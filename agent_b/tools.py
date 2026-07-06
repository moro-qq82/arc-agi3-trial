# -*- coding: utf-8 -*-
"""コーディングエージェントに与えるツール群（OpenAI tools 形式）と実行器。

ファイル操作は workspace 内に制限。ゲームへの直接アクセスは与えず、
run_command から arc_client.py / execute_plan.py 経由でのみ可能（論文と同じく
「直接アクセスは可能だが plan executor を使え」という規律をプロンプトで課す）。
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from agent_b.workspace import PROTECTED

TOOLS_SPEC = [
    {"type": "function", "function": {
        "name": "list_files",
        "description": "List files in the workspace.",
        "parameters": {"type": "object", "properties": {}},
    }},
    {"type": "function", "function": {
        "name": "read_file",
        "description": "Read a text file in the workspace. Large files are truncated.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string"},
            "offset": {"type": "integer", "description": "start line (1-based, optional)"},
            "limit": {"type": "integer", "description": "max lines (optional)"},
        }, "required": ["path"]},
    }},
    {"type": "function", "function": {
        "name": "write_file",
        "description": "Create or overwrite a text file in the workspace.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string"},
            "content": {"type": "string"},
        }, "required": ["path", "content"]},
    }},
    {"type": "function", "function": {
        "name": "replace_in_file",
        "description": "Replace an exact unique substring in a file (surgical edit).",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string"},
            "old": {"type": "string"},
            "new": {"type": "string"},
        }, "required": ["path", "old", "new"]},
    }},
    {"type": "function", "function": {
        "name": "run_command",
        "description": ("Run a shell command in the workspace (mainly `python3 ...`). "
                        "Use it to run verify_world_model.py, verify_planner.py, "
                        "execute_plan.py, or ad-hoc analysis. Output is truncated."),
        "parameters": {"type": "object", "properties": {
            "cmd": {"type": "string"},
        }, "required": ["cmd"]},
    }},
]


def _truncate(s: str, limit: int) -> str:
    if len(s) <= limit:
        return s
    return s[:limit] + f"\n... [truncated, {len(s)} chars total]"


class ToolExecutor:
    def __init__(self, workspace: Path, output_limit: int = 6000,
                 run_timeout: float = 120.0, env: dict | None = None):
        self.ws = workspace.resolve()
        self.output_limit = output_limit
        self.run_timeout = run_timeout
        self.env = env

    def _resolve(self, path: str) -> Path:
        p = (self.ws / path).resolve()
        if not str(p).startswith(str(self.ws)):
            raise ValueError(f"path escapes workspace: {path}")
        return p

    def execute(self, name: str, args: dict) -> str:
        try:
            fn = getattr(self, f"t_{name}", None)
            if fn is None:
                return f"ERROR: unknown tool {name}"
            return fn(**args)
        except Exception as e:
            return f"ERROR: {type(e).__name__}: {e}"

    def t_list_files(self) -> str:
        out = []
        for p in sorted(self.ws.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts:
                rel = p.relative_to(self.ws)
                tag = " (protected)" if p.name in PROTECTED else ""
                out.append(f"{rel} [{p.stat().st_size}B]{tag}")
        return "\n".join(out) or "(empty)"

    def t_read_file(self, path: str, offset: int = 1, limit: int = 400) -> str:
        p = self._resolve(path)
        if not p.exists():
            return f"ERROR: {path} not found"
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        sel = lines[max(0, offset - 1): max(0, offset - 1) + limit]
        body = "\n".join(sel)  # 行番号は付けない（モデルが番号ごとコピーする事故防止）
        note = f"\n... ({len(lines)} lines total)" if len(lines) > offset - 1 + limit else ""
        return _truncate(body + note, self.output_limit)

    def t_write_file(self, path: str, content: str) -> str:
        p = self._resolve(path)
        if p.name in PROTECTED:
            return f"ERROR: {p.name} is protected infrastructure — do not modify it."
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"wrote {path} ({len(content)} chars)"

    def t_replace_in_file(self, path: str, old: str, new: str) -> str:
        p = self._resolve(path)
        if p.name in PROTECTED:
            return f"ERROR: {p.name} is protected infrastructure — do not modify it."
        if not p.exists():
            return f"ERROR: {path} not found"
        text = p.read_text(encoding="utf-8")
        n = text.count(old)
        if n == 0:
            return "ERROR: old string not found"
        if n > 1:
            return f"ERROR: old string occurs {n} times — provide a unique context."
        p.write_text(text.replace(old, new, 1), encoding="utf-8")
        return f"edited {path}"

    def t_run_command(self, cmd: str) -> str:
        try:
            r = subprocess.run(
                cmd, shell=True, cwd=self.ws, env=self.env,
                capture_output=True, text=True, timeout=self.run_timeout,
            )
        except subprocess.TimeoutExpired:
            return f"ERROR: command timed out after {self.run_timeout}s"
        out = (r.stdout or "") + (("\n[stderr]\n" + r.stderr) if r.stderr else "")
        return _truncate(f"[exit {r.returncode}]\n{out}", self.output_limit)
