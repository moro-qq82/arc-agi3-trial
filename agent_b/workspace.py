# -*- coding: utf-8 -*-
"""ラン毎の作業ディレクトリを初期化する（論文 2.2 の initialized workspace）。"""
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

TEMPLATE_DIR = Path(__file__).resolve().parent / "workspace_template"

# LLM に編集させないファイル（検証器・実行器・クライアントは固定インフラ）
PROTECTED = {
    "arc_client.py",
    "verify_world_model.py",
    "verify_planner.py",
    "execute_plan.py",
    "helpers.py",
    "analyze_transitions.py",
    "wm_lib.py",
}


def init_workspace(root: Path, game_key: str) -> Path:
    ws = root / f"{game_key}_{datetime.now():%Y%m%d_%H%M%S}"
    ws.mkdir(parents=True, exist_ok=True)
    for p in TEMPLATE_DIR.iterdir():
        if p.is_file():
            shutil.copy2(p, ws / p.name)
    (ws / "observations").mkdir(exist_ok=True)
    return ws
