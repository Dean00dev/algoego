from uuid import UUID

import pytest

from algoego import (
    AccessibilityWorkflow,
    Decision,
    HapticSignal,
    Runtime,
    SafetyFirstPolicy,
    ScenarioRegistry,
    VisionProviderError,
)
from algoego.models import DetectedObject, FrameData


@pytest.mark.asyncio
async def test_run_accessibility_cycle_returns_frame_and_guidance():
    runtime = Runtime()
    await runtime.start()
    frame, guidance = await runtime.run_accessibility_cycle()
    assert frame.frame_id == 1
    assert guidance.speech
    assert isinstance(guidance.haptic, HapticSignal)


@pytest.mark.asyncio
async def test_explain_last_decision_after_cycle():
    runtime = Runtime()
    await runtime.run_accessibility_cycle()
    explanation = runtime.explain_last_decision()
    assert "Decision:" in explanation
    UUID(runtime.trace_recorder.traces[-1].trace_id)


@pytest.mark.asyncio
async def test_explain_last_decision_before_any_cycle():
    runtime = Runtime()
    assert runtime.explain_last_decision() == "No decisions recorded yet."


@pytest.mark.asyncio
async def test_run_scenario_returns_score():
    runtime = Runtime()
    report = await runtime.run_scenario("hospital_entrance")
    assert report["scenario"] == "Hospital Entrance"
    assert 0 <= report["score"] <= 100
    assert len(report["details"]) == 5
    assert report["assessed_steps"] == 3
    assert report["total_steps"] == 5
    assert sum(step["status"] == "UNASSESSED" for step in report["details"]) == 2


@pytest.mark.asyncio
async def test_run_scenario_is_deterministic():
    """Same seed should produce the same score every time, not just be lucky once."""
    runtime = Runtime()
    scores = [
        (await runtime.run_scenario("hospital_entrance"))["score"] for _ in range(3)
    ]
    assert scores == [scores[0]] * 3


@pytest.mark.asyncio
async def test_unknown_scenario_raises_clear_error():
    """A typo'd scenario name should fail loudly, not silently run the wrong scenario."""
    runtime = Runtime()
    with pytest.raises(KeyError):
        await runtime.run_scenario("this_scenario_does_not_exist")


@pytest.mark.asyncio
async def test_vision_provider_failure_raises_clear_error():
    """A broken vision provider must fail loudly, never silently, for a
    tool a visually impaired user depends on for safety guidance."""

    class BrokenProvider:
        async def get_frame(self):
            raise RuntimeError("camera disconnected")

    workflow = AccessibilityWorkflow(vision_provider=BrokenProvider())
    with pytest.raises(VisionProviderError):
        await workflow.process_frame()


def _frame_with(*, hazard: bool) -> FrameData:
    objects = [DetectedObject("person", 0.9, 2.0), DetectedObject("door", 0.9, 4.0)]
    if hazard:
        objects.append(DetectedObject("step", 0.85, 1.2, hazard=True))
    return FrameData(frame_id=1, timestamp="now", objects=objects, scene="outdoor_path", source="test")


def test_safety_first_policy_voices_hazard_when_present():
    """GuidancePolicy tested in isolation — no Runtime, no vision provider needed."""
    policy = SafetyFirstPolicy()
    decision = policy.decide(_frame_with(hazard=True))
    assert isinstance(decision, Decision)
    assert decision.haptic == HapticSignal.OBSTACLE_AHEAD
    assert "step" in decision.speech.lower()
    assert decision.confidence == 0.85


def test_safety_first_policy_does_not_claim_clear_path_when_no_hazard():
    policy = SafetyFirstPolicy()
    decision = policy.decide(_frame_with(hazard=False))
    assert decision.haptic == HapticSignal.NO_HAZARD_DETECTED
    assert "unknown" in decision.speech.lower()
    assert "clear path" not in decision.speech.lower()
    assert "proceed" not in decision.speech.lower()
    assert decision.confidence == 0.0


@pytest.mark.asyncio
async def test_runtime_accepts_custom_vision_provider():
    expected = _frame_with(hazard=True)

    class FixedProvider:
        async def get_frame(self):
            return expected

    runtime = Runtime(vision_provider=FixedProvider())
    frame, guidance = await runtime.run_accessibility_cycle()
    assert frame is expected
    assert "step" in guidance.speech.lower()


def test_scenario_registry_lists_known_scenarios():
    names = ScenarioRegistry.names()
    assert "hospital_entrance" in names
    assert "demo" in names
