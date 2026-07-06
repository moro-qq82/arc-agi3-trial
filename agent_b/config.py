# -*- coding: utf-8 -*-
"""案B 設定。GPUプロファイル（3090 / rtx6000）はモデル名と文脈長だけの差にし、
--profile / --model / --base-url で上書きできるようにする。"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Profile:
    """サービング側（vLLM）のプロファイル。切替はモデル名変更のみで済む設計。"""
    model: str
    max_model_len: int          # vLLM 起動時と一致させる（文脈管理の予算に使う）
    max_tokens: int = 4096      # 1応答の生成上限。thinking系は<think>で大半を使う
                                # ため大きく取らないと空応答になる（exp_008）
    note: str = ""


# vLLM は OpenAI 互換 API なので、ここのモデル名を変えるだけで切替できる。
# 量子化リポジトリ名は変わり得るので README_B.md の起動コマンドと合わせて更新すること。
PROFILES: dict[str, Profile] = {
    # RTX 3090 (24GB): Qwen3-Coder-30B-A3B の AWQ 4bit（~19GB）+ 32k 文脈
    "3090": Profile(
        model="cpatonn/Qwen3-Coder-30B-A3B-Instruct-AWQ",
        max_model_len=32768,
        note="24GB。AWQ 4bit MoE(active 3B)。KVキャッシュ節約のため32k。",
    ),
    # RTX 3090 (24GB) reasoning 系: coder が越えられなかった抽象化
    # （ピクセル→オブジェクト）を thinking が越えられるかの検証用
    "3090-think": Profile(
        model="cpatonn/Qwen3-30B-A3B-Thinking-2507-AWQ",
        max_model_len=32768,
        max_tokens=16384,
        note="24GB。thinking系。temperature 0.6 推奨。vLLM に --reasoning-parser qwen3、"
             "--tool-call-parser hermes（coder用 qwen3_coder ではない点に注意）。",
    ),
    # RTX 6000 Ada / Blackwell (48GB): 同系 FP8 で文脈を伸ばす（モデル名変更だけ）
    "rtx6000": Profile(
        model="Qwen/Qwen3-Coder-30B-A3B-Instruct-FP8",
        max_model_len=131072,
        note="48GB。FP8で品質向上+131k文脈。より大きな dense 32B 系への差替も可。",
    ),
}


@dataclass
class RunConfig:
    # --- LLM 接続 ---
    profile: str = "3090"
    model: str = ""                       # 空なら PROFILES[profile].model
    base_url: str = "http://localhost:8000/v1"
    api_key: str = "dummy"
    temperature: float = 0.3
    max_tokens: int = 0                   # 0=プロファイルの max_tokens を使う
    request_timeout: float = 600.0

    # --- エージェントループ ---
    max_turns_per_prompt: int = 40        # コントローラ1指示あたりのツール往復上限
    max_controller_rounds: int = 60       # コントローラ指示の総数上限
    tool_output_limit: int = 6000         # ツール結果の文字数上限（切詰め）
    context_char_budget: int = 0          # 0=プロファイルから自動計算（下記メソッド）
    run_timeout_s: float = 120.0          # run_command のタイムアウト

    # --- ゲーム／予算 ---
    game: str = "ls20"
    seed: int = 0
    budget_mult: float = 5.0              # 人間中央値×5（本番仕様）
    max_actions: int = 8000               # 保険の全体上限
    wall_time_limit_s: float = 3600.0     # 1ゲームの実時間上限
    stall_rounds_for_refactor: int = 3    # レベル進行なしがこの回数続いたらリファクタ指示

    # --- サーバ ---
    server_host: str = "127.0.0.1"
    server_port: int = 8765

    # --- その他 ---
    mock: bool = False                    # LLMなしでパイプライン疎通確認
    verbose: bool = True
    workspace_root: str = "runs_b"        # ラン毎の作業ディレクトリ置き場

    def resolved_model(self) -> str:
        return self.model or PROFILES[self.profile].model

    def max_model_len(self) -> int:
        return PROFILES[self.profile].max_model_len

    def resolved_max_tokens(self) -> int:
        return self.max_tokens or PROFILES[self.profile].max_tokens

    def context_budget_chars(self) -> int:
        """会話履歴の文字予算。hexグリッドは約2文字/トークンと悪いので、
        (文脈長 - 生成上限 - 安全マージン) × 2文字 で保守的に見積もる。
        それでも超過した場合は agent_loop が実測で予算を自動縮小する。"""
        if self.context_char_budget:
            return self.context_char_budget
        return max(16000,
                   (self.max_model_len() - self.resolved_max_tokens() - 2048) * 2)
