---
title: "Backup is not disaster recovery: good practice for KVM, and how it gets you through ransomware"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/backup-is-not-dr-cover-en.png
tags: disasterrecovery, security, proxmox, sysadmin
---

Almost every KVM estate has backups. Far fewer have disaster recovery. On a quiet day the two look the same. On the day a site goes down or ransomware hits, they are very different things.

This article pulls together the essentials from three of our vendor neutral guides: what disaster recovery actually requires, how to set and prove recovery objectives, and how to recover cleanly from ransomware. Each section links to the full guide if you want the detail.

## Backup and DR answer different questions

Backup answers: **can I get the data back eventually?**

Disaster recovery answers a harder question: **how quickly can the business be running again, and how much data will we lose?**

Those two questions have names, and every DR plan has to define them:

| Objective | What it measures |
|---|---|
| **RPO**, Recovery Point Objective | How much data you can afford to lose, measured as time. It is set by how often changes are replicated, not by your backup schedule. |
| **RTO**, Recovery Time Objective | How long you can be down. It is governed by how quickly workloads come back online, in the right order, on a reachable network. |

RPO is a replication problem. RTO is an orchestration problem. Backup frequency alone decides neither.

When an environment depends on nightly or weekly copies, both numbers degrade quietly until a real outage tests them:

* **Large recovery windows.** Restoring full disk images one after another does not meet a low RTO.
* **Significant data loss.** The gap between backups is, by definition, the data you lose.
* **Unverified recoverability.** A backup that has never been restored is an assumption, not a guarantee.
* **No orchestration.** Bringing dozens of interdependent VMs back in the right order, on the right network, is a manual scramble.

Backup is still necessary. It just is not the same job.

📄 Full guide: [Disaster Recovery for KVM-Based Virtualization](https://kvmdr.ai/docs/KVMDR_DR_for_KVM_Whitepaper.pdf)

## What good DR practice looks like

Disaster recovery is a set of capabilities working together, not one feature. Whatever tooling you choose, a serious DR posture for Proxmox VE, oVirt, RHV or OLVM includes:

1. **Near continuous replication.** Changed blocks are shipped to a second site as they happen, so the recovery copy trails production by seconds, not hours.
2. **Orchestrated failover and failback.** Interdependent workloads come up together in the right order, and you can return to the source cleanly once it is healthy.
3. **Recovery testing that does not touch production.** If a test means pausing replication or risking production, it will be skipped. Being able to start any recovery point in an isolated sandbox while replication carries on is what turns a plan into a proven capability.
4. **Automatic Re-IP.** The recovery site rarely shares production's addressing, so workloads must be readdressed automatically instead of by hand in the middle of an incident.
5. **Immutable recovery points.** Copies that cannot be altered for a defined retention period, so a known good point survives an attack.

And when you design it:

* **Group by dependency.** Put VMs that must fail over together into one consistency group, so application tiers stay coherent.
* **Tier your objectives.** Not every workload needs the same RPO and RTO.
* **Plan capacity for the whole footprint:** the replica, the retention journal, long term archive and space for recovery testing.

## Set objectives you can prove

A single RPO and RTO for the whole estate is almost always wrong: too lax for the systems that matter, too expensive for the ones that do not. Tier workloads by business impact instead:

| Tier | Typical RPO / RTO | Example workloads |
|---|---|---|
| Tier 0, critical | Seconds / minutes | Transactional databases, core revenue systems, authentication |
| Tier 1, important | Minutes / about an hour | Line of business apps, internal APIs, shared services |
| Tier 2, standard | Hours / hours | Reporting, dev and test, batch and back office |

Agree the targets with the business owners who feel the loss, and measure your real change rate and recovery times before you commit a number to the plan.

Then test, because **a protection strategy is only as good as its last verified recovery, not its last successful backup.** A real test checks four things:

* **Recoverability:** the point boots, the filesystem is consistent and the application actually starts.
* **Ordering:** consistency groups come up in dependency order.
* **Network:** Re-IP lands workloads on a reachable network without manual work.
* **Timing:** measured RTO and RPO, compared with the target.

If a test never produces a number you can compare with your objective, it is a demo, not a DR test.

A cadence that scales:

| How often | What to run |
|---|---|
| Continuously | Automated boot and recovery point health checks |
| Monthly | Sandbox recovery of Tier 0 groups, with RTO and RPO measured |
| Quarterly | Full multi group failover rehearsal, including Re-IP and ordering |
| Annually | End to end failover and clean failback, with stakeholders watching |

📄 Full guide: [RPO, RTO & DR Testing](https://kvmdr.ai/docs/KVMDR_RPO_RTO_DR_Testing_Whitepaper.pdf)

## Why backup alone fails against ransomware

Modern ransomware campaigns go after the virtualization layer and deliberately target the backups an organisation would use to avoid paying. The question is no longer whether protection copies exist, but whether a clean one can be found and restored quickly. (For the scale of the problem, see [Ransomware in numbers](https://blog.kvmdr.ai/ransomware-in-numbers-2025-was-a-record-year-and-2026-is-bigger).)

Three outcomes matter:

* **An untouchable point:** a recovery point that predates the attack and cannot be altered.
* **Confidence it is clean:** a way to find the last good copy quickly, by signal rather than trial and error restores.
* **A rehearsed restore:** a tested path to recover and validate in isolation, then return without reinfecting.

### Prepare before the attack

* Immutable recovery points with a defined retention window.
* Retention deeper than attacker dwell time; campaigns often wait days or weeks before triggering.
* Change rate monitoring with a known baseline, so anomalies stand out.
* An isolated recovery network, separate from production.
* Least privilege access to the DR control plane and recovery storage.
* A written, rehearsed runbook with named owners.

### Detect and contain

Bulk encryption leaves a clear signature in a replication stream long before anyone notices locked files: a sudden, sustained spike in change rate across many disks, and changes that stop compressing, because encrypted data is effectively random. When you see it, protect your existing recovery points, isolate affected hosts, mark the time of the first anomaly, and **do not fail over yet**, or you will simply carry the encryption to the recovery site.

### Recover cleanly

1. **Find the last clean point,** working back from the first anomaly.
2. **Restore it into isolation,** never straight into production.
3. **Validate:** it boots, the data is intact and there are no encryption artefacts.
4. **Re-IP and stage,** bringing consistency groups online in dependency order.
5. **Cut over deliberately,** keeping the compromised primary for forensics.
6. **Resume protection** once stable, so the restored site is protected again.

📄 Full guide: [Ransomware Recovery Playbook](https://kvmdr.ai/docs/KVMDR_Ransomware_Recovery_Playbook.pdf)

## The part tools cannot do for you

Every option you have during an incident is decided beforehand: the recovery points you kept, the network you isolated, the runbook you wrote and rehearsed. The teams that recover cleanly are not the ones with the most ambitious targets. They are the ones who rehearse modest, well understood targets often enough that recovery is routine.

That last part is people, not software. If your team wants a structured way to build those skills, [KVMDR DR Academy](https://academy.kvmdr.ai/) covers DR fundamentals, RPO and RTO, testing and ransomware recovery, with a certificate at the end.

## The short version

* Backup gets data back eventually; DR gets the business running again within a set time and data loss.
* RPO is a replication problem, RTO is an orchestration problem.
* Tier your workloads, set targets with the business, and prove them with regular tests that do not touch production.
* Against ransomware, what matters is an immutable point, a quick way to find the clean one, and a rehearsed, isolated restore.
