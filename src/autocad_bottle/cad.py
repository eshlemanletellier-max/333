"""AutoCAD COM Automation wrapper."""

from __future__ import annotations

import logging
import time
from array import array
from pathlib import Path
from typing import Any

from .config import CadConfig
from .utils import format_com_error, import_pywin32

LOGGER = logging.getLogger(__name__)


class AutoCADController:
    """Small wrapper around AutoCAD ActiveX COM automation."""

    def __init__(self, config: CadConfig) -> None:
        self.config = config
        self.win32com_client, self.pythoncom, self.pywintypes = import_pywin32()
        self.app: Any | None = None
        self.doc: Any | None = None

    def connect(self) -> None:
        """Connect to a running AutoCAD instance or start AutoCAD 2026."""
        self.pythoncom.CoInitialize()
        try:
            LOGGER.info("正在连接已启动的 AutoCAD...")
            self.app = self.win32com_client.GetActiveObject(self.config.prog_id)
            LOGGER.info("已连接 AutoCAD 2026。")
        except Exception:
            try:
                self.app = self.win32com_client.GetActiveObject(self.config.fallback_prog_id)
                LOGGER.info("已通过通用 ProgID 连接 AutoCAD。")
            except Exception:
                LOGGER.info("未发现已启动的 AutoCAD，正在启动 AutoCAD 2026...")
                try:
                    self.app = self.win32com_client.Dispatch(self.config.prog_id)
                except Exception:
                    self.app = self.win32com_client.Dispatch(self.config.fallback_prog_id)
                self._wait_until_ready()
        try:
            self.app.Visible = self.config.visible
        except Exception as exc:
            LOGGER.warning("无法设置 AutoCAD 可见性：%s", format_com_error(exc))

    def _wait_until_ready(self) -> None:
        deadline = time.time() + self.config.startup_timeout_seconds
        last_error: BaseException | None = None
        while time.time() < deadline:
            try:
                _ = self.app.Name
                LOGGER.info("AutoCAD 已启动。")
                return
            except Exception as exc:
                last_error = exc
                time.sleep(1)
        raise RuntimeError(f"AutoCAD 启动超时。请确认 AutoCAD 2026 已授权并可正常打开。最后错误：{last_error}")

    def new_document(self) -> None:
        """Create a new DWG document and configure units/view style."""
        if self.app is None:
            raise RuntimeError("AutoCAD 尚未连接。")
        try:
            self.doc = self.app.Documents.Add()
            self.doc.SetVariable("INSUNITS", 4)
            self.doc.SetVariable("LUNITS", 2)
            self.doc.SetVariable("AUNITS", 0)
            self.doc.ActiveSpace = 1
            LOGGER.info("已新建 DWG，并设置单位为毫米。")
        except Exception as exc:
            raise RuntimeError(f"新建 DWG 失败：{format_com_error(exc)}") from exc

    @property
    def model_space(self) -> Any:
        if self.doc is None:
            raise RuntimeError("当前没有活动图纸。")
        return self.doc.ModelSpace

    def add_revolved_solid_from_profile(self, coords: array) -> Any:
        """Create a Region from a closed polyline and revolve it into a 3D solid."""
        try:
            polyline = self.model_space.AddLightWeightPolyline(coords)
            polyline.Closed = True
            region_variant = self.model_space.AddRegion([polyline])
            region = region_variant[0]
            axis_point = array("d", [0.0, 0.0, 0.0])
            axis_direction = array("d", [0.0, 1.0, 0.0])
            solid = self.model_space.AddRevolvedSolid(region, axis_point, axis_direction, 6.283185307179586)
            try:
                polyline.Delete()
                region.Delete()
            except Exception:
                LOGGER.debug("临时二维对象删除失败，可忽略。", exc_info=True)
            LOGGER.info("已通过 Region + 360° REVOLVE 生成 3D Solid。")
            return solid
        except Exception as exc:
            raise RuntimeError(f"创建 Region 或 REVOLVE 实体失败：{format_com_error(exc)}") from exc

    def set_isometric_view_and_zoom(self) -> None:
        """Switch to an isometric view and zoom to extents."""
        if self.doc is None or self.app is None:
            raise RuntimeError("AutoCAD 尚未准备好。")
        try:
            self.doc.SendCommand("_.VPOINT 1,-1,1 ")
            time.sleep(self.config.command_pause_seconds)
            try:
                self.doc.SendCommand("_.VISUALSTYLES _C ")
                time.sleep(self.config.command_pause_seconds)
            except Exception:
                LOGGER.debug("视觉样式命令不可用，继续执行。", exc_info=True)
            self.app.ZoomExtents()
            LOGGER.info("已切换等轴测视图并执行 Zoom Extents。")
        except Exception as exc:
            raise RuntimeError(f"设置视图失败：{format_com_error(exc)}") from exc

    def save_as(self, path: Path) -> None:
        """Save the active drawing as a DWG file."""
        if self.doc is None:
            raise RuntimeError("当前没有可保存的图纸。")
        try:
            if path.exists():
                path.unlink()
            self.doc.SaveAs(str(path))
            LOGGER.info("已保存 DWG：%s", path)
        except Exception as exc:
            raise RuntimeError(f"保存 bottle.dwg 失败：{format_com_error(exc)}") from exc
