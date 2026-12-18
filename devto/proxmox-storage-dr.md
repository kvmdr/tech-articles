---
title: "LVM thin, thick LVM or ZFS: how KVMDR protects each Proxmox storage type and keeps replication near real time"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/proxmox-storage-dr-cover-en.png
tags: proxmox, disasterrecovery, storage, zfs
---

Ask a room of Proxmox admins how their DR copies are stored and you get three answers: LVM thin, thick LVM on a SAN, or ZFS. Each behaves differently. Thin pools allocate on write and snapshot cheaply. Thick LVM allocates everything up front and has no usable snapshots of its own. ZFS has snapshots and clones built in, and Proxmox's own storage replication works only with ZFS.

A DR tool that treats all three the same way ends up wasting space, keeping only the latest copy, or quietly not supporting one of them. KVMDR takes another route: changes are captured the same way for every VM and container, and the DR copy and its recovery points are kept in whatever form suits the storage at the DR site. This article explains what that means for each storage type, and how replication stays a few seconds behind production while it does.

![KVMDR captures changes at the hypervisor and keeps the DR copy on LVM thin, thick LVM or ZFS at the DR site](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/proxmox-storage-dr-overview.png)

## Production storage does not change how you are protected

KVMDR captures changes at the hypervisor, above the storage layer. It does not rely on snapshots of the production disk or on features of the storage array, so production is never paused or snapshotted to make a copy, and the way a VM is protected is the same whatever its disks sit on.

That split keeps things simple. The production side only answers "what changed?". How a DR copy is kept, versioned, tested and booted is decided at the DR site, by the storage that lives there.

## Where the DR copy lives

Proxmox boots a VM only from storage attached to the host, so KVMDR keeps a warm, bootable copy of every protected VM on the DR host's own storage. You choose that storage per pair: LVM thin, thick LVM or ZFS.

Recovery points are not a second full copy of the disk. They live in the DR storage itself, which keeps the space they use close to the data that actually changed.

![How LVM thin, thick LVM and ZFS keep recovery points, run simulation VMs, go back to an earlier point and protect containers](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/proxmox-storage-dr-storage-types.png)

### LVM thin: the recommended choice

On LVM thin, recovery points are thin snapshots in the same pool as the DR copy. Thin snapshots are copy on write, so a point costs only the blocks that changed after it. A simulation VM runs on its own thin snapshot, so testing never touches the DR copy, and a restore keeps an undo point so it can be rolled back.

It is the simplest layout and the one we recommend for most DR sites. The usual thin pool rules apply: size the pool for data actually written plus headroom, and watch both data and metadata usage. Our earlier article on [thick LVM in production and LVM thin at the DR site](https://blog.kvmdr.ai/thick-lvm-in-production-lvm-thin-at-the-dr-site-what-works-on-proxmox-and-what-to-watch) covers those in detail.

### Thick LVM: points without native snapshots

Thick LVM is common where the DR site uses a SAN volume group, but it gives very little to build on: every volume is fully allocated, and snapshot support in Proxmox is still a technology preview.

So on thick LVM, KVMDR keeps the recovery points together with the DR disk in its own volume, and grows that volume as points accumulate. You get the same recovery points, simulation, point in time recovery and file level recovery as on thin, with no second copy of the disk. If the volume group itself runs short of space, KVMDR raises a critical alert, so keep free space in it for the changes your retention holds. One difference to plan for: failback from a thick LVM DR disk copies the whole disk back.

### ZFS: snapshots and instant clones

On ZFS, each DR disk is a zvol and recovery points are ZFS snapshots of it. A simulation VM or a file level recovery runs on an instant clone of the point, which uses space only for what it writes. Going back to an earlier point does not throw away the later ones: they are kept until retention removes them, so you can still move forward again if the first point you tried was not the right one.

Mark the ZFS storage as thin provisioned in Proxmox, so DR disks take only the space actually written.

### Containers

LXC containers are protected too, at the block level, without snapshots and without restarting the container. They are protected to LVM or LVM thin. On ZFS, Proxmox keeps a container as a filesystem rather than a block volume, so containers on ZFS are not covered yet.

## How replication stays near real time

Keeping points well is half the job. The other half is keeping the DR copy a few seconds behind production through everything real networks and real hosts throw at it.

### Continuous, not scheduled

There is no replication schedule. Changes are sent as they happen, which is near sync replication: the DR site runs a few seconds behind production over an ordinary WAN link, without the latency limits of synchronous replication. Recovery points are available about 5 seconds apart across a 30 day window.

### Interruptions replay, they do not restart

Every piece of replication work is checkpointed. If a cycle is interrupted by a dropped link, a host reboot or a restart, it picks up where it stopped on the next pass, with nothing lost and nothing applied twice. The first full copy of each disk works the same way: an interrupted initial sync resumes from where it stopped instead of starting again, which on a large VM over a WAN is the difference between losing minutes and losing a day.

### When the DR site goes away

![Normal replication, a DR site outage and catching up: held changes are applied oldest first and new changes queue behind them](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/proxmox-storage-dr-outage.png)

If the DR site stops answering, the pair is flagged within seconds and capture on the production side carries on regardless. When the DR site returns, the changes that were held are applied first, oldest first, and new changes queue behind them. Order matters: applying a newer change before an older one to the same data would leave the DR copy wrong without any visible error.

### No shared storage between sites

Replication travels between the sites over one encrypted connection, and nothing at the DR site has to be visible to production. That is why the DR copy can sit on any of the three storage types above: the DR host writes it locally.

### After failover, protection keeps going

When you fail over, the VM at the DR site is protected from the moment it starts. When the original site is back, failback moves only what changed during the outage, not the whole disk, except from thick LVM as noted above.

## Sizing the DR storage

Recovery points live on the DR storage, so it holds the DR copy plus the changes kept by retention. KVMDR keeps 30 days of points and clears old ones in batches, so at its peak the storage holds up to about 60 days of changes. Size for that, and keep DR copies on a capacity tier: they do not need the performance of your production array.

## The short version

Capture works the same for every VM and container and never touches production snapshots. At the DR site, each storage type keeps its recovery points in a way that suits it: thin snapshots on LVM thin, points kept with the disk in its own volume on thick LVM, and ZFS snapshots with instant clones on ZFS. Interrupted work replays instead of starting over, and a DR outage only delays changes, it never loses them. Whichever storage your DR site runs, you get the same result: a warm copy a few seconds behind, and 30 days of points to test or recover from.
