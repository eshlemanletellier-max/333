#!/usr/bin/env bash
set -euo pipefail

# 光纤陀螺测试软件一键启动（Linux/macOS）
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi

source .venv/bin/activate
python -m pip install --upgrade pip >/dev/null
pip install -r requirements.txt

# 默认启动仿真模式，可自行修改参数
python fog_test_software.py --mode sim --duration 10 --sample-rate 50
