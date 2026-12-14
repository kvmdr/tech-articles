---
title: "One port, no shared storage: how KVMDR carries disaster recovery between sites over TLS"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/tls-transport-cover-en.png
tags: security, disasterrecovery, proxmox, networking
---

Most DR designs quietly assume something that is hard to get in real networks: that both sites can see the same storage. Replication writes to an NFS share, the database replicates on its own port, management runs over SSH, and the firewall team ends up opening a list of ports across the WAN for a design that only works while that shared mount stays healthy.

KVMDR's TLS transport takes the opposite approach. Everything between the two sites travels through one encrypted port, and no storage is shared between them. This article explains how it works, when to choose it over Hybrid mode, and how post quantum cryptography is built into the same channel.

## Two transport modes

KVMDR runs as a pair of managers, one at each site, and a lightweight agent on every hypervisor host. Nothing is installed inside the protected VMs. When you set up the pair, you choose how the hosts at one site reach the other.

| | TLS (default) | Hybrid |
|---|---|---|
| How data travels | Everything between sites goes through port 8445 with mutual TLS 1.3 | Replicated data is written straight to a repository both sites can reach |
| Shared storage between sites | None | The repository share |
| Repository | Only at the DR site, on any storage its hosts see | One share both managers enter |
| If something fails | The agent spools locally and resumes | The host switches to TLS by itself, spools locally, then switches back |
| Choose it when | The DR site is far away, on another VLAN, or cannot share storage with production | Both sites already reach the same storage |

Both are valid designs. They exist so KVMDR fits the customer's architecture rather than the other way round. TLS is the default because it makes the fewest demands on the network.

## TLS mode: everything on port 8445

In TLS mode, the only thing the firewall needs between the sites is TCP and UDP port 8445, in both directions, between the managers and the hypervisor hosts of the pair. Through that one port KVMDR carries:

* **Replicated data.** Every change captured on the source hosts.
* **Initial sync.** The first full copy of each disk, and each manager's seed for manager recovery.
* **The journal database.** The database traffic between the two managers.
* **Management traffic.** KVMDR's own SSH calls to hosts at the other site.

There is no NFS across the WAN, no database port exposed between sites and no VPN required.

![KVMDR TLS transport: one port between sites, repository only at the DR site](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/tls-transport-diagram.png)

### The receiver

Each manager runs a service called the receiver on port 8445. When a connection opens, its first message says which channel it wants:

* **tcp:** a byte pipe to a destination the receiver allows, such as the active database or SSH on a hypervisor at that site.
* **journal:** an upload of a directory tree, such as a delta or a seed file, into the site's repository.
* **ping:** liveness and round trip time.

UDP 8445 carries only a probe: a datagram with a random value that the receiver echoes back. It holds no data and no secrets. The agent uses it to tell a receiver that is down from a slow link quickly.

### The data crosses the WAN once

The source host ships each delta to the DR site's repository through the receiver, and the DR host then applies it from that repository copy. Nothing is copied across the WAN twice. The same applies to initial sync: the source sends the disk into the repository, and the DR host builds the DR VM from there.

### Uploads that cannot land half written

Every file is uploaded under a temporary name, checked against its SHA 256 hash, flushed to disk and only then renamed into place. The index of each delta lands last, so apply never sees a delta that is half written. If the link breaks mid upload, files the receiver already holds with the same hash are skipped on the next attempt, so a transfer resumes instead of starting again.

Compression is negotiated per connection: zstd when both ends have it, zlib otherwise. Upload bandwidth can be capped, with a separate limit for office hours on the days you choose.

### When the link goes down

If the DR site cannot be reached, the agent keeps capturing changes and writes them to a local spool on the host. The spool may use up to 10% of the free space on its disk, capped at 20 GB. When the link returns, the spool drains in order.

If an outage is long enough to fill the spool, capture pauses but the host's dirty bitmap keeps recording which blocks changed. Once the spool falls below half its limit, capture resumes and the gap is filled from the bitmap. There is no full resync, and the alert names the window that has no recovery points.

### No shared storage means any storage

Because the repository never has to be visible to the other site, only the DR site needs one, and it can live on any storage that site's hosts and manager can see: NFS, iSCSI, or a block device such as an FC LUN. The DR copy of each VM can then sit on whatever storage the target hypervisor uses: NFS, iSCSI or FC on oVirt, OLVM and RHV, and LVM, LVM thin, ZFS, Ceph or a directory on Proxmox VE.

The same design works in both directions. Source and target are set per replication, not per site, so a VM at the DR site can be protected back to the production site. Each site mounts only its own repositories and reaches the other site's through 8445.

## Authenticated is not the same as authorised

A mutual TLS connection proves who is on the other end. It does not, by itself, decide what that party may do. KVMDR keeps those two questions separate.

**Identity.** Every manager and every host holds a certificate issued by the manager pair's own certificate authority, named for its role: `manager:<name>` or `host:<name>`. Both ends verify each other on every connection. Certificates that have been revoked are refused.

**Authorisation per request.** The receiver checks each request against what that caller is allowed to do, not just whether the caller authenticated:

| Request | Allowed only when |
|---|---|
| Database | The local database is the primary |
| SSH to a host | The destination is a host at this receiver's site |
| Upload | The path is inside the pair's mounted repository; checksum mismatches and paths that escape it are refused |
| Serving the database or SSH | Only a manager. A host certificate may serve repository files and nothing else, so a host posing as a receiver is never handed a tunnelled login |
| Anything | The certificate was issued by the pair's CA and is not revoked. No plain text service runs on the port |

A compromised hypervisor at one site therefore does not inherit the authority of a manager, and it cannot use the channel to reach anything outside its role.

One more boundary is worth stating: only KVMDR's own services use the 8445 route. An administrator's own SSH or SCP from a manager or host goes direct as usual, even while the tunnel is down.

## Post quantum on the same channel

A DR link carries a full, continuous copy of the business, and recovery data is kept for weeks or months. That makes it exactly the kind of traffic worth recording today and decrypting later. Because TLS mode puts everything on one channel, protecting that channel protects everything between the sites.

* **Key exchange.** Port 8445 uses the hybrid post quantum key exchange X25519MLKEM768 wherever both ends run OpenSSL 3.5 or later. The session key comes from both X25519 and ML-KEM, so an attacker has to break both. KVMDR managers run on Debian 13, and Proxmox VE 9 hosts qualify too.
* **Identity.** Each manager and host holds a second certificate signed with ML-DSA-65 alongside its ECDSA one. Nodes switch to proving their identity with ML-DSA once every node in the pair trusts it, so there is no flag day, and a host on an older OpenSSL keeps ECDSA and keeps replicating.
* **Traffic and storage.** Traffic is encrypted with AES 256, and the repository is always encrypted at rest. Symmetric encryption at this strength is not exposed to quantum attacks.
* **SSH.** KVMDR's SSH sessions to hosts negotiate ML-KEM or sntrup761 hybrid key exchange where the host's OpenSSH supports it.
* **Strict CNSA 2.0 mode.** When every node can take it, the receivers accept only ML-KEM key exchange, AES 256 and ML-DSA certificates on 8445, removing the classical fallback entirely. If a host joins that cannot, strict mode turns itself off rather than cut that host off, and turns back on once it can.

You can see where you stand at any time. **Settings, Security, Quantum Safe** lists every place KVMDR uses cryptography and whether it is quantum safe right now, and **Settings, Power Tools, Hypervisor hosts** shows which key exchange each host's 8445 channel and SSH sessions actually negotiated.

For the full post quantum design, see our white paper: [Quantum safe disaster recovery: how KVMDR protects replication, recovery and identity](https://blog.kvmdr.ai/quantum-safe-disaster-recovery-how-kvmdr-protects-replication-recovery-and-identity).

## Choosing between TLS and Hybrid

Choose **TLS** when:

* The DR site is in another data centre, region or cloud.
* The sites are on different VLANs or routed networks.
* Shared storage between the sites is not possible, or you would rather not depend on it.
* You want one port to open, audit and monitor between sites.

Choose **Hybrid** when:

* Both sites already reach the same storage over a fast, reliable network.
* You want replicated data written straight to that storage while it is healthy, with TLS as the automatic fallback.

Both managers must choose the same mode, and you can see what each host is using at any time in the Transport column on the Hypervisor hosts page, with its spool use and the reason for any switch.

## The short version

* One port, 8445, carries replication, initial sync, the database and management traffic between sites.
* No storage is shared between sites, so the DR target can be any storage the hypervisor sees.
* Uploads are checksummed, atomic and resumable, and a link outage never forces a full resync.
* Every request is authorised by role, not just authenticated.
* The channel uses hybrid ML-KEM key exchange and ML-DSA certificates today, and tightens to CNSA 2.0 on its own once every node can take it.
