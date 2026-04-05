"""FastAPI app exposing BugTriage environment endpoints."""

from __future__ import annotations

from typing import Any, Dict

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from environment import BugTriageEnv


app = FastAPI(title="BugTriage-Env", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

env = BugTriageEnv()


@app.get("/health")
def health() -> Dict[str, str]:
    print("[GET] /health")
    return {"status": "ok"}


@app.get("/")
def root() -> Dict[str, str]:
    print("[GET] /")
    return {"name": "BugTriage-Env", "status": "ready", "version": "1.0"}


@app.post("/reset")
def reset(body: Dict[str, Any] | None = None) -> Dict[str, Any]:
    print(f"[POST] /reset body={body}")
    payload = body or {}
    task_level = payload.get("task_level", "easy")
    try:
        return env.reset(task_level=task_level)
    except Exception as exc:
        return {
            "observation": None,
            "state": env.state(),
            "done": False,
            "error": f"reset failed: {str(exc)}",
        }


@app.post("/step")
def step(action: Dict[str, Any]) -> Dict[str, Any]:
    print(f"[POST] /step action={action}")
    try:
        return env.step(action)
    except Exception as exc:
        return {
            "observation": None,
            "reward": 0.0,
            "done": False,
            "info": {"error": f"step failed: {str(exc)}"},
        }


@app.get("/state")
def state() -> Dict[str, Any]:
    print("[GET] /state")
    try:
        return env.state()
    except Exception as exc:
        return {
            "task_level": "",
            "step_count": 0,
            "max_steps": 0,
            "current_issue_index": 0,
            "total_issues": 0,
            "cumulative_reward": 0.0,
            "episode_done": False,
            "score_breakdown": [],
            "error": f"state failed: {str(exc)}",
        }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=7860)
