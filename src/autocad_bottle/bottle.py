"""High-level bottle generation workflow."""

from __future__ import annotations

import logging
from pathlib import Path

from .cad import AutoCADController
from .config import BottleDimensions, CadConfig
from .geometry import outside_profile, to_lwpolyline_coordinates

LOGGER = logging.getLogger(__name__)


def generate_bottle(output_path: Path | None = None) -> Path:
    """Generate the 500 mL bottle model in AutoCAD and save it as a DWG."""
    cad_config = CadConfig()
    target = output_path or cad_config.output_path
    dimensions = BottleDimensions()

    LOGGER.info("开始生成约 500mL 矿泉水瓶：高度 %.1f mm，最大直径 %.1f mm。", dimensions.total_height, dimensions.max_radius * 2)
    controller = AutoCADController(cad_config)
    controller.connect()
    controller.new_document()

    profile = outside_profile(dimensions)
    coords = to_lwpolyline_coordinates(profile)
    controller.add_revolved_solid_from_profile(coords)
    controller.set_isometric_view_and_zoom()
    controller.save_as(target)
    LOGGER.info("任务完成。")
    return target
