# 案B: 実行可能世界モデル合成エージェント（ローカルLLM版）

arXiv:2605.05138 "Executable World Models for ARC-AGI-3 in the Era of Coding Agents"
のローカルLLM再実装。**論文の公式コードは未公開**（リポジトリ
astroseger/arc-3-agents-baseline1 は README と結果表のみ、"released after acceptance"）
のため、論文の記述から以下を再現している:

| 論文の構成要素 | 本実装 |
|---|---|
| スクリプト制御の外部コントローラ (2.2) | `controller.py`（定型プロンプト送出のみ、レベルは解かない） |
| Codex CLI + GPT-5.4 | 自前ツールループ (`agent_loop.py` + `tools.py`) + vLLM 上のローカルLLM |
| server-client 隔離 (3.1) | `server.py`（localhost HTTP。ゲームソースは非公開、観測のみ） |
| 世界モデルテンプレート (2.2) | `workspace_template/world_model_{engine,state_io,main_planner}.py` |
| 世界モデル検証器 (2.3) | `verify_world_model.py`（全記録遷移との照合、mismatch レポート） |
| プランナー検証器 (2.3) | `verify_planner.py`（モデル内でプランがゴール到達するか） |
| プラン実行器 (2.3) | `execute_plan.py`（予測≠観測で即停止・artifact 出力） |
| リファクタリングループ (2.4) | レベルクリア/停滞/GAME_OVER 時の定型リファクタ指示 |

行動カウント・レベル予算（人間中央値×5）は `harness/run_eval.py` と同一仕様。

## 起動手順

### 1. vLLM サーバ（別ターミナル）

**RTX 3090 (24GB) — デフォルトプロファイル `3090`:**

```bash
vllm serve cpatonn/Qwen3-Coder-30B-A3B-Instruct-AWQ \
  --max-model-len 32768 \
  --gpu-memory-utilization 0.92 \
  --enable-auto-tool-choice \
  --tool-call-parser qwen3_coder
```

**RTX 6000 (48GB) — プロファイル `rtx6000`（モデル名を変えるだけ）:**

```bash
vllm serve Qwen/Qwen3-Coder-30B-A3B-Instruct-FP8 \
  --max-model-len 131072 \
  --gpu-memory-utilization 0.92 \
  --enable-auto-tool-choice \
  --tool-call-parser qwen3_coder
```

- 量子化リポジトリ名（AWQ 版）は変わることがあるので HuggingFace で要確認
- 別モデルを試す場合は `--tool-call-parser` をモデルに合わせる
  （Qwen2.5 系は `hermes`）。`config.py` の `PROFILES` に追記すれば恒久化できる

**RTX 3090 (24GB) reasoning 系 — プロファイル `3090-think`（exp_007 の並行テスト）:**

```bash
vllm serve cpatonn/Qwen3-30B-A3B-Thinking-2507-AWQ \
  --max-model-len 32768 \
  --gpu-memory-utilization 0.92 \
  --enable-auto-tool-choice \
  --tool-call-parser hermes \
  --reasoning-parser qwen3
```

実行は `--profile 3090-think --temperature 0.6`。
（AWQ リポジトリ名は HuggingFace で要確認。thinking 系は tool-call-parser が
`hermes`、reasoning-parser 指定が必要な点が coder と異なる）

### 2. エージェント実行（プロジェクトルートで）

```bash
# LLM なしの疎通確認（サーバ・ツール・検証器の配線テスト）
python3 -m agent_b.run_b --game ls20 --mock

# 3090 で 1 ゲーム
python3 -m agent_b.run_b --game ls20

# 48GB へ切替
python3 -m agent_b.run_b --game ls20 --profile rtx6000

# 任意モデル上書き
python3 -m agent_b.run_b --game ls20 --model Qwen/Qwen2.5-Coder-32B-Instruct-AWQ
```

出力: `runs_b/<game>_<日時>/`
- `controller.log` … コントローラとエージェントの全ログ
- `observations/transitions.jsonl` … 全実遷移（検証器の材料）
- `world_model_*.py` … LLM が育てた世界モデル（ラン後に人間がレビュー可能）
- `run_report.json` … 手数・レベル・トークン使用量

## 設計メモ

- **モデル切替**: LLM 接続は OpenAI 互換 API のみに依存。GPU 変更＝vLLM の起動
  モデル変更＋`--profile`（または `--model`）変更のみで、コードは不変。
- **保護ファイル**: 検証器・実行器・クライアント（`workspace.PROTECTED`）は LLM
  から編集不可。世界モデル3ファイル＋NOTES.md＋自作スクリプトのみ編集できる。
- **文脈管理**: 会話が予算超過すると古いブロックから間引く。永続記憶は NOTES.md
  に書く規律をシステムプロンプトで課している（論文にない拡張だがローカルの短い
  文脈長では必須）。
- **案Aとの関係**: `helpers.py`（連結成分抽出・フレーム差分）は案Aの知覚を純Python
  化して workspace に同梱。LLM は生ピクセルでなくオブジェクト表現から状態を作れる。
- **論文との既知の差分**: ①コーディングエージェントが Codex CLI でなく自前ループ
  （Kaggle ネット遮断対応のため意図的）②リファクタ頻度は停滞3ラウンド毎（論文は
  毎継続時）③ RHAE 集計はハーネス側 `harness/scoring.py` を別途通すこと。

## 実行効率の注意

- ラン1回で数百回のLLM呼び出しが走り、履歴を毎回再送するためプリフィルが支配的
  （exp_006: 489呼び出し・980万プロンプトトークン/61分）。vLLM の **prefix caching が
  有効なこと**を必ず確認する（近年のvLLMは既定ON。`--no-enable-prefix-caching` に
  なっていないこと、起動ログに `Prefix caching is enabled` が出ることを確認）。
- 遷移分析は `analyze_transitions.py`（固定ヘルパー）が肩代わりする。LLMに生ピクセル
  差分から規則帰納をさせない。

## 次のステップ（動いてから）

1. `--mock` で疎通 → 3090 実機で ls20 1 ゲーム完走
2. プロンプト調整（ローカルモデルは GPT-5.4 より弱いので指示を細かく）
3. 全ゲームランナー（run_eval.py 相当の一括実行＋RHAE 集計）
4. 時間予算管理（本番 9-12h / 約55ゲーム → 1ゲームあたり上限を動的配分）
5. Kaggle 提出系: vLLM をノートブック内起動、モデル重みを Dataset 同梱
