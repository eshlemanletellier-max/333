@echo off
setlocal

REM 光纤陀螺测试软件一键启动（Windows）
if not exist .venv (
  py -3 -m venv .venv
)

call .venv\Scripts\activate
python -m pip install --upgrade pip >nul
pip install -r requirements.txt

REM 默认启动仿真模式，可自行修改参数
python fog_test_software.py --mode sim --duration 10 --sample-rate 50

endlocal
