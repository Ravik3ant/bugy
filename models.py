"""Pydantic models for BugTriage environment requests and responses."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TriageAction(BaseModel):
    severity: str = Field(description='"critical" | "high" | "medium" | "low"')
    component: str = Field(description='"auth" | "ui" | "api" | "database" | "docs"')
    is_reproducible: bool
    is_duplicate: bool
    duplicate_of: Optional[str] = None


class IssueObservation(BaseModel):
    issue_id: str
    title: str
    body: str
    index: int
    total_issues: int


class StepResult(BaseModel):
    observation: Optional[IssueObservation]
    reward: float
    done: bool
    info: Dict[str, Any]


class EnvState(BaseModel):
    task_level: str
    step_count: int
    max_steps: int
    current_issue_index: int
    total_issues: int
    cumulative_reward: float
    episode_done: bool
    score_breakdown: List[Dict[str, Any]]
