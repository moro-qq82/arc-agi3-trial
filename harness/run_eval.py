# -*- coding: utf-8 -*-
"""ローカル RHAE 評価ハーネス。

公式採点仕様を再現:
- 手数は RESET 含む全アクション（初回 RESET のみ無料）
- レベル毎に人間基準手数の budget-mult 倍（既定5倍）で打ち切り
- スコア計算は harness/scoring.py（公式 scorecard.py の再現）

使い方:
    python3 harness/run_eval.py --agent agent_a
    python3 harness/run_eval.py --agent probing --games ls20,ft09 --max-actions 2000
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from arcengine import ActionInput, GameAction  # noqa: E402

from agent_a.policy import Obs  # noqa: E402
from harness.baselines import make_policy  # noqa: E402
from harness.env_loader import GameInfo, discover_games, load_game  # noqa: E402
from harness.scoring import GameResult, MultiResult  # noqa: E402

DEFAULT_ENV_ROOT = ROOT / "arc-prize-2026-arc-agi-3" / "environment_files"


def make_obs(frame) -> Obs:
    grid = np.asarray(frame.frame[-1]) if frame.frame else np.zeros((64, 64), dtype=int)
    return Obs(
        grid=grid,
        state=frame.state.name if hasattr(frame.state, "name") else str(frame.state),
        levels_completed=frame.levels_completed,
        win_levels=frame.win_levels,
        available_actions=list(frame.available_actions),
    )


def run_game(
    info: GameInfo,
    agent_name: str,
    seed: int = 0,
    max_actions: int = 8000,
    budget_mult: float = 5.0,
    time_limit: float = 180.0,
    verbose: bool = False,
) -> MultiResult:
    game = load_game(info, seed=seed)
    policy = make_policy(agent_name, seed)
    multi = MultiResult(game_id=info.game_id, baseline_actions=info.baseline_actions)
    result = multi.new_play()

    t0 = time.time()
    # 初回 RESET（公式仕様で手数に数えない）
    frame = game.perform_action(ActionInput(id=GameAction.RESET), raw=True)
    prev_levels = 0
    total_all = 0  # 全プレイ合算（グローバル上限用）

    while True:
        obs = make_obs(frame)
        result.final_state = obs.state
        result.levels_completed = obs.levels_completed

        if total_all >= max_actions:
            break
        if time.time() - t0 > time_limit:
            break

        if obs.state == "WIN":
            # 再走対応方策のみ WIN 後の継続を許可（公式: WIN後RESET=フルリセット
            # =新プレイ・手数0から・RESET自体は無料。スコアはプレイ間ベスト採用）
            if not getattr(policy, "supports_replay", False):
                break
            action, _c, reasoning = policy.decide(obs)
            if action != "RESET":
                break  # STOP 等 → 終了
            frame = game.perform_action(ActionInput(id=GameAction.RESET), raw=True)
            result = multi.new_play()
            prev_levels = 0
            if verbose:
                print(f"  [{info.key}] WIN→再走プレイ開始: {reasoning[:60]}")
            continue

        # レベル予算（人間基準 × budget_mult）の打ち切り（プレイ単位）
        lvl = obs.levels_completed
        if lvl < len(info.baseline_actions):
            spent_before = result.level_events[-1][1] if result.level_events else 0
            level_spent = result.total_actions - spent_before
            if level_spent >= budget_mult * info.baseline_actions[lvl]:
                result.budget_exceeded = True
                break

        action, coord, reasoning = policy.decide(obs)
        if action == "STOP":
            break

        if action == "RESET":
            ai = ActionInput(id=GameAction.RESET)
            result.resets += 1
        else:
            ga = GameAction.from_id(int(action))
            data = {"x": coord[0], "y": coord[1]} if (coord and ga is GameAction.ACTION6) else {}
            ai = ActionInput(id=ga, data=data)

        frame = game.perform_action(ai, raw=True)
        result.total_actions += 1  # RESET も 1 手（公式仕様）
        total_all += 1

        if frame.levels_completed != prev_levels:
            if frame.levels_completed > prev_levels:
                result.level_events.append((frame.levels_completed, result.total_actions))
            prev_levels = frame.levels_completed

        if verbose and result.total_actions % 200 == 0:
            print(f"  [{info.key}] {result.total_actions}手 lvl={frame.levels_completed} {reasoning[:40]}")

    result.final_state = frame.state.name if hasattr(frame.state, "name") else str(frame.state)
    result.levels_completed = frame.levels_completed
    multi.wall_seconds = time.time() - t0
    return multi


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--agent", required=True, help="agent_a | probing | random")
    p.add_argument("--games", default="", help="カンマ区切り (例 ls20,ft09)。空=全ゲーム")
    p.add_argument("--env-root", default=str(DEFAULT_ENV_ROOT))
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--max-actions", type=int, default=8000)
    p.add_argument("--budget-mult", type=float, default=5.0)
    p.add_argument("--time-limit", type=float, default=180.0, help="ゲーム毎の秒数上限")
    p.add_argument("--out", default="")
    p.add_argument("--verbose", action="store_true")
    args = p.parse_args()

    infos = discover_games(Path(args.env_root))
    if args.games:
        wanted = {g.strip() for g in args.games.split(",") if g.strip()}
        infos = [i for i in infos if i.key in wanted or i.game_id in wanted]
    if not infos:
        sys.exit("対象ゲームがありません")

    results = []
    print(f"=== agent={args.agent} games={len(infos)} budget×{args.budget_mult} ===")
    for info in infos:
        try:
            r = run_game(
                info, args.agent, seed=args.seed, max_actions=args.max_actions,
                budget_mult=args.budget_mult, time_limit=args.time_limit,
                verbose=args.verbose,
            )
        except Exception as e:  # ゲーム単位で隔離
            print(f"{info.key:>6}: ERROR {type(e).__name__}: {e}")
            r = MultiResult(game_id=info.game_id, baseline_actions=info.baseline_actions)
            r.new_play().final_state = "ERROR"
        results.append(r)
        flag = "予算超過" if r.budget_exceeded else r.final_state
        replay_note = f" plays={len(r.plays)}" if len(r.plays) > 1 else ""
        print(
            f"{info.key:>6}: score={r.game_score():6.2f} "
            f"lvl={r.levels_completed}/{len(r.baseline_actions)} "
            f"手数={r.total_actions:5d} resets={r.resets:3d} "
            f"{flag} ({r.wall_seconds:.1f}s){replay_note}"
        )

    overall = sum(r.game_score() for r in results) / len(results)
    total_levels = sum(r.levels_completed for r in results)
    print(f"--- 総合 RHAE: {overall:.2f} / 100  (クリアレベル計 {total_levels}) ---")

    out = args.out or str(
        ROOT / "reports" / f"eval_{args.agent}_{datetime.now():%Y%m%d_%H%M%S}.json"
    )
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "agent": args.agent,
        "seed": args.seed,
        "budget_mult": args.budget_mult,
        "max_actions": args.max_actions,
        "overall_score": overall,
        "games": [
            {
                "game_id": r.game_id,
                "score": r.game_score(),
                "levels_completed": r.levels_completed,
                "total_actions": r.total_actions,
                "resets": r.resets,
                "final_state": r.final_state,
                "budget_exceeded": r.budget_exceeded,
                "wall_seconds": round(r.wall_seconds, 2),
                "levels": r.per_level(),
                "plays": [
                    {
                        "score": p.game_score(),
                        "levels_completed": p.levels_completed,
                        "total_actions": p.total_actions,
                        "resets": p.resets,
                        "final_state": p.final_state,
                        "budget_exceeded": p.budget_exceeded,
                        "levels": p.per_level(),
                    }
                    for p in r.plays
                ],
            }
            for r in results
        ],
    }
    Path(out).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"レポート: {out}")


if __name__ == "__main__":
    main()
