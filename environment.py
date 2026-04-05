"""Core deterministic environment for GitHub issue triage tasks."""

from __future__ import annotations

import random
from typing import Any, Dict, List

from issues import ISSUES
from models import EnvState, IssueObservation, StepResult, TriageAction


class BugTriageEnv:
    VALID_SEVERITIES = ["critical", "high", "medium", "low"]
    VALID_COMPONENTS = ["auth", "ui", "api", "database", "docs"]

    FIELD_WEIGHTS = {
        "severity": 0.30,
        "component": 0.30,
        "is_reproducible": 0.20,
        "is_duplicate": 0.20,
    }

    def __init__(self) -> None:
        self.task_level: str = ""
        self.current_batch: List[dict] = []
        self.current_issue_index: int = 0
        self.step_count: int = 0
        self.max_steps: int = 0
        self.cumulative_reward: float = 0.0
        self.score_breakdown: List[Dict[str, Any]] = []
        self.episode_done: bool = False

    def reset(self, task_level: str = "easy") -> Dict[str, Any]:
        if task_level not in {"easy", "medium", "hard"}:
            task_level = "easy"

        self.task_level = task_level
        self.current_batch = self._select_batch(task_level)
        self.current_issue_index = 0
        self.step_count = 0
        self.max_steps = len(self.current_batch)
        self.cumulative_reward = 0.0
        self.score_breakdown = []
        self.episode_done = False

        observation = None
        if self.current_batch:
            observation = self._get_observation(self.current_batch[0])

        return {
            "observation": observation,
            "state": self.state(),
            "done": self.episode_done,
        }

    def step(self, action: dict) -> Dict[str, Any]:
        if not self.current_batch:
            result = StepResult(
                observation=None,
                reward=0.0,
                done=True,
                info={"error": "environment not reset"},
            )
            return result.model_dump(mode="json")

        if self.episode_done:
            result = StepResult(
                observation=None,
                reward=0.0,
                done=True,
                info={
                    "message": "episode already completed",
                    "final_score": self._final_score(),
                },
            )
            return result.model_dump(mode="json")

        validation_error = self._validate_action(action)
        if validation_error:
            result = StepResult(
                observation=self._get_observation(self.current_batch[self.current_issue_index]),
                reward=0.0,
                done=False,
                info=validation_error,
            )
            return result.model_dump(mode="json")

        triage_action = TriageAction(**action)
        current_issue = self.current_batch[self.current_issue_index]
        ground_truth = current_issue["labels"]

        score = self._score_action(triage_action.model_dump(mode="json"), ground_truth)
        reward = float(score["total"])

        self.step_count += 1
        self.cumulative_reward = round(self.cumulative_reward + reward, 4)

        issue_score_record = {
            "issue_id": current_issue["id"],
            "predicted": triage_action.model_dump(mode="json"),
            "ground_truth": ground_truth,
            "field_scores": score["field_scores"],
            "reward": reward,
        }
        self.score_breakdown.append(issue_score_record)

        self.current_issue_index += 1
        if self.current_issue_index >= len(self.current_batch):
            self.episode_done = True
            observation = None
        else:
            observation = self._get_observation(self.current_batch[self.current_issue_index])

        info: Dict[str, Any] = {
            "field_scores": score["field_scores"],
            "issue_id": current_issue["id"],
            "step": self.step_count,
            "max_steps": self.max_steps,
            "cumulative_reward": self.cumulative_reward,
        }
        if self.episode_done:
            info["final_score"] = self._final_score()

        result = StepResult(
            observation=IssueObservation(**observation) if observation else None,
            reward=reward,
            done=self.episode_done,
            info=info,
        )
        return result.model_dump(mode="json")

    def state(self) -> Dict[str, Any]:
        state = EnvState(
            task_level=self.task_level,
            step_count=self.step_count,
            max_steps=self.max_steps,
            current_issue_index=self.current_issue_index,
            total_issues=len(self.current_batch),
            cumulative_reward=round(self.cumulative_reward, 4),
            episode_done=self.episode_done,
            score_breakdown=self.score_breakdown,
        )
        return state.model_dump(mode="json")

    def _select_batch(self, task_level: str) -> List[dict]:
        duplicate_issues = [issue for issue in ISSUES if issue["labels"]["is_duplicate"]]
        non_duplicate_issues = [issue for issue in ISSUES if not issue["labels"]["is_duplicate"]]

        easy_candidates = [
            issue
            for issue in non_duplicate_issues
            if issue["labels"]["is_reproducible"]
            and self._is_clear_issue(issue)
        ]

        medium_candidates = [
            issue
            for issue in non_duplicate_issues
            if issue["id"] not in {"issue_001"}
        ]

        rng = random.Random(42)

        if task_level == "easy":
            batch = easy_candidates[:1]
        elif task_level == "medium":
            batch = self._build_medium_batch(medium_candidates)
        else:
            batch = self._build_hard_batch(non_duplicate_issues, duplicate_issues)

        rng.shuffle(batch)
        return batch

    def _build_medium_batch(self, candidates: List[dict]) -> List[dict]:
        clear = [i for i in candidates if self._is_clear_issue(i)]
        ambiguous = [i for i in candidates if not self._is_clear_issue(i)]

        rng = random.Random(42)
        rng.shuffle(clear)
        rng.shuffle(ambiguous)

        batch = clear[:3] + ambiguous[:2]
        return batch[:5]

    def _build_hard_batch(self, non_duplicate: List[dict], duplicates: List[dict]) -> List[dict]:
        duplicate_pairs = [
            (dup, self._find_issue_by_id(dup["labels"]["duplicate_of"]))
            for dup in duplicates
            if dup["labels"]["duplicate_of"] is not None
        ]

        selected_pairs: List[tuple[dict, dict]] = []
        used_targets: set[str] = set()
        for dup, target in duplicate_pairs:
            if target is None:
                continue
            target_id = target["id"]
            if target_id in used_targets:
                continue
            selected_pairs.append((dup, target))
            used_targets.add(target_id)
            if len(selected_pairs) == 3:
                break

        pair_issue_ids = {
            issue["id"] for pair in selected_pairs for issue in pair
        }
        pool = [issue for issue in non_duplicate if issue["id"] not in pair_issue_ids]

        rng = random.Random(42)
        rng.shuffle(pool)

        batch = [issue for pair in selected_pairs for issue in pair]
        batch.extend(pool[:4])
        return batch[:10]

    def _get_observation(self, issue: dict) -> Dict[str, Any]:
        obs = IssueObservation(
            issue_id=issue["id"],
            title=issue["title"],
            body=issue["body"],
            index=self.current_issue_index,
            total_issues=len(self.current_batch),
        )
        return obs.model_dump(mode="json")

    def _score_action(self, action: dict, ground_truth: dict) -> Dict[str, Any]:
        scores: Dict[str, float] = {}

        severity_order = ["critical", "high", "medium", "low"]
        pred_idx = severity_order.index(action["severity"])
        true_idx = severity_order.index(ground_truth["severity"])
        diff = abs(pred_idx - true_idx)
        severity_score = [1.0, 0.5, 0.25, 0.0][diff]
        scores["severity"] = round(
            severity_score * self.FIELD_WEIGHTS["severity"],
            4,
        )

        scores["component"] = (
            self.FIELD_WEIGHTS["component"]
            if action["component"] == ground_truth["component"]
            else 0.0
        )

        scores["is_reproducible"] = (
            self.FIELD_WEIGHTS["is_reproducible"]
            if action["is_reproducible"] == ground_truth["is_reproducible"]
            else 0.0
        )

        if action["is_duplicate"] == ground_truth["is_duplicate"]:
            dup_score = 0.15
            if (
                ground_truth["is_duplicate"]
                and action.get("duplicate_of") == ground_truth["duplicate_of"]
            ):
                dup_score = 0.20
            scores["is_duplicate"] = dup_score
        else:
            scores["is_duplicate"] = 0.0

        total = float(sum(scores.values()))
        return {
            "field_scores": scores,
            "total": round(total, 4),
        }

    def _validate_action(self, action: dict) -> Dict[str, Any] | None:
        if not isinstance(action, dict):
            return {
                "error": "invalid action",
                "valid_values": {
                    "severity": self.VALID_SEVERITIES,
                    "component": self.VALID_COMPONENTS,
                    "is_reproducible": [True, False],
                    "is_duplicate": [True, False],
                    "duplicate_of": "issue id string or null",
                },
            }

        required = ["severity", "component", "is_reproducible", "is_duplicate"]
        for field in required:
            if field not in action:
                return {
                    "error": "invalid action",
                    "message": f"missing required field: {field}",
                    "valid_values": {
                        "severity": self.VALID_SEVERITIES,
                        "component": self.VALID_COMPONENTS,
                        "is_reproducible": [True, False],
                        "is_duplicate": [True, False],
                        "duplicate_of": "issue id string or null",
                    },
                }

        if action["severity"] not in self.VALID_SEVERITIES:
            return {
                "error": "invalid action",
                "valid_values": {
                    "severity": self.VALID_SEVERITIES,
                    "component": self.VALID_COMPONENTS,
                    "is_reproducible": [True, False],
                    "is_duplicate": [True, False],
                    "duplicate_of": "issue id string or null",
                },
            }
        if action["component"] not in self.VALID_COMPONENTS:
            return {
                "error": "invalid action",
                "valid_values": {
                    "severity": self.VALID_SEVERITIES,
                    "component": self.VALID_COMPONENTS,
                    "is_reproducible": [True, False],
                    "is_duplicate": [True, False],
                    "duplicate_of": "issue id string or null",
                },
            }
        if not isinstance(action["is_reproducible"], bool):
            return {
                "error": "invalid action",
                "valid_values": {
                    "severity": self.VALID_SEVERITIES,
                    "component": self.VALID_COMPONENTS,
                    "is_reproducible": [True, False],
                    "is_duplicate": [True, False],
                    "duplicate_of": "issue id string or null",
                },
            }
        if not isinstance(action["is_duplicate"], bool):
            return {
                "error": "invalid action",
                "valid_values": {
                    "severity": self.VALID_SEVERITIES,
                    "component": self.VALID_COMPONENTS,
                    "is_reproducible": [True, False],
                    "is_duplicate": [True, False],
                    "duplicate_of": "issue id string or null",
                },
            }
        if "duplicate_of" in action and action["duplicate_of"] is not None and not isinstance(
            action["duplicate_of"],
            str,
        ):
            return {
                "error": "invalid action",
                "valid_values": {
                    "severity": self.VALID_SEVERITIES,
                    "component": self.VALID_COMPONENTS,
                    "is_reproducible": [True, False],
                    "is_duplicate": [True, False],
                    "duplicate_of": "issue id string or null",
                },
            }

        return None

    def _find_issue_by_id(self, issue_id: str) -> dict | None:
        for issue in ISSUES:
            if issue["id"] == issue_id:
                return issue
        return None

    def _is_clear_issue(self, issue: dict) -> bool:
        text = (issue["title"] + " " + issue["body"]).lower()
        vague_markers = [
            "sometimes",
            "not sure",
            "maybe",
            "might",
            "random",
            "could be",
        ]
        if any(marker in text for marker in vague_markers):
            return False
        return True

    def _final_score(self) -> float:
        if not self.score_breakdown:
            return 0.0
        mean_score = sum(item["reward"] for item in self.score_breakdown) / len(
            self.score_breakdown,
        )
        return round(float(mean_score), 4)
