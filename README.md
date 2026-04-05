---
title: BugTriage-Env
emoji: "🐞"
colorFrom: blue
colorTo: green
sdk: docker
pinned: false
---

# BugTriage-Env

An OpenEnv-compatible environment for evaluating how well LLM agents triage GitHub-style bug reports.

## What It Does

BugTriage-Env presents an agent with realistic issue reports and asks for a structured triage decision. The agent must classify severity, owning component, reproducibility, and duplicate status. The environment scores each prediction with partial credit, so models are rewarded for being directionally correct even when not perfectly accurate.

## Task Levels

| Task | Issues | Challenge | Reward |
|---|---:|---|---|
| easy | 1 | Clear, unambiguous issue; reproducible and non-duplicate | Float `0.0-1.0` for the issue |
| medium | 5 | Mixed clarity; no duplicates in the batch | Mean per-issue reward |
| hard | 10 | Mixed ambiguity with exactly 3 duplicate pairs included | Mean per-issue reward |

## Action Space

The agent sends a JSON action per issue:

```json
{
  "severity": "high",
  "component": "auth",
  "is_reproducible": true,
  "is_duplicate": false,
  "duplicate_of": null
}
```

Valid values:
- `severity`: `critical | high | medium | low`
- `component`: `auth | ui | api | database | docs`
- `is_reproducible`: boolean
- `is_duplicate`: boolean
- `duplicate_of`: issue id string or `null`

## Observation Space

The environment returns one issue at a time:

```json
{
  "issue_id": "issue_014",
  "title": "Admin panel stuck in full-screen modal, cannot close",
  "body": "Opening user permissions modal traps focus and hides close button...",
  "index": 0,
  "total_issues": 10
}
```

## Reward Function

Each step returns a reward in `0.0-1.0`:
- `severity`: weight `0.30` with distance-based partial credit
- `component`: weight `0.30` exact match only
- `is_reproducible`: weight `0.20` exact match
- `is_duplicate`: weight `0.20` (base `0.15` for correct boolean, plus `0.05` if `duplicate_of` id is correct when duplicate is true)

Episode score is the arithmetic mean of per-issue rewards.

## Local Setup

Create and activate a virtual environment first, then install dependencies.

```bash
# from project root
python3 -m venv .venv

# bash/zsh
source .venv/bin/activate

# fish
# source .venv/bin/activate.fish

pip install fastapi==0.110.0 uvicorn==0.27.0 pydantic==2.6.0 openai==1.12.0 requests==2.31.0
# or: pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 7860
```

Health check:

```bash
python -c "import requests; print(requests.get('http://localhost:7860/health', timeout=5).json())"
```

## Run Inference

Run inference in a second terminal while the FastAPI server is still running.

```bash
export API_BASE_URL="https://router.huggingface.co/v1"
export MODEL_NAME="meta-llama/Llama-3.1-8B-Instruct"
export HF_TOKEN="your_api_token"
export ENV_URL="http://localhost:7860"
python inference.py
```

Important: `ENV_URL` must be `http://...` (not `https://...`) for local Uvicorn.

## Docker Setup

```bash
docker build -t bugtriage-env .
docker run -p 7860:7860 bugtriage-env
```

## Podman Setup

```bash
podman build -t bugtriage-env .
podman run --rm -p 7860:7860 bugtriage-env
```

Quick container health check:

```bash
python -c "import requests; print(requests.get('http://localhost:7860/health', timeout=5).json())"
```

## API Endpoints

- `POST /reset` with body `{ "task_level": "easy|medium|hard" }`
- `POST /step` with action JSON
- `GET /state`
- `GET /health`
- `GET /`

## Troubleshooting

- `Connection refused` on `/reset`: make sure `uvicorn` is running on port `7860`.
- `SSL record layer failure` or `Invalid HTTP request received`: use `ENV_URL=http://localhost:7860` (not HTTPS).
- `Connection error` during issue classification: your model endpoint (`API_BASE_URL`/`HF_TOKEN`/`MODEL_NAME`) is failing, not the env.

## Open Source Use Case: Your Own GitHub Repo

You can adapt this environment to your project by replacing `issues.py` with issues exported from your own repository and adding your own ground-truth labels. This lets you benchmark different LLMs on your actual bug triage patterns, compare prompt strategies, and track model quality over time before integrating automation into your engineering workflow.
