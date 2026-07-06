# E0: VLMゴール仮説のオフライン品質評価 — 実行手順

目的: エージェント統合前に「ローカルVLMはARC-AGI-3のゴールを当てられるか」だけを測る（実装計画書_案E.md §6）。

## 前提

- `arc-prize-2026-arc-agi-3/environment_files/` がプロジェクト直下にあること（ハーネスと同じ）
- Python 依存: `pip install pillow`（arcengine, numpy は既存 .venv に導入済み）
- VLM サーバ: **vLLM は Linux 専用のため、3090 では WSL2 上で起動する**

## 手順（すべて Windows / プロジェクト直下で実行）

### 1. 素材収集（GPU不要・1回だけ）

```
python vlm_e/collect.py --games all
```

- `data_e0/<game>/` に節目フレーム（初期・探索後・クリア前後・最終）の PNG（素/注釈付き）、
  オブジェクト表、行動効果統計が保存される
- 事前検証: `python vlm_e/collect.py --demo` は環境ファイル不要（合成迷路）

### 2. VLMサーバ起動（WSL2側、3090）

```
pip install "vllm>=0.11"
vllm serve Qwen/Qwen3-VL-8B-Instruct --max-model-len 16384 --dtype bfloat16
```

- 24GB に収まらない場合: `--max-model-len 8192` や `--gpu-memory-utilization 0.92` を調整
- 代替（vLLMを使わない場合）: LM Studio 等の OpenAI 互換サーバでも可（`--base-url` を合わせる）

### 3. 仮説生成（条件マトリクス）

```
python vlm_e/run_vlm.py --condition image_annot --model Qwen/Qwen3-VL-8B-Instruct
python vlm_e/run_vlm.py --condition image_plain --model Qwen/Qwen3-VL-8B-Instruct
python vlm_e/run_vlm.py --condition text_only  --model Qwen/Qwen3-VL-8B-Instruct
```

- 比較したいモデルがあれば `--model` を替えて再実行（例: Qwen3-VL-4B, 32B-AWQ）
- 応答がJSONで返らないモデルは `--json-mode` を試す
- 疎通なしのパイプライン確認: `--mock`

### 4. 人手評定

```
python vlm_e/make_sheet.py
```

`e0_review.html` をブラウザで開き、各仮説を評定（correct / partial / wrong / na）
→「評定をエクスポート」で `e0_ratings.json` を保存（`reports/` 推奨）。

評定基準の目安:
- **correct**: 手動プレイで判明している勝利条件と本質的に一致（表現の違いは許容）
- **partial**: 方向は合っている（例: 対象オブジェクトは正しいが操作の解釈が誤り）
- **wrong**: 誤り・幻覚

### 5. 集計と判定

```
python vlm_e/make_sheet.py --tally reports/e0_ratings.json
```

判定基準（計画書 §6 改訂版）:
- **GO**: いずれかの条件で correct+partial が過半
- **改良イテレーション**: correct+partial が 1/4〜半分 → プロンプト・注釈・スナップショット選択を1周改良して再評定
- **凍結検討**: 1/4未満かつ定性的にも見込みなし

## 出力ファイル

```
data_e0/<game>/          meta.json, grids.npz, <tag>_{plain,annot}.png
hypotheses_e0/<game>/    <condition>__<model>.json（raw応答と解析済みJSON）
e0_review.html           評定シート（画像埋め込み・単一ファイル）
```
