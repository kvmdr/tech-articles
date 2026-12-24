---
title: VMwareからProxmoxへ：移行の前にまずディスカバリー
tags:
  - proxmox
  - vmware
  - 移行
  - KVM
  - インフラ
private: false
updated_at: '2026-12-24T10:46:13+09:00'
id: 6d2b314f3227dec3a4e9
organization_url_name: null
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---
![](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-first-migration-cover-ja.png)

VMwareから離れるチームの多くは、新しいProxmoxクラスタが立ち上がるとすぐにVMの移行を始めたくなります。最初の数台は問題なく移ります。ところが、1台は起動せず、別の1台はドライバが必要で、3台目には誰も知らなかったスナップショットチェーンがあり、週末の切り替えが1週間に延びてしまいます。

それを防ぐのがディスカバリーです。移行を1件もスケジュールする前に、vCenterのすべてのVMを確認し、どれがすんなり移り、どれに停止時間が必要で、どれを先に直す必要があるかを把握します。数分で済み、週末を守れます。

## ディスカバリーをしないと何が起きるか

* **すべてのVMを同じように扱ってしまう。** 短い切り替えだけで済むウォーム移行ができるVMもあれば、電源を切ってから移すコールド移行が必要なVMもあります。すべて同じ方法で計画すると、停止時間をむだにするか、注意が必要だったVMを壊してしまいます。
* **当日の夜に障害が見つかる。** 未対応のディスク形式、足りないドライバ、古いスナップショットチェーン、パススルーデバイス。こうしたものが移行の途中で止まり、直す時間が一番ないときに表面化します。
* **作業の順番がない。** 簡単なものと難しいものの一覧がなければ、筋の通った順番もありません。すぐ終わるはずのVMが、問題のあるVMの後ろで待たされます。
* **経営層に説明できない。** 準備状況のレポートがなければ、何台が移行可能で、どれだけ時間がかかり、何が必要なのか、誰も答えられません。

## よい移行ディスカバリーとは

* **読み取り専用。** vCenterを読み取るだけで、何も変更しません。だから本番環境でも気軽に実行でき、承認も簡単です。
* **VMごとの判定。** すべてのVMに、ウォーム移行、コールド移行、変更が必要のいずれかという明確な判定と、その理由がつきます。
* **計画で終わる。** そのまま移行のウェーブとスケジュールに落とし込める準備状況レポートです。

## KVMDR Discover for Migrator

[KVMDR Discover for Migrator](https://kvmdr.ai/community)（ベータ版）は、お使いのProxmox VE上で小さな読み取り専用コンテナとして動き、ネットワーク経由でvCenterを読み取ります。すべてのVMについて、次のことを示します。

* Proxmoxへウォーム移行できるか
* コールド移行が必要か
* 先に変更が必要か、必要ならどんな変更か

![KVMDR Discover for Migratorのしくみ](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-first-migration-flow-ja.png)

PDFの準備状況レポートがあれば、当日の夜に問題を見つけるのではなく、自信を持ってスケジュールできる移行計画が手に入ります。vCenterには何も変更を加えず、ライセンスも不要で無料です。

## 移行ディスカバリーのチェックリスト

最初の移行をスケジュールする前に、次のすべてに答えられるか確認しましょう。

- [ ] vCenterのすべてのVMと、その担当者、重要度
- [ ] ウォーム移行できるVM、コールド移行が必要なVM、先に変更が必要なVM
- [ ] 移行前に削除または統合すべきスナップショット
- [ ] ディスク形式、パススルーデバイスなど、Proxmoxで扱いが異なるもの
- [ ] 移行前にVirtIOドライバを入れる必要があるWindows VM
- [ ] 各VMが許容できる停止時間と、その時間帯
- [ ] 各ウェーブに向けたProxmox側のストレージとネットワークの準備
- [ ] ウェーブの順番：ウォーム移行を先に、問題のあるVMは最後に
- [ ] 移行後の各VMのテスト方法と、切り戻しの計画
- [ ] Proxmoxに移したVMをどう保護するか

## ディスカバリー、計画、そして移行

![移行のウェーブ](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/discover-first-migration-waves-ja.png)

* **ディスカバリー：** [KVMDR Discover for Migrator](https://kvmdr.ai/community) で、vCenterで動いているものを把握します。
* **計画：** レポートからウェーブを組みます。ウォーム移行を先に、次にコールド移行、最後に変更が必要なVMです。
* **保護：** VMとコンテナをProxmox VEに移したら、[KVMDR](https://kvmdr.ai/ja/free-trial/) で復旧できる状態を保ち、DR側のサイジングにはKVMDR Discover for Proxmoxを使います。

ディスカバリーから始めた移行は、予定どおりに終わります。

**無料ツールはこちら：** [kvmdr.ai/community](https://kvmdr.ai/community)
