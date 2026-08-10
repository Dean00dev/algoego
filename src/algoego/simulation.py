"""Scenario engine: deterministic, repeatable accessibility scenario testing.

A Scenario is a sequence of steps with expected outcomes. Running one seeds
the RNG for reproducibility, drives the accessibility workflow frame by
frame, and scores how many steps matched expectations.

Scenarios are looked up by name through ScenarioRegistry rather than an
if/elif ladder, so adding a new scenario means registering it, not editing
ScenarioEngine.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Callable, Dict, List, Optional

if TYPE_CHECKING:
    from algoego.runtime import Runtime

logger = logging.getLogger("algoego.simulation")


@dataclass
class ScenarioStep:
    action: str
    expected_objects: List[str] = field(default_factory=list)
    expected_guidance_contains: Optional[str] = None


@dataclass
class Scenario:
    name: str
    steps: List[ScenarioStep]
    description: str = ""
    deterministic_seed: int = 42


ScenarioFactory = Callable[[], Scenario]


class ScenarioRegistry:
    """Maps scenario names to factories that build them.

    A registry instead of an if/elif ladder means a new scenario is a
    registration call, not an edit to ScenarioEngine — contributors adding
    scenarios don't need to touch engine code at all.
    """

    _registry: Dict[str, ScenarioFactory] = {}

    @classmethod
    def register(cls, name: str, factory: ScenarioFactory) -> None:
        cls._registry[name] = factory

    @classmethod
    def get(cls, name: str) -> Scenario:
        if name not in cls._registry:
            available = ", ".join(sorted(cls._registry)) or "(none registered)"
            raise KeyError(f"No scenario registered under name '{name}'. Available: {available}")
        return cls._registry[name]()

    @classmethod
    def names(cls) -> List[str]:
        return sorted(cls._registry)


def _hospital_entrance() -> Scenario:
    # Note: expected_guidance_contains is checked against the actual spoken
    # guidance text, which is currently either "Clear path ahead..." or
    # "Caution: {label} ... ahead" — it never names objects like
    # "reception", "lift", or "ward". Steps below only assert on
    # expected_objects, which is what the vision layer actually reports.
    #
    # Hazard occurrence ("avoid_cleaning_trolley") is deliberately not
    # asserted here: SimulatedLiveVisionProvider rolls hazards randomly per
    # frame (~45% chance) rather than on a scripted per-step basis, so a
    # specific step can't reliably expect one yet. Once the simulated
    # provider supports scripted per-step object injection, this scenario
    # should assert the hazard explicitly instead of leaving it to chance.
    return Scenario(
        "Hospital Entrance",
        [
            ScenarioStep("detect_door", ["door"]),
            ScenarioStep("detect_reception", ["person"]),
            ScenarioStep("avoid_cleaning_trolley", []),
            ScenarioStep("request_lift", ["door"]),
            ScenarioStep("navigate_to_ward", []),
        ],
    )


def _demo() -> Scenario:
    return Scenario("Demo", [ScenarioStep("detect_hazard", [])])


ScenarioRegistry.register("hospital_entrance", _hospital_entrance)
ScenarioRegistry.register("demo", _demo)


class ScenarioEngine:
    def __init__(self, runtime: "Runtime") -> None:
        self.runtime = runtime

    def load_scenario(self, name: str = "hospital_entrance") -> Scenario:
        return ScenarioRegistry.get(name)

    async def run(self, scenario: Scenario) -> Dict[str, Any]:
        logger.info("=== Running Scenario: %s ===", scenario.name)
        # Seed the vision provider's own RNG for reproducibility, if it
        # supports seeding (simulated providers do; real ones won't, and
        # that's fine — "deterministic replay" is a simulation concept).
        vision_provider = self.runtime.accessibility.vision_provider
        seed_fn = getattr(vision_provider, "seed", None)
        if callable(seed_fn):
            seed_fn(scenario.deterministic_seed)
        else:
            logger.warning(
                "Vision provider %s does not support seeding; scenario '%s' will not be reproducible.",
                type(vision_provider).__name__,
                scenario.name,
            )
        passed = 0
        assessed = 0
        details = []

        for step in scenario.steps:
            frame = await self.runtime.accessibility.process_frame()
            guidance = await self.runtime.accessibility.generate_guidance(frame)
            objects = [o.label for o in frame.objects]

            has_assertion = bool(step.expected_objects or step.expected_guidance_contains)
            success = True
            if step.expected_objects and not all(exp in objects for exp in step.expected_objects):
                success = False
            if (
                step.expected_guidance_contains
                and step.expected_guidance_contains.lower() not in guidance.speech.lower()
            ):
                success = False

            if not has_assertion:
                status = "UNASSESSED"
            elif success:
                passed += 1
                assessed += 1
                status = "PASS"
            else:
                assessed += 1
                status = "FAIL"
            details.append({"step": step.action, "status": status})

        score = round(passed / assessed * 100, 1) if assessed else None
        return {
            "scenario": scenario.name,
            "score": score,
            "passed_steps": passed,
            "assessed_steps": assessed,
            "total_steps": len(scenario.steps),
            "details": details,
        }
