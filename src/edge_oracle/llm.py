"""Optional bring-your-own-key LLM suggestions (off by default).

Only runs with ``--llm``. Sends the story text plus the titles of the
deterministic cases (so the model can avoid repeating them). Nothing else
(no code, no .feature file, no file paths) is sent. Keys come only from
environment variables and are never logged or written to disk.
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from collections.abc import Callable
from typing import Any
from urllib.parse import urlparse

from edge_oracle.engine import risk_label, similar
from edge_oracle.models import CATEGORY_ORDER, EdgeCase, StoryModel

DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-5-5"
DEFAULT_OPENAI_MODEL = "gpt-4o-mini"
DEFAULT_OLLAMA_MODEL = "llama3.1"
TIMEOUT_S = 60
MAX_STORY_CHARS = 12_000
MAX_LLM_CASES = 15

Transport = Callable[[str, dict[str, str], bytes], dict[str, Any]]


class LLMError(RuntimeError):
    """Raised when the optional LLM step cannot run."""


SYSTEM_PROMPT = (
    "You are a senior QA analyst. Given a user story and a list of edge cases that were already "
    "generated, suggest ADDITIONAL edge cases that are specific to this story's domain and are NOT "
    "already in the list. Reply with ONLY a JSON array (no prose) of at most {max} objects with keys: "
    "title, category (one of: {cats}), given, when, then, likelihood (1-3), impact (1-3)."
)


def detect_provider(preferred: str | None = None) -> str:
    if preferred:
        return preferred
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.environ.get("OPENAI_API_KEY"):
        return "openai"
    if os.environ.get("OLLAMA_HOST"):
        return "ollama"
    raise LLMError("--llm needs ANTHROPIC_API_KEY, OPENAI_API_KEY (+ optional OPENAI_BASE_URL) or OLLAMA_HOST")


def _require_https(url: str) -> None:
    parsed = urlparse(url)
    local = parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    if parsed.scheme != "https" and not (parsed.scheme == "http" and local):
        raise LLMError(f"refusing non-HTTPS endpoint for a remote provider: {parsed.scheme}://{parsed.hostname}")


def _http_post(url: str, headers: dict[str, str], body: bytes) -> dict[str, Any]:
    if urlparse(url).scheme not in {"https", "http"}:
        raise LLMError("only http(s) endpoints are supported")
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")  # noqa: S310 (scheme checked above)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:  # noqa: S310
            return json.loads(resp.read(2_000_000).decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise LLMError(f"provider returned HTTP {exc.code}") from None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise LLMError(f"provider request failed: {exc.__class__.__name__}") from None


def build_prompt(model: StoryModel, existing: list[EdgeCase]) -> str:
    titles = "\n".join(f"- {c.title}" for c in existing[:150])
    return f"USER STORY:\n{model.text[:MAX_STORY_CHARS]}\n\nALREADY GENERATED:\n{titles}\n"


def describe_request(provider: str, model: StoryModel, existing: list[EdgeCase]) -> str:
    """Human-readable note (for stderr) of exactly what will be sent."""
    host = endpoint(provider)[0]
    return (
        f"edge-oracle --llm: sending the story text ({min(len(model.text), MAX_STORY_CHARS)} chars) and "
        f"{min(len(existing), 150)} generated case titles to {provider} at {urlparse(host).hostname}. "
        "No code, .feature content or file paths are sent."
    )


def endpoint(provider: str) -> tuple[str, str]:
    model_name = os.environ.get("EDGE_ORACLE_MODEL", "")
    if provider == "anthropic":
        return "https://api.anthropic.com/v1/messages", model_name or DEFAULT_ANTHROPIC_MODEL
    if provider == "openai":
        base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        return f"{base}/chat/completions", model_name or DEFAULT_OPENAI_MODEL
    if provider == "ollama":
        host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
        if not host.startswith("http"):
            host = "http://" + host
        return f"{host}/api/chat", model_name or DEFAULT_OLLAMA_MODEL
    raise LLMError(f"unknown provider {provider!r}")


def call_llm(provider: str, prompt: str, transport: Transport | None = None) -> str:
    url, model_name = endpoint(provider)
    if provider != "ollama":
        _require_https(url)
    system = SYSTEM_PROMPT.format(max=MAX_LLM_CASES, cats=", ".join(CATEGORY_ORDER))
    post = transport or _http_post
    if provider == "anthropic":
        key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not key:
            raise LLMError("ANTHROPIC_API_KEY is not set")
        body = {"model": model_name, "max_tokens": 2000, "system": system, "messages": [{"role": "user", "content": prompt}]}
        headers = {"content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"}
        data = post(url, headers, json.dumps(body).encode())
        return "".join(b.get("text", "") for b in data.get("content", []) if isinstance(b, dict))
    if provider == "openai":
        key = os.environ.get("OPENAI_API_KEY", "")
        if not key:
            raise LLMError("OPENAI_API_KEY is not set")
        body = {"model": model_name, "temperature": 0, "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]}
        headers = {"content-type": "application/json", "authorization": f"Bearer {key}"}
        data = post(url, headers, json.dumps(body).encode())
        return str(data.get("choices", [{}])[0].get("message", {}).get("content", ""))
    body = {"model": model_name, "stream": False, "options": {"temperature": 0}, "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]}
    data = post(url, {"content-type": "application/json"}, json.dumps(body).encode())
    return str(data.get("message", {}).get("content", ""))


def parse_suggestions(raw: str) -> list[dict[str, Any]]:
    """Extract the first JSON array from a model reply. Never evaluates code."""
    m = re.search(r"\[.*\]", raw, re.S)
    if not m:
        return []
    try:
        data = json.loads(m.group(0))
    except json.JSONDecodeError:
        return []
    return [d for d in data if isinstance(d, dict) and d.get("title")][:MAX_LLM_CASES]


def _clamp(v: Any) -> int:
    try:
        return max(1, min(3, int(v)))
    except (TypeError, ValueError):
        return 2


def to_cases(items: list[dict[str, Any]], existing: list[EdgeCase]) -> list[EdgeCase]:
    """Convert suggestions to EdgeCases, dropping ones similar to existing titles."""
    out: list[EdgeCase] = []
    titles = [c.title for c in existing]
    for i, item in enumerate(items):
        title = str(item.get("title", "")).strip()[:200]
        if not title or any(similar(title, t) for t in titles):
            continue
        cat = str(item.get("category", "")).strip().lower()
        if cat not in CATEGORY_ORDER:
            cat = "business-rules"
        lk, im = _clamp(item.get("likelihood")), _clamp(item.get("impact"))
        words = re.findall(r"[a-z]{4,}", title.lower())[:6]
        out.append(
            EdgeCase(
                key=f"llm:{i}",
                category=cat,
                title=title,
                given=str(item.get("given", ""))[:300],
                when=str(item.get("when", ""))[:300],
                then=str(item.get("then", ""))[:300],
                likelihood=lk,
                impact=im,
                risk=lk * im,
                risk_label=risk_label(lk * im, im),
                tags=["llm-suggested"],
                signals=words,
                source="llm",
                pack="llm",
            )
        )
        titles.append(title)
    return out


def suggest(model: StoryModel, existing: list[EdgeCase], provider: str, transport: Transport | None = None) -> list[EdgeCase]:
    raw = call_llm(provider, build_prompt(model, existing), transport)
    return to_cases(parse_suggestions(raw), existing)
