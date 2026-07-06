# -*- coding: utf-8 -*-
"""コーディングエージェントのツールループ（1コントローラ指示ぶんを回す）。

- LLM がツールを呼ぶ間はループ継続、平文応答が来たら制御をコントローラへ返す
- 文脈が予算を超えたら古い tool 結果から間引く（NOTES.md への外部記憶を前提）
"""
from __future__ import annotations

import json

from agent_b.llm import ContextLengthError


def _msg_chars(m: dict) -> int:
    n = len(m.get("content") or "")
    for tc in m.get("tool_calls") or []:
        n += len(json.dumps(tc))
    return n


def trim_history(messages: list[dict], char_budget: int) -> list[dict]:
    """system(先頭) と直近のやり取りを残し、古い順に間引く。
    tool_calls と tool 結果の対応が壊れないよう、assistant(tool_calls) から
    それに続く tool 群までを1ブロックとして扱う。"""
    total = sum(_msg_chars(m) for m in messages)
    if total <= char_budget:
        return messages

    head = messages[:1]  # system
    body = messages[1:]
    # ブロック化
    blocks: list[list[dict]] = []
    cur: list[dict] = []
    for m in body:
        if m["role"] in ("user", "assistant") and cur and cur[-1]["role"] != "assistant":
            blocks.append(cur)
            cur = [m]
        elif m["role"] == "user" and cur:
            blocks.append(cur)
            cur = [m]
        else:
            cur.append(m)
    if cur:
        blocks.append(cur)

    # 末尾から予算内に収まるだけ採用
    kept: list[list[dict]] = []
    budget = char_budget - sum(_msg_chars(m) for m in head) - 200
    for b in reversed(blocks):
        c = sum(_msg_chars(m) for m in b)
        if budget - c < 0 and kept:
            break
        budget -= c
        kept.append(b)
    kept.reverse()
    dropped = len(blocks) - len(kept)
    note = {"role": "user",
            "content": f"[controller] {dropped} older message block(s) were trimmed "
                       "to fit context. Persistent facts are in NOTES.md."}
    out = head + ([note] if dropped else [])
    for b in kept:
        out.extend(b)
    return out


def run_agent(llm, executor, messages: list[dict], tools_spec: list[dict],
              max_turns: int, char_budget: int, verbose: bool = True,
              log=print) -> str:
    """ツールループを回し、エージェントの最終平文応答を返す。messages は破壊的更新。"""
    budget = char_budget
    last_call: tuple | None = None   # 直前のツール呼び出し（空転検出）
    repeat = 0
    for turn in range(max_turns):
        trimmed = trim_history(messages, budget)
        if len(trimmed) != len(messages):
            messages[:] = trimmed

        # 文脈超過は予算を6割に縮めて間引き→再送（hexグリッドは文字/トークン比が
        # 悪くchar予算の見積りが外れ得るため、実測でこの予算に収束させる）
        while True:
            try:
                msg = llm.chat(messages, tools=tools_spec)
                break
            except ContextLengthError:
                budget = int(budget * 0.6)
                if budget < 8000:
                    raise
                log(f"    [context] overflow — shrinking history budget to {budget} chars")
                messages[:] = trim_history(messages, budget)

        tool_calls = msg.get("tool_calls") or []
        entry = {"role": "assistant", "content": msg.get("content")}
        if tool_calls:
            entry["tool_calls"] = tool_calls
        messages.append(entry)

        if not tool_calls:
            text = (msg.get("content") or "").strip()
            if verbose:
                log(f"    [agent done] {text[:200]}")
            return text or "(no content)"

        force_yield = False
        for tc in tool_calls:
            fn = tc["function"]["name"]
            try:
                args = json.loads(tc["function"].get("arguments") or "{}")
            except json.JSONDecodeError as e:
                args = None
                result = f"ERROR: bad tool arguments JSON: {e}"

            if args is not None:
                # 同一コマンドの無変更リピート検出（読み取り系は編集を挟まない限り
                # 結果が変わらないので、繰り返しはターンの純粋な浪費）
                key = (fn, json.dumps(args, sort_keys=True))
                mutating = fn in ("write_file", "replace_in_file")
                if key == last_call and not mutating:
                    repeat += 1
                else:
                    repeat = 0
                    last_call = None if mutating else key

                if repeat >= 2:
                    result = ("WARNING: you have now issued this exact command "
                              f"{repeat + 1} times without editing any file in "
                              "between. The result cannot change. STOP repeating; "
                              "change the model code or your hypothesis instead.")
                    if repeat >= 4:
                        force_yield = True
                else:
                    result = executor.execute(fn, args)
            if verbose:
                arg_s = (tc["function"].get("arguments") or "")[:120]
                log(f"    [tool] {fn}({arg_s}) -> {result[:160]}")
            messages.append({
                "role": "tool",
                "tool_call_id": tc.get("id", ""),
                "content": result,
            })

        if force_yield:
            log("    [loop guard] repeated identical commands — forcing yield")
            return ("(forced yield: agent repeated the same command 5+ times "
                    "without editing files — likely stuck)")
    return "(max turns reached)"
