---
title: ランサムウェアが記録を更新し続ける理由：AIエージェント、盗まれた認証情報、未検証の復旧、DR知識の不足
tags:
  - ランサムウェア
  - Security
  - DR
  - AI
  - インフラ
private: false
updated_at: '2026-12-20T22:30:56+09:00'
id: 55ae92d1bce15d8d8ecd
organization_url_name: null
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

![](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/ransomware-causes-cover-ja.png)

ランサムウェアの被害公表件数は4年連続で過去最多を更新しており（[Black Kite](https://blackkite.com/reports/2026-ransomware-report)）、2026年はそのすべてを上回る勢いです。問うべきは「何件か」ではなく「なぜ増え続けるのか」、そして「攻撃を受けたとき、何が被害を本当に抑えるのか」です。本記事では数字を確認したうえで、2026年の各種レポートに繰り返し現れる4つの原因を見ていきます。

## 数字で見る2026年

ランサムウェアグループは被害組織をリークサイトに掲載し、公開トラッカーがそれを集計しています。

- 2026年（12月16日まで）にリークサイトへ掲載された被害組織は **11,557件**。202の攻撃グループによるもので、2025年の同期間より **38.6%増** です（[Ransomtracker](https://ransomnews.com/ransomtracker/2026/)）。
- **2026年第3四半期は2,830件** と四半期として過去最多。117のブランドが犯行を主張し、そのうち42は新規でした（[Check Point Research／Help Net Security](https://www.helpnetsecurity.com/2026/11/24/check-point-ransomware-attacks-q3-2026-report/)）。
- 2026年の攻撃1件あたりの平均復旧コストは、身代金を除いて **170万米ドル**（[Sophos State of Ransomware 2026](https://itbranschen.com/wp-content/uploads/2026/07/sophos-state-ransomware-report-2026.pdf)）。

リークサイトの件数は犯行側の主張であり、確認済みのインシデントではありません。また、ひそかに身代金を支払った被害者は含まれません。それでも方向性ははっきりしています。グループは増え、被害者も四半期ごとに増えています。

## 原因1：AIエージェントで攻撃が安く、速くなった

2026年は、攻撃そのものをAIに任せ始めた年です。

- 2026年7月、JADEPUFFERと呼ばれるランサムウェア攻撃が、人間が各段階を指示することなく **AIモデルによって最初から最後まで実行された** ことが判明しました（[DSCI脅威レポート](https://www.dsci.in/files/content/advisory/2026/threat-report-september-26.pdf)）。
- Unit 42が調査した侵入事例では、AIエージェントが偵察、侵入、横展開を担い、企業ネットワークへの侵入を **10時間未満** で完了しました。人間のチームなら約 **2週間** かかる作業です（[The Register](https://www.theregister.com/security/2026/09/02/ai-agents-carried-out-every-step-of-this-ransomware-attack-then-left-the-victim-an-80-page-security-audit/5294009)）。
- Semperisの2026年調査では、被害者の **84%** が攻撃にAIが使われたと回答し、**44%** が自社のAIエージェントやシステムを悪用されたと回答しています（[Semperisレポートの要約／Delana](https://delana.co/cybersecurity/ai-ransomware-own-ai-agents-exploited-semperis-2026-report-ibm-ai-governance-gap/)）。

影響は単純です。かつては熟練チームが必要だったスキルがツールキットから手に入るため、小規模なグループでも攻撃でき、しかも人間の防御側が反応できない速さで進みます。Check Pointによると、第3四半期には上位10グループ以外が初めて被害の過半数を占めました（[Check Point Researchの要約／Mallory](https://mallory.ai/stories/01a1ef31-bc4d-72d8-a9b6-beb702fa811e)）。

## 原因2：侵入ではなく「ログイン」してくる

最も多い侵入経路は、今も正規のユーザー名とパスワードです。Sophosの2026年調査では、ランサムウェア攻撃の **79%** が **侵害されたIDから始まっていました**（[Sophos](https://www.sophos.com/en-us/press/press-releases/2026/07/79-percent-ransomware-attacks-originate-from-compromised-identities)）。AIが書くフィッシング、大量に売買されるインフォスティーラーのログ、使い回しのパスワードがその供給源です。正規の認証情報でログインした攻撃者は、暗号化が始まるまで普通のユーザーと見分けがつきません。

## 原因3：誰も試していない復旧

攻撃が「つらい1日」で済むか「失われた1か月」になるかを決めるのがこの原因です。多くの組織は復旧できると考えていますが、実際に証明できている組織はごくわずかです。

- **24.1%** は完全復旧を一度もテストしたことがなく、**64.6%** はテスト未実施、直近のテストに失敗、または目標時間内に復旧できませんでした（[Arcserve 2026 State of Data Resilience／StorageNewsletter](https://www.storagenewsletter.com/2026/06/10/arcserve-report-65-of-organizations-overestimate-ransomware-recovery-readiness/)）。
- 事業継続に最低限必要なシステムの計画を正式に文書化し、テストまで済ませている組織は世界で **22%** にとどまります（[Cohesity／Insurance Business](https://www.insurancebusinessmag.com/au/news/cyber/australian-businesses-struggle-to-recover-from-cyberattacks-as-planned-590820.aspx)）。
- 攻撃後に復旧できたデータは、平均で影響を受けたデータの **72%** にすぎません（[Veeam Data Trust and Resilience Report 2026／ITWeb](https://www.itweb.co.za/article/organisations-delusional-about-ransomware-recovery-capability/Olx4z7kawJRq56km)）。

## 原因4：DRの知識不足

ディザスタリカバリ（DR）は、体系的に教わる機会がほとんどありません。多くのインフラチームは現場で、しかも最初の本番障害のときに学ぶことになり、その時点ではきちんと設計し直すには遅すぎます。

最もよくある誤解は、バックアップをDRと同じものだと考えることです。夜間バックアップが答えるのは「コピーはあるか」。DRが答えるのは「どれだけ早く業務を再開でき、どれだけの作業を失うか」です。夜間バックアップでは、正直な答えは数日、そして最大1日分のデータ損失になりがちです。攻撃者もバックアップが逃げ道だと知っています。Sophosによると、バックアップを侵害された被害者が身代金を支払った割合は **67%** で、バックアップが無事だった被害者の **36%** を大きく上回りました（[Sophos／Backup Drill](https://backupdrill.com/research/backup-restore-failure-statistics)）。

## 被害を本当に抑えるもの

すべての侵入を防ぐことはできません。AIエージェントが最初の侵入から暗号化まで数時間で到達する今はなおさらです。コントロールできるのは、その後に何が起きるかです。

1. **間隔の短い復旧ポイント。** 最新のクリーンなコピーが昨夜のものなら、1日分の作業を失います。暗号化が始まる数秒前のものなら、ほとんど何も失いません。
2. **攻撃者が届かないコピー。** 復旧用のコピーは別サイトに、別の認証情報で保管します。本番環境の管理者アカウントが盗まれても届かないようにするためです。
3. **実際に実行したことのある復旧。** 本番に影響を与えず、隔離した環境で定期的にフェイルオーバーをテストしましょう。一度も実行していない計画は推測にすぎません。
4. **復元ではなく、素早い再開。** ファイルが戻ることと、業務が戻ることは別物です。アプリケーションが再びユーザーにサービスを提供できるまでの時間を測りましょう。

## まず知識のギャップを埋める

ツールが役に立つのは、それを運用する人が「正しい状態」を知っているときだけです。業務部門と合意したRPOとRTOの決め方、DRサイトの設計、本番を壊さないフェイルオーバーテストの進め方、ランサムウェア後のクリーンな復旧方法などです。

そのために私たちは [KVMDR DR Academy](https://academy.kvmdr.ai/?lang=ja) を立ち上げました。オンラインで受講できるディザスタリカバリの認定資格で、現在はDR ProfessionalとDR Administratorの2つのレベルがあり、英語、日本語、韓国語に対応しています。どのデバイスからでも自分のペースで学び、準備ができたら試験を受け、取得した認定証を勤務先やお客様と共有できます。

## KVMDRの役割

KVMDRは、Proxmox VEをはじめとするKVMプラットフォーム向けの継続的ディザスタリカバリです。保護対象のすべてのVMをDRサイトへニアシンクでレプリケーションし、30日間にわたり数秒間隔の復旧ポイントを保持します。ランサムウェア攻撃を受けても、昨夜ではなく、暗号化が始まる直前の時点に戻せます。

DRサイトで本番から隔離されたシミュレーションVMを起動すれば、いつでも復旧を検証し、アプリケーションが本当に戻ることを確認できます。本番の障害時にはフェイルオーバーは数分で完了し、グラニュラーリカバリならフェイルオーバーせずに個別のファイルを取り戻せます。

ランサムウェアの件数はこれからも増え続けるでしょう。本当に重要なのは、業務が止まる時間です。[KVMDR DR Academy](https://academy.kvmdr.ai/?lang=ja) で認定資格を取得する、[kvmdr.ai](https://kvmdr.ai/ja/) でKVMDRの仕組みを見る、または [KVMDRコミュニティページ](https://kvmdr.ai/ja/community.html) でハウツー動画をご覧ください。
