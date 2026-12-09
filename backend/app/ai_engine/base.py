"""Abstract provider contracts for Root Cause Analysis."""

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass(slots=True)
class RCAResult:
    """Structured diagnostic output returned by any RCA analyzer."""

    provider_used: str
    model_name: str
    summary: str
    probable_root_cause: str
    confirmed_findings: list[dict[str, Any]] = field(default_factory=list)
    ai_hypotheses: list[dict[str, Any]] = field(default_factory=list)
    affected_files: list[dict[str, Any]] = field(default_factory=list)
    affected_services: list[str] = field(default_factory=list)
    possible_consequences: list[str] = field(default_factory=list)
    recommended_solution: str = ""
    alternative_explanations: list[str] = field(default_factory=list)
    confidence_score: float = 0.5


class RCAAnalyzer(Protocol):
    """Protocol implemented by rule-based and LLM-backed analyzers."""

    async def analyze(
        self,
        *,
        incident_title: str,
        category: str,
        severity: str,
        affected_component: str,
        occurrence_count: int,
        events: list[dict[str, Any]],
        workspace_path: str | None = None,
    ) -> RCAResult:
        """Analyze an incident and return structured empirical + hypothetical findings."""
