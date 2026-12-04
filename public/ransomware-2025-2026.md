---
title: 数字で見るランサムウェア：2025年は過去最多、2026年はそれを上回る
tags:
  - ランサムウェア
  - Security
  - バックアップ
  - インフラ
  - 仮想化
private: false
updated_at: '2026-12-05T01:25:53+09:00'
id: 14cbe6d92b7f81f3fe9b
organization_url_name: null
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---
![](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/ransomware-2025-2026-infographic-ja.jpg)

2025年はランサムウェアの被害が過去最多となった年でした。そして2026年は、第3四半期までの集計ですでにそれを上回るペースで推移しています。主要な調査会社のトラッキングデータと被害組織への調査結果を、1つにまとめました。

## 被害を受けた組織の数

もっともわかりやすい公開指標は、ランサムウェアグループが自らのデータリークサイトで公表した被害組織の数です。Check Point Research は70以上のリークサイトを四半期ごとに集計しています。

| 四半期 | 公表された被害組織 | 四半期 | 公表された被害組織 |
|---|---|---|---|
| 2025年 Q1 | 2,285 | 2026年 Q1 | 2,122 |
| 2025年 Q2 | 1,607 | 2026年 Q2 | 2,139 |
| 2025年 Q3 | 1,592 | 2026年 Q3 | **2,830** |
| 2025年 Q4 | 2,416 | | |

4四半期を合計すると、**2025年は 7,900 件**です。2026年は1〜9月の時点で **7,091 件**に達しており、2025年の同じ9か月と比べて **29% 増**です。2026年第3四半期は、四半期として過去最多を記録しました。

グループの数も増えています。Check Point によると、**2026年第3四半期に活動したランサムウェアグループは 117**で、第2四半期の91から増加し、そのうち42グループはこの四半期に初めて被害組織を公表しました。上位10グループが占める割合は第1四半期の71%から半分以下まで下がっており、攻撃者が分散しています。第3四半期の上位は Qilin と The Gentlemen でした。

注意点が2つあります。リークサイトに載るのは攻撃者が公表を選んだ被害組織だけなので、実際の攻撃件数はこれより多くなります。また、集計方法は調査会社ごとに異なり、Searchlight Cyber は2025年の被害組織を 7,458 件と集計しています（Check Point は 7,900 件）。ただし、どちらも同じ増加傾向を示しています。

## 侵入経路

Sophos は毎年、ランサムウェアの被害を受けた数千の組織に、攻撃の技術的な根本原因を調査しています。

| 根本原因 | 2025年 | 2026年 |
|---|---|---|
| 脆弱性の悪用 | 32% | 18% |
| 認証情報の漏えい | 23% | 23% |
| 悪意のあるメール | 19% | 26% |
| フィッシング | 18% | 24% |

脆弱性の悪用はトップから後退し、悪意のあるメールとフィッシングを合わせると攻撃全体の半分を占めるようになりました。Sophos によると、2026年の攻撃の79%はアイデンティティを狙った手口から始まっており、認証情報の漏えいが原因だった被害組織の97%は、何らかの形で多要素認証を導入していました。

インシデント対応の現場データも同じ傾向です。Beazley Security が2026年第3四半期に対応したランサムウェア案件では、**47% がリモートサービスの認証情報窃取**から始まり、28% がインターネット公開システムの脆弱性悪用、19% がマルウェア（主に ClickFix）によるものでした。

## 侵入されたあとに起きたこと

| 結果（Sophos） | 2025年 | 2026年 |
|---|---|---|
| データが暗号化された割合 | 50% | 56% |
| 暗号化された組織のうち身代金を支払った割合 | 49% | 48% |
| 身代金支払額の中央値 | 100万ドル | 76.9万ドル |
| 平均復旧コスト（身代金を除く） | 153万ドル | 170万ドル |
| 暗号化された組織のうちバックアップから復旧した割合 | 54% | 66% |

身代金の支払額は下がっていますが、暗号化される割合は上がり、復旧にかかるコストは増えています。最大のコストはもはや身代金ではなく、システム停止と再構築です。

## インフラ担当者にとっての意味

**侵入される前提で考える。** 攻撃の半分はメールか盗まれたログイン情報から始まります。境界防御だけでこれをすべて止めることはできないため、暗号化がサーバーに到達した日のことを前提に計画しておく必要があります。

**ハイパーバイザーも標的になっている。** ランサムウェアグループは Windows だけでなく、Linux やハイパーバイザー向けの暗号化ツールも用意しています。Check Point によると、LockBit 5.0 は Windows、Linux、ESXi で動作します。ホストが1台侵害されれば、その上のすべての VM が一度に暗号化されます。

**結果を左右するのはバックアップ。** 2026年は、暗号化された組織の3分の2がバックアップから復旧しており、2025年の約半数から増えています。攻撃者が到達も削除もできないコピーを少なくとも1つ持ち、実際にリストアできるかを定期的に確認しておくことが重要です。

**本当のコストは復旧時間。** 身代金を除いても1件あたり平均170万ドルかかる以上、停止時間は1時間でも短いほうがよいはずです。最新のクリーンなコピーがどれだけ古いのか、そこからワークロードを戻すのにどれだけかかるのかを把握しておきましょう。

## 出典

* Check Point Research：[State of Ransomware Q3 2025](https://research.checkpoint.com/2025/the-state-of-ransomware-q3-2025/)、[Q1 2026](https://research.checkpoint.com/2026/the-state-of-ransomware-q1-2026/)、[Q2 2026](https://research.checkpoint.com/2026/the-state-of-ransomware-q2-2026/)、[Q3 2026](https://research.checkpoint.com/2026/the-state-of-ransomware-q3-2026/)
* Sophos：[The State of Ransomware 2025](https://www.sophos.com/en-us/blog/the-state-of-ransomware-2025)、[The State of Ransomware 2026](https://www.sophos.com/en-us/blog/sophos-state-of-ransomware-2026)
* Beazley Security：[Quarterly Threat Report, Q3 2026](https://beazley.security/insights/quarterly-threat-report-third-quarter-2026)
* Searchlight Cyber（Infosecurity Magazine 経由）：[Record number of ransomware victims and groups in 2025](https://www.infosecurity-magazine.com/news/record-number-ransomware-victims/)
