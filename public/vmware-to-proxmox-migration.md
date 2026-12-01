---
title: VMware から Proxmox VE へ移行する：インポートウィザードの手順とチェックリスト
tags:
  - proxmox
  - vmware
  - KVM
  - 仮想化
  - 移行
private: false
updated_at: '2026-12-02T08:30:58+09:00'
id: 36a015f1cea69508743a
organization_url_name: null
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---
![](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/vmware-to-proxmox-cover-ja.png)

Broadcom による買収以降、VMware から少しずつ離れる企業が増えています。CloudBolt が 2026 年 1 月に北米の大企業の IT 責任者 302 人に行った調査では、**86% が VMware の利用を積極的に減らしている**と回答しました。

オンプレミスに残すワークロードの移行先として、Proxmox VE を選ぶケースは多いです。KVM と QEMU をベースに、クラスタ、ライブマイグレーション、Web 管理画面を備え、Proxmox VE 8.2 からは ESXi から VM を直接取り込める**インポートウィザード**が標準で入っています。

この記事では、公式 Wiki の手順をもとに、実際の移行で押さえるべきポイントをチェックリスト形式でまとめます。

## 1. まず計画を立てる

* **棚卸し**：すべての VM について OS、CPU、メモリ、ディスク、データストア、ネットワークを一覧にする。スナップショット、暗号化ディスク、vSAN、仮想 TPM を使っている VM には印をつける（追加作業が必要）
* **ウェーブ分け**：アプリケーションと依存関係でグループ化し、リスクの低いものから移す
* **停止時間**：整合性のあるコピーのため VM を一度停止するので、担当者と短い停止枠を決めておく
* **切り戻し計画**：移行後の VM が承認されるまで、元の VMware 側 VM は削除せず停止状態で残す
* **テスト移行**：まず影響の小さい VM 1 台で、ストレージ、ネットワーク、ドライバを通しで確認する

> **大原則：同じ VM を VMware と Proxmox VE で同時に起動しないこと。** ディスク破損の原因になります。

## 2. VMware 側で各 VM を準備する

* ネットワーク設定（IP、ゲートウェイ、DNS）を記録する。移行後はアダプタ名が変わる
* **VMware Tools は VMware 上にあるうちに削除**する。移行後の削除はかなり面倒
* Windows：VirtIO ドライバを入れておく。固定 IP は外しておく（新しいアダプタで重複警告が出るため）
* Linux：VirtIO ドライバが initramfs に含まれていることを確認する（起動失敗を防ぐ）
* スナップショットを削除する（あるとインポートがかなり遅くなる）
* ストレージポリシーによるディスク暗号化を解除する（暗号化ディスクはインポートできない）
* vSAN 上のディスクは別のデータストアへ移す（vSAN 上はインポートに失敗する）
* `+` などの特殊文字を含むデータストア名は変更しておく
* 仮想 TPM（BitLocker など）を使っている場合は回復キーを手元に用意する。vTPM の状態は移行できない

## 3. インポートウィザードで取り込む

1. **データセンター → ストレージ → 追加 → ESXi** で、管理者アカウントを使って ESXi を登録する。vCenter 経由はかなり遅いので、**各 ESXi ホストに直接接続**するのがおすすめ
2. 自己署名証明書の場合は、CA を信頼ストアに入れるか「Skip Certificate Verification」を有効にする
3. 登録した ESXi ストレージを選び、VM を選んで **Import**
4. 移行先ストレージとネットワークブリッジを指定し、**Advanced** タブと **Resulting Config** タブを確認する
5. 元の VM を停止してからインポートを開始し、完了後に Proxmox VE 側で起動する

**ライブインポート**を使うと、データのコピー中に VM を起動できるので停止時間を短くできます。ただしインポートが失敗すると、開始以降に書き込まれたデータは失われます。まず影響の小さい VM で試してください。

台数が多い場合は、**同時に取り込むディスクは 4 本程度まで**に抑えます。ESXi の接続数制限（503 エラー）やホストのメモリ不足を避けるためです。

## 4. 移行後の推奨設定

| 項目 | 推奨 |
|---|---|
| CPU タイプ | 全ノードが同じ CPU なら `host`、そうでなければ `x86-64-v2` / `v3` |
| ディスク | VirtIO SCSI single の SCSI、Discard と IO thread を有効 |
| ネットワーク | VirtIO（古い OS のみ E1000） |
| メモリ | Ballooning デバイスを有効 |
| ゲストエージェント | QEMU guest agent を導入 |
| ファームウェア | BIOS 系は SeaBIOS、UEFI 系は OVMF と EFI ディスク |
| Windows | VirtIO ドライバ読み込み後に起動ディスクを VirtIO SCSI へ切り替え |

最後に、記録しておいたネットワーク設定を戻し、DHCP 予約を使っている場合は MAC アドレスを更新します。

## 5. 確認と切り替え

* VM が正常に起動し、サービスが立ち上がること
* アプリケーション担当者の動作確認と承認
* DNS、ファイアウォール、監視、ライセンスの更新
* 新しい環境でのバックアップ取得と、リストアテスト
* 承認後、決めておいた保持期間を過ぎてから VMware 側の VM を削除する

## まとめ

* Proxmox VE 8.2 以降なら、ESXi からの移行は標準のインポートウィザードで十分こなせる
* 成否を分けるのは事前準備：VMware Tools の削除、VirtIO ドライバ、スナップショットと暗号化の解除
* 同じ VM を両側で同時に動かさない。切り戻し用に元の VM は承認まで残す

参考：[Proxmox VE Wiki: Migrate to Proxmox VE](https://pve.proxmox.com/wiki/Migrate_to_Proxmox_VE)、[CloudBolt 調査（2026 年 2 月）](https://www.cloudbolt.io/company/news/new-cloudbolt-research-86-of-companies-actively-reducing-their-vmware-footprint/)
