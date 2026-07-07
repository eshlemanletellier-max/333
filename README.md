# autocad-bottle

一个完整、可直接运行的 Python 3.14 项目，用 **pywin32 + AutoCAD COM Automation + ActiveX API** 自动控制中文版 AutoCAD 2026，在 Windows 11 上生成约 500mL 的三维矿泉水瓶模型，并保存为 `bottle.dwg`。

本项目不需要修改 AutoCAD 安装目录，不使用 AutoLISP、VBA、C#、.NET、ObjectARX、Fusion360 API 或 FreeCAD API；整个流程都由 Python 自动控制 AutoCAD。

## 功能

运行程序后会自动完成：

1. 连接 AutoCAD 2026。
2. 如果 AutoCAD 未启动，则自动启动。
3. 新建 DWG 图纸。
4. 设置毫米单位。
5. 使用 Python 生成矿泉水瓶二维半截面轮廓。
6. 通过 ActiveX `AddRegion` 创建 Region。
7. 通过 ActiveX `AddRevolvedSolid` 执行 360° 旋转。
8. 生成真正的 3D Solid，而不是 Surface。
9. 执行 Zoom Extents。
10. 切换等轴测视图。
11. 保存为 `bottle.dwg`。
12. 程序结束。

## 模型尺寸

单位：毫米。

- 总高度：约 240 mm
- 最大直径：约 64 mm
- 类型：约 500mL PET 矿泉水瓶
- 包含：瓶底、瓶身、收腰、瓶肩、瓶口、瓶盖位置
- 轮廓：使用多段平滑过渡点生成连续可旋转区域

## 环境要求

- Windows 11
- Python 3.14
- 中文版 AutoCAD 2026（已安装、已授权、可正常手动启动）
- pywin32

> 注意：AutoCAD COM Automation 只能在 Windows 桌面环境中工作，不能在 Linux、macOS、WSL 或无桌面会话的服务环境中直接运行。

## 安装步骤

建议在项目目录中创建虚拟环境：

```powershell
cd autocad-bottle
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

也可以用可编辑模式安装命令行入口：

```powershell
python -m pip install -e .
```

## 如何运行

方式一：直接运行模块：

```powershell
python -m autocad_bottle.main
```

方式二：安装为可编辑包后运行命令：

```powershell
autocad-bottle
```

指定输出路径：

```powershell
python -m autocad_bottle.main --output C:\Users\Public\Documents\bottle.dwg
```

开启详细日志：

```powershell
python -m autocad_bottle.main --verbose
```

## 如何生成 bottle.dwg

1. 确认 AutoCAD 2026 可以手动打开，并且没有授权弹窗阻塞。
2. 打开 PowerShell。
3. 进入项目目录。
4. 安装依赖。
5. 运行：

```powershell
python -m autocad_bottle.main
```

默认会在当前工作目录生成：

```text
bottle.dwg
```

如果当前目录已有 `bottle.dwg`，程序会先删除旧文件，再保存新文件。

## AutoCAD COM 配置说明

程序优先使用 AutoCAD 2026 的 COM ProgID：

```text
AutoCAD.Application.25
```

如果连接失败，会回退到通用 ProgID：

```text
AutoCAD.Application
```

这通常可以连接到当前已注册的 AutoCAD 版本。AutoCAD 安装完成后会自动注册 COM 组件，一般不需要手动配置，也不需要修改 AutoCAD 安装目录。

如果 COM 无法连接，请检查：

- AutoCAD 2026 是否已正确安装。
- AutoCAD 是否能手动正常启动。
- 是否存在首次启动设置、登录、授权、隐私确认等弹窗。
- Python 与 AutoCAD 是否运行在同一 Windows 用户桌面会话中。
- 是否用管理员权限混合运行：例如 AutoCAD 以管理员权限运行，而 Python 不是，可能导致 COM 连接异常。建议二者使用相同权限级别。

## Python 3.14 注意事项

- 请确认 pywin32 版本支持当前 Python 3.14 环境。
- 如果 `pip install pywin32` 找不到合适 wheel，请先升级 pip：

```powershell
python -m pip install --upgrade pip setuptools wheel
python -m pip install pywin32
```

- 如果使用多个 Python 版本，请明确使用：

```powershell
py -3.14 -m pip install -r requirements.txt
py -3.14 -m autocad_bottle.main
```

## 可能出现的错误

### 未安装 pywin32

错误现象：

```text
未安装 pywin32，无法使用 AutoCAD COM Automation
```

解决：

```powershell
py -3.14 -m pip install pywin32
```

### AutoCAD 未授权或首次启动弹窗阻塞

错误现象：程序启动 AutoCAD 后超时，或者 COM 调用失败。

解决：

1. 手动打开 AutoCAD 2026。
2. 完成登录、授权、许可确认和首次启动设置。
3. 关闭 AutoCAD。
4. 再运行本程序。

### COM 连接失败

可能原因：

- AutoCAD 未正确注册 COM。
- AutoCAD 与 Python 权限级别不同。
- AutoCAD 安装损坏。
- 当前不是交互式 Windows 桌面会话。

建议：

```powershell
python -m autocad_bottle.main --verbose
```

查看详细日志，并确认 AutoCAD 可手动启动。

### 保存失败

可能原因：

- 输出目录没有写入权限。
- `bottle.dwg` 正被 AutoCAD 或其他程序占用。
- 路径包含无权限位置。

解决：

```powershell
python -m autocad_bottle.main --output C:\Users\Public\Documents\bottle.dwg
```

### Region 或 Revolve 失败

可能原因：

- AutoCAD 当前命令被人工操作打断。
- 当前图纸状态异常。
- COM 调用被未关闭的对话框阻塞。

解决：关闭 AutoCAD 中所有模态弹窗，重新运行程序。

## 项目结构

```text
autocad-bottle/
├── README.md
├── pyproject.toml
├── requirements.txt
└── src/
    └── autocad_bottle/
        ├── __init__.py
        ├── bottle.py
        ├── cad.py
        ├── config.py
        ├── geometry.py
        ├── main.py
        └── utils.py
```
