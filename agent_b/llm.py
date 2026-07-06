# -*- coding: utf-8 -*-
"""OpenAI互換 chat.completions クライアント（tool calling 対応）+ Mock。

vLLM 想定。モデル切替は config の model 名変更のみ。
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request


class ContextLengthError(RuntimeError):
    """プロンプトがモデルの文脈長を超過（リトライ無意味、間引きが必要）。"""


class LLMClient:
    def __init__(self, base_url: str, api_key: str, model: str,
                 temperature: float = 0.3, max_tokens: int = 4096,
                 timeout: float = 600.0):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.total_prompt_tokens = 0
        self.total_completion_tokens = 0
        self.calls = 0

    def chat(self, messages: list[dict], tools: list[dict] | None = None,
             retries: int = 3) -> dict:
        """assistant メッセージ dict（content / tool_calls）を返す。"""
        payload: dict = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        last_err: Exception | None = None
        for attempt in range(retries):
            try:
                req = urllib.request.Request(
                    self.base_url + "/chat/completions",
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json",
                             "Authorization": f"Bearer {self.api_key}"},
                )
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    resp = json.loads(r.read().decode("utf-8"))
                usage = resp.get("usage") or {}
                self.total_prompt_tokens += usage.get("prompt_tokens", 0)
                self.total_completion_tokens += usage.get("completion_tokens", 0)
                self.calls += 1
                return resp["choices"][0]["message"]
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", "replace")[:500]
                if e.code == 400 and ("maximum context length" in body
                                      or "input_tokens" in body):
                    raise ContextLengthError(body)  # 同一ペイロード再送は無意味
                last_err = RuntimeError(f"HTTP {e.code}: {body}")
            except Exception as e:  # 接続断・タイムアウト等
                last_err = e
            time.sleep(2.0 * (attempt + 1))
        raise RuntimeError(f"LLM request failed after {retries} tries: {last_err}")


class MockLLM:
    """GPUなしでパイプラインを疎通確認するための決め打ち応答。

    シナリオ: NOTES確認 → 実ゲームを数手探索 → 検証器実行 → 終了報告。
    """

    def __init__(self, *a, **kw):
        self.calls = 0
        self.total_prompt_tokens = 0
        self.total_completion_tokens = 0
        self.model = "mock"
        self._script = [
            ("run_command", {"cmd": "python3 -c \"import arc_client,helpers; "
                             "o=arc_client.get_obs(); "
                             "print(o['state'], o['levels_completed'], o['available_actions']); "
                             "print(helpers.summarize_objects(o['frame']))\""}),
            ("run_command", {"cmd": "python3 -c \"import arc_client; "
                             "print(arc_client.act(1).get('action_count'))\""}),
            ("run_command", {"cmd": "python3 verify_world_model.py"}),
            ("read_file", {"path": "verification_report.txt"}),
        ]

    def chat(self, messages, tools=None, retries=3):
        self.calls += 1
        idx = self.calls - 1
        if idx < len(self._script):
            name, args = self._script[idx]
            return {
                "role": "assistant",
                "content": None,
                "tool_calls": [{
                    "id": f"mock{idx}",
                    "type": "function",
                    "function": {"name": name, "arguments": json.dumps(args)},
                }],
            }
        return {"role": "assistant",
                "content": "Mock run complete: pipeline (server/tools/verifier) is wired up."}
