# ARC-AGI-3 をブラウザで手動プレイする

`play_browser.py` は、ダウンロード済みの `environment_files/` を **オフラインで**
ローカル配信し、ブラウザ上でキーボード・マウス操作で遊べるようにするランチャーです。
API キーや `three.arcprize.org` への通信は不要です。

## 仕組み

`arc_agi` パッケージには Flask 製の API サーバ（`/api/games`, `/api/cmd/ACTION1..7`
など）が入っていますが、フロントエンド HTML は付属していません。
`play_browser.py` は Arcade を `OperationMode.OFFLINE` で起動し、
`extra_api_routes` で自作の 1 枚 HTML（盤面を Canvas 描画するプレイ画面）を
同じポートに追加して配信します。

## 必要環境（重要）

- **Python 3.12 が必要です。** `arc-agi` は `requires-python >=3.12`。
  現在の `.venv` は 3.11 なので、そのままでは入りません。
- 同梱の `arc_agi_3_wheels/` は **Linux / cp312 向け**（Kaggle 実行用）です。
  Windows でローカルに動かす場合は PyPI から入れてください。

### セットアップ（Windows / uv）

```powershell
# 3.12 の仮想環境を作る
uv venv --python 3.12 .venv312
.venv312\Scripts\activate

# 依存をインストール（PyPI から Windows 用ホイールを取得）
pip install arc-agi arcengine flask numpy pydantic
```

## 実行

```powershell
python play_browser.py
```

- サーバが `http://127.0.0.1:8001/` で起動し、ブラウザが自動で開きます。
- 読み込まれたゲーム一覧がヘッダーのプルダウンに出ます。

オプション:

```powershell
python play_browser.py --environments-dir "arc-prize-2026-arc-agi-3\environment_files"
python play_browser.py --port 8080 --no-browser
```

## 操作

| 入力 | 送信されるアクション |
|------|----------------------|
| ↑ / W | ACTION1 |
| ↓ / S | ACTION2 |
| ← / A | ACTION3 |
| → / D | ACTION4 |
| Space | ACTION5 |
| 7 | ACTION7 |
| 盤面クリック | ACTION6（クリックしたセルの `x,y`(0-63) を送信）|
| R | RESET |

- ゲームごとに有効なアクションだけボタンが押せます（`available_actions` に基づく）。
- アクションの意味（移動・選択など）はゲームによって異なるので、
  まずは色々押して挙動を観察するのが基本です。

## 色について

フレームの値 0–15 は ARC 公式の 16 色パレットで描画します
（`arc_agi.rendering.COLOR_MAP` と同じ）。

## エージェントで自動プレイしたい場合

手動ではなくエージェントで回す場合は同梱の
`ARC-AGI-3-Agents/`（`uv run main.py --agent=random --game=ls20`）を使います。
`play_browser.py` はあくまで「人間が挙動を観察する」ための最小 UI です。

## エージェント観戦ビューア

| スクリプト | 方策 | 実装方式 |
|-----------|------|---------|
| `agent_play_browser.py` | ProbingAgent | 方策を JS に移植（ブラウザ側で判断） |
| `agent_v3_browser.py` | **AgentA v3**（予算メーター + 最短再走） | **本物の Python 方策をサーバ側で実行** |

`agent_v3_browser.py` は提出ビルドと完全に同じ判断（`agent_a/meta.py` の
`AgentAPolicyV3`）を観察できます。表示: 盤面と手ごとの理由、モード
（explore / replay / fallback / exploit）、公式予算バー（レベル内消費 / 5×人間基準）、
エージェント自身の予算推定、レベル解の圧縮率（生系列→BFS最短）。
WIN 後は再走プレイ（プレイ2）への移行もそのまま観察できます。

```powershell
.venv312\Scripts\activate
pip install arcengine flask numpy pydantic   # 済みなら不要（arc-agi は不要）
python agent_v3_browser.py                   # http://127.0.0.1:8002/ が開く
python agent_v3_browser.py --game ls20 --no-browser
```

操作: 「▶ 観戦」= 自動プレイ、「⏩ 100手」= 高速早送り、「⟲ 最初から」= やり直し。
速度スライダー最速(10)はまとめて5手ずつ送ります。
