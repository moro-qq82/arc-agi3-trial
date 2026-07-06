# -*- coding: utf-8 -*-
"""案B エントリポイント。

使い方（WSL、プロジェクトルートで）:
    # 疎通確認（LLM不要）
    python3 -m agent_b.run_b --game ls20 --mock

    # 3090 プロファイル（vLLM を localhost:8000 で起動しておく。README_B.md 参照）
    python3 -m agent_b.run_b --game ls20

    # 48GB へ切替（vLLM 側のモデルを変えて --profile を変えるだけ）
    python3 -m agent_b.run_b --game ls20 --profile rtx6000

    # 任意モデルで上書き
    python3 -m agent_b.run_b --game ls20 --model Qwen/Qwen2.5-Coder-32B-Instruct-AWQ
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent_b.config import PROFILES, RunConfig  # noqa: E402
from agent_b.controller import run_game_b  # noqa: E402
from harness.env_loader import discover_games  # noqa: E402

DEFAULT_ENV_ROOT = ROOT / "arc-prize-2026-arc-agi-3" / "environment_files"


def main() -> None:
    p = argparse.ArgumentParser(description="案B: 実行可能世界モデル合成エージェント")
    p.add_argument("--game", default="ls20", help="ゲームキー（例 ls20）")
    p.add_argument("--profile", default="3090", choices=list(PROFILES))
    p.add_argument("--model", default="", help="プロファイルのモデル名を上書き")
    p.add_argument("--base-url", default="http://localhost:8000/v1")
    p.add_argument("--env-root", default=str(DEFAULT_ENV_ROOT))
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--budget-mult", type=float, default=5.0)
    p.add_argument("--wall-time", type=float, default=3600.0)
    p.add_argument("--max-rounds", type=int, default=60)
    p.add_argument("--server-port", type=int, default=8765)
    p.add_argument("--temperature", type=float, default=0.3)
    p.add_argument("--max-tokens", type=int, default=0,
                   help="0=プロファイル既定（thinking系は16384）")
    p.add_argument("--mock", action="store_true", help="LLMなしでパイプライン疎通確認")
    p.add_argument("--quiet", action="store_true")
    args = p.parse_args()

    infos = [i for i in discover_games(Path(args.env_root))
             if i.key == args.game or i.game_id == args.game]
    if not infos:
        sys.exit(f"ゲームが見つかりません: {args.game}")

    cfg = RunConfig(
        profile=args.profile, model=args.model, base_url=args.base_url,
        game=args.game, seed=args.seed, budget_mult=args.budget_mult,
        wall_time_limit_s=args.wall_time, max_controller_rounds=args.max_rounds,
        server_port=args.server_port, temperature=args.temperature,
        max_tokens=args.max_tokens,
        mock=args.mock, verbose=not args.quiet,
        workspace_root=str(ROOT / "runs_b"),
    )

    result = run_game_b(cfg, infos[0])
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
