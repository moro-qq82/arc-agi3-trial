# -*- coding: utf-8 -*-
"""E0 VLM実行: 収集済み素材から仮説JSONを取得（OpenAI互換エンドポイント / vLLM想定）。

使い方（3090側で vLLM を起動しておく。README_E0.md 参照）:
    python3 vlm_e/run_vlm.py --condition image_annot --model Qwen/Qwen3-VL-8B-Instruct
    python3 vlm_e/run_vlm.py --condition text_only --games ls20,tu93
    python3 vlm_e/run_vlm.py --condition image_plain --mock   # 疎通なしでパイプライン検証

出力: hypotheses_e0/<game>/<condition>__<model>.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from vlm_e.prompts import build_messages  # noqa: E402

CONDITIONS = ("image_annot", "image_plain", "text_only")


def chat_completion(base_url: str, api_key: str, payload: dict, timeout: float = 300.0) -> dict:
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def parse_json_lenient(text: str):
    """応答から最初のJSONオブジェクトを抽出（```json フェンス等も許容）。"""
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    start = text.find("{")
    if start < 0:
        return None
    dec = json.JSONDecoder()
    try:
        obj, _ = dec.raw_decode(text[start:])
        return obj
    except json.JSONDecodeError:
        return None


MOCK_RESPONSE = {
    "game_type": "maze",
    "avatar": "object color 8",
    "goal_hypotheses": [
        {"description": "reach the blue exit cell", "confidence": 0.8,
         "evidence": "clear_pre frame shows avatar adjacent to blue cell"}
    ],
    "next_subgoal": {"dsl": "ReachObject(color=9)", "rationale": "blue cell looks like exit"},
    "uncertainties": ["role of color 3 border unknown"],
}


def load_images(game_dir: Path, meta: dict, condition: str) -> dict:
    if condition == "text_only":
        return {}
    suffix = "_annot.png" if condition == "image_annot" else "_plain.png"
    images = {}
    for snap in meta["snapshots"]:
        p = game_dir / f"{snap['tag']}{suffix}"
        if p.exists():
            images[snap["tag"]] = Image.open(p)
    return images


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--materials", default=str(ROOT / "data_e0"))
    p.add_argument("--out", default=str(ROOT / "hypotheses_e0"))
    p.add_argument("--games", default="all")
    p.add_argument("--condition", choices=CONDITIONS, required=True)
    p.add_argument("--model", default="Qwen/Qwen3-VL-8B-Instruct")
    p.add_argument("--base-url", default="http://localhost:8000/v1")
    p.add_argument("--api-key", default="dummy")
    p.add_argument("--max-tokens", type=int, default=1200)
    p.add_argument("--temperature", type=float, default=0.2)
    p.add_argument("--json-mode", action="store_true", help="response_format=json_object を要求")
    p.add_argument("--mock", action="store_true", help="HTTPせずに固定応答（パイプライン検証）")
    p.add_argument("--overwrite", action="store_true")
    args = p.parse_args()

    mat_root = Path(args.materials)
    out_root = Path(args.out)
    model_safe = re.sub(r"[^A-Za-z0-9._-]", "_", args.model)

    game_dirs = sorted(d for d in mat_root.iterdir() if (d / "meta.json").exists())
    if args.games != "all":
        wanted = {g.strip() for g in args.games.split(",")}
        game_dirs = [d for d in game_dirs if d.name in wanted]
    if not game_dirs:
        sys.exit(f"素材がありません: {mat_root}（先に collect.py を実行）")

    for gd in game_dirs:
        out_dir = out_root / gd.name
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{args.condition}__{model_safe}.json"
        if out_path.exists() and not args.overwrite:
            print(f"{gd.name:>6}: skip（既存。--overwrite で再実行）")
            continue

        meta = json.loads((gd / "meta.json").read_text(encoding="utf-8"))
        messages = build_messages(meta, load_images(gd, meta, args.condition), args.condition)

        t0 = time.time()
        if args.mock:
            content = json.dumps(MOCK_RESPONSE)
            usage = {}
        else:
            payload = {
                "model": args.model,
                "messages": messages,
                "max_tokens": args.max_tokens,
                "temperature": args.temperature,
            }
            if args.json_mode:
                payload["response_format"] = {"type": "json_object"}
            try:
                resp = chat_completion(args.base_url, args.api_key, payload)
            except Exception as e:
                print(f"{gd.name:>6}: ERROR {type(e).__name__}: {e}")
                continue
            content = resp["choices"][0]["message"]["content"]
            usage = resp.get("usage", {})
        dt = time.time() - t0

        parsed = parse_json_lenient(content)
        record = {
            "game": gd.name,
            "condition": args.condition,
            "model": args.model,
            "latency_s": round(dt, 1),
            "usage": usage,
            "parsed": parsed,
            "raw": content,
        }
        out_path.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
        ok = "OK" if parsed else "JSONパース失敗"
        print(f"{gd.name:>6}: {ok} {dt:.1f}s -> {out_path.name}")


if __name__ == "__main__":
    main()
