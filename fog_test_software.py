#!/usr/bin/env python3
"""光纤陀螺（FOG）测试软件 - 命令行版。

功能：
1. 串口采集（若安装 pyserial）。
2. 仿真数据模式（用于无硬件联调）。
3. 输出 CSV 原始数据与 JSON 测试报告。
4. 提供基础指标：零偏均值、零偏标准差、角速度峰峰值。
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Generator, Iterable, Optional


@dataclass
class GyroSample:
    timestamp: float
    rate_dps: float
    temperature_c: Optional[float] = None


@dataclass
class TestMetrics:
    sample_count: int
    duration_s: float
    sample_rate_hz: float
    bias_mean_dps: float
    bias_std_dps: float
    peak_to_peak_dps: float


class SimulatedSource:
    """用于测试流程的陀螺仿真信号源。"""

    def __init__(self, sample_rate_hz: float, bias_dps: float = 0.02, noise_dps: float = 0.005):
        self.sample_rate_hz = sample_rate_hz
        self.bias_dps = bias_dps
        self.noise_dps = noise_dps

    def stream(self, duration_s: float) -> Generator[GyroSample, None, None]:
        dt = 1.0 / self.sample_rate_hz
        total = int(duration_s * self.sample_rate_hz)
        start = time.time()
        for i in range(total):
            t = time.time() - start
            # 模拟缓慢漂移 + 噪声
            drift = 0.01 * math.sin(2 * math.pi * i / max(total, 1))
            noise = random.gauss(0.0, self.noise_dps)
            rate = self.bias_dps + drift + noise
            yield GyroSample(timestamp=t, rate_dps=rate, temperature_c=25.0 + random.uniform(-0.5, 0.5))
            time.sleep(dt)


class SerialSource:
    """串口数据源。每行格式：rate 或 rate,temp。"""

    def __init__(self, port: str, baudrate: int, sample_rate_hz: float):
        self.port = port
        self.baudrate = baudrate
        self.sample_rate_hz = sample_rate_hz

    def stream(self, duration_s: float) -> Generator[GyroSample, None, None]:
        try:
            import serial  # type: ignore
        except ImportError as exc:
            raise RuntimeError("串口模式需要安装 pyserial：pip install pyserial") from exc

        deadline = time.time() + duration_s
        t0 = time.time()
        with serial.Serial(self.port, self.baudrate, timeout=1) as ser:
            while time.time() < deadline:
                line = ser.readline().decode("utf-8", errors="ignore").strip()
                if not line:
                    continue
                parts = [p.strip() for p in line.split(",")]
                try:
                    rate = float(parts[0])
                    temp = float(parts[1]) if len(parts) > 1 else None
                except ValueError:
                    continue
                yield GyroSample(timestamp=time.time() - t0, rate_dps=rate, temperature_c=temp)


class FogTester:
    def __init__(self, source):
        self.source = source

    @staticmethod
    def calc_metrics(samples: Iterable[GyroSample], duration_s: float, sample_rate_hz: float) -> TestMetrics:
        rates = [s.rate_dps for s in samples]
        if not rates:
            raise ValueError("没有采集到有效数据，请检查连接或参数")

        return TestMetrics(
            sample_count=len(rates),
            duration_s=duration_s,
            sample_rate_hz=sample_rate_hz,
            bias_mean_dps=statistics.mean(rates),
            bias_std_dps=statistics.pstdev(rates),
            peak_to_peak_dps=max(rates) - min(rates),
        )

    def run(self, duration_s: float, sample_rate_hz: float) -> list[GyroSample]:
        return list(self.source.stream(duration_s=duration_s))


def save_csv(samples: Iterable[GyroSample], out_file: Path) -> None:
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with out_file.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp", "rate_dps", "temperature_c"])
        writer.writeheader()
        for sample in samples:
            writer.writerow(asdict(sample))


def save_report(metrics: TestMetrics, out_file: Path) -> None:
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with out_file.open("w", encoding="utf-8") as f:
        json.dump(asdict(metrics), f, ensure_ascii=False, indent=2)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="光纤陀螺测试软件（命令行）")
    parser.add_argument("--mode", choices=["sim", "serial"], default="sim", help="采集模式")
    parser.add_argument("--duration", type=float, default=10.0, help="采集时长（秒）")
    parser.add_argument("--sample-rate", type=float, default=50.0, help="采样率（Hz）")
    parser.add_argument("--port", type=str, default="COM3", help="串口号（serial 模式）")
    parser.add_argument("--baudrate", type=int, default=115200, help="串口波特率（serial 模式）")
    parser.add_argument("--csv", type=Path, default=Path("output/fog_samples.csv"), help="CSV 输出文件")
    parser.add_argument("--report", type=Path, default=Path("output/fog_report.json"), help="报告输出文件")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.mode == "sim":
        source = SimulatedSource(sample_rate_hz=args.sample_rate)
    else:
        source = SerialSource(port=args.port, baudrate=args.baudrate, sample_rate_hz=args.sample_rate)

    tester = FogTester(source)

    print(f"开始测试: mode={args.mode}, duration={args.duration}s, sample_rate={args.sample_rate}Hz")
    samples = tester.run(duration_s=args.duration, sample_rate_hz=args.sample_rate)
    metrics = tester.calc_metrics(samples, duration_s=args.duration, sample_rate_hz=args.sample_rate)

    save_csv(samples, args.csv)
    save_report(metrics, args.report)

    print("测试完成，指标如下：")
    print(json.dumps(asdict(metrics), ensure_ascii=False, indent=2))
    print(f"CSV 已保存：{args.csv}")
    print(f"报告已保存：{args.report}")


if __name__ == "__main__":
    main()
