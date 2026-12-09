"""One model client, stdlib only, shared by every arm.

All arms must run the same model with the same settings -- the experiment varies
the *scaffolding*, never the model. The id is pinned here and echoed into every
result row, because a benchmark that does not survive a model change is a press
release.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

API = "https://api.mistral.ai/v1/chat/completions"


class _ThinkingBudget(Exception):
    """The model wrote only reasoning parts: thinking ate the completion budget.

    GLM reasons before it writes, and reasoning counts against max_tokens --
    the request did not fail, it just spent everything before arriving at the
    text. Retryable with a larger budget.
    """

    def __init__(self, usage: dict):
        super().__init__(str(usage))
        self.usage = usage
# PO directive (2026-12-09): DeepSeek V4.1 Flash on max thinking for every
# surface. Recorded rows keep the model id they ran with (zai-glm-5-3); new
# runs default here. The v16 note stands: mistral-large-4-0 sensing measured
# strictly worse (-13% recall, +38% cost) than GLM 5.3 — runs/E1v16_structural.
DEFAULT_MODEL = os.environ.get("BENCH_MODEL", "deepseek-v4-1-flash-1017")
SENSING_MODEL = os.environ.get("BENCH_SENSING_MODEL", "deepseek-v4-1-flash-1017")


def available() -> bool:
    return bool(os.environ.get("MISTRAL_API_KEY"))


def chat(prompt: str, system: str = "", temperature: float = 0.0, timeout: int = 420,
         max_tokens: int = 6000, sensing: bool = False) -> tuple[str, int]:
    """Returns (text, total_tokens). Raises on transport or API errors."""
    key = os.environ.get("MISTRAL_API_KEY")
    if not key:
        raise RuntimeError("MISTRAL_API_KEY not set")
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    req = urllib.request.Request(
        API,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    last: Exception | None = None
    for attempt, budget in enumerate([max_tokens, max_tokens * 2, max_tokens * 4,
                                      max_tokens * 8, max_tokens * 16]):
        try:
            req.data = json.dumps(
                {
                    "model": SENSING_MODEL if sensing else DEFAULT_MODEL,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": budget,
                    # Mistral chat API: the field pydantic-ai exposes as
                    # `thinking` is `reasoning_effort` on the wire (sending
                    # `thinking` here is 422 extra_forbidden, live 2026-12-09).
                    "reasoning_effort": "max",
                }
            ).encode()
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read())
            text = data["choices"][0]["message"]["content"]
            # GLM returns content as a parts list (thinking, then text);
            # deepseek returns a plain string. Both must land as one string,
            # else every downstream JSON regex silently breaks.
            if isinstance(text, list):
                text = "".join(part.get("text", "") for part in text
                               if isinstance(part, dict) and part.get("type") == "text")
                if not text.strip():
                    raise _ThinkingBudget(data.get("usage", {}))
            return text, int(data.get("usage", {}).get("total_tokens", 0))
        except _ThinkingBudget as exc:
            last = exc
            continue  # reasoning-only response: retry once at the doubled budget
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError,
                ConnectionError, OSError, KeyError) as exc:
            last = exc
            time.sleep(1.5 * (attempt + 1))
    if isinstance(last, _ThinkingBudget):
        raise RuntimeError(
            f"reasoning consumed {last.usage.get('completion_tokens', '?')} of "
            f"{max_tokens * 16} completion tokens with no text part -- this case "
            f"needs a bigger budget or a shorter prompt")
    raise RuntimeError(f"model call failed: {last}")
