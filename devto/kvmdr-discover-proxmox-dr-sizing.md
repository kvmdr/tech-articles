---
title: "Size disaster recovery for Proxmox VE from your own data, with a read only container"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/kvmdr-discover-cover-en-1600x840.png
tags: proxmox, disasterrecovery, opensource, sysadmin
---

Sizing DR for a Proxmox cluster usually starts with a spreadsheet and a few guesses. How much storage does the DR site need? How much bandwidth will replication use on a busy day? Can the DR site even run everything you want to protect?

The answers are already in your cluster: the guests, their real disk use, how much they write each day, what the DR site has spare. So we built a small tool that reads them. **KVMDR Discover** is a read only container for Proxmox VE. It reads your clusters through read only API tokens, asks a few questions only you can answer, and writes a PDF report. It is open source under the Apache License 2.0.

## What it reads

* **Nodes:** CPU, threads, memory, bridges
* **Storage:** type, shared or local, capacity and use, plus Ceph, backup jobs, replication jobs and HA
* **Every guest:** vCPU, memory, disk size, space actually used, and **30 days of write history**, which gives the daily change rate
* **Inside VMs:** whether the guest agent is running, and the VirtIO drivers of Windows VMs

It sends GET requests only, with a token that has the PVEAuditor role. It changes nothing in your clusters.

## What the report tells you

* **DR storage, repository and total storage,** based on the data in use (or the full disk size, if you prefer)
* **Average and peak bandwidth** needed to keep up with change
* **Whether your DR site can run the protected guests:** memory, placement on nodes, vCPU per CPU thread, storage and networks
* **A diagram** of how your sites connect, and both directions when you protect guests at the DR site too

The raw data is attached inside the PDF as `discover-data.json` and `discover-guests.csv`, so nothing is hidden in the numbers. The report is in English, Japanese or Korean.

In our lab, 13 guests with 171 GB in use came out at 99 GB of change a day, 9.2 Mbps on average and 544 Mbps at the busiest half hour, 2.0 TB of DR storage and an 8.5 TB repository. It also flagged that the DR host was short of memory for all of them, which is exactly the kind of thing you want to know before the bad day. See it for yourself: a [sample report](https://kvmdr.ai/docs/KVMDR-Discover-sample-report-en.pdf) from our lab, with the names hidden. It is also in [Japanese](https://kvmdr.ai/docs/KVMDR-Discover-sample-report-ja.pdf) and [Korean](https://kvmdr.ai/docs/KVMDR-Discover-sample-report-ko.pdf).

![The report summary](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-report-en.jpg)

## Install

**Proxmox VE 9.1 and later:** select a storage that holds CT templates, open **CT Templates**, and use **Pull from OCI Registry** with:

```
ghcr.io/ravi-gitprime/kvmdr-discover:latest
```

**Any version:** download `kvmdr-discover-2.0.0_amd64.tar.xz` from the [release page](https://github.com/ravi-gitprime/kvmdr-discover/releases/latest) and upload it under **CT Templates**.

Then create a container from it:

* unprivileged
* 1 core, 512 MiB memory, 1 GiB disk
* one network interface on a bridge that can reach your Proxmox nodes (a static IP is easiest; DHCP works too)

The password you set is not used: there is no login. Start the container and open its **Console**. It shows the address to open, the firewall rules, an access code and the certificate fingerprint. Press Enter to show them again.

![The Discover console in Proxmox](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-console.jpg)

## One port to open

Discover serves its pages over HTTPS on one port, and the console tells you exactly what to ask your security team for:

* your browser to the container: **TCP 8442**
* the container to each Proxmox node: **TCP 8006**

8442 is deliberately not 443 or 8443, so a rule opened for Discover is never mistaken for another service.

## A read only token per site

Each site gets its own token name. The first command removes a token left from an earlier run, so the token and its secret are always new. On any node of the production cluster:

```sh
pveum user token remove root@pam discoverprod 2>/dev/null
pveum user token add root@pam discoverprod --privsep 1
pveum acl modify / --tokens 'root@pam!discoverprod' --roles PVEAuditor
```

At the DR site, the same with `discoverdr`. Before it reads anything, Discover checks that the token has the PVEAuditor rights on `/`, and warns you if it has more rights than reading needs.

![Adding a cluster, with the commands to run](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-add-en.jpg)

## Check the certificate before the first read

The first time Discover meets a node, it shows the SHA-256 fingerprint of the node's certificate and waits. In Proxmox, select the node, then **System, Certificates**, select `pve-ssl.pem` (or your own certificate) and click **View Certificate**. You can also run `pvenode cert info` on the node.

![The fingerprint in Proxmox](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-proxmox-cert.jpg)

When the two fingerprints match, tick the box and click **Trust and read**. From then on the fingerprint is pinned.

![The same fingerprint in Discover](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-trust-en.jpg)

## Choose guests, answer a few questions

Guests at the DR site, and Discover itself, start unticked. Templates are left out. Tick a DR site guest to protect it in the other direction too.

The questions are the ones only you can answer: the link between sites, recovery time targets, how many monthly and yearly points to keep, the rules you follow, what protects the guests today, and where the repository will live. For the repository, **Exists now** lists the shared storage Discover found (NFS, iSCSI, ZFS over iSCSI, shared LVM or a shared directory) and uses its real free space; **Planned** lets you type it in.

## Built to be trusted

A tool that reads your clusters should earn that access. Discover sends GET requests only, with a PVEAuditor token, and warns you if the token has more rights than reading needs. Each site gets its own token, and the setup commands remove any token left from an earlier run. Discover pins each node's certificate only after you compare its fingerprint with Proxmox. It opens one port, TCP 8442, and tells you the exact firewall rules to ask for. The OCI image has no shell, no login and no package manager. What it reads stays in memory and leaves only in the PDF you download. And all of it is open source.

## Your data stays with you

What Discover reads stays in the container's memory until you wipe it or stop the container. It leaves only in the PDF you download. When you finish, use **Wipe**, delete the container and remove the tokens:

```sh
pveum user token remove root@pam discoverprod
pveum user token remove root@pam discoverdr
```

## Get it

* Source: [github.com/ravi-gitprime/kvmdr-discover](https://github.com/ravi-gitprime/kvmdr-discover)
* Release 2.0.0: [classic template and OCI image](https://github.com/ravi-gitprime/kvmdr-discover/releases/latest)
* Image: `ghcr.io/ravi-gitprime/kvmdr-discover:latest`

The report is what we at KVMDR use to size continuous data protection for Proxmox, but it is yours: the data is inside it, and it is useful for any DR plan. Issues and pull requests are welcome.
