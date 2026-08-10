# Safety boundary

AlgoEgo 0.2.0 is a research prototype. It is not an assistive navigation
product and must not be relied on to avoid hazards or make safety-critical
decisions.

## What the current software establishes

- The included provider can generate synthetic object records.
- A policy can turn provider-supplied hazard flags into text and an enum.
- A decision trace can record why that policy produced its output.
- Seeded scenarios can reproduce the included synthetic sequence.

## What it does not establish

- That a camera saw the complete scene.
- That an object detector is accurate, complete, timely, or unbiased.
- That an unflagged frame represents a clear or safe path.
- That speech or haptic output reaches a user in time.
- That the software is suitable for independent mobility, clinical use, or
  emergency use.

The default no-hazard output deliberately says that path safety is unknown and
records zero confidence. Contributors must preserve that distinction unless a
stronger claim is supported by explicit evidence and review.

## Failure expectations

Downstream applications should announce guidance unavailability when input
fails. They must provide a separate, tested fallback and must not silently reuse
stale guidance. A successful test run or scenario score is not a safety
certification.

If you discover behaviour that could encourage unsafe reliance, please follow
the private reporting route in [SECURITY.md](SECURITY.md).
