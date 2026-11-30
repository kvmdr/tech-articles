---
title: Migrating off VMware to KVM? The hypervisor is the easy part
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/kvm-migration-cover-en.png
tags: proxmox, virtualization, sysadmin, devops
---

Since Broadcom changed VMware's licensing, a lot of teams are moving their estates to KVM: Proxmox VE, oVirt, RHV and OLVM. Most of them find the same thing within a few months. Swapping the hypervisor is the straightforward part. The real project is everything that used to sit around it.

## What you are actually leaving behind

On vSphere you were inside a mature ecosystem: backup, replication, DR, monitoring and automation, much of it from third parties, all built to work together. The hypervisor has a clear KVM equivalent. A lot of that surrounding tooling does not.

| Layer | What it gives you | Typical state on KVM today |
|---|---|---|
| Backup | Point in time copies, retention, file and VM restore | Good and improving (Proxmox Backup Server, oVirt incremental backup API) |
| Disaster recovery | Continuous replication, orchestrated failover and failback, recovery testing | The biggest gap. Rarely native, often missing |
| Monitoring | Health, capacity and performance across the estate | Workable with open tooling, but you assemble it |
| Automation | Provisioning, config, lifecycle | Strong primitives (API, Ansible, Terraform), integration is on you |
| Support | An accountable support path and lifecycle | Depends on the platform and partner you pick |

A monitoring gap shows up gradually. A DR gap shows up all at once, on the worst possible day.

## Why DR is the gap that hurts

Backup and DR get lumped together, but they answer different questions:

* **Backup** answers "can I get yesterday's data back?" Copies are hours old and a full restore takes as long as it takes.
* **DR** answers "can the business run from another site in minutes, with seconds of data loss?"

What the KVM platforms give you natively:

* **Proxmox VE** has storage replication (`pvesr`), but it needs ZFS, runs on a schedule (one minute at best) and replicates between nodes of the same cluster. It is great for fast local HA, not a second site with its own failure domain.
* **oVirt / RHV / OLVM** document an active passive DR setup driven by Ansible, but it relies on replication at the storage array level. No array replication, no DR.
* Neither gives you orchestrated failover of a group of dependent VMs, or a way to test recovery while replication keeps running.

So if your old runbook said "fail over the ERP stack to site B and keep replicating", that capability did not migrate with your VMs.

## Six capabilities to plan before cut-over

1. **Backup with verified restore.** File and VM level, and routinely test restored. An untested backup is an assumption.
2. **DR, not just backup.** Changed block replication to a separate site, failover and failback across groups of dependent VMs, and recovery tests that do not stop replication.
3. **Monitoring.** One view of health, capacity and performance, so problems surface before the outage.
4. **Automation.** Provisioning and recovery steps written as code, not as a wiki page someone follows at 3am.
5. **Ransomware resilience.** Recovery points an attacker cannot rewrite, kept long enough to outlast dwell time, plus detection of abnormal change patterns.
6. **Agentless, native tooling.** Use the platform's own KVM/QEMU interfaces (dirty bitmaps, the backup API) instead of installing an agent in every guest.

## A migration sequence that holds up

* **Inventory the old ecosystem first.** List every backup, DR, monitoring and automation capability you rely on today, and map each to its KVM replacement before moving a single workload.
* **Tier your workloads.** Not every VM needs the same RPO and RTO. Size replication, retention and backup per tier.
* **Size storage for the whole footprint.** Replica, retention journal, archive, and scratch space for recovery tests, not just the running VMs.
* **Prove DR before cut-over.** Run a real failover on the new platform while the old one is still there as a fallback.

## Readiness checklist

- [ ] Backup with test verified restore across all tiers
- [ ] Near continuous, changed block replication to a second site with a configurable RPO
- [ ] Orchestrated failover and failback for groups of dependent VMs
- [ ] Recovery testing without stopping replication
- [ ] Recovery points that cannot be altered, plus anomaly detection
- [ ] Agentless operation using native KVM/QEMU interfaces
- [ ] A clear support path for the platform you chose

## The short version

The move to KVM is real, and for many teams it is the right call. The migrations that stick treat the hypervisor as the starting point. The layer most likely to be underestimated is the one that matters most under pressure: disaster recovery. Design it in from the start, or discover it during an incident.

---

*This is a summary of our free whitepaper, [Migrating to KVM Is an Ecosystem Decision](https://kvmdr.ai/docs/KVMDR_Migrating_to_KVM_Whitepaper.pdf). I build [KVMDR](https://kvmdr.ai), disaster recovery for Proxmox VE, oVirt, OLVM and RHV, so DR is the layer I spend my days on. Questions welcome in the comments.*
