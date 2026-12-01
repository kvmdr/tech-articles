---
title: "Moving from VMware to Proxmox VE: migrate first, then protect"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/vmware-to-proxmox-cover-en.png
tags: proxmox, vmware, virtualization, devops
---

Since the Broadcom acquisition, most VMware customers have started to move at least part of their estate elsewhere. CloudBolt's January 2026 survey of 302 enterprise IT leaders found that **86% are actively reducing their VMware footprint**, and a Rimini Street study published in October 2026 found that **90% are considering alternatives**.

For workloads staying on premises, Proxmox VE is a common destination. It is built on KVM and QEMU, it has clustering, live migration and a familiar web interface, and since Proxmox VE 8.2 it includes an import wizard that reads VMs straight from ESXi.

This post is a short version of our white paper. The full paper, with a printable checklist, is free to download: **[Moving from VMware to Proxmox VE: Migrate, Then Protect (PDF)](https://kvmdr.ai/docs/KVMDR_VMware_to_Proxmox_Whitepaper.pdf)**.

![Migrate, protect, prove](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/vmware-to-proxmox-flow.jpg)

## 1. Plan before you move anything

* **Inventory** every VM: OS, CPU, memory, disks, datastore and network. Flag VMs with snapshots, encrypted disks, vSAN storage or a virtual TPM, because each needs extra work.
* **Waves**: group VMs by application and dependency, and move the lowest risk ones first.
* **Downtime**: each VM is powered off for a consistent copy, so agree short windows with the application owners.
* **Rollback**: keep the original VMware VM powered off but intact until the migrated one is signed off.
* **Test move**: prove storage, network and drivers with one low risk VM first.

> Golden rule: a VM must never run in VMware and in Proxmox VE at the same time. Running both risks disk corruption.

## 2. Prepare each VM on the VMware side

* Record the network settings. The adapter name changes after the move.
* Remove VMware Tools while the VM is still on VMware. It is much harder afterwards.
* Windows: install the VirtIO drivers, and remove any static IP to avoid duplicate address warnings.
* Linux: make sure the VirtIO drivers are in the initramfs.
* Remove snapshots (they slow the import a lot) and storage policy encryption (encrypted disks cannot be imported).
* Move disks off vSAN, and rename datastores with special characters such as `+`.
* If a virtual TPM is used, for example with BitLocker, keep the recovery keys to hand. vTPM state cannot be migrated.

## 3. Run the import wizard

1. **Datacenter → Storage → Add → ESXi**, with an administrator account. Connect to each ESXi host directly; going through vCenter is much slower.
2. Select the ESXi storage, pick a VM and click **Import**.
3. Choose the target storage and network bridge, and check the **Advanced** and **Resulting Config** tabs.
4. Power off the source VM and start the import.
5. Boot the VM in Proxmox VE.

**Live import** boots the VM while its data is still copying, which shortens downtime. If the import fails, anything written since it started is lost, so try it on a low risk VM first. For large estates, run no more than about four disk imports at once to stay within ESXi connection limits and host memory.

## 4. Settings after the move

| Setting | Recommendation |
|---|---|
| CPU type | `host` if all nodes share the same CPU, otherwise `x86-64-v2` or `v3` |
| Disk | SCSI on VirtIO SCSI single, with Discard and IO thread |
| Network | VirtIO |
| Memory | Ballooning device enabled |
| Guest agent | QEMU guest agent installed |
| Firmware | SeaBIOS for BIOS guests, OVMF with an EFI disk for UEFI guests |
| Windows | Switch the boot disk to VirtIO SCSI once the driver is loaded |

## 5. The gap after you land

Once the VMs run on Proxmox VE, the next question is how they are protected. Proxmox VE gives you scheduled backups, scheduled ZFS storage replication, and HA that restarts VMs when a node in the same cluster fails. These are valuable, but they are not site level disaster recovery.

| Need | Backups and cluster HA | Disaster recovery |
|---|---|---|
| Data loss after an incident | Back to the last scheduled job | Seconds, with continuous replication |
| Losing the whole site | Restore to new hardware | Fail over to a running copy at a second site |
| Proving recovery works | Manual restore tests, often skipped | Routine tests that never touch production |
| Ransomware | Find a clean backup, then restore | Roll back to just before the attack |

Teams that relied on VMware replication before the move usually still owe recovery commitments to boards, regulators and insurers. Those do not change with the hypervisor, so protection should be in place before a migrated VM is called finished.

![Roll back to the clean point before the attack](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/vmware-to-proxmox-rollback.jpg)

## 6. A sequence that works

**Plan → Build → Migrate → Validate → Protect → Prove.** Switch on replication to the DR site as each wave lands, run a recovery Simulation to prove it, and only then retire the VMware copies.

That last part is what we build at KVMDR: near sync replication for Proxmox VE, oVirt, OLVM and RHV, one click failover and failback, Simulation in an isolated network, and ransomware rollback.

**[Download the full white paper and checklist (PDF)](https://kvmdr.ai/docs/KVMDR_VMware_to_Proxmox_Whitepaper.pdf)**

*Sources: [CloudBolt, Feb 2026](https://www.cloudbolt.io/company/news/new-cloudbolt-research-86-of-companies-actively-reducing-their-vmware-footprint/) · [Computing, Oct 2026](https://www.computing.co.uk/news/2026/90-per-cent-vmware-users-eyeing-exit) · [Proxmox VE wiki: Migrate to Proxmox VE](https://pve.proxmox.com/wiki/Migrate_to_Proxmox_VE)*
