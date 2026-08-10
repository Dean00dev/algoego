"""Shared domain models for frames, detections, and guidance output."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import List, Optional


class HapticSignal(Enum):
    """Valid haptic feedback signals.

    An Enum instead of a bare string: prevents typos (e.g. "obstacal_ahead"
    silently doing nothing), gives IDE autocomplete, and gives future
    haptic hardware integration one place to map signals to actual
    vibration patterns.
    """

    NO_HAZARD_DETECTED = "no_hazard_detected"
    OBSTACLE_AHEAD = "obstacle_ahead"
    WARNING = "warning"
    STOP = "stop"


@dataclass
class DetectedObject:
    label: str
    confidence: float
    distance: float
    hazard: bool = False


@dataclass
class FrameData:
    frame_id: int
    timestamp: str
    objects: List[DetectedObject]
    scene: str
    source: str


@dataclass
class GuidanceOutput:
    speech: str
    haptic: HapticSignal
    priority: str
    frame_id: Optional[int] = None
    trace_id: Optional[str] = None
