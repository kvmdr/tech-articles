---
title: "Thick LVM in production, LVM-thin at the DR site: what works on Proxmox and what to watch"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/proxmox-thick-lvm-to-thin-cover-en.png
tags: proxmox, disasterrecovery, storage, sysadmin
---

A very common Proxmox VE layout looks like this: production VMs live on a SAN LUN presented over Fibre Channel or iSCSI, formatted as shared **thick LVM** so every node in the cluster can run them. The DR site is smaller and cheaper, usually local disks with **LVM-thin**, the default `local-lvm` storage.

So the question comes up a lot: can VMs on thick LVM be recovered onto LVM-thin? The short answer is yes. This article explains why, which recovery paths work, which one does not, and what to watch on the thin side.

## Thick and thin in one minute

* **Thick LVM** (`lvm`) allocates the full size of every disk up front. A 500 GB disk takes 500 GB of the volume group the moment it is created. It is simple, predictable and it is the type Proxmox uses for **shared** block storage on a SAN, because thin pools cannot be shared between nodes.
* **LVM-thin** (`lvmthin`) allocates space only when the guest writes to it. A 500 GB disk that holds 80 GB of data uses about 80 GB of the pool. Snapshots are cheap and fast. A thin pool is local to one node.

Both store VM disks as **raw block devices**. There is no format conversion between them, which is why moving data from one to the other is straightforward.

## What works

### Backup and restore

Backups taken with vzdump or Proxmox Backup Server can be restored to any storage, regardless of where the VM ran:

```bash
qmrestore /mnt/backup/vzdump-qemu-101.vma.zst 101 --storage local-lvm
```

On storage that starts out zeroed, like LVM-thin, the restore skips large runs of zeros. A thick 500 GB disk holding 80 GB of data comes back as a thin volume using roughly 80 GB.

Two details matter here:

* **Leave thin pool zeroing on** (the default). The restore assumes skipped regions read back as zero. With zeroing turned off, those regions can contain old data from earlier volumes, and the restored VM may not boot.
* **Live restore** (starting the VM while it restores from Proxmox Backup Server) can allocate the whole disk. Enable `discard` on the VM disk and run `fstrim` in the guest afterwards to give the space back to the pool.

### Move Disk and migration

Within a cluster, **Move Disk** copies a disk from thick LVM to LVM-thin while the VM runs:

```bash
qm disk move 101 scsi0 local-lvm --delete 0
```

Keep `--delete 0` until you have checked the copy. The same applies to migrating a VM to a node that only has thin storage: choose the target storage during the migration.

### Copying the raw device yourself

Because both sides are raw block devices, you can also copy the LV directly. Create a fresh thin volume of the same size, then copy without writing zeros into it, for example with `qemu-img convert -n -O raw --target-is-zero` or `dd conv=sparse`. Writing zeros would allocate them in the pool and waste the benefit of thin provisioning.

## What does not work

**Proxmox storage replication** (`pvesr`, the Replication tab) only supports **ZFS**. It does not work with thick LVM or LVM-thin at all. It uses snapshots so that, after the first full copy, only new data is sent, and ZFS can produce those incremental snapshot streams natively. LVM has no built-in send and receive. For LVM-thin, the low level `thin_delta` tool from thin-provisioning-tools can list the blocks that changed between two snapshots, but Proxmox does not use it. Replication jobs also target other nodes in the same cluster, so it is not a tool for a separate DR site. Teams sometimes plan DR around it and find this out late. If your production is on LVM over a SAN, replication has to come from the backup layer, from the storage array, or from a DR tool that works at the VM level.

## Snapshots on thick LVM

Historically thick LVM had no snapshot support in Proxmox. Since **Proxmox VE 9**, thick LVM can do snapshots as a **volume chain** (qcow2 layered on LVM volumes). It is still marked a **technology preview**, with open issues such as a disk size limit of about 16 TiB. If your DR process depends on snapshots on the production side, test it carefully or keep snapshot based steps on the thin side.

## What to watch on the thin side

### Overcommit

Thin pools let you allocate more virtual disk space than the pool really has. That is the point of thin provisioning, and also the main risk. When a thin pool fills up, writes fail and VMs stop. During a real disaster, every recovered VM starts writing at once, so the pool fills faster than it did in testing.

Check usage regularly:

```bash
lvs -o lv_name,lv_size,data_percent,metadata_percent pve/data
```

Alert on both **data** and **metadata** usage. A full metadata area stops the pool just as surely as full data space.

### Autoextend

If the volume group has free space, LVM can grow the pool automatically. In `/etc/lvm/lvm.conf`:

```
thin_pool_autoextend_threshold = 80
thin_pool_autoextend_percent = 20
```

This only helps if there is free space left in the volume group, so size the volume group with headroom.

### Sizing the DR pool

Size the pool for the **data actually written** across all protected VMs, not for their provisioned size, then add headroom for:

* growth between now and the day you fail over,
* the extra writes that happen after failover, when DR becomes production,
* snapshots kept for testing or for point in time recovery.

A reasonable starting point is used data plus 30 to 50 percent.

### Discard

Enable `discard` on VM disks and keep TRIM running in the guests (`fstrim.timer` on Linux, the default optimisation task on Windows). Without it, blocks freed inside the guest stay allocated in the pool and usage only ever goes up.

### Performance

LVM-thin has some overhead compared with thick LVM, mostly on the first write to new blocks and when many snapshots exist. For most DR sites this is fine. If a recovered workload is very write heavy, test it on the DR hardware before you need it.

## A short checklist

| Check | Why |
|---|---|
| DR thin pool sized for used data plus headroom | A full pool stops every recovered VM |
| Data and metadata usage monitored | Either one filling up stops the pool |
| Thin pool zeroing left on | Restores rely on skipped regions reading as zero |
| `discard` enabled, TRIM running in guests | Keeps the pool from growing forever |
| Not relying on `pvesr` for LVM | Storage replication is ZFS only |
| Restore tested to the thin pool | Proves boot, size and performance before a real event |

## The short version

Thick LVM in production and LVM-thin at the DR site is a normal and sensible combination. Both use raw disks, so backups, Move Disk and direct copies all work, and the DR copy only uses the space your data needs. The things to get right are on the thin side: size the pool for real data with headroom, monitor data and metadata, keep zeroing and discard on, and test a restore before the day you need it.
