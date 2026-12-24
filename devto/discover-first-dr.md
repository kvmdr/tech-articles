---
title: "Size your DR from your own data: why discovery comes first"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-first-dr-cover-en-1600x840.png
tags: disasterrecovery, proxmox, sysadmin, devops
---

Most disaster recovery projects go wrong before a single byte is replicated. The DR site is sized on guesses: a rough VM count, a storage figure from last year, a bandwidth number someone remembers. Then the first real failover test shows up, and the plan breaks.

Discovery fixes that. It means measuring what you actually run, how fast it actually changes, and what your network and storage can actually carry, before you buy DR hardware or sign a DR contract. It is the cheapest step in the whole project, and the one most often skipped.

## Start with RPO and RTO

Every DR plan rests on two numbers for each workload:

* **RPO (recovery point objective):** how much data you can afford to lose, measured in time. An RPO of seconds means you can lose only the last few seconds of writes. An RPO of 24 hours means a nightly backup is enough.
* **RTO (recovery time objective):** how long the workload can be down before it is running again at the DR site.

Discovery is what turns these targets into a design. Your write rate and bandwidth decide whether a tight RPO is actually achievable. Your DR hosts, storage and the size of your guests decide how fast you can meet your RTO. Set the targets without measuring, and you either overspend or miss them on the day.

![RPO and RTO on a timeline](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-first-dr-rpo-rto.png)

## What goes wrong without discovery

* **DR storage sized on capacity, not change.** The size of your VMs tells you how much space the first copy needs. It tells you nothing about how much your workloads write every hour, and that write rate is what fills journals and recovery points.
* **Bandwidth that cannot keep up.** A link that looks fine on paper can fall behind during month end batch jobs or backups. Your RPO quietly drifts from seconds to hours, and nobody notices until the day you need it.
* **A DR site that cannot run the guests.** If the target hosts lack the CPU, memory or storage to start your critical VMs and containers, your RTO is only a number on paper.
* **Retention that does not fit.** How far back you can recover depends on how much change you keep. Without real write history, retention is a guess too.

## What good DR discovery looks like

* **Read only.** It must never change anything in production. Security teams sign off much faster on a tool that only reads.
* **Based on real write history.** Averages hide peaks. DR sizing has to follow what your environment actually wrote over time, busy days included.
* **Covers the whole path.** Source storage, the link between sites, the repository and the DR hosts all have to fit together.
* **Ends in a report you can act on.** A clear document you can hand to your team, your partner or your management, not a pile of raw metrics.

## KVMDR Discover for Proxmox

[KVMDR Discover for Proxmox](https://kvmdr.ai/community) is a small, read only container for Proxmox VE. It reads your clusters, asks a few questions about your plans, and produces a PDF report that sizes your disaster recovery:

* the DR storage you need, based on your real write history
* the repository space for recovery points
* the bandwidth needed to meet your RPO
* whether your DR site can run your guests and meet your RTO

![How KVMDR Discover for Proxmox works](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-first-dr-flow.png)

It changes nothing in your clusters, needs no licence and is free. Send the report to KVMDR or your partner for a proposal, or use it to plan with your own team.

## DR discovery checklist

Before you size or buy anything for DR, make sure you can answer each of these:

- [ ] Every VM and container you must protect, and which ones are critical
- [ ] The RPO and RTO each critical workload needs
- [ ] How much each workload writes per hour, on a normal day and at peak
- [ ] Total storage in use today, and its growth rate
- [ ] The bandwidth between sites, and what else already uses it
- [ ] Where recovery points will be kept, and how far back you need to go
- [ ] Whether the DR hosts have the CPU, memory and storage to run the critical guests
- [ ] The storage types on both sides: LVM, LVM thin, ZFS, Ceph or SAN
- [ ] Who signs off the plan, and when you will run the first DR test

## Discover, learn, then protect

* **Discover** what you run, with your own data, using [KVMDR Discover for Proxmox](https://kvmdr.ai/community).
* **Learn** the principles. The [KVMDR DR Academy](https://academy.kvmdr.ai) covers DR design, testing and recovery in English, Japanese and Korean.
* **Protect** with the right numbers. When you are ready to protect your VMs and containers on Proxmox VE, oVirt or OLVM, start a [free trial of KVMDR](https://kvmdr.ai/free-trial/).

Guesswork is expensive. Discovery takes minutes, and every DR decision after it gets easier.

**Get the free tool:** [kvmdr.ai/community](https://kvmdr.ai/community)
