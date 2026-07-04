# -*- coding: utf-8 -*-
"""E0 プロンプト構築: 画像+オブジェクト表ハイブリッドでゴール仮説を求める。

設計原則（実装計画書_案E.md §2）:
- VLMに聞くのは「何を達成すべきか」(what) のみ。アクション番号は聞かない
- 精密な座標・数量はオブジェクト表で与える（VLMの数え間違い対策）
- 出力はサブゴールDSLに接地可能なJSONのみ
- ゲーム固有名・固有知識はプロンプトに書かない（過適合防止）
"""
from __future__ import annotations

import base64
import io
import json

SYSTEM_PROMPT = """You are an expert game analyst. You are shown observations from an \
unknown turn-based puzzle game played on a 64x64 grid of 16 colors. The agent can use up \
to 7 abstract actions (their meaning differs per game and is NOT known a priori; empirical \
effects are provided as statistics). Some games also allow clicking a grid cell.

Your job is to infer, from the observations only:
1. what kind of game this is,
2. what the WINNING CONDITION (goal) of the current level probably is,
3. which concrete subgoal the agent should pursue next.

Be rigorous: base every hypothesis on visible evidence (objects, changes between frames, \
what happened right before a level was cleared). Distrust decorations and HUD elements \
(score bars, counters) near the grid edges. If evidence is insufficient, say so and \
propose the most falsifiable hypothesis.

Respond with ONLY a JSON object, no other text, matching the schema given by the user."""

# サブゴールDSL（Grounderが実行できる述語のみ。実装計画書_案E.md §3.3）
DSL_DOC = """Allowed subgoal DSL (use exactly one for next_subgoal.dsl):
- ReachObject(id=<obj id> | color=<0-15>)   : move the avatar onto/adjacent to that object
- TouchAll(color=<0-15>)                    : touch every object of that color
- OrderedTouch(colors=[c1,c2,...])          : touch colors in this order
- ClickObject(id=<obj id> | color=<0-15>)   : click that object (click-based games)
- AvoidColor(color=<0-15>)                  : constraint: never touch this color
- Explore()                                 : no good hypothesis yet; systematic exploration"""

JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "game_type": {"type": "string", "description": "e.g. maze / collect / lock-and-key / click-puzzle / other"},
        "avatar": {"type": "string", "description": "which object id/color seems to be player-controlled, or 'none'"},
        "goal_hypotheses": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "description": {"type": "string"},
                    "confidence": {"type": "number"},
                    "evidence": {"type": "string"},
                },
                "required": ["description", "confidence", "evidence"],
            },
            "minItems": 1,
        },
        "next_subgoal": {
            "type": "object",
            "properties": {
                "dsl": {"type": "string", "description": "one DSL expression"},
                "rationale": {"type": "string"},
            },
            "required": ["dsl", "rationale"],
        },
        "uncertainties": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["game_type", "goal_hypotheses", "next_subgoal"],
}


def img_to_data_url(img) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def object_table(objects: list[dict], max_rows: int = 20) -> str:
    """スナップショットのオブジェクト表（IDは注釈画像と一致）。"""
    lines = ["id | color | size | bbox(x0,y0,x1,y1) | centroid(x,y)"]
    for o in objects[:max_rows]:
        lines.append(
            f"{o['id']} | {o['color']} | {o['size']} | {tuple(o['bbox'])} | {tuple(o['centroid'])}"
        )
    if len(objects) > max_rows:
        lines.append(f"... ({len(objects) - max_rows} more objects)")
    return "\n".join(lines)


def action_stats_text(stats: dict) -> str:
    """行動効果統計（collect.py が算出）を表にする。"""
    lines = ["action | tried | changed board | avg changed cells | observed object moves (dx,dy):count"]
    for aid in sorted(stats, key=str):
        s = stats[aid]
        moves = ", ".join(f"({k}):{v}" for k, v in sorted(s.get("moves", {}).items(), key=lambda kv: -kv[1])[:4])
        lines.append(
            f"{aid} | {s['count']} | {s['changed']} | {s['avg_diff']:.1f} | {moves or '-'}"
        )
    return "\n".join(lines)


SNAPSHOT_CAPTIONS = {
    "initial": "Frame A: initial board at level start.",
    "early": "Frame B: board after some exploration actions.",
    "final": "Frame Z: latest board (agent may be stuck here).",
}


def _caption(tag: str) -> str:
    if tag in SNAPSHOT_CAPTIONS:
        return SNAPSHOT_CAPTIONS[tag]
    if tag.startswith("clear") and tag.endswith("_pre"):
        return f"Frame {tag}: board IMMEDIATELY BEFORE a level was cleared (the next action cleared it)."
    if tag.startswith("clear") and tag.endswith("_post"):
        return f"Frame {tag}: board right after that level was cleared (likely next level's start)."
    return f"Frame {tag}."


def build_messages(meta: dict, images: dict, condition: str) -> list[dict]:
    """OpenAI互換 chat messages を構築。

    meta: collect.py の meta.json 内容
    images: {tag: PIL.Image}（condition に応じ plain / annot を呼び出し側で選択）
    condition: image_annot | image_plain | text_only
    """
    parts: list[dict] = []
    head = (
        f"Game observations. Levels completed so far: {meta['levels_completed']} / "
        f"{meta.get('win_levels', '?')}. States seen: {meta.get('states_seen', {})}.\n"
        "Coordinates are (x right, y down), grid is 64x64, colors are palette indices 0-15.\n"
    )
    if condition != "text_only":
        head += (
            "Each frame image is shown upscaled. "
            + ("Objects are outlined with white boxes labeled by numeric ids matching the object tables below.\n"
               if condition == "image_annot" else "\n")
        )
    parts.append({"type": "text", "text": head})

    for snap in meta["snapshots"]:
        tag = snap["tag"]
        txt = _caption(tag) + "\nObject table (background color "
        txt += f"{snap['background']}):\n" + object_table(snap["objects"]) + "\n"
        parts.append({"type": "text", "text": txt})
        if condition != "text_only" and tag in images:
            parts.append({"type": "image_url", "image_url": {"url": img_to_data_url(images[tag])}})

    parts.append({"type": "text", "text": "Empirical action-effect statistics:\n" + action_stats_text(meta["action_stats"])})
    if meta.get("game_over_count"):
        parts.append({"type": "text", "text": f"GAME_OVER happened {meta['game_over_count']} times during exploration."})

    parts.append({
        "type": "text",
        "text": DSL_DOC + "\n\nRespond with ONLY JSON matching this schema:\n" + json.dumps(JSON_SCHEMA, indent=1),
    })
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": parts},
    ]
