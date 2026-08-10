"""Basic AlgoEgo usage: run one accessibility cycle and a scenario."""

import asyncio

from algoego import Runtime


async def main() -> None:
    runtime = Runtime()
    await runtime.start()

    frame, guidance = await runtime.run_accessibility_cycle()
    print(f"Frame {frame.frame_id}: {guidance.speech}")
    print()
    print(runtime.explain_last_decision())

    print()
    report = await runtime.run_scenario("hospital_entrance")
    score = "unassessed" if report["score"] is None else f"{report['score']}%"
    print(f"Scenario '{report['scenario']}' score: {score}")
    for step in report["details"]:
        print(f"  {step['step']}: {step['status']}")


if __name__ == "__main__":
    asyncio.run(main())
