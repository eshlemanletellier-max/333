"""Generate a 500 mL mineral water bottle in AutoCAD using pywin32.

The script creates a closed half-section profile, converts it to a region,
revolves it around the center axis into a 3D solid, adds several visual rings,
and saves the result as ``bottle.dwg``.

Run on Windows with AutoCAD 2026 installed::

    python -m autocad_bottle.bottle --output bottle.dwg
"""

from __future__ import annotations

import argparse
import math
import sys
import time
from pathlib import Path
from typing import Iterable, Sequence

try:
    import pythoncom
    import win32com.client
except ImportError:  # pragma: no cover - exercised only on non-Windows/without pywin32
    pythoncom = None
    win32com = None
else:
    from win32com.client import VARIANT

ACAD_PROGIDS = ("AutoCAD.Application.25", "AutoCAD.Application")
AC_ANGLE_DEGREES = 0
AC_DECIMAL_UNITS = 2
AC_MILLIMETERS = 4
AC_3D_WIREFRAME = 2
FULL_REVOLUTION = math.tau

# Coordinates are millimetres. X is radius from the revolution axis, Z is height.
# The dimensions approximate a common 500 mL PET mineral-water bottle.
BOTTLE_PROFILE_XZ: tuple[tuple[float, float], ...] = (
    (0.0, 0.0),
    (27.0, 0.0),
    (29.5, 5.0),
    (31.5, 14.0),
    (32.0, 35.0),
    (31.0, 60.0),
    (30.5, 100.0),
    (31.0, 145.0),
    (29.0, 176.0),
    (23.0, 196.0),
    (17.0, 208.0),
    (14.2, 218.0),
    (14.2, 232.0),
    (12.8, 234.0),
    (12.8, 240.0),
    (0.0, 240.0),
)

DECORATIVE_RING_HEIGHTS = (20.0, 62.0, 104.0, 146.0, 219.0, 229.0)


def _variant_point(x: float, y: float, z: float):
    return VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (float(x), float(y), float(z)))


def _variant_doubles(values: Iterable[float]):
    return VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, tuple(float(v) for v in values))


def _variant_dispatch(objects: Sequence[object]):
    return VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, tuple(objects))


def connect_autocad(visible: bool = True):
    """Start or attach to AutoCAD and return the application COM object."""
    last_error: Exception | None = None
    for progid in ACAD_PROGIDS:
        try:
            app = win32com.client.Dispatch(progid)
            app.Visible = visible
            return app
        except Exception as exc:  # noqa: BLE001 - COM exceptions vary by install
            last_error = exc
    raise RuntimeError(
        "Unable to start AutoCAD through COM. Install AutoCAD 2026 and run this "
        "script from a normal Windows user session."
    ) from last_error


def create_document(app):
    """Create and configure a new drawing document."""
    doc = app.Documents.Add()
    doc.SetVariable("INSUNITS", AC_MILLIMETERS)
    doc.SetVariable("LUNITS", AC_DECIMAL_UNITS)
    doc.SetVariable("AUNITS", AC_ANGLE_DEGREES)
    doc.SetVariable("LUPREC", 2)
    # VisualStyle is available in modern AutoCAD but can fail on very old profiles;
    # the drawing still generates correctly if this display-only setting is rejected.
    try:
        doc.ActiveViewport.VisualStyle = AC_3D_WIREFRAME
    except Exception:  # noqa: BLE001 - COM exceptions vary by profile and template
        pass
    return doc


def draw_profile_region(model_space, profile_xz: Sequence[tuple[float, float]]):
    """Draw the 2D bottle half-section and convert it to an AutoCAD region."""
    xyz: list[float] = []
    for x, z in profile_xz:
        xyz.extend((x, 0.0, z))
    polyline = model_space.Add3DPoly(_variant_doubles(xyz))
    polyline.Closed = True
    polyline.Update()

    regions = model_space.AddRegion(_variant_dispatch((polyline,)))
    region = regions[0]
    polyline.Delete()
    return region


def add_visual_rings(model_space) -> None:
    """Add shallow circular guide rings to make the generated bottle recognizable."""
    for z in DECORATIVE_RING_HEIGHTS:
        radius = 12.8 if z >= 219.0 else 31.0
        circle = model_space.AddCircle(_variant_point(0.0, 0.0, z), radius)
        circle.Color = 8


def build_bottle(doc) -> object:
    """Build and return the revolved 3D bottle solid."""
    model_space = doc.ModelSpace
    profile_region = draw_profile_region(model_space, BOTTLE_PROFILE_XZ)
    solid = model_space.AddRevolvedSolid(
        profile_region,
        _variant_point(0.0, 0.0, 0.0),
        _variant_point(0.0, 0.0, 1.0),
        FULL_REVOLUTION,
    )
    solid.Layer = "0"
    solid.Color = 151
    profile_region.Delete()
    add_visual_rings(model_space)
    doc.Regen(1)
    return solid


def save_document(doc, output: Path) -> Path:
    """Save the current drawing as a DWG file and return its absolute path."""
    output = output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.SaveAs(str(output))
    return output


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate bottle.dwg with AutoCAD 2026 and pywin32.")
    parser.add_argument("--output", default="bottle.dwg", help="DWG output path. Default: bottle.dwg")
    parser.add_argument("--hidden", action="store_true", help="Run AutoCAD hidden while generating the DWG.")
    parser.add_argument("--close", action="store_true", help="Close the drawing after saving.")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if sys.platform != "win32":
        print("This project must be run on Windows because pywin32 controls AutoCAD through COM.", file=sys.stderr)
        return 2
    if pythoncom is None:
        print("pywin32 is not installed. Run: python -m pip install -e .", file=sys.stderr)
        return 2
    pythoncom.CoInitialize()
    try:
        app = connect_autocad(visible=not args.hidden)
        doc = create_document(app)
        build_bottle(doc)
        output = save_document(doc, Path(args.output))
        print(f"Saved AutoCAD bottle model to: {output}")
        time.sleep(0.2)
        if args.close:
            doc.Close(False)
    finally:
        pythoncom.CoUninitialize()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
