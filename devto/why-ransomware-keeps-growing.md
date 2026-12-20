---
title: "Why ransomware keeps breaking records: AI agents, stolen logins, untested recovery and lack of DR knowledge"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/ransomware-causes-cover-en.png
tags: security, ransomware, disasterrecovery, ai
---

Ransomware disclosures have set a new record four years running ([Black Kite](https://blackkite.com/reports/2026-ransomware-report)), and 2026 is on course to beat them all. The question worth asking is not how many, but why it keeps growing, and what actually limits the damage when it lands. This piece looks at the numbers, then at the four causes that keep showing up in the 2026 reports.

## The numbers

Ransomware gangs publish their victims on leak sites, and the public trackers count them.

- **11,557 victims** were listed on leak sites in 2026 up to 16 December, across 202 operations, **38.6% more** than the same period of 2025 ([Ransomtracker](https://ransomnews.com/ransomtracker/2026/)).
- **2,830 victims in Q3 2026**, the highest quarter on record, claimed by 117 ransomware brands, 42 of them new ([Check Point Research via Help Net Security](https://www.helpnetsecurity.com/2026/11/24/check-point-ransomware-attacks-q3-2026-report/)).
- **US$1.7 million**: the average cost to recover from an attack in 2026, not counting any ransom ([Sophos State of Ransomware 2026](https://itbranschen.com/wp-content/uploads/2026/07/sophos-state-ransomware-report-2026.pdf)).

Leak site counts are claims, not confirmed incidents, and they miss victims who paid quietly. They still show the direction clearly: more groups, more victims, every quarter.

## Cause 1: AI agents have made attacks cheap and fast

2026 is the year ransomware crews started handing the attack itself to AI.

- In July 2026 a ransomware campaign known as JADEPUFFER was found to have been run **from start to finish by an AI model**, with no human directing each step ([DSCI threat report](https://www.dsci.in/files/content/advisory/2026/threat-report-september-26.pdf)).
- Unit 42 investigated an intrusion where AI agents did the reconnaissance, access and lateral movement, breaching an enterprise network in **under 10 hours**, against roughly **two weeks** for a human team ([The Register](https://www.theregister.com/security/2026/09/02/ai-agents-carried-out-every-step-of-this-ransomware-attack-then-left-the-victim-an-80-page-security-audit/5294009)).
- In Semperis' 2026 survey, **84% of victims** said attackers used AI against them, and **44%** said attackers exploited the victim's own AI agents or systems ([Delana summary of the Semperis report](https://delana.co/cybersecurity/ai-ransomware-own-ai-agents-exploited-semperis-2026-report-ibm-ai-governance-gap/)).

The effect is simple. Skills that once needed an experienced team now come out of a toolkit, so more small groups can run attacks, and each attack moves faster than a human defender can react. Check Point notes that in Q3, groups outside the top ten claimed the majority of victims for the first time ([Mallory summary of Check Point Research](https://mallory.ai/stories/01a1ef31-bc4d-72d8-a9b6-beb702fa811e)).

## Cause 2: attackers log in rather than break in

The most common way in is still a valid username and password. Sophos found that **79% of ransomware attacks** in its 2026 survey started with **compromised identities** ([Sophos](https://www.sophos.com/en-us/press/press-releases/2026/07/79-percent-ransomware-attacks-originate-from-compromised-identities)). Phishing written by AI, infostealer logs sold in bulk and reused passwords feed that pipeline, and an attacker who logs in with real credentials looks like a normal user until the encryption starts.

## Cause 3: recovery nobody has tested

This is the cause that decides whether an attack is a bad day or a lost month. Organisations believe they can recover, but very few have shown it.

- **24.1%** have never tested a full recovery, and **64.6%** either never tested, failed their last test or recovered too slowly to meet their targets ([Arcserve 2026 State of Data Resilience, via StorageNewsletter](https://www.storagenewsletter.com/2026/06/10/arcserve-report-65-of-organizations-overestimate-ransomware-recovery-readiness/)).
- Only **22%** of organisations worldwide have formally documented and tested a plan for the minimum set of systems they need to keep running ([Cohesity, via Insurance Business](https://www.insurancebusinessmag.com/au/news/cyber/australian-businesses-struggle-to-recover-from-cyberattacks-as-planned-590820.aspx)).
- After an attack, organisations recovered on average just **72% of affected data** ([Veeam Data Trust and Resilience Report 2026, via ITWeb](https://www.itweb.co.za/article/organisations-delusional-about-ransomware-recovery-capability/Olx4z7kawJRq56km)).

## Cause 4: a disaster recovery knowledge gap

Disaster recovery is rarely taught. Most infrastructure teams learn it on the job, often during their first real incident, when it is too late to design things properly.

The most common misunderstanding is treating backup as disaster recovery. A nightly backup answers "do we have a copy?". Disaster recovery answers "how quickly is the business running again, and how much work do we lose?". With nightly backups the honest answers are often days, and up to a full day of data. And attackers know backups are the way out: Sophos found that victims whose backups were compromised were far more likely to pay, **67% against 36%** for those whose backups survived ([Sophos, via Backup Drill](https://backupdrill.com/research/backup-restore-failure-statistics)).

## What actually limits the damage

You cannot stop every intrusion, especially when an AI agent can get from first access to encryption in hours. What you can control is what happens next.

1. **Recovery points close together.** If your newest clean copy is from last night, you lose a day of work. If it is from seconds before the encryption started, you lose almost nothing.
2. **A copy the attacker cannot reach.** Keep the recovery copy on a separate site, with separate credentials, so a stolen admin login on production does not reach it.
3. **Recovery you have actually run.** Test failover regularly, in isolation, without touching production. A plan you have never run is a guess.
4. **Fast restart, not just restore.** Getting files back is not the same as getting the business back. Measure the time until applications are serving users again.

## Close the knowledge gap first

Tools only help when the people running them know what good looks like: how to set RPO and RTO targets the business agrees with, how to design a DR site, how to run a failover test without breaking production, and how to recover cleanly after ransomware.

That is why we built the [KVMDR DR Academy](https://academy.kvmdr.ai). It is an online disaster recovery certification with two levels today, DR Professional and DR Administrator, available in English, Japanese and Korean. Learn at your own pace on any device, take the exam when you feel ready, and share your certificate with your employer or your customers.

## Where KVMDR fits

KVMDR is continuous disaster recovery for Proxmox VE and other KVM platforms. It replicates every protected VM to your DR site in near sync, keeping recovery points seconds apart across a 30 day window, so after a ransomware attack you roll back to the moment just before the encryption, not to last night.

You can prove recovery whenever you like by starting a simulation VM at the DR site, isolated from production, and checking that the applications really come back. When it is real, failover takes minutes, and granular recovery pulls individual files back without failing anything over.

Ransomware numbers will keep climbing. The number that matters is how long your business is down. Get certified at the [KVMDR DR Academy](https://academy.kvmdr.ai), see how KVMDR works at [kvmdr.ai](https://kvmdr.ai), or watch the how to videos on the [KVMDR community page](https://kvmdr.ai/community.html).
