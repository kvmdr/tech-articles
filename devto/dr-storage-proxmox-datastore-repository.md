---
title: "DR storage on Proxmox VE: the datastore, the repository and why they are separate"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/dr-storage-proxmox-cover-en.png
tags: proxmox, disasterrecovery, storage, vmware
---

A KVMDR DR site on Proxmox VE uses two storage areas. The DR datastore holds a warm copy of every protected VM and container. The replication repository holds everything KVMDR needs to rebuild any point in time. Teams coming from VMware often ask why both cannot live in one datastore, the way they did on VMFS. This post explains what each area holds, why KVMDR keeps a warm DR copy at all, and why Proxmox VE needs two allocations today.

This post is a short version of our white paper. The full paper is free to download: **[DR Storage on Proxmox VE: Datastore and Repository (PDF)](https://kvmdr.ai/docs/KVMDR_DR_Storage_on_Proxmox_VE_Whitepaper.pdf)**.

![Production Proxmox VE hosts replicate in near sync over one encrypted port to the DR site, where changes land in the repository and are applied to the warm DR copies on the DR datastore](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/dr-storage-proxmox-overview.png)

## Two storage areas, two jobs

| | DR datastore | Replication repository |
|---|---|---|
| What it holds | A warm DR copy of each protected VM and container, ready to start, with its recovery points | The base copy, deltas and journal behind your recovery points, the archive and KVMDR's own records |
| Where it lives | On the DR host itself: Proxmox VE starts a VM only from storage on its host | On storage that KVMDR mounts and manages at the DR site |
| Storage options | LVM thin (recommended), thick LVM or ZFS. Containers: LVM or LVM thin | An NFS share, an iSCSI LUN, or a block device on the KVMDR manager: an FC LUN or a virtual disk from Proxmox VE storage such as LVM, ZFS or Ceph |
| Grows with | About 1x the used data you protect, plus the changes kept for recovery points | About 1x the used data for the base copy, plus daily change rate × retention days, plus archive |

With TLS only, the default transport, changes cross between the sites on one encrypted port, land in the repository at the DR site and are applied to the warm DR copies on the DR datastore. Only the DR site needs a repository, and no storage is shared between the sites.

## What the repository holds

The repository is KVMDR's own store at the DR site, and everything in it is encrypted at rest.

| Item | What it is | Kept for |
|---|---|---|
| Base copy | The full copy of each disk, taken at initial sync. The deltas build on it | While protected |
| Deltas | Each cycle's changes, timestamped and linked to the one before, so any point can be rebuilt | 30 days (up to 60 on disk between cleanups) |
| Journal files | Each capture lands here first. An interrupted cycle replays from it, so nothing is lost or applied twice | Until applied at DR |
| Journal DB copy | The index of every recovery point, kept current so the managers can be rebuilt, even if both are lost | Always current |
| Archive | An indexed copy for long term points, seeded from a DR snapshot and updated nightly. Each monthly or yearly point is a searchable snapshot of it | Monthly: 1 to 24 months. Yearly: 1 to 10 years |
| Setup files and witness | Both sites' setup files, used to rebuild the managers, and the witness the managers use for failover | Always current |
| Working space | Catalogs, logs, reports and restores in progress | A small share |

## Why KVMDR keeps a warm DR copy

The DR copy is always warm and bootable. Each DR VM is created once, during initial sync, its disks sit on the DR host's Proxmox VE storage, and every change is applied to them in near sync.

* **Faster failover.** Failover starts the DR VM that is already there. Without a warm copy, every VM would first be created and its disks copied onto Proxmox VE storage.
* **Recovery time that does not grow with disk size.** Before the VM boots, only the changes not yet on the DR copy are applied.
* **No second copy.** Simulation and point in time recovery run from the warm copy's snapshots.
* **The trade.** About 1x the protected data on the DR datastore. VM creation and the full copy happen once, at initial sync, not at failover.

## Why they are two allocations today

Proxmox VE keeps VM disks on block storage. LVM, LVM thin, ZFS and Ceph RBD store each disk as a raw volume. Shared LVM on an iSCSI or FC LUN lets every node in a cluster use those volumes, but the nodes share volumes, not a file system.

The repository is a file system that several KVMDR nodes work with. A LUN with XFS or ext4 is safe on one node at a time; mounted on two at once, it risks corruption. So KVMDR uses an NFS share, or a block device that one KVMDR manager mounts and serves to the others over port 8445.

> **In short:** the DR datastore and the repository can come from the same array, or even the same Proxmox VE storage, but each needs its own allocation. What Proxmox VE does not offer is one shared file system on a LUN that holds both.

## Why VMware DR can use one datastore

On VMware vSphere, a SAN LUN is formatted with VMFS, VMware's cluster file system. Every ESXi host mounts the same datastore at the same time, and VMFS uses on disk locking so that two hosts never write the same VM's files. VM disks are files on VMFS, so a DR product for vSphere can keep the replica disks and the journal side by side in one datastore, and some do so by default.

Proxmox VE has no built in equivalent of VMFS. Cluster file systems such as OCFS2 can be set up by hand, but Proxmox does not officially support them.

![On VMware every ESXi host mounts one VMFS datastore holding the replica disks and the journal. On Proxmox VE with KVMDR today, the warm DR copies and the repository are two separate allocations](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/dr-storage-proxmox-vmfs.png)

## What to allocate at your DR site

* **DR datastore.** Proxmox VE storage on each DR host. LVM thin is recommended; thick LVM and ZFS work too. Containers go to LVM or LVM thin.
* **Repository.** An NFS share, an iSCSI LUN, or a block device on the KVMDR manager. A block device repository is mounted by that manager only; never mount it on a Proxmox VE host.
* **Transport.** With TLS only, the default, only the DR site needs a repository and no storage is shared between the sites. Hybrid writes straight to a repository that both sites can reach.
* **Archive.** Optional monthly and yearly points can go to a separate NFS share.
* **Sizing.** Plan 2.5 to 3 times the protected data across both areas at the DR site, and work out exact figures with the [DR storage calculator](https://kvmdr.ai/storage-calculator.html). DR storage does not need to match your production array; a capacity tier suits it.

**[Download the full white paper (PDF)](https://kvmdr.ai/docs/KVMDR_DR_Storage_on_Proxmox_VE_Whitepaper.pdf)**

*Sources: [VMware vSphere: VMFS datastore concepts](https://docs.vmware.com/en/VMware-vSphere/7.0/com.vmware.vsphere.storage.doc/GUID-52DC7277-5321-4BB5-86B4-D73D258F6529.html) · [Proxmox VE wiki: Storage](https://pve.proxmox.com/wiki/Storage) · [Proxmox forum: VMFS equivalent in Proxmox?](https://forum.proxmox.com/threads/vmfs-equivalent-in-proxmox-shared-iscsi-filesystem-across-multiple-nodes.179209/)*
