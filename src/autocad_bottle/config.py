"""Configuration values for the AutoCAD bottle generator."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class BottleDimensions:
    """Main dimensions for an approximately 500 mL PET water bottle, in millimetres."""

    total_height: float = 240.0
    max_radius: float = 32.0
    base_radius: float = 30.0
    waist_radius: float = 28.0
    shoulder_radius: float = 28.0
    neck_radius: float = 11.0
    mouth_radius: float = 10.5
    cap_radius: float = 14.0
    cap_height: float = 18.0


@dataclass(frozen=True)
class CadConfig:
    """AutoCAD automation configuration."""

    prog_id: str = "AutoCAD.Application.25"
    fallback_prog_id: str = "AutoCAD.Application"
    visible: bool = True
    startup_timeout_seconds: int = 45
    command_pause_seconds: float = 0.8
    output_filename: str = "bottle.dwg"

    @property
    def output_path(self) -> Path:
        return Path.cwd() / self.output_filename
