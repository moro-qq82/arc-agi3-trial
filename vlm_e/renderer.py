# -*- coding: utf-8 -*-
"""E0 レンダラ: 盤面(64x64, 0-15) → PNG。素 / オブジェクトID注釈付き。"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

# 公式16色パレット（agent_play_browser.py と同一）
PALETTE_HEX = [
    "#FFFFFF", "#CCCCCC", "#999999", "#666666", "#333333", "#000000",
    "#E53AA3", "#FF7BCC", "#F93C31", "#1E93FF", "#88D8F1", "#FFDC00",
    "#FF851B", "#921231", "#4FCC30", "#A356D6",
]
PALETTE_RGB = np.array(
    [[int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)] for h in PALETTE_HEX],
    dtype=np.uint8,
)


def render_grid(grid: np.ndarray, scale: int = 8) -> Image.Image:
    """64x64 の色インデックス盤面を scale 倍の RGB 画像にする（既定 512x512）。"""
    g = np.asarray(grid, dtype=np.int64) % 16
    rgb = PALETTE_RGB[g]
    img = Image.fromarray(rgb, "RGB")
    return img.resize((g.shape[1] * scale, g.shape[0] * scale), Image.NEAREST)


def render_annotated(
    grid: np.ndarray,
    objects,  # list[agent_a.perception.GridObject]（サイズ降順を想定）
    scale: int = 8,
    max_labels: int = 24,
    skip_larger_than: int = 800,
) -> Image.Image:
    """オブジェクトのBBox枠とID番号を重畳した版。

    - 巨大成分（壁・背景枠など skip_larger_than セル超）はラベル対象外（枠のみ省略）
    - ID はオブジェクト表（prompts.object_table）と対応させる
    """
    img = render_grid(grid, scale)
    draw = ImageDraw.Draw(img)
    labeled = 0
    for i, obj in enumerate(objects):
        if labeled >= max_labels:
            break
        if obj.size > skip_larger_than:
            continue
        x0, y0, x1, y1 = obj.bbox
        rx0, ry0 = x0 * scale - 1, y0 * scale - 1
        rx1, ry1 = (x1 + 1) * scale, (y1 + 1) * scale
        # 二重枠（黒+白）でどの背景色でも視認可能に
        draw.rectangle([rx0 - 1, ry0 - 1, rx1 + 1, ry1 + 1], outline=(0, 0, 0))
        draw.rectangle([rx0, ry0, rx1, ry1], outline=(255, 255, 255))
        # ラベル: 白地に黒字で "#i"
        label = f"{i}"
        tw = 6 * len(label) + 4
        th = 12
        lx = min(max(rx0, 0), img.width - tw)
        ly = ry0 - th if ry0 - th >= 0 else ry1 + 1
        ly = min(ly, img.height - th)
        draw.rectangle([lx, ly, lx + tw, ly + th], fill=(255, 255, 255), outline=(0, 0, 0))
        draw.text((lx + 2, ly), label, fill=(0, 0, 0))
        labeled += 1
    return img


def save_png(img: Image.Image, path) -> None:
    img.save(path, format="PNG", optimize=True)
