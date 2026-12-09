---
title: "Continuous data protection, demystified: why it decides how well you fail over, test and fail back"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/continuous-protection-demystified-cover-en.png
tags: disasterrecovery, virtualization, proxmox, sysadmin
---

Ask ten teams how their disaster recovery works and most will describe their backups. Ask how long it takes to get the business running again, test that without touching production, and then move everything back home afterwards, and the answers get vague.

That gap is what continuous data protection (CDP) is for. It is often sold as "faster backup", which undersells it and confuses it. This article explains what CDP actually is, and why it changes three things that backups struggle with: failover, testing and failback.

## Backups, snapshots and CDP are different tools

* **Backups** copy your data on a schedule, usually once a night. They are excellent for keeping data for months or years, and for restoring a single file.
* **Snapshots** freeze a point in time on the same storage. They are fast, but they live next to the data they protect, so they share its fate.
* **CDP** captures every change as it happens, sends it to another site, and keeps a journal of those changes. You can recover to any point inside the journal window, not just to the last scheduled copy.

Most practical CDP for virtual machines is **near sync**: changes are captured continuously and arrive at the DR site a few seconds behind production. That is a very different promise from a nightly backup, and it does not need the low latency links that synchronous replication does.

## Why it matters for failover

Failover is bringing the workloads up at the DR site. Two numbers decide how painful it is.

* **RPO, how much data you lose.** With nightly backups, a failure at 4 pm loses everything since last night. With CDP, you lose seconds.
* **RTO, how long until you are running.** Restoring terabytes from backup takes hours. With CDP the DR copy is already sitting on disk at the DR site, so there is nothing to restore: failover is mostly a matter of booting VMs in the right order.

### Unplanned and planned failover

There are two kinds, and CDP handles both.

* **Unplanned failover** is the disaster: the production site is gone, and you recover from whatever reached the DR site. With near sync CDP that is everything up to a few seconds before the failure.
* **Planned failover** is a move you choose: a data centre migration, a power shutdown, a storm on the way. Production is still running, so the VMs are shut down cleanly, the last changes are sent, and they start at the DR site with **zero data loss**.

### What happens during a failover

1. **Pick the point.** Usually the latest. After ransomware, the minute before the encryption started (more on that below).
2. **Bring the DR copies up at that point.** The disks are already at the DR site, so this takes seconds, not hours.
3. **Boot in order.** Databases first, then application servers, then web tiers. A defined boot order with delays between groups stops applications from starting before their dependencies.
4. **Fix up the network.** VMs land on the DR site's networks, with new IP addresses where the sites use different subnets, and DNS follows.
5. **Start protecting in reverse.** From the moment the VMs run at the DR site, their changes are captured. That is what makes failback cheap later, and it means the DR site is never running unprotected.

### Choosing the point

The journal adds something backups cannot: **choice of point**. In a ransomware attack, the latest copy is already encrypted. With a journal you pick the minute before the encryption started, rather than choosing between "encrypted now" and "clean but a day old". If the first point you try is still infected, you go back further and try again, without losing anything.

### Keeping applications whole

* **Consistency groups.** An application's database, app server and web tier must recover to the same point, or the application comes up broken. CDP tools that group VMs and recover them together solve this.
* **Time it.** The real RTO is the time from "declare a disaster" to "users can work", including the boot order and the network changes, not just the time to start the VMs.

## Why it matters for testing

A DR plan that has not been tested is a hope, not a plan. The reason most teams rarely test is that testing with backups is expensive: restore everything, find an isolated network, and hope nothing leaks into production.

With CDP, testing (often called simulation) becomes routine:

* A test copy is created from the journal at the DR site, at any point you choose.
* It boots in an isolated network, so it never collides with production.
* Replication keeps running underneath, so protection is never paused during the test.
* When you are done, the test copy is thrown away.

Because a test takes minutes and touches nothing in production, you can run it monthly, time it, and report a real RTO instead of a spreadsheet estimate.

## Why it matters most for failback

Failback is moving the workloads home once the original site is fixed. It is the step most plans ignore, and the one that hurts most.

Without CDP, failback usually means copying everything back: every disk, in full, across the WAN. For a few terabytes that can take days, and the business runs at the DR site, unprotected, the whole time.

With CDP, the DR site is protected in reverse while it runs:

1. **Reverse sync, no downtime.** Every block the VMs change at the DR site is captured and sent back towards the original site. Only the changed blocks travel, with no full resync. If the original site is not reachable yet, the changes are kept at the DR site and sent once it is.
2. **Cutover, the real outage.** In a planned window, the DR VMs are quiesced, the last few seconds of changes are sent, the VMs stop at the DR site and boot at the original site. This is the only downtime, and it is usually minutes.
3. **Protection restored.** Replication resumes in the original direction, so the original site is protected again.

It helps to time these three steps separately. Step 1 can run for hours without hurting anyone. Step 2 is the number worth reporting. Step 3 tells you when you are safe again.

## What CDP costs, and what to plan for

CDP is not free. Plan for these before you switch it on:

* **Journal storage.** The journal holds every change for the window you keep. Size it from your change rate multiplied by the retention you want. A busy database needs far more than a quiet file server.
* **WAN bandwidth.** The link must carry your peak change rate, not your average, or replication falls behind and your RPO grows.
* **Retention window.** Longer windows let you go further back after a slow burning incident, but cost more storage. Pick it based on how long an attack could go unnoticed.
* **Consistency level.** Most CDP is crash consistent: like pulling the power cord, which modern databases recover from. If an application needs application consistent points, check how your tool provides them.

## Three myths

**"CDP is just faster backup."** No. Backups are for long term retention and single file restores. CDP is for getting whole systems running again quickly, at a point you choose. Most organisations need both.

**"CDP replaces backups."** It does not. A journal covers days, not years, and it is not a long term archive. Keep your backups.

**"You need synchronous replication for real protection."** Synchronous replication needs very low latency and slows every write. Near sync CDP gives an RPO of seconds over ordinary WAN links, which is enough for almost every workload.

## A short checklist

| Question | Why it matters |
|---|---|
| What is your real RPO today? | The time since your last good copy is what you lose |
| Can you recover to a point before an attack? | The latest copy may already be encrypted |
| Do application tiers recover together? | Otherwise the application comes up broken |
| When did you last test, and how long did it take? | Untested plans fail on the day |
| How long would failback take? | Without CDP, often days of full copy |
| Is the journal sized for your change rate? | Too small and you lose your window |

## The short version

Backups answer "can I get my data back?". Continuous protection answers "how fast can the business run again, and how fast can it come home?". It turns failover from hours into minutes, testing from a yearly event into a routine, and failback from a full copy into sending only what changed. If your plan stops at backups, those are the three questions to ask next.

