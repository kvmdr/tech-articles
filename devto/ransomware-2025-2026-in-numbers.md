---
title: "Ransomware in numbers: 2025 was a record year, and 2026 is bigger"
published: true
tags: security, ransomware, devops, sysadmin
---

2025 was already a record year for ransomware. With three quarters of 2026 counted, this year is ahead of it. Here are the numbers from the main public trackers and victim surveys, in one place.

![Ransomware in numbers, 2025 vs 2026](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/ransomware-2025-2026-infographic.jpg)

## How many organisations were hit

The clearest public signal is the number of victims that ransomware groups name on their data leak sites. Check Point Research tracks more than 70 of these sites every quarter.

| Quarter | 2025 | 2026 | Change |
|---|---|---|---|
| Q1 | 2,285 | 2,122 | down 7% |
| Q2 | 1,607 | 2,139 | up 33% |
| Q3 | 1,592 | **2,830** | **up 78%** |
| Q4 | 2,416 | quarter not over yet | |
| **Total** | **7,900** | **7,091** (Q1 to Q3) | |

That adds up to **7,900 victims in 2025**. The first nine months of 2026 already reached **7,091**, which is **29% more** than the same nine months of 2025. Q3 2026 was the highest quarter ever recorded.

The number of groups is growing too. Check Point counted **117 active ransomware brands in Q3 2026**, up from 91 in Q2, and 42 of them claimed their first victims that quarter. The ten biggest groups now account for less than half of all victims, down from 71% in Q1. Qilin and The Gentlemen led Q3.

Two caveats. Leak sites only show victims that attackers chose to name, so the real number of attacks is higher. And trackers count differently: Searchlight Cyber counted 7,458 victims in 2025, against Check Point's 7,900. Both show the same trend.

## How attackers got in

Sophos asks thousands of ransomware victims every year what the technical root cause was.

| Root cause | 2025 | 2026 |
|---|---|---|
| Exploited vulnerabilities | 32% | 18% |
| Compromised credentials | 23% | 23% |
| Malicious email | 19% | 26% |
| Phishing | 18% | 24% |

Exploited vulnerabilities fell from the top spot, and email and phishing together now start half of all attacks. Sophos says 79% of 2026 attacks began with an identity based approach, and 97% of victims hit through stolen credentials had multi factor authentication in some form.

Incident response data tells a similar story. In Beazley Security's ransomware cases for Q3 2026, **47% started with stolen credentials on remote services**, 28% with exploitation of internet facing systems, and 19% with malware, mostly ClickFix lures.

## What happened once they were in

| Outcome (Sophos) | 2025 | 2026 |
|---|---|---|
| Attacks that encrypted data | 50% | 56% |
| Encrypted victims who paid | 49% | 48% |
| Median ransom payment | $1M | $769K |
| Average recovery cost, excluding ransom | $1.53M | $1.7M |
| Encrypted victims who recovered from backups | 54% | 66% |

Payments are falling, but encryption is up and recovery is getting more expensive. The ransom is no longer the biggest cost. Downtime and rebuilding are.

## What this means for infrastructure teams

**Assume they get in.** Half of attacks start with an email or a stolen login. No perimeter stops all of that, so plan for the day encryption reaches your servers.

**The hypervisor is a target.** Groups now ship encryptors for Linux and hypervisors, not just Windows. Check Point notes that LockBit 5.0 runs on Windows, Linux and ESXi. One compromised host can encrypt every VM on it at once.

**Backups decide the outcome.** Two thirds of encrypted victims in 2026 recovered from backups, up from just over half in 2025. Keep at least one copy that attackers cannot reach or delete, and test restoring it.

**Recovery time is the real cost.** At $1.7M per incident before any ransom, every hour of downtime counts. Know how old your newest clean copy is, and how long it takes to bring your workloads back from it.

## Sources

* Check Point Research: [State of Ransomware Q3 2025](https://research.checkpoint.com/2025/the-state-of-ransomware-q3-2025/), [Q1 2026](https://research.checkpoint.com/2026/the-state-of-ransomware-q1-2026/), [Q2 2026](https://research.checkpoint.com/2026/the-state-of-ransomware-q2-2026/), [Q3 2026](https://research.checkpoint.com/2026/the-state-of-ransomware-q3-2026/)
* Sophos: [The State of Ransomware 2025](https://www.sophos.com/en-us/blog/the-state-of-ransomware-2025), [The State of Ransomware 2026](https://www.sophos.com/en-us/blog/sophos-state-of-ransomware-2026)
* Beazley Security: [Quarterly Threat Report, Q3 2026](https://beazley.security/insights/quarterly-threat-report-third-quarter-2026)
* Searchlight Cyber via Infosecurity Magazine: [Record number of ransomware victims and groups in 2025](https://www.infosecurity-magazine.com/news/record-number-ransomware-victims/)
