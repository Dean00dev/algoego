"""Guidance policy: decides what a frame means, independent of how that
decision gets voiced or logged.

Splitting this out of AccessibilityWorkflow does two things: it makes the
policy independently testable (no Runtime/vision-provider setup needed to
test "does this pick the right hazard"), and it gives future accessibility
profiles (low vision, cognitive accessibility, etc.) a real extension
point — a new profile is a new GuidancePolicy implementation, not a change
to the workflow.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Protocol, runtime_checkable

from algoego.models import FrameData, HapticSignal


@dataclass
class Decision:
    """What a GuidancePolicy decided, before it's turned into a trace or spoken."""

    decision: str
    observation: str
    evidence: List[str]
    reasoning: str
    policy: str
    confidence: float
    speech: str
    haptic: HapticSignal
    priority: str


@runtime_checkable
class GuidancePolicy(Protocol):
    def decide(self, frame: FrameData) -> Decision: ...


class SafetyFirstPolicy:
    """Prototype policy: voice the first hazard flag in provider order.

    Known limitation: if multiple hazards appear in one frame, only the
    first (by detection order) is voiced — there's no closest/most-urgent
    ranking yet. That's tracked as a GitHub issue, not hidden; a future
    policy (or an upgrade to this one) can rank by distance/confidence
    without any change to AccessibilityWorkflow, since it only depends on
    this Protocol.
    """

    def decide(self, frame: FrameData) -> Decision:
        hazards = [o for o in frame.objects if o.hazard]

        if hazards:
            h = hazards[0]
            return Decision(
                decision="Immediate warning",
                observation=f"Hazard detected: {h.label}",
                evidence=[
                    f"provider_confidence={h.confidence}",
                    f"distance_metres={h.distance}",
                    f"frame_source={frame.source}",
                ],
                reasoning="Prototype policy voices the first provider-supplied hazard flag",
                policy="SafetyFirstPrototype",
                confidence=h.confidence,
                speech=f"Caution: {h.label} {h.distance} metres ahead.",
                haptic=HapticSignal.OBSTACLE_AHEAD,
                priority="high",
            )

        return Decision(
            decision="No hazard flag",
            observation="No hazard flagged in the current frame",
            evidence=[f"objects_evaluated={len(frame.objects)}", "hazard_flags=0"],
            reasoning=(
                "No input object carried a hazard flag; this does not establish "
                "a clear or safe path"
            ),
            policy="SafetyFirstPrototype",
            confidence=0.0,
            speech="No hazard detected in this frame; path safety is unknown.",
            haptic=HapticSignal.NO_HAZARD_DETECTED,
            priority="informational",
        )
