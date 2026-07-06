# -*- coding: utf-8 -*-
"""E0 人手評定シート生成と集計。

    python3 vlm_e/make_sheet.py                        # e0_review.html を生成
    python3 vlm_e/make_sheet.py --tally reports/e0_ratings.json   # 評定を集計

シートの使い方: ブラウザで開き、各仮説を 正解/部分的/誤り で評定 →
「評定をエクスポート」で e0_ratings.json を保存 → --tally で集計。
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RATINGS = ("correct", "partial", "wrong", "na")


def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def hyp_card(rec: dict, key: str) -> str:
    p = rec.get("parsed")
    label = f"{rec['condition']} / {rec['model'].split('/')[-1]} ({rec.get('latency_s','?')}s)"
    if not p:
        body = f"<pre class='raw'>JSONパース失敗:\n{html.escape(str(rec.get('raw'))[:800])}</pre>"
    else:
        goals = "".join(
            f"<li>{html.escape(g.get('description',''))} "
            f"<span class='conf'>conf={g.get('confidence','?')}</span><br>"
            f"<span class='ev'>根拠: {html.escape(g.get('evidence',''))}</span></li>"
            for g in p.get("goal_hypotheses", [])
        )
        sub = p.get("next_subgoal", {})
        body = (
            f"<div><b>type:</b> {html.escape(str(p.get('game_type','')))} "
            f"<b>avatar:</b> {html.escape(str(p.get('avatar','')))}</div>"
            f"<ol class='goals'>{goals}</ol>"
            f"<div class='sub'><b>subgoal:</b> <code>{html.escape(str(sub.get('dsl','')))}</code><br>"
            f"<span class='ev'>{html.escape(str(sub.get('rationale','')))}</span></div>"
        )
    sel = "".join(f"<option value='{r}'>{r}</option>" for r in RATINGS)
    return (
        f"<div class='card'><div class='cardhead'>{html.escape(label)}</div>{body}"
        f"<div class='rate'>評定: <select data-key='{html.escape(key)}'>"
        f"<option value=''>--</option>{sel}</select> "
        f"<input type='text' placeholder='メモ' data-note='{html.escape(key)}'></div></div>"
    )


def build_sheet(mat_root: Path, hyp_root: Path, out_path: Path) -> None:
    sections = []
    game_dirs = sorted(d for d in mat_root.iterdir() if (d / "meta.json").exists())
    if not game_dirs:
        sys.exit(f"素材がありません: {mat_root}")
    for gd in game_dirs:
        meta = json.loads((gd / "meta.json").read_text(encoding="utf-8"))
        imgs = []
        for snap in meta["snapshots"]:
            for suffix, cls in (("_annot.png", ""), ("_plain.png", "hidden plain")):
                p = gd / f"{snap['tag']}{suffix}"
                if p.exists():
                    imgs.append(
                        f"<figure class='{cls}'><img src='data:image/png;base64,{b64(p)}'>"
                        f"<figcaption>{snap['tag']}</figcaption></figure>"
                    )
        cards = []
        hyp_dir = hyp_root / gd.name
        if hyp_dir.exists():
            for hp in sorted(hyp_dir.glob("*.json")):
                rec = json.loads(hp.read_text(encoding="utf-8"))
                cards.append(hyp_card(rec, f"{gd.name}/{hp.stem}"))
        info = (
            f"lvl {meta['levels_completed']}/{meta.get('win_levels','?')}, "
            f"{meta['actions_taken']}手, GAME_OVER {meta.get('game_over_count',0)}回"
        )
        sections.append(
            f"<section><h2>{gd.name} <small>{html.escape(info)}</small></h2>"
            f"<div class='frames'>{''.join(imgs)}</div>"
            f"<div class='cards'>{''.join(cards) or '<i>仮説なし（run_vlm.py 未実行）</i>'}</div></section>"
        )

    page = f"""<!DOCTYPE html><html lang='ja'><head><meta charset='utf-8'>
<title>E0 仮説評定シート</title><style>
body{{font-family:'Segoe UI',Meiryo,sans-serif;background:#14161a;color:#e8eaed;margin:20px}}
h2 small{{color:#8b909a;font-weight:400;font-size:13px;margin-left:10px}}
.frames{{display:flex;flex-wrap:wrap;gap:10px}}
figure{{margin:0}} figure img{{width:256px;image-rendering:pixelated;border:1px solid #2a2e37}}
figcaption{{font-size:12px;color:#8b909a;text-align:center}}
.plain{{display:none}} body.showplain .plain{{display:block}}
.cards{{display:flex;flex-wrap:wrap;gap:12px;margin-top:10px}}
.card{{background:#1c1f26;border:1px solid #2a2e37;border-radius:10px;padding:12px;width:420px;font-size:13px}}
.cardhead{{color:#9ecbff;font-weight:600;margin-bottom:6px}}
.conf{{color:#ffdf8a}} .ev{{color:#8b909a;font-size:12px}} .goals{{margin:6px 0;padding-left:20px}}
.sub{{margin-top:6px}} code{{color:#8ff0a8}}
.rate{{margin-top:8px;border-top:1px solid #2a2e37;padding-top:6px}}
select,input{{background:#262a33;color:#e8eaed;border:1px solid #3a3f4b;border-radius:6px;padding:3px}}
input{{width:220px}} .raw{{white-space:pre-wrap;color:#ff8a8a;font-size:11px}}
button{{background:#243b57;color:#9ecbff;border:1px solid #2f5b86;border-radius:8px;padding:8px 14px;cursor:pointer;margin-right:8px}}
#bar{{position:sticky;top:0;background:#14161a;padding:10px 0;z-index:5;border-bottom:1px solid #2a2e37}}
section{{margin-bottom:36px}}
</style></head><body>
<div id='bar'><button onclick='exportRatings()'>評定をエクスポート (e0_ratings.json)</button>
<button onclick='document.body.classList.toggle("showplain")'>素画像の表示切替</button>
<span id='count' style='color:#8b909a'></span></div>
{''.join(sections)}
<script>
function collect(){{const out={{}};
document.querySelectorAll('select[data-key]').forEach(s=>{{
 const k=s.dataset.key; const note=document.querySelector(`input[data-note="${{k}}"]`).value;
 if(s.value||note) out[k]={{rating:s.value,note:note}};}});
return out;}}
function exportRatings(){{const blob=new Blob([JSON.stringify(collect(),null,1)],{{type:'application/json'}});
const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='e0_ratings.json';a.click();}}
setInterval(()=>{{const n=Object.keys(collect()).length;
document.getElementById('count').textContent=` 評定済み: ${{n}}`;}},2000);
</script></body></html>"""
    out_path.write_text(page, encoding="utf-8")
    print(f"評定シート: {out_path}（ゲーム {len(game_dirs)} 件）")


def tally(ratings_path: Path) -> None:
    ratings = json.loads(ratings_path.read_text(encoding="utf-8"))
    per_cond = defaultdict(lambda: defaultdict(int))
    per_game = defaultdict(dict)
    for key, val in ratings.items():
        game, stem = key.split("/", 1)
        cond_model = stem  # condition__model
        r = val.get("rating") or "na"
        per_cond[cond_model][r] += 1
        per_game[game][cond_model] = r
    print("=== 条件×モデル別 ===")
    for cm, counts in sorted(per_cond.items()):
        n = sum(counts.values())
        ok = counts.get("correct", 0)
        part = counts.get("partial", 0)
        print(f"{cm}: correct {ok}/{n} ({100*ok/max(n,1):.0f}%)  partial {part}  wrong {counts.get('wrong',0)}")
    print("=== ゲーム別（correctの有無）===")
    solved = [g for g, cms in per_game.items() if any(r == "correct" for r in cms.values())]
    print(f"どれかの条件で correct: {len(solved)}/{len(per_game)}  -> {sorted(solved)}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--materials", default=str(ROOT / "data_e0"))
    p.add_argument("--hypotheses", default=str(ROOT / "hypotheses_e0"))
    p.add_argument("--out", default=str(ROOT / "e0_review.html"))
    p.add_argument("--tally", default="", help="e0_ratings.json を集計")
    args = p.parse_args()
    if args.tally:
        tally(Path(args.tally))
    else:
        build_sheet(Path(args.materials), Path(args.hypotheses), Path(args.out))


if __name__ == "__main__":
    main()
