---
title: "Moving from VMware to Proxmox? Discover before you migrate"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-first-migration-cover-en-1600x840.png
tags: proxmox, vmware, migration, sysadmin
---

Many teams leaving VMware want to start moving VMs as soon as the new Proxmox cluster is up. The first few move fine. Then one will not boot, another needs a driver, a third has a snapshot chain nobody knew about, and the weekend cutover turns into a week.

Discovery prevents that. Before you schedule a single migration, look at every VM in vCenter and find out which ones will move cleanly, which need downtime, and which need fixing first. It takes minutes and saves weekends.

## What goes wrong without discovery

* **Every VM treated the same.** Some VMs can move warm, with only a short switchover. Others need a cold move with the VM powered off. Planning them all the same way either wastes downtime or breaks the ones that needed care.
* **Blockers found on the night.** An unsupported disk type, a missing driver, an old snapshot chain or a passthrough device stops a move halfway through, when you have the least time to fix it.
* **No order of work.** Without a list of what is easy and what is hard, there is no sensible order. Quick wins wait behind problem VMs.
* **No story for management.** Without a readiness report, nobody can say how many VMs are ready, how long the move will take, or what it needs.

## What good migration discovery looks like

* **Read only.** It reads vCenter and changes nothing. That makes it easy to run in production and easy to approve.
* **VM by VM.** Every VM gets a clear verdict: warm move, cold move, or needs a change first, with the reason.
* **Ends in a plan.** A readiness report you can turn straight into migration waves and a schedule.

## KVMDR Discover for Migrator

[KVMDR Discover for Migrator](https://kvmdr.ai/community) (beta) runs as a small, read only container on your Proxmox VE and reads your vCenter over the network. For every VM it shows:

* whether it can move to Proxmox warm
* whether it needs a cold move
* whether it needs a change first, and what that change is

![How KVMDR Discover for Migrator works](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-first-migration-flow.png)

Its PDF readiness report gives you a migration plan you can schedule with confidence, instead of discovering the problems on the night. It changes nothing in vCenter, needs no licence and is free.

## Migration discovery checklist

Before you schedule the first move, make sure you can answer each of these:

- [ ] Every VM in vCenter, with its owner and how critical it is
- [ ] Which VMs can move warm, which need a cold move, and which need a change first
- [ ] Snapshots that must be removed or consolidated before the move
- [ ] Disk types, passthrough devices and anything else Proxmox handles differently
- [ ] Windows VMs that need VirtIO drivers installed before they move
- [ ] The downtime each VM can accept, and when
- [ ] Storage and network on the Proxmox side ready for each wave
- [ ] The order of waves: warm moves first, problem VMs last
- [ ] How each VM will be tested after the move, and the rollback plan
- [ ] How the moved VMs will be protected once they are on Proxmox

## Discover, plan, then move

![Migration waves](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-first-migration-waves.png)

* **Discover** what you run in vCenter with [KVMDR Discover for Migrator](https://kvmdr.ai/community).
* **Plan** waves from the report: the warm moves first, then the cold moves, then the VMs that need changes.
* **Protect** what you moved. Once your VMs and containers are on Proxmox VE, keep them recoverable with [KVMDR](https://kvmdr.ai/free-trial/), and size the DR side with KVMDR Discover for Proxmox.

A migration that starts with discovery ends on schedule.

**Get the free tool:** [kvmdr.ai/community](https://kvmdr.ai/community)
