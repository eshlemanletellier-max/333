# AutoCAD 2026 500 mL Bottle Generator

这是一个可运行的 Python 项目，使用 `pywin32` 通过 AutoCAD COM/ActiveX 自动化接口控制 AutoCAD 2026：

1. 在 AutoCAD 中创建新图纸。
2. 绘制 500 mL 矿泉水瓶的二维半截面轮廓。
3. 将轮廓转换为 Region。
4. 调用 `AddRevolvedSolid` 执行 360° REVOLVE，生成三维实体。
5. 保存为 `bottle.dwg`。

## 项目结构

```text
autocad-bottle/
├── README.md
├── pyproject.toml
└── src/
    └── autocad_bottle/
        ├── __init__.py
        └── bottle.py
```

## 运行环境

- Windows 10/11
- AutoCAD 2026（已完成授权并能正常启动）
- Python 3.10+
- `pywin32`

> 说明：本项目依赖 Windows COM 自动化，不能在 Linux/macOS 或未安装 AutoCAD 的环境中生成 DWG。

## 安装步骤

在 Windows 的 PowerShell 或 CMD 中执行：

```powershell
cd path\to\autocad-bottle
py -3.10 -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e .
```

如果使用已有 Python，也可以直接安装依赖：

```powershell
python -m pip install pywin32
```

## 生成 `bottle.dwg`

```powershell
python -m autocad_bottle.bottle --output bottle.dwg
```

或使用安装后的命令行入口：

```powershell
make-bottle --output bottle.dwg
```

常用选项：

- `--output bottle.dwg`：指定 DWG 保存路径。
- `--hidden`：生成时隐藏 AutoCAD 窗口。
- `--close`：保存后关闭当前图纸。

## 模型尺寸

脚本采用毫米为单位，瓶高约 240 mm，瓶身最大半径约 32 mm。二维半截面位于 X-Z 平面，Z 轴为旋转轴；旋转 360° 后得到近似 500 mL 矿泉水瓶外形实体。代码中还会添加几条浅色圆环，便于在 AutoCAD 中识别瓶底、瓶身和瓶口位置。

## 关键实现位置

- `src/autocad_bottle/bottle.py` 中的 `BOTTLE_PROFILE_XZ` 定义二维截面控制点。
- `draw_profile_region()` 使用 `Add3DPoly` 绘制闭合截面并调用 `AddRegion`。
- `build_bottle()` 调用 `ModelSpace.AddRevolvedSolid(...)` 完成三维旋转实体生成。
- `save_document()` 调用 `Document.SaveAs(...)` 保存 DWG。

## 故障排查

- 如果提示无法启动 AutoCAD，请先手动启动一次 AutoCAD 2026，并确认许可弹窗或初始化向导已经处理完成。
- 如果提示缺少 `pywin32`，请在当前虚拟环境中执行 `python -m pip install pywin32`。
- 如果 AutoCAD COM ProgID 不匹配，脚本会先尝试 `AutoCAD.Application.25`，再回退到通用的 `AutoCAD.Application`。
