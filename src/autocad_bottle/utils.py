"""Utility helpers for logging, validation, and COM imports."""

from __future__ import annotations

import importlib
import logging
import platform
import sys
from types import ModuleType


def configure_logging(verbose: bool = False) -> None:
    """Configure human-readable console logging."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(level=level, format="%(asctime)s | %(levelname)-8s | %(message)s", datefmt="%H:%M:%S")


def require_windows() -> None:
    """Fail early if the program is not running on Windows."""
    if platform.system() != "Windows":
        raise RuntimeError("本项目必须在 Windows 11 + AutoCAD 2026 环境中运行。当前系统不是 Windows。")


def require_python_version() -> None:
    """Warn when the interpreter is older than the target Python 3.14."""
    if sys.version_info < (3, 14):
        raise RuntimeError(f"需要 Python 3.14 或更高版本，当前版本为 {sys.version.split()[0]}。")


def import_pywin32() -> tuple[ModuleType, ModuleType, ModuleType]:
    """Import pywin32 modules with an actionable error message."""
    try:
        win32com_client = importlib.import_module("win32com.client")
        pythoncom = importlib.import_module("pythoncom")
        pywintypes = importlib.import_module("pywintypes")
    except ImportError as exc:
        raise RuntimeError(
            "未安装 pywin32，无法使用 AutoCAD COM Automation。请运行：\n"
            "  py -3.14 -m pip install -r requirements.txt\n"
            "或：\n"
            "  py -3.14 -m pip install pywin32"
        ) from exc
    return win32com_client, pythoncom, pywintypes


def format_com_error(exc: BaseException) -> str:
    """Return a readable COM error string."""
    details = getattr(exc, "excepinfo", None)
    if details:
        return f"{exc} | COM excepinfo={details}"
    return str(exc)
