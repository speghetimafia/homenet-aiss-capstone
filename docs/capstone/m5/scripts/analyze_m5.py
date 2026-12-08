#!/usr/bin/env python3
"""Derive report tables and dependency-free SVG figures from M5 raw samples."""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path
from statistics import mean, stdev


def f(row: dict[str, str], key: str) -> float | None:
    value = row.get(key, "")
    try:
        return float(value) if value else None
    except ValueError:
        return None


def ci95(values: list[float]) -> tuple[float, float]:
    if len(values) < 2:
        return (mean(values) if values else float("nan"), float("nan"))
    half = 1.96 * stdev(values) / math.sqrt(len(values))
    return mean(values), half


def svg_chart(path: Path, title: str, x_label: str, y_label: str, series: dict[str, list[tuple[float, float]]]) -> None:
    width, height = 960, 560
    left, right, top, bottom = 90, 30, 70, 85
    plot_w, plot_h = width - left - right, height - top - bottom
    points = [point for values in series.values() for point in values]
    if not points:
        return
    xmin, xmax = min(x for x, _ in points), max(x for x, _ in points)
    ymin, ymax = 0.0, max(y for _, y in points) * 1.12 or 1.0
    if xmax == xmin:
        xmax = xmin + 1
    def px(x: float) -> float: return left + (x - xmin) / (xmax - xmin) * plot_w
    def py(y: float) -> float: return top + plot_h - (y - ymin) / (ymax - ymin) * plot_h
    colors = ["#1d4ed8", "#b45309", "#047857", "#9333ea", "#dc2626"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           '<style>text{font-family:Arial,sans-serif;fill:#17202a} .grid{stroke:#d8dee6;stroke-width:1} .axis{stroke:#17202a;stroke-width:2}</style>',
           f'<rect width="100%" height="100%" fill="white"/><text x="{width/2}" y="32" text-anchor="middle" font-size="20" font-weight="bold">{title}</text>']
    for i in range(6):
        y = top + i * plot_h / 5
        value = ymax * (1 - i / 5)
        out.append(f'<line class="grid" x1="{left}" y1="{y:.1f}" x2="{left+plot_w}" y2="{y:.1f}"/>')
        out.append(f'<text x="{left-10}" y="{y+5:.1f}" text-anchor="end" font-size="12">{value:.2f}</text>')
    out += [f'<line class="axis" x1="{left}" y1="{top+plot_h}" x2="{left+plot_w}" y2="{top+plot_h}"/>',
            f'<line class="axis" x1="{left}" y1="{top}" x2="{left}" y2="{top+plot_h}"/>',
            f'<text x="{left+plot_w/2}" y="{height-28}" text-anchor="middle" font-size="14">{x_label}</text>',
            f'<text x="18" y="{top+plot_h/2}" transform="rotate(-90 18 {top+plot_h/2})" text-anchor="middle" font-size="14">{y_label}</text>']
    for index, (label, values) in enumerate(series.items()):
        color = colors[index % len(colors)]
        coords = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in values)
        out.append(f'<polyline fill="none" stroke="{color}" stroke-width="3" points="{coords}"/>')
        for x, y in values:
            out.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="4" fill="{color}"/>')
        ly = 58 + index * 20
        out.append(f'<line x1="{width-230}" y1="{ly}" x2="{width-205}" y2="{ly}" stroke="{color}" stroke-width="3"/>')
        out.append(f'<text x="{width-198}" y="{ly+5}" font-size="12">{label}</text>')
    out.append('</svg>')
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = list(csv.DictReader((args.input / "samples.csv").open(encoding="utf-8")))
    args.output.mkdir(parents=True, exist_ok=True)

    throughput_rows: list[dict[str, object]] = []
    for config in sorted({r["config"] for r in rows if r["group"] == "M5-A/B/C/H"}):
        for level in sorted({int(r["level"]) for r in rows if r["group"] == "M5-A/B/C/H" and r["config"] == config}):
            values = [f(r, "throughput_pps") for r in rows if r["group"] == "M5-A/B/C/H" and r["config"] == config and int(r["level"]) == level]
            values = [v for v in values if v is not None]
            avg, half = ci95(values)
            accepted = [f(r, "accepted_packets") for r in rows if r["group"] == "M5-A/B/C/H" and r["config"] == config and int(r["level"]) == level]
            dropped = [f(r, "rejected_packets") for r in rows if r["group"] == "M5-A/B/C/H" and r["config"] == config and int(r["level"]) == level]
            throughput_rows.append({"config": config, "input_packets": level, "repetitions": len(values), "throughput_mean_pps": avg,
                                    "throughput_ci95_pps": half, "accepted_mean": mean([x for x in accepted if x is not None]),
                                    "rejected_mean": mean([x for x in dropped if x is not None])})
    with (args.output / "throughput_and_drops.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(throughput_rows[0])); writer.writeheader(); writer.writerows(throughput_rows)

    inference_rows = [r for r in rows if r["group"] == "M5-B"]
    with (args.output / "inference_latency.csv").open("w", newline="", encoding="utf-8") as stream:
        fields = ["config", "repetition", "model_load_latency", "inference_latency", "throughput_pps", "threshold", "model_sha256"]
        writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader(); writer.writerows({k: r.get(k, "") for k in fields} for r in inference_rows)
    api_rows = [r for r in rows if r["group"] == "M5-G"]
    with (args.output / "api_latency.csv").open("w", newline="", encoding="utf-8") as stream:
        fields = ["config", "repetition", "api_latency", "throughput_rps"]
        writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader(); writer.writerows({k: r.get(k, "") for k in fields} for r in api_rows)
    deception_rows = [r for r in rows if r["group"] == "M5-F"]
    with (args.output / "deception_timing.csv").open("w", newline="", encoding="utf-8") as stream:
        fields = ["repetition", "startup_ms", "stop_ms", "connection_latency", "event_count", "evidence_integrity"]
        writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader(); writer.writerows({k: r.get(k, "") for k in fields} for r in deception_rows)
    resilience_rows = [r for r in rows if r["group"] == "M5-I"]
    with (args.output / "resilience_timing.csv").open("w", newline="", encoding="utf-8") as stream:
        fields = ["config", "repetition", "latency_ms", "events"]
        writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader(); writer.writerows({k: r.get(k, "") for k in fields} for r in resilience_rows)

    series: dict[str, list[tuple[float, float]]] = {}
    for config in sorted({str(r["config"]) for r in throughput_rows}):
        series[config] = [(float(r["input_packets"]), float(r["throughput_mean_pps"])) for r in throughput_rows if r["config"] == config]
    svg_chart(args.output / "throughput_vs_load.svg", "M5 rootless operational throughput", "Input PacketMetadata per run", "Packets per second", series)
    latency_series: dict[str, list[tuple[float, float]]] = {}
    for config in ("complete_nonadaptive", "inference_policy_simulated"):
        values = []
        for r in rows:
            if r["group"] == "M5-A/B/C/H" and r["config"] == config:
                raw = r.get("end_to_end_latency", "")
                if raw and "p50_ms" in raw:
                    try: values.append((float(r["level"]), float(raw.split("'p50_ms': ")[1].split(",")[0])))
                    except (ValueError, IndexError): pass
        if values: latency_series[config] = values
    svg_chart(args.output / "end_to_end_latency_vs_load.svg", "M5 end-to-end latency p50", "Input packets per run", "p50 latency (ms)", latency_series)
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
