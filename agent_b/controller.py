# -*- coding: utf-8 -*-
"""外部コントローラ（論文 2.2）: レベルは解かない。ゲーム進行を監視し、
状況に応じた定型プロンプトをコーディングエージェントに送るだけ。"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

from agent_b import prompts
from agent_b.agent_loop import run_agent
from agent_b.config import RunConfig
from agent_b.llm import LLMClient, MockLLM
from agent_b.server import GameServer, serve
from agent_b.tools import TOOLS_SPEC, ToolExecutor
from agent_b.workspace import TEMPLATE_DIR, init_workspace

sys.path.insert(0, str(TEMPLATE_DIR))
import helpers as _helpers  # noqa: E402  （テンプレの知覚ヘルパを要約表示に流用）

HEX = "0123456789ABCDEF"


def _ascii(grid) -> str:
    return "\n".join("".join(HEX[int(c) & 15] for c in row) for row in grid)


def obs_summary(server: GameServer, with_frame: bool = True) -> str:
    o = server.obs_dict()
    lines = [
        f"state={o['state']}  levels_completed={o['levels_completed']}/{o['win_levels']}  "
        f"actions_used={o['action_count']}  attempt={o['attempt']}  "
        f"level_budget_remaining={o['level_budget_remaining']}",
        f"available_actions={o['available_actions']}",
        "object summary:",
        _helpers.summarize_objects(o["frame"]),
    ]
    if with_frame:
        lines += ["frame (64x64, hex colors):", _ascii(o["frame"])]
    else:
        lines.append("(full frame omitted — fetch it via arc_client.get_obs() if needed)")
    return "\n".join(lines)


def verifier_verdict(ws: Path, env: dict) -> str:
    """コントローラ自身が検証器を実行し、客観的な判定文字列を返す。
    （ローカルLLMは exit code を無視して成功を自称しがちなので、判定は
    コントローラ側で取り、毎プロンプトに注入する）"""
    try:
        r = subprocess.run(
            ["python3", "verify_world_model.py", "--max-report", "2"],
            cwd=ws, env=env, capture_output=True, text=True, timeout=60,
        )
        status = "PASS" if r.returncode == 0 else "FAIL"
        head = (r.stdout or r.stderr or "").strip()[:800]
        return (f"[controller-run verifier: {status}]\n{head}\n"
                + ("" if status == "PASS" else
                   "The verifier FAILS. Fixing the reported mismatch is your ONLY "
                   "objective right now — do not claim success, do not run echo/ls."))
    except Exception as e:
        return f"[controller-run verifier: ERROR {type(e).__name__}: {e}]"


def run_game_b(cfg: RunConfig, info) -> dict:
    """1ゲームを 案B エージェントでプレイし、結果 dict を返す。"""
    ws = init_workspace(Path(cfg.workspace_root), info.key)
    server = GameServer(info, ws, seed=cfg.seed,
                        budget_mult=cfg.budget_mult, max_actions=cfg.max_actions)
    httpd = serve(server, cfg.server_host, cfg.server_port)
    base = f"http://{cfg.server_host}:{cfg.server_port}"

    log_path = ws / "controller.log"

    def log(*a):
        line = " ".join(str(x) for x in a)
        if cfg.verbose:
            print(line, flush=True)
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")

    if cfg.mock:
        llm = MockLLM()
    else:
        llm = LLMClient(cfg.base_url, cfg.api_key, cfg.resolved_model(),
                        temperature=cfg.temperature,
                        max_tokens=cfg.resolved_max_tokens(),
                        timeout=cfg.request_timeout)

    env = dict(os.environ, ARC_SERVER=base)
    executor = ToolExecutor(ws, output_limit=cfg.tool_output_limit,
                            run_timeout=cfg.run_timeout_s, env=env)

    messages: list[dict] = [{"role": "system", "content": prompts.SYSTEM_PROMPT}]
    t0 = time.time()
    last_levels = 0
    stall = 0
    empty_streak = 0  # 空応答の連続回数（LLM設定不備の早期検出）
    next_prompt = prompts.start_prompt(obs_summary(server))
    rounds = 0

    log(f"=== 案B run: game={info.key} model={llm.model} ws={ws} ===")
    try:
        while rounds < cfg.max_controller_rounds:
            rounds += 1
            if time.time() - t0 > cfg.wall_time_limit_s:
                log("[controller] wall time limit — stopping")
                break

            messages.append({"role": "user", "content": next_prompt})
            log(f"[controller] round {rounds}: prompt sent "
                f"(levels={server.prev_levels}, actions={server.action_count})")
            summary = run_agent(llm, executor, messages, TOOLS_SPEC,
                                max_turns=cfg.max_turns_per_prompt,
                                char_budget=cfg.context_budget_chars(),
                                verbose=cfg.verbose, log=log)
            log(f"[controller] agent yielded: {summary[:300]}")

            # 空応答の連発 = LLM設定不備（max_tokens不足・tool parser不整合等）。
            # ラウンドを浪費せず異常終了して設定を直させる
            if summary.startswith("(no content"):
                empty_streak += 1
                if empty_streak >= 3:
                    log("[controller] ABORT: 3 consecutive empty agent responses — "
                        "check max_tokens (thinking models need >=16k), "
                        "--tool-call-parser and --reasoning-parser on the vLLM side.")
                    break
            else:
                empty_streak = 0

            if cfg.mock and llm.calls > len(llm._script):
                log("[controller] mock script exhausted — stopping")
                break

            st = server.status_dict()
            state = st["state"]
            if state == "WIN":
                log(f"[controller] WIN! actions={st['action_count']}")
                break
            if st["action_count"] >= cfg.max_actions:
                log("[controller] global action cap reached")
                break

            if state == "GAME_OVER":
                server.act("RESET")  # 論文どおりコントローラが RESET（1手消費）
                next_prompt = prompts.game_over_prompt(obs_summary(server, with_frame=False))
                stall += 1
            elif st["levels_completed"] > last_levels:
                last_levels = st["levels_completed"]
                stall = 0
                next_prompt = prompts.level_complete_prompt(obs_summary(server, with_frame=False))
            else:
                stall += 1
                if stall >= cfg.stall_rounds_for_refactor:
                    stall = 0
                    next_prompt = prompts.stall_refactor_prompt(obs_summary(server, with_frame=False))
                else:
                    next_prompt = prompts.continue_prompt(obs_summary(server, with_frame=False))

            # 客観的な検証器判定を毎プロンプトに注入
            next_prompt += "\n\n" + verifier_verdict(Path(ws), env)

            # レベル予算枯渇 → これ以上の行動は不可能なので終了
            if (st["level_budget_remaining"] is not None
                    and st["level_budget_remaining"] <= 0
                    and state != "WIN"):
                log("[controller] level budget exhausted — stopping")
                break
    finally:
        httpd.shutdown()

    st = server.status_dict()
    result = {
        "game": info.key,
        "model": llm.model,
        "state": st["state"],
        "levels_completed": st["levels_completed"],
        "win_levels": st["win_levels"],
        "actions_used": st["action_count"],
        "level_events": st["level_events"],
        "baseline_actions": info.baseline_actions,
        "controller_rounds": rounds,
        "llm_calls": llm.calls,
        "prompt_tokens": llm.total_prompt_tokens,
        "completion_tokens": llm.total_completion_tokens,
        "wall_seconds": round(time.time() - t0, 1),
        "workspace": str(ws),
    }
    (ws / "run_report.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"[controller] report -> {ws / 'run_report.json'}")
    return result
