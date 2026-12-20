---
title: "How native VM and container replication works on Proxmox VE, and where it stops"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/pve-replication-cover-en.png
tags: proxmox, disasterrecovery, virtualization, security
---

*The current state of replication for Proxmox, and why it is not ready for DR in the age of AI*

Replication is where disaster recovery starts. It decides your RPO: how much work you lose when a host, a site or a ransomware attack takes your VMs and containers away. Proxmox VE gives you several native ways to copy them from one place to another. None of them was built as disaster recovery, and in 2026 that gap matters more than it ever has.

## Why the bar moved in 2026

Attacks no longer move at human speed.

- Unit 42 investigated an intrusion where AI agents did the reconnaissance, access and lateral movement, breaching an enterprise network in **under 10 hours**, against roughly **two weeks** for a human team ([The Register](https://www.theregister.com/security/2026/09/02/ai-agents-carried-out-every-step-of-this-ransomware-attack-then-left-the-victim-an-80-page-security-audit/5294009)).
- In July 2026 a ransomware campaign known as JADEPUFFER was run **from start to finish by an AI model** ([DSCI threat report](https://www.dsci.in/files/content/advisory/2026/threat-report-september-26.pdf)).
- **79%** of ransomware attacks in Sophos' 2026 survey started with **compromised identities** ([Sophos](https://www.sophos.com/en-us/press/press-releases/2026/07/79-percent-ransomware-attacks-originate-from-compromised-identities)), and victims whose backups were compromised paid far more often, **67% against 36%** ([Sophos, via Backup Drill](https://backupdrill.com/research/backup-restore-failure-statistics)).

So a DR copy now has to do four things: stay seconds behind production, keep points in time from *before* the attack, sit where an attacker inside a VM cannot reach it, and be tested without stopping the business. Here is how the Proxmox options measure up.

## Proxmox replicates at the storage layer

![Native Proxmox VE replication options](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/pve-replication-native-options-en.png)

### ZFS storage replication

Proxmox VE's built in replication (`pvesr`) "replicates guest volumes to another node so that all data is available without using shared storage" ([Proxmox VE docs](https://pve.proxmox.com/pve-docs/chapter-pvesr.html)). Its stated purpose is to bring redundancy to guests on local storage and to reduce migration time.

- **ZFS only.** The only storage type the documentation lists is local ZFS.
- **One minute at best.** "The minimum replication interval is one minute"; new jobs default to every 15 minutes ([Proxmox wiki](https://pve.proxmox.com/wiki/Storage_Replication)).
- **Data loss is expected.** The wiki says plainly that "there may be some data loss between the last synced time and the time a node failed."

Proxmox VE 9.3, released 25 November 2026, added an option to skip freezing the guest filesystem during replication. Extending replication beyond ZFS is still a roadmap item ([Proxmox VE roadmap](https://pve.proxmox.com/wiki/Roadmap)).

### Ceph RBD mirroring

If both sites run Ceph, RBD mirroring copies block devices between clusters in journal mode or snapshot mode ([Proxmox wiki](https://pve.proxmox.com/wiki/Ceph_RBD_Mirroring)).

- **Command line only.** Users, keyrings, pool peering and the `rbd-mirror` daemon are all set up by hand on both clusters.
- **Manual failover.** You promote the images on the second site yourself and copy the VM and container configuration files across yourself.
- **Journal mode has a cost.** Every write goes to the data and to the journal. If the target cannot keep up, journal objects can fill the source cluster. Containers need KRBD, which does not support journal mirroring, so they fall back to snapshot mode.

### Proxmox Backup Server

PBS is backup, not replication. Sync jobs copy a datastore to or from another PBS on a schedule ([PBS docs](https://pbs.proxmox.com/docs/managing-remotes.html)). Getting a VM back means a restore, and your RPO is your backup schedule.

### Proxmox Datacenter Manager

Datacenter Manager 1.0 (December 2025) brought cross cluster live migration ([Proxmox](https://proxmox.com/en/about/company-details/press-releases/proxmox-datacenter-manager-1-0)). Live migration needs both sites up, so it helps planned maintenance, not disasters. The latest release, 1.2 (2 December 2026), lists no replication or DR features. "Off-site replication copies of virtual guests for manual recovery on a datacenter failure (not HA)" sits on the roadmap as a direction, without a date ([PDM roadmap](https://pdm.proxmox.com/roadmap.html)).

## Where it stops

**Storage.** If your VMs live on LVM thin, LVM thick, iSCSI or FC LUNs, directory storage or NFS, Proxmox has no built in replication for them at all. Many production clusters sit exactly there.

**Time.** A replica is only as recent as its last sync, and only as clean as the data it copied. If ransomware encrypts a disk, the next sync copies the encrypted blocks. What you need then is a point in time from before the encryption started, and replication alone does not give you a timeline to choose from.

![A replica copies the attack too. Recovery points don't.](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/pve-replication-replica-vs-recovery-point-en.png)

**Testing.** Arcserve found that **24.1%** of organisations have never tested a full recovery ([StorageNewsletter](https://www.storagenewsletter.com/2026/06/10/arcserve-report-65-of-organizations-overestimate-ransomware-recovery-readiness/)). If a test means stopping replication or promoting the only good copy, people simply do not test.

## Orchestration is half of DR, and failback is where native tools break

Copying blocks is the easy half. A failover is a sequence: bring up the right VMs and containers in the right order, give them the right addresses at the DR site, prove they work, and later bring everything home again without losing what changed while you were away. That sequence is orchestration, and Proxmox does not ship it.

![Replication is one step. Orchestration is the rest.](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/pve-replication-orchestration-en.png)

Blockbridge mapped VMware's DR features to native Proxmox tools in 2026 ([Blockbridge technote](https://kb.blockbridge.com/technote/proxmox-vmware-disaster-recovery/)) and found:

- **No recovery plan.** "Proxmox has nothing that holds a recovery plan." The runbook lives in scripts and documents outside the platform.
- **No start order** at the DR site, and **no copy of guest configurations** to a second cluster.
- **No re-addressing.** Guests that were not prepared for it have to be given new IP addresses by hand.
- **No test mode**, so a rehearsal means cloning or restoring onto an isolated network yourself.
- **No failback across sites.** Replication has to be reversed by hand, one guest at a time.

Failback is where this hurts most, because it happens when the team is tired and the original site has just come back:

- **ZFS replication with HA.** When a failed node rejoins, the move back can fail because old volumes are still sitting on it. In one 2026 forum report, failback broke with "volume ... already exists" and retried every 10 seconds; Proxmox staff suggested removing the volume on the failed node by hand ([Proxmox forum](https://forum.proxmox.com/threads/vm-failback-with-cloudinit-and-zfs-replication-fails.181516/)). Users have reported the same pattern since replication first shipped ([pve-devel, 2017](https://pve.proxmox.com/pipermail/pve-devel/2017-November/029583.html)), and the usual fix is deleting volumes and editing jobs manually.
- **Ceph RBD mirroring.** After an unplanned failover the old primary still believes it owns the image, "so the return trip goes through split-brain and a from-scratch resync every time" ([Proxmox forum](https://forum.proxmox.com/posts/865222/)). That is a full copy of every disk over the site link. One user following the Proxmox wiki found that after failback, every change made at the DR site was gone ([Proxmox forum](https://forum.proxmox.com/threads/im-struggle-with-failback-in-ceph-rbd-mirror.187141/)).

A DR product earns its place here: one plan that knows the order, the addresses and the recovery point, a test you can run on a Tuesday afternoon without touching production, and a failback that brings everything home in order.

## Side by side

| | ZFS replication | Ceph RBD mirroring | PBS sync | KVMDR |
|---|---|---|---|---|
| Storage | Local ZFS only | Ceph at both sites | Any (backup) | Works on the host, above the storage |
| Best case RPO | 1 minute interval | Depends on mode and link | Backup schedule | Seconds (near sync) |
| Recover to a point before the attack | No, latest sync only | No, latest mirrored state | Only to a backup | Yes, any recovery point |
| Failover | HA restart on the replica node | Manual promote and config copy | Restore | One click |
| Failback | Manual cleanup after HA failover | Split brain and full resync | Restore again | Yes, staged return to source |
| Recovery plan | No | No | No | Yes, groups with boot order |
| Boot order and Re-IP | No | No | No | Yes |
| VM and container configs at DR site | Shared within the cluster | Copied by hand | In the backup | Yes |
| DR test without disruption | No | No | Manual restore | Yes, simulation VM |
| Containers (LXC) | Yes | Snapshot mode only | Yes (backup) | Yes, Proxmox VE to Proxmox VE |

## KVMDR: the complete DR operation, with RPO and RTO turbo charged

KVMDR is not another way to copy disks. It is the complete DR operation for Proxmox VE, oVirt and OLVM, every step from the diagram above in one product, for VMs and containers.

**RPO turbo charged: seconds, not minutes.** KVMDR replicates every change from the hypervisor host in near sync, with nothing installed inside the guest. Native replication waits a minute at best and 15 minutes by default. KVMDR keeps recovery points seconds apart, so you lose seconds of work, not a schedule's worth.

**RTO turbo charged: recover in a click, not a project.** No restore from backup, no promoting images by hand, no scripts at 3am. Consistency groups bring linked VMs back together in boot order with automatic Re-IP, and failover is one click.

**Every step of DR, built in:**

- **Replicate** in near sync, with recovery points kept outside the VM so ransomware inside a guest cannot stop protection or delete them.
- **Plan** with consistency groups, boot order and Re-IP for the DR site.
- **Test** any time with a simulation VM, isolated from production, while protection keeps running.
- **Fail over** whole applications in one click.
- **Fail back** with a staged return to source when the original site is ready, without the manual cleanup and full resyncs native tools need.
- **Recover from ransomware** by rolling back to the moment before the attack, not last night's backup, with AI detection that flags suspicious activity early.
- **Keep history** with long term archives for compliance and deep rollback.
- **Go across hypervisors**, replicating between Proxmox VE and oVirt or OLVM in either direction.

At the DR site KVMDR writes to the storage you already have: LVM, ZFS, Ceph or directory storage on Proxmox VE. Containers are protected the same way as VMs between Proxmox VE sites.

Proxmox gives you good building blocks: redundancy for local storage, faster migration and solid backup. Attacks that run at machine speed need the finished operation: an RPO in seconds, recovery in a click, and a DR test you can run today without anyone noticing.

---

Try it on your own lab with the [7 day free trial](https://kvmdr.ai/free-trial/), watch the how to videos on the [KVMDR community page](https://kvmdr.ai/community.html), or learn the DR fundamentals behind all of this at the [KVMDR DR Academy](https://academy.kvmdr.ai).
