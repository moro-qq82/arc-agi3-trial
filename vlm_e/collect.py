# -*- coding: utf-8 -*-
"""E0 素材収集: ハーネスでゲームを走らせ、節目フレーム・オブジェクト表・行動効果統計を保存。

使い方:
    python3 vlm_e/collect.py --games all
    python3 vlm_e/collect.py --games ls20,tu93 --agent agent_a_v3 --max-actions 1500
    python3 vlm_e/collect.py --demo          # 合成迷路でパイプライン検証（環境ファイル不要）

出力: data_e0/<game>/meta.json, grids.npz, <tag>_plain.png, <tag>_annot.png
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from arcengine import ActionInput, GameAction  # noqa: E402

from agent_a.perception import background_color, extract_objects  # noqa: E402
from harness.baselines import make_policy  # noqa: E402
from harness.env_loader import GameInfo, discover_games, load_game  # noqa: E402
from harness.run_eval import make_obs  # noqa: E402
from vlm_e.renderer import render_annotated, render_grid, save_png  # noqa: E402

DEFAULT_ENV_ROOT = ROOT / "arc-prize-2026-arc-agi-3" / "environment_files"
MAX_CLEAR_SNAPS = 3  # クリア前後スナップショットを取る最大レベル数
EARLY_AT = 40        # 「探索序盤」スナップショットの手数


def obj_records(grid: np.ndarray) -> tuple[int, list[dict]]:
    """スナップショット用オブジェクト表（IDはサイズ降順の連番＝注釈画像と一致）。"""
    bg = background_color(grid)
    objs = extract_objects(grid)
    recs = [
        {
            "id": i,
            "color": o.color,
            "size": o.size,
            "bbox": list(o.bbox),
            "centroid": list(o.centroid),
        }
        for i, o in enumerate(objs)
    ]
    return bg, recs


def object_moves(prev: np.ndarray, cur: np.ndarray) -> list[tuple[int, int, int]]:
    """(color, dx, dy): 両フレームで一意に対応づく同(色,サイズ)オブジェクトの重心移動。"""
    moves = []
    po = defaultdict(list)
    for o in extract_objects(prev):
        po[(o.color, o.size)].append(o)
    co = defaultdict(list)
    for o in extract_objects(cur):
        co[(o.color, o.size)].append(o)
    for key, plist in po.items():
        clist = co.get(key, [])
        if len(plist) == 1 and len(clist) == 1:
            dx = clist[0].centroid[0] - plist[0].centroid[0]
            dy = clist[0].centroid[1] - plist[0].centroid[1]
            if (dx, dy) != (0, 0):
                moves.append((key[0], dx, dy))
    return moves


class Collector:
    def __init__(self, out_dir: Path, scale: int = 8):
        self.out = out_dir
        self.out.mkdir(parents=True, exist_ok=True)
        self.scale = scale
        self.snapshots: list[dict] = []
        self.grids: dict[str, np.ndarray] = {}

    def snap(self, tag: str, grid: np.ndarray, action_idx: int) -> None:
        if tag in self.grids:
            return
        grid = np.asarray(grid, dtype=np.uint8)
        bg, recs = obj_records(grid)
        self.grids[tag] = grid
        self.snapshots.append(
            {"tag": tag, "action_idx": action_idx, "background": bg, "objects": recs}
        )
        save_png(render_grid(grid, self.scale), self.out / f"{tag}_plain.png")
        objs = extract_objects(grid)
        save_png(render_annotated(grid, objs, self.scale), self.out / f"{tag}_annot.png")

    def finish(self, meta: dict) -> None:
        meta["snapshots"] = self.snapshots
        np.savez_compressed(self.out / "grids.npz", **self.grids)
        (self.out / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8"
        )


def collect_game(
    info: GameInfo,
    agent: str,
    out_root: Path,
    seed: int = 0,
    max_actions: int = 1200,
    time_limit: float = 90.0,
    game_obj=None,
) -> dict:
    game = game_obj if game_obj is not None else load_game(info, seed=seed)
    policy = make_policy(agent, seed)
    col = Collector(out_root / info.key)

    t0 = time.time()
    frame = game.perform_action(ActionInput(id=GameAction.RESET), raw=True)
    obs = make_obs(frame)
    col.snap("initial", obs.grid, 0)

    stats: dict[str, dict] = defaultdict(
        lambda: {"count": 0, "changed": 0, "avg_diff": 0.0, "moves": Counter()}
    )
    states_seen = Counter()
    game_over = 0
    prev_levels = 0
    clear_snaps = 0
    n = 0

    while n < max_actions and time.time() - t0 < time_limit:
        obs = make_obs(frame)
        states_seen[obs.state] += 1
        if obs.state == "WIN":
            break
        action, coord, _r = policy.decide(obs)
        if action == "STOP":
            break
        if action == "RESET":
            ai = ActionInput(id=GameAction.RESET)
        else:
            ga = GameAction.from_id(int(action))
            data = {"x": coord[0], "y": coord[1]} if (coord and ga is GameAction.ACTION6) else {}
            ai = ActionInput(id=ga, data=data)

        prev_grid = obs.grid
        frame = game.perform_action(ai, raw=True)
        n += 1
        nobs = make_obs(frame)

        # 行動効果統計
        key = str(action)
        s = stats[key]
        d = int((prev_grid != nobs.grid).sum()) if prev_grid.shape == nobs.grid.shape else 4096
        s["avg_diff"] = (s["avg_diff"] * s["count"] + d) / (s["count"] + 1)
        s["count"] += 1
        if d:
            s["changed"] += 1
            if d <= 200:  # 全面書き換え（レベル遷移等）は移動解析しない
                for _c, dx, dy in object_moves(prev_grid, nobs.grid):
                    s["moves"][f"{dx},{dy}"] += 1

        if nobs.state == "GAME_OVER":
            game_over += 1
        if n == EARLY_AT:
            col.snap("early", nobs.grid, n)
        if nobs.levels_completed > prev_levels and clear_snaps < MAX_CLEAR_SNAPS:
            clear_snaps += 1
            col.snap(f"clear{nobs.levels_completed}_pre", prev_grid, n - 1)
            col.snap(f"clear{nobs.levels_completed}_post", nobs.grid, n)
        prev_levels = max(prev_levels, nobs.levels_completed)

    final_obs = make_obs(frame)
    col.snap("final", final_obs.grid, n)
    meta = {
        "game_id": info.game_id,
        "key": info.key,
        "agent": agent,
        "seed": seed,
        "actions_taken": n,
        "levels_completed": final_obs.levels_completed,
        "win_levels": final_obs.win_levels,
        "baseline_actions": info.baseline_actions,
        "states_seen": dict(states_seen),
        "game_over_count": game_over,
        "action_stats": {
            k: {**v, "moves": dict(v["moves"]), "avg_diff": round(v["avg_diff"], 2)}
            for k, v in stats.items()
        },
        "wall_seconds": round(time.time() - t0, 1),
    }
    col.finish(meta)
    return meta


def make_demo_game():
    """環境ファイル不要の合成2レベル迷路（パイプライン検証用）。"""
    from arcengine import (  # noqa: WPS433
        ARCBaseGame, BlockingMode, Camera, InteractionMode, Level, Sprite,
    )

    player = Sprite(pixels=[[8]], name="player", blocking=BlockingMode.BOUNDING_BOX,
                    interaction=InteractionMode.TANGIBLE)
    exit_s = Sprite(pixels=[[9]], name="exit", blocking=BlockingMode.BOUNDING_BOX,
                    interaction=InteractionMode.TANGIBLE)
    maze = Sprite(
        pixels=[
            [5, 5, 5, 5, 5, 5, 5, 5],
            [5, -1, -1, -1, 5, -1, -1, 5],
            [5, -1, 5, -1, 5, -1, 5, 5],
            [5, -1, 5, -1, -1, -1, -1, 5],
            [5, -1, 5, 5, 5, 5, -1, 5],
            [5, -1, -1, -1, -1, 5, -1, 5],
            [5, 5, 5, 5, -1, -1, -1, 5],
            [5, 5, 5, 5, 5, 5, 5, 5],
        ],
        name="maze", blocking=BlockingMode.PIXEL_PERFECT,
        interaction=InteractionMode.TANGIBLE, layer=-1,
    )
    levels = [
        Level(sprites=[maze.clone(), player.clone().set_position(1, 1),
                       exit_s.clone().set_position(6, 6)], grid_size=(8, 8)),
        Level(sprites=[maze.clone(), player.clone().set_position(6, 1),
                       exit_s.clone().set_position(1, 5)], grid_size=(8, 8)),
    ]

    class DemoMaze(ARCBaseGame):
        def __init__(self) -> None:
            super().__init__(game_id="demo-maze", levels=levels,
                             camera=Camera(background=0, letter_box=3))

        def step(self) -> None:
            dx = dy = 0
            if self.action.id == GameAction.ACTION1: dy = -1
            elif self.action.id == GameAction.ACTION2: dy = 1
            elif self.action.id == GameAction.ACTION3: dx = -1
            elif self.action.id == GameAction.ACTION4: dx = 1
            collided = self.try_move("player", dx, dy)
            if collided and any(s.name == "exit" for s in collided):
                self.win() if self.is_last_level() else self.next_level()
            self.complete_action()

    return DemoMaze()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--games", default="all", help="カンマ区切り or all")
    p.add_argument("--agent", default="agent_a_v3")
    p.add_argument("--env-root", default=str(DEFAULT_ENV_ROOT))
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--max-actions", type=int, default=1200)
    p.add_argument("--time-limit", type=float, default=90.0)
    p.add_argument("--out", default=str(ROOT / "data_e0"))
    p.add_argument("--demo", action="store_true", help="合成迷路でパイプライン検証")
    args = p.parse_args()
    out_root = Path(args.out)

    if args.demo:
        info = GameInfo(key="demo", game_id="demo-maze", class_name="DemoMaze",
                        game_dir=Path("."), baseline_actions=[10, 10])
        meta = collect_game(info, args.agent, out_root, args.seed,
                            args.max_actions, args.time_limit, game_obj=make_demo_game())
        print(f"demo: {meta['actions_taken']}手 lvl={meta['levels_completed']} "
              f"snaps={[s['tag'] for s in meta['snapshots']]}")
        return

    infos = discover_games(Path(args.env_root))
    if args.games != "all":
        wanted = {g.strip() for g in args.games.split(",") if g.strip()}
        infos = [i for i in infos if i.key in wanted or i.game_id in wanted]
    if not infos:
        sys.exit(f"対象ゲームがありません（env-root={args.env_root}）")

    for info in infos:
        try:
            meta = collect_game(info, args.agent, out_root, args.seed,
                                args.max_actions, args.time_limit)
            print(f"{info.key:>6}: {meta['actions_taken']:4d}手 "
                  f"lvl={meta['levels_completed']}/{meta['win_levels']} "
                  f"snaps={len(meta['snapshots'])} ({meta['wall_seconds']}s)")
        except Exception as e:
            print(f"{info.key:>6}: ERROR {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
