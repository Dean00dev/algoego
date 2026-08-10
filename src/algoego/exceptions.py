"""AlgoEgo exception hierarchy.

Guidance failures matter more here than in most software: a user relying
on spoken/haptic navigation needs to know when guidance is unavailable,
not experience a silent crash. Catch AlgoEgoError (or a specific subclass)
at the boundary where output is delivered to the user, and surface a clear
"guidance unavailable" signal rather than letting the process die.
"""

from __future__ import annotations


class AlgoEgoError(Exception):
    """Base class for all AlgoEgo-specific errors."""


class VisionProviderError(AlgoEgoError):
    """Raised when a vision provider fails to produce a frame."""
