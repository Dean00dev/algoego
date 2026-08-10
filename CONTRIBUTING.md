# Contributing to AlgoEgo

Thanks for considering contributing — AlgoEgo is early-stage and every bit
of help matters, especially given the accessibility mission behind it.

## Before you start

This is an early alpha with a known set of limitations, documented in the
README. If you're planning a large change, please open an issue first to
discuss direction — the API may shift as the project matures, and it's
easier to align before writing code than after.

## Getting set up

```bash
git clone https://github.com/Dean00dev/algoego.git
cd algoego
python -m pip install -e ".[dev]"
```

## Running tests

```bash
ruff check .
pytest
```

## Code style

- Type hints on public functions and methods.
- Docstrings on public classes explaining *why*, not just *what* — this
  project has already had gaps between what the code claimed and what it
  actually did; docstrings that name known limitations directly (like
  `AccessibilityWorkflow`'s hazard-policy note) are preferred over silence.
- Prefer small, focused pull requests over large ones.

## Priorities right now

Check open issues for the current list, but broadly:

1. A real vision provider (camera/CV backend) implementing `IVisionProvider`
2. Multi-hazard prioritisation (currently first-detected-wins)
3. Test coverage for edge cases and custom `IVisionProvider` implementations

## Accessibility-first review

Because this project exists to help blind and visually impaired users,
any change touching guidance output, timing, or failure handling should
consider: what does the user experience if this fails? Silence is the
worst failure mode for this project — prefer a clear "guidance
unavailable" signal over an unhandled exception or a quiet no-op. Changes
must not turn "no hazard detected" into a claim that a path is safe. Read
[SAFETY.md](SAFETY.md) before changing guidance semantics.

## Code of conduct

Contributors must follow [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
