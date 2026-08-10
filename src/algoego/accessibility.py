"""Vision input and the accessibility workflow.

This module defines the vision provider interface, the simulated vision
provider used for development and testing, and AccessibilityWorkflow,
which orchestrates: get a frame, ask a GuidancePolicy what it means,
record a DecisionTrace, and return the guidance. Decision logic itself
lives in policy.py, not here — this module's job is orchestration and
vision I/O, not deciding what a frame means.
"""

from __future__ import annotations

import random
import time
import uuid
from datetime import datetime, timezone
from typing import Optional, Protocol, runtime_checkable

from algoego.decision_trace import DecisionTrace, DecisionTraceRecorder
from algoego.exceptions import VisionProviderError
from algoego.models import DetectedObject, FrameData, GuidanceOutput
from algoego.policy import GuidancePolicy, SafetyFirstPolicy

# ── Vision provider interface ──────────────────────────────────────────────

@runtime_checkable
class IVisionProvider(Protocol):
    async def get_frame(self) -> FrameData: ...


class SimulatedLiveVisionProvider:
    """Generates synthetic frames for development, demos, and tests.

    This is NOT a real computer-vision integration — it randomly generates
    plausible-looking objects so the rest of the pipeline (guidance,
    decision tracing, scenario testing) can be built and exercised before
    a real camera/CV backend is wired in.
    """

    def __init__(self, seed: Optional[int] = None) -> None:
        self.frame_count = 0
        # A dedicated Random instance, not the module-level random.seed(),
        # so seeding this provider never affects unrelated randomness
        # elsewhere in the process (or in a test suite run in parallel).
        self._rng = random.Random(seed)

    def seed(self, seed: int) -> None:
        """Reset this provider's RNG and frame counter for reproducible runs.

        Simulation-specific — real vision providers won't have this method,
        which is expected: determinism is a property of the simulator, not
        of a real camera.
        """
        self._rng = random.Random(seed)
        self.frame_count = 0

    async def get_frame(self) -> FrameData:
        self.frame_count += 1
        objects = [
            DetectedObject("person", round(0.89 + self._rng.random() * 0.09, 3), round(2.4 + self._rng.random(), 2)),
            DetectedObject("door", round(0.86 + self._rng.random() * 0.09, 3), round(4.7 + self._rng.random(), 2)),
        ]
        if self._rng.random() > 0.55:
            objects.append(
                DetectedObject(
                    self._rng.choice(["puddle", "step", "obstacle"]),
                    round(0.83 + self._rng.random() * 0.11, 3),
                    round(0.7 + self._rng.random() * 1.1, 2),
                    hazard=True,
                )
            )
        scene = "outdoor_path" if self.frame_count % 5 != 0 else "junction"
        return FrameData(
            frame_id=self.frame_count,
            timestamp=datetime.now(timezone.utc).isoformat(),
            objects=objects,
            scene=scene,
            source="simulated_live_vision_provider",
        )


# ── Accessibility workflow ─────────────────────────────────────────────────

class AccessibilityWorkflow:
    """Orchestrates vision → policy decision → decision trace → guidance.

    Decision-making is delegated to a GuidancePolicy (default:
    SafetyFirstPolicy), so swapping guidance behaviour — e.g. for a future
    accessibility profile — never requires touching this class.
    """

    def __init__(
        self,
        vision_provider: Optional[IVisionProvider] = None,
        policy: Optional[GuidancePolicy] = None,
        trace_recorder: Optional[DecisionTraceRecorder] = None,
    ) -> None:
        self.vision_provider = (
            vision_provider if vision_provider is not None else SimulatedLiveVisionProvider()
        )
        self.policy = policy if policy is not None else SafetyFirstPolicy()
        self.trace_recorder = (
            trace_recorder if trace_recorder is not None else DecisionTraceRecorder()
        )

    async def process_frame(self) -> FrameData:
        try:
            return await self.vision_provider.get_frame()
        except Exception as exc:
            # A blind or visually impaired user relies on guidance being
            # available or clearly absent — never silently missing. Any
            # vision provider failure is re-raised as a specific, catchable
            # error rather than an opaque provider-internal exception, so
            # callers (and eventually speech/haptic output) can announce
            # "guidance unavailable" instead of failing silently.
            raise VisionProviderError(f"Vision provider failed to produce a frame: {exc}") from exc

    async def generate_guidance(self, frame: FrameData) -> GuidanceOutput:
        start = time.perf_counter()
        decision = self.policy.decide(frame)

        trace = DecisionTrace(
            observation=decision.observation,
            evidence=decision.evidence,
            reasoning=decision.reasoning,
            policy=decision.policy,
            decision=decision.decision,
            confidence=decision.confidence,
            output=decision.speech,
            execution_time_ms=(time.perf_counter() - start) * 1000,
            correlation_id=str(uuid.uuid4()),
        )
        self.trace_recorder.record(trace)

        return GuidanceOutput(decision.speech, decision.haptic, decision.priority, frame.frame_id, trace.trace_id)
