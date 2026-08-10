"""Public Runtime API.

    from algoego import Runtime

    runtime = Runtime()
    await runtime.start()
    frame, guidance = await runtime.run_accessibility_cycle()
"""

from __future__ import annotations

import logging
from typing import Optional, Tuple

from algoego.accessibility import AccessibilityWorkflow, IVisionProvider
from algoego.decision_trace import DecisionTraceRecorder
from algoego.models import FrameData, GuidanceOutput
from algoego.policy import GuidancePolicy
from algoego.simulation import ScenarioEngine

logger = logging.getLogger("algoego.runtime")


class Runtime:
    """Entry point for using AlgoEgo as a library."""

    def __init__(
        self,
        policy: Optional[GuidancePolicy] = None,
        vision_provider: Optional[IVisionProvider] = None,
    ) -> None:
        self.trace_recorder = DecisionTraceRecorder()
        self.accessibility = AccessibilityWorkflow(
            vision_provider=vision_provider,
            policy=policy,
            trace_recorder=self.trace_recorder,
        )
        self.scenario_engine = ScenarioEngine(self)
        logger.info("AlgoEgo Runtime initialized")

    async def start(self) -> None:
        logger.info("AlgoEgo Runtime started")

    async def run_accessibility_cycle(self) -> Tuple[FrameData, GuidanceOutput]:
        """Process one frame end-to-end and return (frame, guidance).

        Raises VisionProviderError if the vision provider fails. Callers
        delivering guidance to a user should catch this and announce that
        guidance is temporarily unavailable, rather than letting it
        propagate as an unhandled crash.
        """
        frame = await self.accessibility.process_frame()
        guidance = await self.accessibility.generate_guidance(frame)
        return frame, guidance

    async def run_scenario(self, name: str = "hospital_entrance"):
        """Run a named deterministic scenario and return a score report."""
        scenario = self.scenario_engine.load_scenario(name)
        return await self.scenario_engine.run(scenario)

    def explain_last_decision(self) -> str:
        """Return a human-readable explanation of the most recent decision."""
        return self.trace_recorder.explain_last()
