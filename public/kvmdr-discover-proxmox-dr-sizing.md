---
title: Proxmox VEのDRを自分の環境のデータでサイジングする：読み取り専用コンテナ KVMDR Discover
tags:
  - proxmox
  - DR
  - KVM
  - インフラ
  - OSS
private: false
updated_at: ''
id: f968286ec271dabb6854
organization_url_name: null
slide: false
ignorePublish: false
---
![](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/kvmdr-discover-cover-ja.png)

ProxmoxクラスタのDRサイジングは、たいていスプレッドシートといくつかの推測から始まります。DRサイトにストレージはどれだけ必要か。忙しい日にレプリケーションはどれだけ帯域を使うか。そもそもDRサイトで、保護したいゲストをすべて動かせるのか。

答えは、すでにクラスタの中にあります。ゲスト、実際のディスク使用量、1日にどれだけ書き込むか、DRサイトにどれだけ余裕があるか。そこで、それを読み取る小さなツールを作りました。**KVMDR Discover** は、Proxmox VE向けの読み取り専用コンテナです。読み取り専用のAPIトークンでクラスタを読み取り、お客様にしか答えられないいくつかの質問とあわせて、PDFレポートを作成します。Apache License 2.0のオープンソースです。

## 読み取るもの

* **ノード：** CPU、スレッド数、メモリ、ブリッジ
* **ストレージ：** 種類、共有かどうか、容量と使用量。Ceph、バックアップジョブ、レプリケーションジョブ、HAも
* **すべてのゲスト：** vCPU、メモリ、ディスク容量、実際の使用量、そして **30日分の書き込み履歴**（ここから1日の変更量がわかります）
* **VMの中：** ゲストエージェントが動いているか、WindowsのVMのVirtIOドライバ

送るのはGETリクエストだけで、トークンのロールはPVEAuditorです。クラスタ内のものは何も変更しません。

## レポートでわかること

* **DRストレージ、リポジトリ、ストレージ合計**（使用中のデータ、またはディスクの全容量を基準に）
* 変更に追いつくための **平均帯域幅とピーク帯域幅**
* **DRサイトで保護するゲストを動かせるか：** メモリ、ノードへの配置、CPUスレッドあたりのvCPU、ストレージ、ネットワーク
* サイト間の接続を示す **構成図**。DRサイトのゲストも保護する場合は双方向で

元データはPDFの中に `discover-data.json` と `discover-guests.csv` として添付されるので、数字の根拠をそのまま確認できます。レポートは日本語、英語、韓国語で作成できます。

私たちのラボでは、使用中171 GBのゲスト13台で、1日の変更量99 GB、平均9.2 Mbps、最も負荷の高い30分で544 Mbps、DRストレージ2.0 TB、リポジトリ8.5 TBという結果でした。DRホストのメモリがすべてのゲストには足りないことも指摘されました。障害の日の前に知っておきたいのは、まさにこういうことです。ラボで作成した[サンプルレポート](https://kvmdr.ai/docs/KVMDR-Discover-sample-report-ja.pdf)（名前は伏せています）もご覧ください。[英語版](https://kvmdr.ai/docs/KVMDR-Discover-sample-report-en.pdf)もあります。

![レポートのサマリー](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-report-ja.jpg)

## インストール

**Proxmox VE 9.1以降：** CTテンプレートを置けるストレージを選び、「CT Templates」を開いて「Pull from OCI Registry」で次を指定します。

```
ghcr.io/ravi-gitprime/kvmdr-discover:latest
```

**どのバージョンでも：** [リリースページ](https://github.com/ravi-gitprime/kvmdr-discover/releases/latest) から `kvmdr-discover-2.0.0_amd64.tar.xz` をダウンロードし、「CT Templates」にアップロードします。

そのテンプレートからコンテナを作成します。

* 非特権コンテナ
* 1コア、メモリ512 MiB、ディスク1 GiB
* Proxmoxのノードに届くブリッジにネットワークインターフェースを1つ（固定IPが簡単ですが、DHCPでも動きます）

設定するパスワードは使われません。ログインはありません。コンテナを起動してコンソールを開くと、開くアドレス、ファイアウォールのルール、アクセスコード、証明書のフィンガープリントが表示されます。Enterを押すと、もう一度表示されます。

![Proxmoxのコンソールに表示されるDiscover](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-console.jpg)

## 開けるポートは1つ

DiscoverはHTTPSで1つのポートだけを使います。セキュリティチームに依頼する内容は、コンソールにそのまま表示されます。

* ブラウザからコンテナへ： **TCP 8442**
* コンテナから各Proxmoxノードへ： **TCP 8006**

8442は、443や8443と取り違えられないように選んだ番号です。

## サイトごとに読み取り専用トークンを1つ

トークン名はサイトごとに分けます。最初のコマンドは、以前の実行で残ったトークンがあれば削除するので、トークンとシークレットは常に新しくなります。本番クラスタのいずれかのノードで：

```sh
pveum user token remove root@pam discoverprod 2>/dev/null
pveum user token add root@pam discoverprod --privsep 1
pveum acl modify / --tokens 'root@pam!discoverprod' --roles PVEAuditor
```

DRサイトでは `discoverdr` で同じことをします。Discoverは読み取りの前に、トークンが `/` にPVEAuditorの権限を持っているかを確認し、必要以上の権限があれば警告します。

![クラスタの追加画面。実行するコマンドも表示されます](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-add-ja.jpg)

## 最初の読み取りの前に証明書を確認する

Discoverが初めて接続するノードでは、ノードの証明書のSHA-256フィンガープリントを表示して待ちます。Proxmoxでノードを選び、「System」の「Certificates」を開いて `pve-ssl.pem`（独自の証明書を入れている場合はそれ）を選び、「View Certificate」をクリックします。ノードで `pvenode cert info` を実行しても確認できます。

![Proxmoxに表示されるフィンガープリント](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-proxmox-cert.jpg)

2つのフィンガープリントが一致したら、チェックを入れて「信頼して読み取る」をクリックします。以降、そのフィンガープリントが固定されます。

![Discoverに表示される同じフィンガープリント](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-trust-ja.jpg)

## ゲストを選び、いくつかの質問に答える

DRサイトのゲストとDiscover自身は、最初からチェックが外れています。テンプレートは対象外です。DRサイトのゲストにチェックを入れると、逆方向にも保護します。

質問は、お客様にしか答えられないものだけです。サイト間の回線、復旧時間の目標、月次と年次のポイントをいくつ保持するか、準拠するルール、現在何でゲストを保護しているか、そしてリポジトリの置き場所。リポジトリは「既に存在する」を選ぶと、Discoverが見つけた共有ストレージ（NFS、iSCSI、ZFS over iSCSI、共有LVM、共有ディレクトリ）から選べて、実際の空き容量が使われます。「計画中」なら手入力です。

## 信頼できる設計

クラスタを読み取るツールには、それにふさわしい信頼が必要です。DiscoverはGETリクエストだけを送り、トークンのロールはPVEAuditorです。読み取りに必要な以上の権限があれば警告します。トークンはサイトごとに分け、セットアップのコマンドは以前の実行で残ったトークンを削除します。ノードの証明書は、Proxmoxのフィンガープリントと比べてから固定します。開くポートはTCP 8442の1つだけで、必要なファイアウォールのルールもそのまま表示します。OCIイメージにはシェルもログインもパッケージマネージャーもありません。読み取った内容はメモリの中だけにあり、外に出るのはダウンロードしたPDFだけです。そして、すべてオープンソースです。

## データは手元に残る

Discoverが読み取った内容は、消去するかコンテナを停止するまで、コンテナのメモリの中だけにあります。外に出るのは、ダウンロードしたPDFだけです。終わったら「消去」を押し、コンテナを削除して、トークンも削除します。

```sh
pveum user token remove root@pam discoverprod
pveum user token remove root@pam discoverdr
```

## 入手先

* ソース： [github.com/ravi-gitprime/kvmdr-discover](https://github.com/ravi-gitprime/kvmdr-discover)
* リリース2.0.0： [クラシックテンプレートとOCIイメージ](https://github.com/ravi-gitprime/kvmdr-discover/releases/latest)
* イメージ： `ghcr.io/ravi-gitprime/kvmdr-discover:latest`

レポートの中身は、どんなDR計画にも使えます。IssueやPull Requestも歓迎します。
