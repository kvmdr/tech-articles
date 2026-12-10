---
title: "Quantum safe disaster recovery: how KVMDR protects replication, recovery and identity"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/quantum-safe-dr-cover-en.png
tags: security, disasterrecovery, proxmox, cryptography
---

*A KVMDR white paper.*

## Your DR link carries a full copy of the business

Disaster recovery moves a complete, continuously updated copy of production from one site to another. Every block of every protected VM crosses the network, and recovery data is kept for days or weeks. That makes the replication channel one of the most valuable streams an attacker can record.

Quantum computers able to break RSA and elliptic curve cryptography do not exist yet, but traffic recorded today can be decrypted once they do. Governments have now set dates. NIST deprecates RSA and elliptic curve algorithms at every key size after 2030 and disallows them after 2035. The UK NCSC expects organisations to finish their highest priority migrations by 2031 and to complete migration by 2035.

KVMDR 3.2 builds post quantum cryptography into every place the product uses cryptography: the replication channel, node identity, the link between managers, management access, the web console, the licence and stored secrets. Each one is measured live and reported on a single screen, and a strict mode closes the remaining classical paths automatically once every node can support it.

> **The question is not when a quantum computer arrives.** It is whether the data you replicate today must still be confidential when one does. For most businesses, it must.

## Harvest now, decrypt later

A large enough quantum computer running Shor's algorithm breaks the public key cryptography that protects almost every connection today: RSA, Diffie Hellman, ECDH, ECDSA and EdDSA. Larger keys do not help. Symmetric cryptography is different. Grover's algorithm only roughly halves the effective key length, so AES 256 remains secure.

The job is therefore not to replace all encryption. It is to replace every place a public key is used: key exchange, digital signatures and certificates. An attacker does not need a quantum computer to start. Recording encrypted traffic today and decrypting it later is enough, which is why key exchange is the most urgent part.

### Why disaster recovery is especially exposed

* **Volume.** Replication carries entire disks, then every change to them, around the clock.
* **Lifetime.** Journals, recovery points and long retention copies hold sensitive data for months or years.
* **Path.** DR traffic crosses WAN links between sites, often over provider networks or VPN tunnels.
* **Trust.** A forged node identity could redirect replication or inject data into a recovery copy.

| Where DR uses cryptography | Risk once quantum attacks are practical |
|---|---|
| Replication key exchange | Recorded replication traffic can be decrypted, exposing full copies of production disks |
| Node certificates | An attacker can impersonate a manager or a host and redirect or tamper with replication |
| Management SSH | Recorded administrator sessions and the commands inside them can be read |
| Software licence signature | Licences can be forged |
| Data at rest with AES 256 | No practical quantum attack; symmetric encryption at this strength stays safe |

## Built on the NIST post quantum standards

NIST published the first post quantum standards in August 2024 after an eight year public competition. KVMDR uses the two that replace key exchange and signatures.

| Standard | Algorithm | Replaces | Used in KVMDR for |
|---|---|---|---|
| FIPS 203 | ML-KEM | ECDH and RSA key exchange | Replication channel, SSH, web console |
| FIPS 204 | ML-DSA | ECDSA and RSA signatures | Node certificates, licence signature |
| FIPS 197 | AES 256 | Not replaced, already quantum safe | Traffic, repository at rest, stored secrets |

### Why hybrid

KVMDR uses hybrid key exchange, X25519MLKEM768, wherever it is available. The session key is derived from both the classical X25519 exchange and ML-KEM, so an attacker has to break both. This protects against a future quantum computer and against any weakness found later in the newer algorithm. It is the same approach used today by Chrome, Firefox, Cloudflare, OpenSSH and OpenSSL 3.5, and it is what several national security agencies recommend during the transition.

> **Crypto agility matters as much as the algorithm.** KVMDR negotiates its algorithms through OpenSSL and OpenSSH rather than hard coding them, so stronger parameters arrive with a library upgrade, not a product redesign.

## Post quantum protection in every layer

KVMDR runs as a pair of managers, one at each site, and a lightweight agent on every hypervisor host. Nothing is installed inside the protected VMs. The figure shows every place cryptography is used.

![Where KVMDR uses cryptography, and what protects each path](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/quantum-safe-dr-diagram.png)

| Area | How KVMDR protects it | Quantum safe when |
|---|---|---|
| Replication channel key exchange (port 8445) | TLS 1.3 with hybrid ML-KEM key exchange (X25519MLKEM768) | Both ends run OpenSSL 3.5 or later |
| Replication traffic | TLS 1.3 with AES 256 GCM or ChaCha20 Poly1305 | Always |
| Node identity | Every manager and host holds an ECDSA and an ML-DSA-65 certificate from the pair's own certificate authority | Every node trusts the ML-DSA authority |
| Database link between managers | Carried inside the encrypted 8445 channel | The tunnel is active |
| Repository at rest | AES 256 GCM encryption, always on | Always |
| SSH from managers to hosts | OpenSSH hybrid key exchange: mlkem768x25519 or sntrup761x25519 | The host's OpenSSH supports it |
| Web console | Hybrid ML-KEM offered to every browser that supports it | A current browser is used |
| Licence | Signed twice, with Ed25519 and ML-DSA-65 | The post quantum licence is installed |
| Stored secrets (API keys, tokens) | AES 256 GCM; older entries re-encrypted automatically | Always |

### Replication channel

All traffic between sites runs over one TLS 1.3 channel on port 8445: replicated changes, control messages and, in Hybrid mode, the database stream between the two managers. When both ends of a connection run OpenSSL 3.5 or later, OpenSSL negotiates X25519MLKEM768 automatically. A host on an older OpenSSL still connects with classical key exchange and keeps replicating, and KVMDR lists it by name so nothing is hidden.

### Node identity without a flag day

Changing the certificates of a live DR estate is where most migrations go wrong. KVMDR avoids a cut over. Each pair has its own certificate authority, and every manager and host is issued an ML-DSA-65 certificate alongside its existing ECDSA one. The nodes only start proving their identity with ML-DSA once every node in the pair trusts the ML-DSA authority. Until then ECDSA stays in use, so no node is ever cut off part way through.

### Data at rest

The repository at the DR site, which holds the disk images and the journal of changes, is encrypted with AES 256 GCM and has been on by default since KVMDR 3.2. Secrets the manager stores, such as API keys and tokens, are encrypted with AES 256 GCM too. Neither depends on public key cryptography, so neither is exposed to a quantum attack.

### Licence integrity

Licences for current managers carry two signatures over the same content, one Ed25519 and one ML-DSA-65. A manager that understands post quantum licences checks both, so a forged licence would need both algorithms broken.

## Strict mode: closing the last classical paths

Hybrid key exchange protects every connection that can use it, but an estate is only as strong as its weakest permitted path. Strict mode removes the classical fallback on the replication channel entirely. When it is active the channel accepts only:

* **TLS 1.3** with the AES 256 GCM cipher suite.
* **ML-KEM key exchange,** X25519MLKEM768 or SecP384r1MLKEM1024.
* **ML-DSA signatures,** ML-DSA-65 or ML-DSA-87.

Strict mode switches itself. It turns on only when every node in the pair can take it: both managers and every host with an agent report OpenSSL 3.5 or later, and every node trusts the ML-DSA authority. If a host joins later that cannot, for example an older server added during an outage, strict mode turns itself off again rather than cut that host off, and the console says why. Administrators who prefer to stay on hybrid mode can keep it off.

> **Protection must never be the casualty.** A DR product that blocks replication to enforce a cryptography policy has failed at its first job. KVMDR tightens the policy only when it can do so without dropping a single node.

## Know exactly where you stand

Regulators and auditors now ask for an inventory of where an organisation uses cryptography and what protects it. KVMDR keeps that inventory for its own estate, measured live rather than declared.

* **Settings, Security, Quantum Safe** lists every place KVMDR uses cryptography, what protects it and whether it is quantum safe right now: safe, partial or classical. Show details gives the reason behind each status, such as the names of hosts that still need an OpenSSL upgrade.
* **Settings, Power Tools, Hypervisor hosts** with Show Quantum Safe ticked shows, for every host, which key exchange its 8445 channel and its SSH sessions actually negotiated: ML-KEM, sntrup761 or classical.

This turns the migration into a checklist that shrinks as hosts are upgraded, instead of a project that has to be planned blind.

## From partial to fully quantum safe

Most estates start partly protected: AES 256 at rest and in transit from day one, with key exchange and identity improving as the platform underneath is upgraded. The path to fully quantum safe is short.

| Step | What to do | What it unlocks |
|---|---|---|
| 1 | Run the KVMDR managers on a base with OpenSSL 3.5 or later, such as Debian 13 | Hybrid ML-KEM on the replication channel, ML-DSA certificates and the post quantum web console |
| 2 | Upgrade hypervisor hosts to an OpenSSL 3.5 or later base. Proxmox VE 9 is built on Debian 13 and qualifies; check the OpenSSL version on oVirt and OLVM hosts | Hybrid ML-KEM to every host, and the condition for strict mode |
| 3 | Install the post quantum licence file (the one ending in -pq.lic) | Dual signed licence |
| 4 | Check Settings, Security, Quantum Safe until node identity shows safe | Every node proving its identity with ML-DSA |
| 5 | Leave strict mode on automatic | Classical fallback removed as soon as every node can take it |
| 6 | Keep OpenSSH current on hosts and use a current browser for the console | Post quantum SSH and console sessions |

> **Start with the data that has the longest life.** Replication between sites carries everything, so it is the first path to move to ML-KEM. Hosts that protect regulated or long retention workloads should be upgraded first.

## Recovery you can trust past 2030

Post quantum migration is no longer a research topic. The standards are final, the deadlines are set, and the libraries are already shipping in the operating systems KVMDR runs on. For disaster recovery the stakes are higher than for most systems, because the DR link carries a full, continuous copy of the business and recovery data lives for a long time.

KVMDR treats this as part of the product, not a future project. Post quantum key exchange and identity are built into every layer, AES 256 protects data in transit and at rest, strict mode closes the remaining gaps without ever cutting off a node, and the console shows exactly where each estate stands.

---

**About KVMDR.** KVMDR is continuous data protection and disaster recovery built natively for KVM: Proxmox VE, oVirt, Red Hat Virtualization and Oracle Linux Virtualization Manager. We protect VMs and containers with near sync replication, any point recovery, orchestrated failover, non disruptive Simulations and failback that sends only the changes, with post quantum protection built in. Learn more at [kvmdr.ai](https://kvmdr.ai).
