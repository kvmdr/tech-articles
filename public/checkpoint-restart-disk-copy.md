---
title: 長時間のディスクコピーを中断に強くする：チェックポイント再開の設計と実装
tags:
  - Python
  - バックアップ
  - DR
  - KVM
  - proxmox
private: false
updated_at: '2026-12-02T23:49:45+09:00'
id: ca109c01ac8a6ac5e634
organization_url_name: null
slide: false
ignorePublish: false
posting_campaign_uuid: null
agreed_posting_campaign_term: false
---

![](https://raw.githubusercontent.com/kvmdr/tech-articles/main/images/cdp-checkpoint-restart-cover-ja.png)

継続的データ保護（CDP）やレプリケーションは、運用に入ってしまえば変更を数秒単位で送るだけです。しかしその前に、保護するすべてのディスクで **DR サイトへの初回フル同期** が必要です。フェイルオーバー後のフェイルバックでも、フルコピーが発生することがあります。

この「最初のコピー」は DR の中で一番長いジョブです。数時間から数日かかり、その間に回線は切れ、ホストは再起動し、ストレージは満杯になります。途中から再開できないコピーは、それまでの作業をすべて捨てて最初からやり直しになり、その間ワークロードは保護されません。雑に再開するコピーはもっと危険で、起動はするのに中身が壊れた DR コピーを作ってしまいます。

この記事では、長時間のディスクコピーを中断に強くする **チェックポイント再開** の考え方と、最小限の実装例をまとめます。

## AI 時代に問題が大きくなる理由

学習データ、モデルの重み、特徴量ストア、ベクトル DB などで、1 台の VM のディスクが数 TB になるのは珍しくありません。ディスクが大きくなれば初回同期は長くなり、取り込みや再学習のパイプラインは常に書き込みを続けます。

AI の学習ジョブは、とうの昔にこの問題を解決しています。最後のチェックポイントから再開できない学習は、いつまでも終わりません。データ保護にも同じ考え方が必要です。

## ゼロからやり直すコスト

ディスクを 1 回コピーするのにかかる時間（回線速度いっぱい、プロトコルのオーバーヘッドなし）：

| ディスク容量 | 100 Mbps | 1 Gbps | 10 Gbps |
|---|---|---|---|
| 1 TB | 22 時間 | 2.2 時間 | 13 分 |
| 4 TB | 3.7 日 | 8.9 時間 | 53 分 |
| 10 TB | 9.3 日 | 22 時間 | 2.2 時間 |

100 Mbps で 4 TB のディスクを送り、90% で失敗して最初からやり直すと、3 日以上の作業が無駄になり、さらに 3.7 日間 DR コピーがない状態が続きます。

## チェックポイント再開の 5 つのルール

* **確定してから記録する**：受信側で fsync（またはフラッシュ）が終わってから、そのチャンクを完了として記録する。記録前にクラッシュしても、そのチャンクをやり直すだけで済む
* **何度やっても同じ結果にする**：書き込み先を固定オフセットや一時ファイル名にして、同じ処理を 2 回実行しても結果が変わらないようにする
* **順序どおりに再適用する**：差分は古い順に適用し、新しい書き込みはバックログの後ろに並べる。追い越させない
* **クラッシュ後は検証する**：制御された停止なら進捗マップをそのまま信頼する。異常終了なら、完了済みの部分を検証してから進む
* **進捗を見せる**：長時間ジョブは、今どこまで進んでいるかを常に表示する

## 最小実装：チャンク単位で再開できるコピー

ファイルやブロックデバイスをチャンク単位でコピーし、中断しても続きから再開できる概念実装です。

```python
#!/usr/bin/env python3
"""チェックポイント再開つきチャンクコピー（概念実装）
使い方: python3 resumable_copy.py SRC DST
"""
import hashlib, json, os, sys

CHUNK = 64 * 1024 * 1024
src, dst = sys.argv[1], sys.argv[2]
state_path = dst + ".state.json"

def load_state():
    try:
        with open(state_path) as f:
            return json.load(f)
    except FileNotFoundError:
        return {"done": [], "clean": True}

def save_state(st):
    # 状態ファイルも一時ファイル + fsync + rename で原子的に更新する
    tmp = state_path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, state_path)

def sha(fd, off, n):
    return hashlib.sha256(os.pread(fd, n, off)).hexdigest()

st = load_state()
s = os.open(src, os.O_RDONLY)
d = os.open(dst, os.O_RDWR | os.O_CREAT, 0o600)
size = os.lseek(s, 0, os.SEEK_END)
total = (size + CHUNK - 1) // CHUNK
done = set(st["done"])

# 前回が異常終了なら、完了済みチャンクを両側で検証して、違うものだけやり直す
if not st["clean"]:
    for i in sorted(done):
        n = min(CHUNK, size - i * CHUNK)
        if sha(s, i * CHUNK, n) != sha(d, i * CHUNK, n):
            done.discard(i)

st["clean"] = False            # 実行中は「異常終了扱い」にしておく
st["done"] = sorted(done)
save_state(st)

try:
    for i in range(total):
        if i in done:
            continue
        off = i * CHUNK
        n = min(CHUNK, size - off)
        os.pwrite(d, os.pread(s, n, off), off)   # 固定オフセットに書く
        os.fsync(d)                              # 確定してから
        done.add(i)                              # 完了として記録する
        st["done"] = sorted(done)
        save_state(st)
        print(f"\r{len(done)}/{total} chunks", end="", flush=True)
except KeyboardInterrupt:
    st["clean"] = True         # 制御された停止：次回は検証なしで再開
    save_state(st)
    sys.exit(1)

st["clean"] = True
save_state(st)
print("\ncomplete")
```

ポイントは次のとおりです。

* チャンクは **fsync の後** にだけ完了として記録するので、電源断で途中のチャンクが壊れても、そのチャンクは「未完了」のまま残り、次回やり直される
* 書き込み先は常に同じオフセットなので、同じチャンクを 2 回書いても結果は同じ
* `clean` フラグで「Ctrl+C で止めた」のか「落ちた」のかを区別し、落ちた場合だけ完了済みチャンクをハッシュで検証する

## 稼働中のディスクをコピーする場合

ソースが稼働中の VM ディスクなら、コピー中にも書き込みが入ります。チャンクを先頭から順に読むと、各チャンクは読んだ時点の内容になり、全体としては一貫しません。

これを正しくするには、**コピーを始める前に変更追跡（QEMU の dirty bitmap など）を有効にする** ことが必要です。コピー中にすでに送ったチャンクへ書き込みがあっても、変更追跡がそれを記録しているので、初回同期の後の最初の差分サイクルで送り直せます。変更追跡をコピーの後に有効にすると、その間の書き込みは失われます。

## ファイル単位なら rsync

ファイル単位の転送であれば、rsync にも再開のためのオプションがあります。

* `--partial`：中断した転送の途中ファイルを残し、次回の転送で利用する
* `--append-verify`：既存ファイルの続きから追記し、完了後にファイル全体のチェックサムで検証する

ただし、これらはファイル単位の仕組みです。数 TB のディスクイメージや稼働中のブロックデバイスでは、上のようなチャンク単位の進捗管理と変更追跡を組み合わせる必要があります。

## まとめ

* CDP の定常レプリケーションは数秒単位でも、初回同期とフェイルバックのフルコピーは数日かかることがある
* 長時間ジョブは必ず中断される。問題は、中断したときに何を失うか
* 確定してから記録する、何度やっても同じ結果にする、順序どおりに再適用する、クラッシュ後は検証する、進捗を見せる。この 5 つを守れば、中断で失うのは回線が止まっていた時間だけになる
