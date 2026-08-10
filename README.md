# AlgoEgo

> A simulation-first accessibility research toolkit for explainable visual guidance.

AlgoEgo is an early open-source foundation for exploring how visual observations,
guidance policies, and decision traces can work together for blind and visually
impaired users. It separates input, policy, trace, and output so each decision can
be inspected rather than hidden behind a single result.

> [!WARNING]
> AlgoEgo is a research prototype using synthetic frames. It has no real computer
> vision, camera, speech, or haptic hardware integration and must not be used for
> navigation, obstacle avoidance, or any safety-critical decision. A report that
> no hazard was detected does not mean a path is clear or safe. See [SAFETY.md](SAFETY.md).

## Why it exists

I built AlgoEgo because I am visually impaired, and accessibility should be part
of a system's reasoning—not a checkbox added at the end. The aim is to create an
open place where accessibility guidance can be simulated, challenged, explained,
and improved with the people it is intended to serve.

AlgoEgo is not presented as a finished product. Version 0.2.0 is a small,
testable research foundation.

## What works today

| Capability | Current boundary |
|---|---|
| Vision-provider interface | Accepts interchangeable asynchronous providers |
| Included provider | Generates synthetic objects only |
| Guidance policy | Voices the first provider-supplied hazard flag |
| Decision trace | Records observation, evidence, reasoning, policy, confidence, and output in memory |
| Scenario engine | Replays seeded simulations and scores only steps that contain assertions |
| Spoken and haptic output | Returns text and enum values; no physical output integration |

## Install from source

AlgoEgo has not yet been released on PyPI. Clone the repository and install it
locally:

```bash
git clone https://github.com/Dean00dev/algoego.git
cd algoego
python -m pip install -e .
```

For development tools:

```bash
python -m pip install -e ".[dev]"
```

## Quick start

```python
import asyncio

from algoego import Runtime


async def main():
    runtime = Runtime()
    await runtime.start()

    frame, guidance = await runtime.run_accessibility_cycle()
    print(f"Frame {frame.frame_id}: {guidance.speech}")
    print(runtime.explain_last_decision())

    report = await runtime.run_scenario("hospital_entrance")
    print(report)


asyncio.run(main())
```

Run the included example with:

```bash
python examples/basic_usage.py
```

## Core design

```mermaid
flowchart TD
    R[Runtime] --> W[Accessibility workflow]
    W --> V[Vision provider]
    W --> P[Guidance policy]
    P --> T[Decision trace]
    T --> G[Guidance output]
```

- `Runtime` is the public entry point and accepts an optional custom vision
  provider and guidance policy.
- `IVisionProvider` is the input boundary. The included
  `SimulatedLiveVisionProvider` is deterministic when seeded.
- `GuidancePolicy` keeps decision logic separate from orchestration.
- `DecisionTraceRecorder` retains inspectable traces for the current process.
- `ScenarioRegistry` lets contributors add named scenario factories without
  modifying the engine.

### Scenario scoring

A step is scored only when it declares `expected_objects` or
`expected_guidance_contains`. Steps with no assertions are reported as
`UNASSESSED`; they cannot inflate the score by passing automatically. Random
sampling is useful for finding problems, but a passing simulation is not proof
that a real-world system is safe.

## Verify the checkout

```bash
ruff check .
pytest
```

The GitHub Actions workflow runs both checks on Python 3.9 through 3.12.

## Known limitations

- All included visual input is synthetic.
- The default policy uses the first hazard in provider order; it does not rank
  multiple hazards by urgency, distance, or confidence.
- Provider-supplied detections are not independently verified.
- A no-hazard result carries zero confidence in path safety.
- Traces are process-local and are not tamper-evident or persisted.
- The included scenario library is small and is not a safety benchmark.
- There has been no user study, clinical validation, certification, hardware
  validation, or independent security review.

## Roadmap

Near-term work is deliberately evidence-led:

1. Scripted frames with explicit expected hazards and failure cases.
2. Multi-hazard prioritisation with predetermined tests.
3. Accessibility review with blind and visually impaired contributors.
4. A read-only experimental CV adapter, clearly separated from trusted output.
5. Speech and haptic experiments only after failure behaviour is specified.

## Contributing

Issues and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md),
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and [SAFETY.md](SAFETY.md) first.
Security-sensitive reports should follow [SECURITY.md](SECURITY.md).

## License

AlgoEgo is available under the [MIT License](LICENSE).
