"""AlgoEgo — simulation-first accessibility guidance research toolkit.

Public API:

    from algoego import Runtime

    runtime = Runtime()
    await runtime.start()
    frame, guidance = await runtime.run_accessibility_cycle()
    print(runtime.explain_last_decision())
"""

from algoego.accessibility import (
    AccessibilityWorkflow,
    IVisionProvider,
    SimulatedLiveVisionProvider,
)
from algoego.decision_trace import DecisionTrace, DecisionTraceRecorder
from algoego.exceptions import AlgoEgoError, VisionProviderError
from algoego.models import DetectedObject, FrameData, GuidanceOutput, HapticSignal
from algoego.policy import Decision, GuidancePolicy, SafetyFirstPolicy
from algoego.runtime import Runtime
from algoego.simulation import Scenario, ScenarioEngine, ScenarioRegistry, ScenarioStep

__version__ = "0.2.0"

__all__ = [
    "AccessibilityWorkflow",
    "AlgoEgoError",
    "Decision",
    "DecisionTrace",
    "DecisionTraceRecorder",
    "DetectedObject",
    "FrameData",
    "GuidanceOutput",
    "GuidancePolicy",
    "HapticSignal",
    "IVisionProvider",
    "Runtime",
    "SafetyFirstPolicy",
    "Scenario",
    "ScenarioEngine",
    "ScenarioRegistry",
    "ScenarioStep",
    "SimulatedLiveVisionProvider",
    "VisionProviderError",
    "__version__",
]
