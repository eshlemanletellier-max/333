"""Bottle profile geometry in millimetres."""

from __future__ import annotations

from array import array
from math import cos, pi
from typing import Iterable

from .config import BottleDimensions

Point2D = tuple[float, float]


def _smooth_segment(y0: float, r0: float, y1: float, r1: float, steps: int) -> list[Point2D]:
    """Create a cosine-smoothed radius transition between two heights."""
    if steps < 1:
        return [(r1, y1)]
    points: list[Point2D] = []
    for index in range(1, steps + 1):
        t = index / steps
        smooth = (1.0 - cos(pi * t)) / 2.0
        y = y0 + (y1 - y0) * t
        radius = r0 + (r1 - r0) * smooth
        points.append((radius, y))
    return points


def outside_profile(dim: BottleDimensions) -> list[Point2D]:
    """Return the right-side outside silhouette from bottom to top.

    The x-coordinate is radius and the y-coordinate is height. The profile is
    intentionally smooth and suitable for revolving around the Y axis.
    """
    points: list[Point2D] = [(0.0, 0.0), (18.0, 0.0), (dim.base_radius, 4.0)]
    points += _smooth_segment(4.0, dim.base_radius, 16.0, dim.max_radius, 5)
    points += [(dim.max_radius, 70.0)]
    points += _smooth_segment(70.0, dim.max_radius, 110.0, dim.waist_radius, 8)
    points += _smooth_segment(110.0, dim.waist_radius, 150.0, dim.max_radius, 8)
    points += [(dim.max_radius, 172.0)]
    points += _smooth_segment(172.0, dim.max_radius, 198.0, dim.shoulder_radius, 8)
    points += _smooth_segment(198.0, dim.shoulder_radius, 215.0, dim.neck_radius, 8)
    points += [(dim.neck_radius, 222.0), (dim.cap_radius, 222.0), (dim.cap_radius, 238.0)]
    points += [(dim.mouth_radius, 240.0), (0.0, dim.total_height), (0.0, 0.0)]
    return points


def to_lwpolyline_coordinates(points: Iterable[Point2D]) -> array:
    """Convert profile points to an AutoCAD lightweight polyline coordinate array."""
    coords = array("d")
    for x, y in points:
        coords.extend([float(x), float(y)])
    return coords
