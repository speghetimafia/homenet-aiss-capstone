#!/usr/bin/env python3
"""Generate report figures from benchmark CSV only."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader((args.input / "samples.csv").open(encoding="utf-8")))
    disabled = [float(row["packets_per_second"]) for row in rows if row["instrumented"] == "False"]
    enabled = [float(row["packets_per_second"]) for row in rows if row["instrumented"] == "True"]
    fig, ax = plt.subplots(figsize=(7, 4.2), constrained_layout=True)
    ax.boxplot([disabled, enabled], tick_labels=["Telemetry disabled", "Telemetry enabled"], showmeans=True)
    ax.set_ylabel("Packets processed per second")
    ax.set_title("Operational pipeline throughput overhead")
    ax.grid(axis="y", alpha=.3)
    png = args.output / "F12_observability_overhead.png"
    pdf = args.output / "F12_observability_overhead.pdf"
    fig.savefig(png, dpi=220)
    fig.savefig(pdf)
    plt.close(fig)
    print(f"{png}\n{pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

