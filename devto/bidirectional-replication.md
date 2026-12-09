---
title: "Bidirectional replication between two sites: what to plan before you switch it on"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/bidirectional-replication-cover-en.png
tags: proxmox, disasterrecovery, virtualization, sysadmin
---

Most DR designs start active/passive: production runs at site A, site B sits waiting. As soon as a company has two real sites, the obvious next step is to make both sites useful. Some VMs run at A and replicate to B, others run at B and replicate to A. Each site is the DR site for the other.

It is a good design. It uses hardware you already pay for, and a disaster at either site is covered. It also has a few traps that only show up on the day you fail over. Here is what to plan for.

## 1. Size each site for the worst day, not a normal day

On a normal day each site runs its own production and holds replicas of the other site's VMs. On the day one site fails, the surviving site has to run **everything**.

* **CPU and RAM:** the survivor needs room for its own VMs plus every VM that fails over to it. If that is not realistic, decide now which VMs fail over and which wait, and write it down.
* **Storage capacity:** each site holds its own disks, the other site's replica disks, and any recovery history (journals, snapshots) you keep.
* **Storage performance:** replica disks take a constant stream of writes. Keep them on storage that can absorb that without slowing local production, ideally a separate pool.

A simple check: add up the RAM of everything that would run at site B if site A disappeared. If it does not fit, you have a capacity plan, not a DR plan.

## 2. Treat the WAN as two separate pipes

Replication now flows both ways at once. WAN links are usually full duplex, but plenty of business circuits are asymmetric, and VPN appliances often have a combined throughput limit.

* Measure the **change rate** of the VMs at each site separately. A busy database at A and a quiet file server at B produce very different traffic.
* Check that each direction can carry its own peak change rate and still keep up with your RPO.
* Put replication on its own VLAN, or at least its own QoS class, so a large initial sync does not starve user traffic or cluster heartbeats.
* Open firewall rules **in both directions**. It is common to open A to B, test it, and forget B to A until the first reverse failover.

## 3. Do not stretch your cluster to get there

With Proxmox VE it is tempting to build one cluster across both sites. Corosync expects LAN latency, around 5 ms or less between nodes, and a WAN hiccup can cost you quorum on both sides at once.

Two independent clusters, one per site, with replication between them, is the safer layout. Each site keeps working on its own when the link drops, which is exactly the situation DR is for.

## 4. Decide how failed over VMs get their network

Both sites are live, so both have their own subnets. A VM that fails over from A to B has to come up somewhere sensible.

* **New IP on failover:** the VM gets a site B address. Simple at the network layer, but DNS records, firewall rules and anything with a hard coded IP must follow.
* **Stretched layer 2:** the VM keeps its address. Easier for applications, harder for the network, and a broadcast storm can now cross sites.

Pick one approach per application, document it, and make sure DNS TTLs are short enough that clients follow a failover in minutes, not hours.

## 5. Keep application tiers together

Replication direction is per VM, so it is easy to end up with an application's database replicating A to B while its app server replicates B to A. After a single site failure, half the application is in the wrong place.

* Group VMs that belong to one application and give them the **same direction**.
* Replicate them as one consistency group, so they recover to the same point in time.
* Make sure shared services, such as AD, DNS and DHCP, exist at both sites independently rather than relying on a replica coming up first.

## 6. The management plane must survive either site

If the system that runs failover lives only at site A, you cannot fail over from site A. With bidirectional replication either site can be the one that fails, so:

* Run the DR management at both sites, or in a way that the survivor can always take control.
* Keep runbooks, credentials and contact lists reachable when either site is down. A wiki that is replicated to the dead site does not count.

## 7. Watch out for replication loops

When both sites send and receive, it becomes possible to replicate a replica. That usually starts with a VM that was failed over and never failed back.

* Use a naming convention that marks replica VMs clearly, for example a `-dr` suffix or a dedicated pool.
* After any failover, plan the failback straight away so the VM returns to its normal direction.
* Review the replication list regularly and check that each VM has exactly one source and one target.

## 8. Ransomware: two connected sites can mean two infected sites

Bidirectional replication links both sites closely. That is the point, but it means one compromised admin account can reach both.

* Use separate admin credentials per site, and do not reuse hypervisor root passwords.
* Keep recovery history (journals or snapshots) that an attacker cannot delete from the production side.
* Make sure you can recover to a point **before** the encryption started, not just the latest state, which is already encrypted.

## 9. Test both directions, and test failback

A test of A to B proves nothing about B to A. Each direction has its own firewall rules, storage, network mapping and boot order.

* Run non disruptive tests for each direction on a schedule, in an isolated network.
* Include failback in the test. Moving workloads home is where most surprises live.
* Time the tests. Your real RTO is what the stopwatch says, not what the spreadsheet says.

## A short checklist

| Area | Question to answer |
|---|---|
| Capacity | Can each site run everything if the other one is gone? |
| WAN | Can each direction carry its own peak change rate within your RPO? |
| Firewall | Are rules open both ways, including for failback? |
| Clusters | One cluster per site, not stretched across the WAN? |
| Network | New IP or stretched L2, decided per application? |
| Grouping | Do all tiers of an application replicate in the same direction? |
| Management | Can failover be run from either site alone? |
| Loops | Is every VM replicated exactly once, in one direction? |
| Ransomware | Can you recover to a point before the attack? |
| Testing | Are both directions and failback tested regularly? |

## The short version

Bidirectional replication turns two sites into each other's safety net and makes good use of hardware you already own. Size each site for the day it has to carry both, give each direction its own capacity on the WAN, keep applications together, and test both directions, including failback. Do that and either site can fail without taking the business with it.

