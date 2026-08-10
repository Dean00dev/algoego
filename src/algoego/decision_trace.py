"""Decision trace models and recorder.

Every guidance decision AlgoEgo makes is recorded as a DecisionTrace so it
can be explained after the fact: what was observed, what evidence supported
the decision, what policy was applied, and how confident the system was.
"""

from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass, field
from typing import List

logger = logging.getLogger("algoego.decision_trace")


@dataclass
class DecisionTrace:
    observation: str
    evidence: List[str]
    reasoning: str
    policy: str
    decision: str
    confidence: float
    output: str
    execution_time_ms: float
    correlation_id: str
    subsystem: str = "accessibility"
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4()))


class DecisionTraceRecorder:
    """Keeps an in-memory log of decision traces and can explain the last one."""

    def __init__(self) -> None:
        self.traces: List[DecisionTrace] = []

    def record(self, trace: DecisionTrace) -> None:
        self.traces.append(trace)
        logger.info("[TRACE %s] %s (conf=%.0f%%)", trace.trace_id, trace.decision, trace.confidence * 100)

    def explain_last(self) -> str:
        if not self.traces:
            return "No decisions recorded yet."
        t = self.traces[-1]
        return (
            f"Decision: {t.decision}\n"
            f"Observation: {t.observation}\n"
            f"Evidence: {', '.join(t.evidence)}\n"
            f"Reasoning: {t.reasoning}\n"
            f"Policy: {t.policy}\n"
            f"Confidence: {t.confidence:.0%}\n"
            f"Output: {t.output}"
        )
