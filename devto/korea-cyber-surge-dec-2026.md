---
title: "South Korea's December cyber surge: 68 attacks on large companies in 15 days, and what it means for recovery"
published: true
cover_image: https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/korea-cyber-surge-cover-en.png
tags: security, disasterrecovery, ransomware, proxmox
---

In the first 15 days of December 2026, large South Korean companies reported 68 cyberattacks to the Korea Internet & Security Agency (KISA). In the same 15 days of 2025 there were 7, and in 2024 there were 2. That is close to a tenfold rise in a year ([Bernama via Free Malaysia Today](https://www.freemalaysiatoday.com/category/business/2026/12/20/south-korean-firms-see-sharp-rise-in-cyberattacks), reporting Yonhap and a KISA report submitted to lawmaker Hwang Jung-a).

The type of attack changed too. Both 2024 cases were DDoS. In 2026, **63 of the 68 cases (92.6%) were system hacking** and the other 5 were malware infections. KISA did not name the companies, citing the risk of further attacks.

That shift matters more than the count. A DDoS attack takes a service offline until it stops. Hacking and malware go inside: they can take over core systems, steal confidential data and corrupt it, and experts quoted in the report note that this takes longer and costs more to recover from.

## The year that led here

December did not come out of nowhere.

- KISA received **1,236 incident reports in the first half of 2026**, up 19.5% on the same period of 2025 ([Digital Today](https://www.digitaltoday.co.kr/en/view/87272/first-half-cyber-intrusion-reports-up-20-percent-ddos-ransomware-surge)). Annual reports rose from 640 in 2021 to 2,383 in 2025 ([Korea Herald](https://www.koreaherald.com/article/10878611)).
- **145 ransomware incidents** were reported in the first half of 2026, up 76.8% on a year earlier ([Korea JoongAng Daily](https://www.koreajoongangdaily.com/bilingual-news/outdated-defenses-cannot-stop-cyberattacks-kor/13015932)).
- Nearly **90 million personal data leaks** were recorded in Korea this year ([Korea JoongAng Daily](https://www.koreajoongangdaily.com/business/koreas-year-of-data-breaches-nearly-90-million-instances-and-counting/13028150)).
- Since 11 September, Korean law allows fines of **up to 10% of total revenue** for some repeated or large breaches involving intentional misconduct or gross negligence ([Korea Herald](https://www.koreaherald.com/article/10878611)).

## Two incidents that show the real cost

### LG Energy Solution: 15 plants stopped

On 6 December, LG Energy Solution detected an external cyberattack and shut down its network systems to stop the damage spreading, which halted production at all 15 of its plants in six countries ([CPO Magazine](https://www.cpomagazine.com/cyber-security/cyber-attack-at-largest-non-chinese-battery-maker-lg-energy-solution-disrupts-global-production/), [The EV Report](https://theevreport.com/lg-energy-solution-cyberattack-production-halt)).

Recovery came plant by plant: 7 by 3 pm on 7 December, 10 by 10 pm that night, and 14 by 8 December, with the last site in China following after that ([Korea Times](https://www.koreatimes.co.kr/business/companies/20261207/lg-energy-solution-suspends-global-production-after-cyberattack), [CXO Digital Pulse](https://www.cxodigitalpulse.com/cyberattack-forces-lg-energy-solution-to-shut-down-all-15-battery-plants-worldwide-production-nears-full-recovery/)). Hanwha Investment & Securities estimated that the 15 plants together generate about **104.8 billion won (US$79 million) in sales a day** (CXO Digital Pulse).

The company's response was fast and the right call: isolate first. But isolating is only the first half. Every system that was shut down then has to be checked, cleaned and brought back, and that is where the days go.

### Korea's largest banks: breached, and slow to notice

At the end of September, Shinhan Bank, KB Kookmin Bank and Hana Bank all reported customer data leaks from external hacking that authorities suspect used AI tools ([Korea Times](https://www.koreatimes.co.kr/path/A2026100210440004938)). Shinhan exposed the data of 25,727 customers, KB Kookmin 119 and Hana 89.

The detail that should worry every IT team is how long the breaches went unseen: **15 hours 26 minutes at Shinhan, 41 hours 44 minutes at Hana and 67 hours 41 minutes at KB Kookmin** ([Korea JoongAng Daily](https://www.koreajoongangdaily.com/business/from-banks-to-lenders-suspected-ai-hacks-expose-cracks-in-koreas-financial-defenses/12904281)).

## What this means for recovery

Put the two incidents together and three requirements fall out.

**1. Recovery points from before the attack, and enough of them.** When an intrusion can sit unseen for 15 to 67 hours, last night's backup or the latest replica may already contain the attacker's changes. You need a history of clean points to go back to, spaced seconds apart, reaching back further than your detection gap.

**2. Recovery measured in minutes, not plant by plant over days.** Shutting the network down stops the spread. Getting back to work then depends on how fast you can bring clean copies of whole applications up somewhere safe, in the right order, with the right network settings.

**3. A recovery you have already tested.** If the first time you run the recovery is during the incident, every surprise costs hours. A DR test that runs while production keeps going removes those surprises in advance.

## Where KVMDR fits

KVMDR is the complete DR operation for KVM: Proxmox VE, oVirt and OLVM. It replicates every change from the hypervisor host in near sync, with nothing installed inside the guest, and keeps recovery points seconds apart outside the VMs, where ransomware inside a guest cannot reach them.

When an attack is found, you choose a clean point from before it started, check it in a simulation VM isolated from production, then fail whole applications over in one click, in boot order and with Re-IP. VMs and containers are protected the same way.

Korean IT teams can learn the DR fundamentals behind all of this in Korean at the [KVMDR DR Academy](https://academy.kvmdr.ai/?lang=ko), or try KVMDR on their own lab with the [7 day free trial](https://kvmdr.ai/ko/free-trial/).
