# -*- coding: utf-8 -*-
"""environment_files からゲームを発見・動的ロードする（arcengine 直結・arc_agi 非依存）。"""
from __future__ import annotations

import json
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from arcengine import ARCBaseGame


@dataclass
class GameInfo:
    key: str                    # 例 "ls20"
    game_id: str                # 例 "ls20-9607627b"
    class_name: str             # 例 "Ls20"
    game_dir: Path
    baseline_actions: list[int] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)


_module_cache: dict[str, type] = {}
_cache_lock = threading.Lock()


def _derive_class_name(game_id: str) -> str:
    head = game_id[:4]
    return head[0].upper() + head[1:]


def discover_games(env_root: Path) -> list[GameInfo]:
    """env_root/*/*/metadata.json を走査して GameInfo 一覧を返す。"""
    infos: list[GameInfo] = []
    for meta_path in sorted(env_root.glob("*/*/metadata.json")):
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        game_id = meta["game_id"]
        infos.append(
            GameInfo(
                key=game_id.split("-")[0],
                game_id=game_id,
                class_name=meta.get("class_name") or _derive_class_name(game_id),
                game_dir=meta_path.parent,
                baseline_actions=list(meta.get("baseline_actions") or []),
                tags=list(meta.get("tags") or []),
            )
        )
    return infos


def load_game(info: GameInfo, seed: int = 0) -> ARCBaseGame:
    """ゲームクラスを exec ロードしてインスタンス化する（公式 LocalEnvironmentWrapper と同じ方式）。"""
    candidates = [
        info.game_dir / f"{info.class_name.lower()}.py",
        info.game_dir / f"{info.class_name}.py",
        info.game_dir / f"{info.key}.py",
    ]
    game_file = next((p for p in candidates if p.exists()), None)
    if game_file is None:
        raise FileNotFoundError(f"game source not found in {info.game_dir}")

    cache_key = f"{game_file.resolve()}::{info.class_name}"
    with _cache_lock:
        cls = _module_cache.get(cache_key)
    if cls is None:
        namespace: dict = {}
        exec(game_file.read_text(encoding="utf-8"), namespace)
        loaded = namespace.get(info.class_name)
        if loaded is None or not isinstance(loaded, type) or not issubclass(loaded, ARCBaseGame):
            raise TypeError(f"class {info.class_name} not found / invalid in {game_file}")
        with _cache_lock:
            _module_cache[cache_key] = loaded
        cls = loaded

    import inspect

    kwargs = {}
    try:
        if "seed" in inspect.signature(cls).parameters:
            kwargs["seed"] = seed
    except (TypeError, ValueError):
        pass
    return cls(**kwargs)
