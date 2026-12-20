---
title: Proxmox VEのネイティブなVM・コンテナ複製はどう動き、どこで止まるのか
tags:
  - proxmox
  - DR
  - 仮想化
  - Security
  - インフラ
private: false
updated_at: '2026-12-21T03:45:04+09:00'
id: 85741dbe234fd7d046c1
organization_url_name: null
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

![](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/pve-replication-cover-ja.png)

*Proxmoxのレプリケーションの現状と、それがAI時代のDRにまだ対応できない理由*

レプリケーションはディザスタリカバリ（DR）の出発点です。レプリケーションがRPO、つまりホストやサイトの障害、ランサムウェア攻撃でVMとコンテナを失ったときに、どれだけの作業が失われるかを決めます。Proxmox VEには、VMとコンテナを別の場所へコピーするネイティブな手段がいくつかあります。しかし、そのどれもDRとして作られたものではありません。そして2026年、その差はかつてないほど重要になっています。

## 2026年、求められる水準が変わった

攻撃はもう人間の速度では動いていません。

- Unit 42は、AIエージェントが偵察、侵入、横展開を担い、企業ネットワークへの侵入を**10時間未満**で完了させた事例を調査しました。人間のチームなら約**2週間**かかるとされています（[The Register](https://www.theregister.com/security/2026/09/02/ai-agents-carried-out-every-step-of-this-ransomware-attack-then-left-the-victim-an-80-page-security-audit/5294009)）。
- 2026年7月には、JADEPUFFERと呼ばれるランサムウェア攻撃が**最初から最後までAIモデルによって**実行されていたことが判明しました（[DSCI脅威レポート](https://www.dsci.in/files/content/advisory/2026/threat-report-september-26.pdf)）。
- Sophosの2026年調査では、ランサムウェア攻撃の**79%が****侵害されたアカウント**から始まっていました（[Sophos](https://www.sophos.com/en-us/press/press-releases/2026/07/79-percent-ransomware-attacks-originate-from-compromised-identities)）。また、バックアップを侵害された被害者は身代金を支払う割合がはるかに高く、**67%対36%でした**（[Sophos、Backup Drill経由](https://backupdrill.com/research/backup-restore-failure-statistics)）。

つまり今のDRコピーには4つの条件が求められます。本番から数秒しか遅れないこと、攻撃*前*の時点を保持していること、VM内の攻撃者が手を出せない場所にあること、業務を止めずにテストできること。Proxmoxの各手段がこれをどこまで満たすかを見ていきます。

## Proxmoxはストレージ層で複製する

![Proxmox VEのネイティブ複製手段](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/pve-replication-native-options-ja.png)

### ZFSストレージレプリケーション

Proxmox VE標準のレプリケーション（`pvesr`）は、「ゲストのボリュームを別のノードへ複製し、共有ストレージを使わずにすべてのデータを利用可能にする」機能です（[Proxmox VEドキュメント](https://pve.proxmox.com/pve-docs/chapter-pvesr.html)）。目的として明記されているのは、ローカルストレージ上のゲストの冗長化と、マイグレーション時間の短縮です。

- **ZFSのみ。** ドキュメントに記載されているストレージタイプはローカルZFSだけです。
- **最短でも1分。** 最小の複製間隔は1分で、新しいジョブの既定値は15分ごとです（[Proxmox Wiki](https://pve.proxmox.com/wiki/Storage_Replication)）。
- **データ損失は前提。** Wikiには、最後の同期からノード障害までの間にデータ損失が起こり得ると明記されています。

2026年11月25日にリリースされたProxmox VE 9.3では、複製時にゲストのファイルシステムのフリーズを省略するオプションが追加されました。ZFS以外への複製の拡張は、まだロードマップ上の項目です（[Proxmox VEロードマップ](https://pve.proxmox.com/wiki/Roadmap)）。

### Ceph RBDミラーリング

両サイトでCephを運用している場合、RBDミラーリングでブロックデバイスをクラスタ間でジャーナルモードまたはスナップショットモードで複製できます（[Proxmox Wiki](https://pve.proxmox.com/wiki/Ceph_RBD_Mirroring)）。

- **コマンドラインのみ。** ユーザー、キーリング、プールのピアリング、`rbd-mirror`デーモンは、両クラスタですべて手作業で構成します。
- **フェイルオーバーは手作業。** 2つ目のサイトでイメージを自分で昇格させ、VMとコンテナの設定ファイルも自分でコピーします。
- **ジャーナルモードには代償がある。** すべての書き込みがデータとジャーナルの両方に入ります。ターゲットが追いつけないと、ジャーナルオブジェクトでソースクラスタが埋まることがあります。コンテナにはKRBDが必要ですが、KRBDはジャーナルミラーリングに対応していないため、スナップショットモードになります。

### Proxmox Backup Server

PBSはバックアップであり、レプリケーションではありません。同期ジョブはデータストアをスケジュールに従って別のPBSへ、または別のPBSからコピーします（[PBSドキュメント](https://pbs.proxmox.com/docs/managing-remotes.html)）。VMを取り戻すにはリストアが必要で、RPOはバックアップのスケジュールそのものです。

### Proxmox Datacenter Manager

Datacenter Manager 1.0（2025年12月）では、クラスタ間のライブマイグレーションが加わりました（[Proxmox](https://proxmox.com/en/about/company-details/press-releases/proxmox-datacenter-manager-1-0)）。ライブマイグレーションは両サイトが稼働していることが前提なので、計画メンテナンスには役立ちますが、災害には役立ちません。最新の1.2（2026年12月2日）にも、レプリケーションやDRの機能はありません。障害時に手動で復旧するためのオフサイト複製は、日付のない開発方針としてロードマップに載っているだけです（[PDMロードマップ](https://pdm.proxmox.com/roadmap.html)）。

## どこで止まるのか

**ストレージ。** VMがLVM thin、LVM thick、iSCSIやFCのLUN、ディレクトリストレージ、NFS上にあるなら、Proxmoxには標準の複製機能がまったくありません。多くの本番クラスタはまさにそこにあります。

**時間。** レプリカは最後の同期の時点までしか新しくなく、コピーしたデータ以上にきれいにはなりません。ランサムウェアがディスクを暗号化すれば、次の同期は暗号化されたブロックをコピーします。そのとき必要なのは暗号化が始まる前の時点であり、レプリケーションだけでは選べる時間軸がありません。

![レプリカは攻撃もコピーする。復旧ポイントはしない。](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/pve-replication-replica-vs-recovery-point-ja.png)

**テスト。** Arcserveの調査では、組織の**24.1%が**完全な復旧を一度もテストしたことがありません（[StorageNewsletter](https://www.storagenewsletter.com/2026/06/10/arcserve-report-65-of-organizations-overestimate-ransomware-recovery-readiness/)）。テストのたびに複製を止めたり、唯一の正常なコピーを昇格させたりする必要があるなら、誰もテストしなくなります。

## オーケストレーションはDRの半分。そしてフェイルバックでネイティブツールは壊れる

ブロックのコピーは簡単な半分です。フェイルオーバーとは一連の手順です。正しいVMとコンテナを正しい順序で起動し、DRサイトで正しいアドレスを与え、動作を確認し、後で離れている間に変わったものを失わずにすべてを元に戻す。この一連の流れがオーケストレーションであり、Proxmoxはそれを提供していません。

![複製は一工程にすぎない。残りはオーケストレーション。](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/pve-replication-orchestration-ja.png)

Blockbridgeは2026年、VMwareのDR機能をProxmoxのネイティブツールに対応付けて整理し（[Blockbridge技術ノート](https://kb.blockbridge.com/technote/proxmox-vmware-disaster-recovery/)）、次の点を指摘しています。

- **復旧計画がない。** Proxmoxには復旧計画を保持する仕組みがありません。手順書はプラットフォームの外のスクリプトや文書にあります。
- DRサイトでの**起動順序の制御がなく**、2つ目のクラスタへ**ゲスト設定をコピーする仕組みもない**。
- **アドレス変更がない。** 事前に準備していないゲストは、手作業で新しいIPアドレスを設定する必要があります。
- **テストモードがない。** リハーサルは、分離したネットワークへ自分でクローンやリストアを行うことを意味します。
- **サイト間のフェイルバックがない。** 複製の方向はゲストごとに手作業で反転させる必要があります。

最も痛いのはフェイルバックです。チームが疲れ切っていて、元のサイトが復旧したばかりのタイミングで行うからです。

- **ZFSレプリケーションとHA。** 障害ノードがクラスタに戻ると、古いボリュームが残っているために元へ戻す移行が失敗することがあります。2026年のフォーラム報告では、フェイルバックが「volume ... already exists」で失敗し、10秒ごとに再試行を繰り返しました。Proxmoxのスタッフは、障害ノード上のボリュームを手作業で削除するよう案内しています（[Proxmoxフォーラム](https://forum.proxmox.com/threads/vm-failback-with-cloudinit-and-zfs-replication-fails.181516/)）。同じパターンはレプリケーションが登場した当初から報告されており（[pve-devel、2017年](https://pve.proxmox.com/pipermail/pve-devel/2017-November/029583.html)）、通常の対処はボリュームの削除とジョブの手動編集です。
- **Ceph RBDミラーリング。** 計画外のフェイルオーバーの後、旧プライマリは自分がまだイメージの所有者だと認識しているため、戻る際には毎回スプリットブレインとゼロからの再同期が発生します（[Proxmoxフォーラム](https://forum.proxmox.com/posts/865222/)）。つまりサイト間回線で全ディスクを丸ごとコピーし直すことになります。Proxmox Wikiの手順に従ったあるユーザーは、フェイルバック後にDRサイトで行った変更がすべて消えていたと報告しています（[Proxmoxフォーラム](https://forum.proxmox.com/threads/im-struggle-with-failback-in-ceph-rbd-mirror.187141/)）。

ここでDR製品が真価を発揮します。順序、アドレス、復旧ポイントを把握したひとつの計画。本番に触れずに平日の午後に実行できるテスト。そしてすべてを順序どおりに元へ戻すフェイルバックです。

## 比較表

| | ZFSレプリケーション | Ceph RBDミラーリング | PBS同期 | KVMDR |
|---|---|---|---|---|
| ストレージ | ローカルZFSのみ | 両サイトにCeph | 任意（バックアップ） | ホストで動作し、ストレージの上で保護 |
| 最良のRPO | 1分間隔 | モードと回線次第 | バックアップの間隔 | 数秒（ニアシンク） |
| 攻撃前の時点への復旧 | 不可、最新の同期のみ | 不可、最新のミラー状態のみ | バックアップの時点のみ | 可能、任意の復旧ポイント |
| フェイルオーバー | レプリカノードでHA再起動 | 手作業で昇格と設定コピー | リストア | ワンクリック |
| フェイルバック | HAフェイルオーバー後は手作業の後始末 | スプリットブレインと全量再同期 | 再度リストア | 可能、段階的にソースへ戻す |
| 復旧計画 | なし | なし | なし | あり、起動順序付きグループ |
| 起動順序とRe-IP | なし | なし | なし | あり |
| DRサイトのVM・コンテナ設定 | クラスタ内で共有 | 手作業でコピー | バックアップ内 | あり |
| 業務を止めないDRテスト | なし | なし | 手作業のリストア | あり、シミュレーションVM |
| コンテナ（LXC） | 対応 | スナップショットモードのみ | 対応（バックアップ） | 対応、Proxmox VE間 |

## KVMDR：完全なDR運用と、RPO・RTOの大幅な短縮

KVMDRはディスクをコピーするもうひとつの手段ではありません。Proxmox VE、oVirt、OLVMのための完全なDR運用であり、上の図のすべての工程をひとつの製品で、VMとコンテナの両方に提供します。

**RPOを大幅に短縮：分ではなく秒。** KVMDRはハイパーバイザーホストからすべての変更をニアシンクで複製し、ゲストの中には何もインストールしません。ネイティブの複製は最短でも1分、既定では15分待ちます。KVMDRは数秒間隔で復旧ポイントを保持するため、失うのはスケジュール1回分の作業ではなく、数秒分だけです。

**RTOを大幅に短縮：復旧はプロジェクトではなくワンクリック。** バックアップからのリストアも、手作業でのイメージ昇格も、深夜3時のスクリプトも不要です。整合性グループが関連するVMを起動順序どおりにまとめて戻し、Re-IPも自動で行い、フェイルオーバーはワンクリックです。

**DRのすべての工程を標準搭載：**

- **複製**：ニアシンクで複製し、復旧ポイントはVMの外に保持するため、ゲスト内のランサムウェアは保護を止めることも復旧ポイントを削除することもできません。
- **計画**：整合性グループ、起動順序、DRサイト用のRe-IP。
- **テスト**：保護を続けたまま、本番から分離したシミュレーションVMでいつでも実行。
- **フェイルオーバー**：アプリケーション全体をワンクリックで。
- **フェイルバック**：元のサイトの準備ができたら段階的にソースへ戻し、ネイティブツールで必要な手作業の後始末や全量再同期は不要。
- **ランサムウェアからの復旧**：前夜のバックアップではなく攻撃直前の時点へロールバックし、AIによる検知が不審な動きを早期に知らせます。
- **履歴の保持**：コンプライアンスと長期のロールバックのための長期アーカイブ。
- **ハイパーバイザーをまたぐ**：Proxmox VEとoVirtまたはOLVMの間で、どちらの方向にも複製。

DRサイトでは、既存のストレージに書き込みます。Proxmox VEではLVM、ZFS、Ceph、ディレクトリストレージです。コンテナもProxmox VEサイト間でVMと同じように保護されます。

Proxmoxは優れた部品を提供しています。ローカルストレージの冗長化、高速なマイグレーション、堅実なバックアップです。しかし機械の速度で進む攻撃に必要なのは完成された運用です。数秒のRPO、ワンクリックの復旧、そして誰にも気づかれずに今日実行できるDRテストです。

---

[7日間の無料トライアル](https://kvmdr.ai/ja/free-trial/)で自分のラボで試すか、[KVMDRコミュニティページ](https://kvmdr.ai/ja/community.html)でハウツー動画を見るか、[KVMDR DRアカデミー](https://academy.kvmdr.ai/?lang=ja)でこのすべての土台となるDRの基礎を学んでください。
