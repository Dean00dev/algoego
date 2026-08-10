# Changelog

All notable changes to AlgoEgo will be documented here. The project follows
[Semantic Versioning](https://semver.org/) while recognising that 0.x releases
may change the public API.

## [0.2.0] - 2026-08-09

First public open-source release.

### Added

- Injectable vision-provider and guidance-policy boundaries.
- In-memory decision traces with full UUID identifiers.
- Seeded scenario execution and a scenario registry.
- Typed haptic output signals and explicit vision-provider errors.
- Tests across the runtime, policy, scenario, and failure paths.
- CI, contribution guidance, and explicit safety and security boundaries.

### Corrected before publication

- Assertion-free scenario steps are now `UNASSESSED` and cannot inflate scores.
- A missing hazard flag no longer produces a clear-path or safe-path claim.
- Policy confidence now reflects provider confidence for a flagged hazard and
  zero confidence for path safety when no hazard is flagged.

[0.2.0]: https://github.com/Dean00dev/algoego/releases/tag/v0.2.0
