"""Reference inference client for BugTriage-Env."""

from __future__ import annotations

import json
import os
import re
import time
from typing import Any, Dict

import requests
from openai import OpenAI
from openai import APIConnectionError, APIStatusError, APITimeoutError


API_BASE_URL = os.environ["API_BASE_URL"]
MODEL_NAME = os.environ["MODEL_NAME"]
HF_TOKEN = os.environ["HF_TOKEN"]
ENV_URL = os.environ.get("ENV_URL", "http://localhost:7860")

client = OpenAI(base_url=API_BASE_URL, api_key=HF_TOKEN)

SYSTEM_PROMPT = """You are an expert software engineering lead who triages GitHub issues.
For each issue you receive, you must classify it with:
- severity: exactly one of "critical", "high", "medium", "low"
  - critical: system down, data loss, security breach
  - high: major feature broken, no workaround
  - medium: feature partially broken, workaround exists
  - low: minor issue, cosmetic, typo
- component: exactly one of "auth", "ui", "api", "database", "docs"
- is_reproducible: true if steps to reproduce are clear, false if vague
- is_duplicate: true if this seems like a previously reported issue
- duplicate_of: the issue ID it duplicates (e.g. "issue_007"), or null

Respond ONLY with a valid JSON object. No explanation. No markdown. Just JSON."""


def _normalize_env_url(env_url: str) -> str:
    """Normalize common local URL mistakes for the env endpoint."""
    normalized = env_url.strip().rstrip("/")
    if normalized.startswith("https://localhost") or normalized.startswith("https://127.0.0.1"):
        fixed = "http://" + normalized[len("https://") :]
        print(
            "[WARNING] ENV_URL uses HTTPS for a local server. "
            f"Switching to HTTP automatically: {fixed}",
        )
        return fixed
    return normalized


def _env_post(path: str, payload: Dict[str, Any]) -> requests.Response:
    """POST helper with actionable network diagnostics."""
    try:
        return requests.post(f"{ENV_URL}{path}", json=payload, timeout=30)
    except requests.RequestException as exc:
        raise RuntimeError(
            "Environment request failed. Ensure the FastAPI server is running and "
            f"ENV_URL is reachable ({ENV_URL}). Original error: {exc}",
        ) from exc


def _check_env_health() -> None:
    """Fail fast with a clear message when the local env server is unavailable."""
    try:
        resp = requests.get(f"{ENV_URL}/health", timeout=10)
        resp.raise_for_status()
        payload = resp.json()
        if payload.get("status") != "ok":
            raise RuntimeError(f"Unexpected /health payload: {payload}")
    except Exception as exc:
        raise RuntimeError(
            "Cannot reach environment health endpoint. "
            f"Start server with `uvicorn app:app --host 0.0.0.0 --port 7860` and "
            f"set ENV_URL correctly (current: {ENV_URL}). Details: {exc}",
        ) from exc


def _call_model(user_msg: str) -> str:
    """Call the model with better provider-side error messages."""
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg},
            ],
            max_tokens=200,
            temperature=0.0,
        )
    except APIStatusError as exc:
        raise RuntimeError(
            "Model API returned an error status. "
            f"status={exc.status_code}, response={exc.response}",
        ) from exc
    except (APIConnectionError, APITimeoutError) as exc:
        raise RuntimeError(
            "Model API connection failed. Check API_BASE_URL, MODEL_NAME, and HF_TOKEN. "
            f"Details: {exc}",
        ) from exc
    except Exception as exc:
        raise RuntimeError(f"Unexpected model call failure: {exc}") from exc

    return response.choices[0].message.content or ""


def parse_action(text: str) -> Dict[str, Any]:
    """Robust JSON extractor with fallback action."""
    try:
        parsed = json.loads(text.strip())
        if isinstance(parsed, dict):
            return parsed
    except Exception:
        pass

    block_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if block_match:
        try:
            parsed = json.loads(block_match.group(1))
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            pass

    obj_match = re.search(r"\{.*?\}", text, re.DOTALL)
    if obj_match:
        try:
            parsed = json.loads(obj_match.group())
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            pass

    print(f"  [WARNING] Could not parse LLM output: {text[:120]}")
    return {
        "severity": "medium",
        "component": "api",
        "is_reproducible": False,
        "is_duplicate": False,
        "duplicate_of": None,
    }


def run_episode(task_level: str) -> float:
    """Run one full episode and return final mean score."""
    print(f"\n{'=' * 50}")
    print(f"TASK LEVEL: {task_level.upper()}")
    print(f"{'=' * 50}")

    reset_resp = _env_post("/reset", {"task_level": task_level})
    reset_resp.raise_for_status()
    data = reset_resp.json()

    observation = data.get("observation")
    scores: list[float] = []

    while observation and not data.get("done", False):
        issue_title = observation["title"]
        issue_body = observation["body"]
        total = observation["total_issues"]
        idx = observation["index"] + 1

        print(f"\n  Issue {idx}/{total}: {issue_title[:70]}")

        user_msg = (
            f"Issue ID: {observation['issue_id']}\n"
            f"Title: {issue_title}\n\n"
            f"{issue_body}"
        )
        raw = _call_model(user_msg)
        action = parse_action(raw)
        print(
            "  Agent classified: "
            f"severity={action.get('severity')} component={action.get('component')} "
            f"duplicate={action.get('is_duplicate')}"
        )

        step_resp = _env_post("/step", action)
        step_resp.raise_for_status()
        data = step_resp.json()

        reward = float(data.get("reward", 0.0))
        scores.append(reward)
        info = data.get("info", {})
        print(f"  Score: {reward:.3f} | Breakdown: {info.get('field_scores', {})}")

        observation = data.get("observation")

    final_score = sum(scores) / len(scores) if scores else 0.0
    print(f"\n  FINAL SCORE [{task_level}]: {final_score:.4f}")
    return final_score


def main() -> None:
    global ENV_URL
    ENV_URL = _normalize_env_url(ENV_URL)

    start_time = time.time()
    results: Dict[str, float | None] = {}

    print("CONFIG")
    print(f"  ENV_URL      : {ENV_URL}")
    print(f"  API_BASE_URL : {API_BASE_URL}")
    print(f"  MODEL_NAME   : {MODEL_NAME}")
    print(f"  HF_TOKEN_SET : {bool(HF_TOKEN)}")

    _check_env_health()

    for task_level in ["easy", "medium", "hard"]:
        elapsed = time.time() - start_time
        if elapsed > 18 * 60:
            print(f"[WARNING] Approaching 20 minute limit. Skipping {task_level}.")
            results[task_level] = None
            continue

        try:
            score = run_episode(task_level)
            results[task_level] = score
        except Exception as exc:
            print(f"[ERROR] {task_level} failed: {exc}")
            results[task_level] = 0.0

    print(f"\n{'=' * 50}")
    print("FINAL RESULTS")
    print(f"{'=' * 50}")
    for level, score in results.items():
        status = f"{score:.4f}" if score is not None else "SKIPPED"
        print(f"  {level:10s}: {status}")

    completed = [score for score in results.values() if score is not None]
    if completed:
        print(f"  {'OVERALL':10s}: {sum(completed) / len(completed):.4f}")

    total_time = time.time() - start_time
    print(f"\nTotal runtime: {total_time / 60:.2f} minutes")


if __name__ == "__main__":
    main()
