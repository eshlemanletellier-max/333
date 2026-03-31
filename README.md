# 光纤陀螺测试软件

这是一个可直接运行的 **光纤陀螺（FOG）测试软件** 命令行版本，支持：

- 仿真数据采集（无硬件时也可验证流程）
- 串口采集（对接实际陀螺设备）
- 输出原始 CSV 数据和 JSON 测试报告
- 计算基础指标：零偏均值、零偏标准差、峰峰值

## 多久可以在电脑直接运行？

- **Windows（首次）**：约 **3~5 分钟**（创建虚拟环境 + 安装依赖）
- **Linux/macOS（首次）**：约 **3~5 分钟**
- **再次运行**：通常 **10~30 秒**

> 你现在就可以直接运行，按下面“一键启动”即可。

## 一键启动

### Windows

双击 `run_fog_test.bat`，或在终端运行：

```bat
run_fog_test.bat
```

### Linux / macOS

```bash
./run_fog_test.sh
```

## 手动启动（可选）

```bash
python3 fog_test_software.py --mode sim --duration 5 --sample-rate 20
```

运行后会在 `output/` 目录生成：

- `fog_samples.csv`：采样原始数据
- `fog_report.json`：测试指标报告

## 串口模式

若需要串口采集：

```bash
pip install -r requirements.txt
python3 fog_test_software.py --mode serial --port COM3 --baudrate 115200 --duration 30 --sample-rate 100
```

串口输入每行格式：

- `rate`
- 或 `rate,temp`

例如：

```text
0.0123,26.4
```

## 主要参数

- `--mode`：`sim` 或 `serial`
- `--duration`：采集时长（秒）
- `--sample-rate`：采样率（Hz）
- `--port`：串口号（serial 模式）
- `--baudrate`：串口波特率（serial 模式）
- `--csv`：CSV 输出文件路径
- `--report`：JSON 报告输出文件路径
