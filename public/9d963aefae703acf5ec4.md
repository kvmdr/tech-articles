---
title: Proxmox VE と oVirt：同じ KVM でも DR 設計がまったく違う理由
tags:
  - proxmox
  - oVirt
  - KVM
  - Olvm
  - 仮想化
private: false
updated_at: '2026-11-20T07:51:09+09:00'
id: 9d963aefae703acf5ec4
organization_url_name: null
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---
## はじめに
oVirt や RHV から Proxmox VE への移行、あるいは本番は oVirt/OLVM、DR サイトは Proxmox VE という構成が増えています。どちらも KVM/QEMU の仮想マシンを動かすため、VM そのものはデータを保ったまま行き来できます。

しかし管理の仕組みがまったく違うため、DR で「できること」と「事前に計画すべきこと」が変わります。本記事では、私たちが公開したホワイトペーパー「Cross Hypervisor DR, Part 1」の要点を日本語で紹介します。

## 1. 最大の違い：誰が VM を起動するのか
* **Proxmox VE**：各ノードが自身の API と UI を持ち、中央管理サーバはありません。どのノードも単独で VM を作成・起動できます。
* **oVirt / OLVM / RHV**：中央の engine が全 VM、ディスク、ネットワークをデータベースで管理します。ホストの vdsm は engine の指示がなければ VM を起動しません。

つまり **Proxmox の復旧は DR ホストだけに依存しますが、oVirt の復旧は engine の稼働にも依存します。**

## 2. ソフトウェアスタックの比較
| 項目 | Proxmox VE | oVirt / OLVM / RHV |
|---|---|---|
| 管理 | ノードごとの API と UI | 中央の engine |
| VM 定義 | /etc/pve/qemu-server の設定ファイル | engine の PostgreSQL |
| QEMU 制御 | QMP ソケットを直接利用（libvirt 不使用） | vdsm が libvirt 経由で制御 |
| ロック | pmxcfs のクラスタロック | 共有ストレージ上の sanlock |
| コンテナ | LXC 対応 | 非対応 |
| VM 名 | ホスト名として有効な文字のみ（アンダースコア不可） | アンダースコア可 |

## 3. スナップショットの扱いが DR に効く
Proxmox の LVM thin や ZFS のスナップショットはストレージ層でほぼ瞬時に作られ、独立したブロックデバイスとして扱えます。元のディスクに触れずに開いて起動し、そのまま破棄できます。

一方 oVirt のスナップショットは既存ボリュームの上に qcow2 を重ねるチェーン構造で、VM の書き込み先そのものが変わります。チェーンは engine のデータベース上で1つの VM に属し、作成は SPM ホストが担います。

## 4. oVirt を DR 先にするときの注意点
* **engine が止まっていると復旧できない**：hosted engine が停止、または ovirt-ha-broker が動かない状態では、復旧した VM を起動できません。
* **ディスクはストレージドメイン内に置く必要がある**：DR 先のドメインを事前に決め、保護対象の容量に合わせて用意します。
* **テストには追加容量が必要**：本番を止めない DR テスト（シミュレーション）では、oVirt 側にテスト用ベースラインが必要です。Proxmox 側はほぼ追加容量なしで実施できます。
* **名前とネットワークの変換**：Proxmox はアンダースコアを使えず、vmbr0 などの Linux ブリッジを使います。oVirt の論理ネットワークや vNIC プロファイルとの対応を決めておく必要があります。

## 5. 方向別にできること（抜粋）
* VM のレプリケーション、Re-IP、本番を止めない DR テストは双方向で可能
* LXC コンテナは oVirt に移せないため、Proxmox 同士でのみ保護
* oVirt への切り替えは engine の稼働が前提、Proxmox への切り替えは DR ホストのみで可能

## ホワイトペーパー全文（無料・登録不要）
本記事は一部の抜粋です。全文では、構成図付きのアーキテクチャ比較、現時点の制約、そして「保護前」「ネットワーク」「テスト」「切り替えと切り戻し」に分けたベストプラクティスのチェックリストを掲載しています（英語、7ページ）。

https://kvmdr.ai/docs/KVMDR_Cross_Hypervisor_DR_Part1.pdf

続編の Part 2 では、QEMU 層での変更キャプチャと、両プラットフォームで同じ操作感の復旧を実現する方法を解説しています。
https://kvmdr.ai/resources
