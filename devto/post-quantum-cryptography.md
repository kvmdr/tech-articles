---
title: "Post-quantum cryptography: what it is, why 2026 changed the timeline, and what it breaks in your stack"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/post-quantum-cryptography-cover-en.png
tags: security, cryptography, linux, sysadmin
---

Almost every secure connection you make today relies on two kinds of public key maths: RSA and elliptic curves. They protect TLS, SSH, VPNs, code signing, firmware updates, smart cards and the certificates that tie it all together. A large enough quantum computer running Shor's algorithm breaks both.

Post-quantum cryptography (PQC) is the replacement: new public key algorithms that run on ordinary computers but are built on maths that quantum computers are not known to solve. This article covers where PQC came from, why 2026 pushed the timeline forward, and what it changes across the tech ecosystem.

## What is actually at risk

Not all cryptography is equally exposed.

* **Public key cryptography is broken.** RSA, Diffie Hellman, ECDH, ECDSA and EdDSA all fall to Shor's algorithm. Bigger keys do not help.
* **Symmetric cryptography survives.** AES and SHA-2/SHA-3 are only weakened by Grover's algorithm, which roughly halves the effective key length. AES-256 stays comfortably safe. AES-128 is generally still considered acceptable, but many policies now prefer 256.

So the job is not "replace all encryption". It is "replace every place a public key is used": key exchange, digital signatures and certificates. That turns out to be almost everywhere.

## Harvest now, decrypt later

The reason this matters before a quantum computer exists is simple. An attacker can record encrypted traffic today and decrypt it once the hardware arrives. Anything that must stay secret for ten years or more (health records, legal files, state secrets, intellectual property, long retention backups) is already exposed if it crosses a network protected only by classical key exchange.

Signatures are different. A forged signature only matters once someone can actually forge it, so authentication can migrate a little later. Key exchange cannot wait.

## The new standards

NIST ran an open competition from 2016 and published the first three standards in August 2024:

| Standard | Algorithm | Replaces | Based on |
|---|---|---|---|
| FIPS 203 | ML-KEM (Kyber) | ECDH, RSA key exchange | Module lattices |
| FIPS 204 | ML-DSA (Dilithium) | ECDSA, RSA signatures | Module lattices |
| FIPS 205 | SLH-DSA (SPHINCS+) | Signatures, conservative backup | Hash functions only |

Two more are on the way. FN-DSA (Falcon), with smaller signatures, is being specified as FIPS 206; NIST's latest plan uses fixed point arithmetic only, to avoid the floating point pitfalls that make Falcon hard to implement safely. HQC, a code based key exchange, was selected in March 2025 as a backup to ML-KEM so that not everything rests on lattices.

## Why 2026 changed the timeline

For years the honest answer to "when?" was "probably the 2030s, nobody knows". Three things in 2026 made organisations stop waiting.

**The hardware estimates keep falling.** In May 2025 a Google researcher estimated RSA-2048 could be factored in under a week with fewer than one million noisy qubits, a twentyfold drop from his 2019 estimate. In 2026 new papers went further for elliptic curves: Google Quantum AI estimated a 256 bit curve could be solved in about 18 minutes on a 500,000 qubit machine, and a not yet peer reviewed design from Oratomic claimed around 26,000 qubits and ten days. Today's largest chips are around a hundred qubits, so this is still far off, but the gap is closing from both ends.

**AI entered cryptanalysis.** On 2 December 2026 the US National Cyber Director, NSA and CISA issued a joint statement saying frontier AI companies had disclosed advances against "some cryptography currently in use". They did not name the algorithms and said the findings "do not present an immediate and widespread threat", but they asked organisations to upgrade expeditiously. Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI and Oracle issued a parallel statement backing migration as soon as possible. The NSA told owners of national security systems to "immediately accelerate".

Separately, Anthropic published research on 30 November describing a theoretical quantum algorithm against the structured lattice problems behind ML-KEM and ML-DSA. It only wins at key sizes far larger than those used in practice, and at real sizes it is much slower than existing attacks, so ML-KEM and ML-DSA are not broken. The reviewers' advice was telling though: keep migrating, use the highest security level you can, prefer hybrids that mix different kinds of maths, and build systems that can swap algorithms quickly.

**The deadlines became official.**

| Who | Deadline | What |
|---|---|---|
| UK NCSC | 2028 | Discovery done, migration plan built |
| UK NCSC | 2031 | Highest priority migrations done |
| UK NCSC | 2035 | Migration complete |
| EU roadmap | End of 2026 | National roadmaps and first pilots |
| EU roadmap | End of 2030 | High risk use cases migrated |
| US EO 14412 | 31 Dec 2030 | Federal high value systems on PQC key exchange; contractors on PQC FIPS |
| US EO 14412 | 31 Dec 2031 | Same systems on PQC signatures |
| NIST IR 8547 | After 2030 | RSA and ECC deprecated at every key size |
| NIST IR 8547 | After 2035 | RSA and ECC disallowed |

The NIST report was finalised in October 2026 and is stricter than its 2024 draft, which would have let RSA-3072, P-256 and Ed25519 run until 2035. Now everything classical is deprecated after 2030. Anyone selling to governments, banks or regulated industries will see these dates arrive as procurement requirements long before 2030.

## What changes across the ecosystem

### Web and TLS

This is the part that has quietly already happened. Chrome, Firefox, Edge and Safari negotiate a hybrid key exchange, X25519MLKEM768, by default, and Cloudflare reports that about 73% of human browser traffic reaching it is now post-quantum encrypted. OpenSSL 3.5, the current long term support release, ships ML-KEM, ML-DSA and SLH-DSA and offers the hybrid group by default, so recent distributions such as Debian 13 and RHEL 10 get it for free.

Hybrid means the session key comes from both X25519 and ML-KEM. An attacker has to break both, which protects you if either one turns out weaker than expected.

The catch is size. An X25519 key share is 32 bytes; an ML-KEM-768 public key is 1,184 bytes. The ClientHello no longer fits in one packet, and during rollout some middleboxes, load balancers and badly written TLS stacks broke on it. If you run an inspection proxy or an old appliance in the path, test it.

### Certificates and the web PKI

Encryption was the easy half. Authentication is harder because signatures are much bigger: an ECDSA P-256 signature is about 64 bytes, while ML-DSA-44 is 2,420 bytes and its public key 1,312 bytes. A normal TLS handshake carries several signatures and public keys across the chain plus Certificate Transparency proofs, so a straight swap could add many kilobytes to every new connection.

Chrome's answer is Merkle Tree Certificates: the CA signs one tree head covering many certificates and the browser receives a small inclusion proof instead of a chain of signatures. Chrome plans a quantum resistant root store that accepts only these from Q3 2027, and Cloudflare expects to issue them from early 2027. Plain post-quantum X.509 certificates are expected first in private PKIs. If you run an internal CA, this is where your work is.

### SSH

OpenSSH 10.0 (April 2025) made the hybrid `mlkem768x25519-sha256` key exchange the default, and 10.1 warns when a connection falls back to a classical one. If you see that warning, one end is old. Host and user keys are still Ed25519 or RSA; post-quantum SSH signatures are not standardised yet, so plan for a second round of key rotation later.

### VPNs

IPsec has a standard way to add extra key exchanges (RFC 9370), and the major firewall vendors are shipping ML-KEM support. WireGuard has no post-quantum key exchange built in; its optional pre-shared key is the usual mitigation, or a companion such as Rosenpass. Site to site tunnels carrying replication or backup traffic are a classic harvest now, decrypt later target and should be high on the list.

### Messaging

Signal added post-quantum key agreement (PQXDH) in 2023 and a post-quantum ratchet in 2025. Apple's iMessage moved to PQ3 in 2024. End to end messaging is ahead of most enterprise systems.

### Code signing, firmware and hardware

This is the slow, painful part. Secure boot chains, firmware update keys, TPMs, HSMs, smart cards and payment terminals have keys burned into hardware or ROM with lifetimes of ten to twenty years. A device shipped today with only RSA or ECDSA verification may never be able to trust a post-quantum update. The NSA specifically flags firmware and hardware roots of trust as hard to change. SLH-DSA and the stateful hash based schemes (LMS, XMSS) are the usual choices here because their security rests only on hash functions.

### Storage, backups and DR

Data at rest encrypted with AES-256 is fine. The problem is how the keys get there:

* Keys wrapped with RSA in a key management system or HSM.
* Replication and backup streams protected by TLS or VPNs with classical key exchange.
* Long retention archives whose confidentiality must outlast the 2030s.

Inventory these, move the transport to hybrid key exchange, and check your KMS vendor's roadmap.

### Embedded and constrained devices

ML-KEM is fast, often faster than ECDH, but keys and signatures are larger. On microcontrollers with little RAM, or radio links with tiny packets, that size is the real cost. FN-DSA's smaller signatures will help once FIPS 206 is final.

## What to do now

1. **Build an inventory.** Find every place you use public key cryptography: protocols, libraries, certificates, HSMs, firmware, third party services. A cryptographic bill of materials (CBOM) is becoming a formal requirement; US agencies must publish its minimum elements under EO 14412.
2. **Rank by data lifetime.** Anything that must stay secret past 2030 and crosses a network goes first.
3. **Turn on hybrid key exchange.** Update OpenSSL, OpenSSH, browsers, load balancers and VPN gateways. In many places this is just a version upgrade.
4. **Test the size change.** Larger handshakes break old middleboxes and tight MTUs. Find out in a test window, not in production.
5. **Build crypto agility.** Do not hard code algorithms. The 2026 research is a reminder that today's choice may need changing again.
6. **Ask your vendors.** Request written PQC roadmaps, especially for hardware, firmware and anything with a ten year life.
7. **Plan the signature migration.** Internal CAs, code signing and device identities take years. Start now.

## The short version

PQC replaces RSA and elliptic curves, not AES. Key exchange is urgent because of harvest now, decrypt later, and on the web it is already mostly done by default. Certificates, firmware and hardware are the hard part and will take most of the decade. 2026 brought official deadlines, falling qubit estimates and AI assisted cryptanalysis, and every major government is now saying the same thing: inventory, prioritise, and start migrating.
