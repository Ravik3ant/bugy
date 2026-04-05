"""Hackathon-compatible inference script for Bugy."""

from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, Optional

import requests
from openai import OpenAI


API_BASE_URL = os.getenv("API_BASE_URL", "https://router.huggingface.co/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "Qwen/Qwen2.5-72B-Instruct")
HF_TOKEN = os.getenv("HF_TOKEN")
LOCAL_IMAGE_NAME = os.getenv("LOCAL_IMAGE_NAME")

ENV_URL = os.getenv("ENV_URL", "http://localhost:7860").strip().rstrip("/")
TASK_NAME = os.getenv("TASK_NAME", "easy")
BENCHMARK = os.getenv("BENCHMARK", "bugy")
MAX_STEPS = int(os.getenv("MAX_STEPS", "10"))
TEMPERATURE = 0.0
MAX_TOKENS = 200

SYSTEM_PROMPT = """You are an expert software engineering lead who triages GitHub issues.
For each issue you receive, classify it with exactly these fields:
- severity: one of critical|high|medium|low
- component: one of auth|ui|api|database|docs
- is_reproducible: boolean
- is_duplicate: boolean
- duplicate_of: issue id string or null

Respond only with a JSON object and no additional text."""

_VALID_SEVERITY = {"critical", "high", "medium", "low"}
_VALID_COMPONENT = {"auth", "ui", "api", "database", "docs"}
_DEFAULT_ACTION: Dict[str, Any] = {
    "severity": "medium",
    "component": "api",
    "is_reproducible": False,
    "is_duplicate": False,
    "duplicate_of": None,
}


def log_start(task: str, env: str, model: str) -> None:
    print(f"[START] task={task} env={env} model={model}", flush=True)


def log_step(step: int, action: str, reward: float, done: bool, error: Optional[str]) -> None:
    done_val = str(done).lower()
    error_val = error if error else "null"
    print(
        f"[STEP] step={step} action={action} reward={reward:.2f} done={done_val} error={error_val}",
        flush=True,
    )


def log_end(success: bool, steps: int, score: float, rewards: list[float]) -> None:
    rewards_str = ",".join(f"{reward:.2f}" for reward in rewards)
    print(
        f"[END] success={str(success).lower()} steps={steps} score={score:.2f} rewards={rewards_str}",
        flush=True,
    )


def _extract_json_dict(text: str) -> Dict[str, Any]:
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

    obj_match = re.search(r"\{.*\}", text, re.DOTALL)
    if obj_match:
        try:
            parsed = json.loads(obj_match.group())
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            pass

    return dict(_DEFAULT_ACTION)


def _sanitize_action(raw_action: Dict[str, Any]) -> Dict[str, Any]:
    action = dict(_DEFAULT_ACTION)

    severity = str(raw_action.get("severity", action["severity"]))
    component = str(raw_action.get("component", action["component"]))
    is_reproducible = bool(raw_action.get("is_reproducible", action["is_reproducible"]))
    is_duplicate = bool(raw_action.get("is_duplicate", action["is_duplicate"]))
    duplicate_of = raw_action.get("duplicate_of")

    action["severity"] = severity if severity in _VALID_SEVERITY else _DEFAULT_ACTION["severity"]
    action["component"] = component if component in _VALID_COMPONENT else _DEFAULT_ACTION["component"]
    action["is_reproducible"] = is_reproducible
    action["is_duplicate"] = is_duplicate
    action["duplicate_of"] = str(duplicate_of) if duplicate_of is not None else None

    if not action["is_duplicate"]:
        action["duplicate_of"] = None

    return action


def _call_model(client: OpenAI, observation: Dict[str, Any]) -> Dict[str, Any]:
    issue_id = observation.get("issue_id", "")
    title = observation.get("title", "")
    body = observation.get("body", "")
    user_prompt = f"Issue ID: {issue_id}\nTitle: {title}\n\n{body}"

    completion = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )
    message = completion.choices[0].message.content or ""
    parsed = _extract_json_dict(message)
    return _sanitize_action(parsed)


def _post(path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    response = requests.post(f"{ENV_URL}{path}", json=payload, timeout=30)
    response.raise_for_status()
    data = response.json()
    return data if isinstance(data, dict) else {}


def main() -> None:
    rewards: list[float] = []
    steps_taken = 0
    score = 0.0
    success = False

    log_start(task=TASK_NAME, env=BENCHMARK, model=MODEL_NAME)

    try:
        if not HF_TOKEN:
            raise RuntimeError("HF_TOKEN is required")

        client = OpenAI(base_url=API_BASE_URL, api_key=HF_TOKEN)
        data = _post("/reset", {"task_level": TASK_NAME})
        done = bool(data.get("done", False))
        observation = data.get("observation")

        for step in range(1, MAX_STEPS + 1):
            if done or not observation:
                break

            action = _call_model(client, observation)
            action_str = json.dumps(action, separators=(",", ":"))

            data = _post("/step", action)
            reward = float(data.get("reward", 0.0) or 0.0)
            done = bool(data.get("done", False))
            info = data.get("info") if isinstance(data.get("info"), dict) else {}
            error = data.get("last_action_error") or info.get("error")

            rewards.append(reward)
            steps_taken = step
            log_step(step=step, action=action_str, reward=reward, done=done, error=error)

            observation = data.get("observation")

        score = sum(rewards) / len(rewards) if rewards else 0.0
        score = min(max(score, 0.0), 1.0)
        success = bool(done)

    except Exception:
        success = False

    finally:
        log_end(success=success, steps=steps_taken, score=score, rewards=rewards)


if __name__ == "__main__":
    main()
