"""Command-line entry point."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from .bottle import generate_bottle
from .utils import configure_logging, require_python_version, require_windows

LOGGER = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Use Python + pywin32 to generate bottle.dwg in AutoCAD 2026.")
    parser.add_argument("--output", type=Path, default=Path.cwd() / "bottle.dwg", help="DWG output path. Default: ./bottle.dwg")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    configure_logging(args.verbose)

    try:
        require_windows()
        require_python_version()
        output = generate_bottle(args.output.resolve())
        LOGGER.info("生成文件位置：%s", output)
        return 0
    except Exception as exc:
        LOGGER.error("运行失败：%s", exc)
        LOGGER.error("请确认：AutoCAD 2026 已安装并授权、可手动启动，且 pywin32 已安装。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
