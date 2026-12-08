"""CLI entrypoint for development host fingerprint capture, preflight validation, and launcher."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from homenet_aiss.benchmarking.launcher import launch_with_thread_controls
from homenet_aiss.benchmarking.resource_benchmark_runner import (
    BenchmarkExecutionMode,
    TrackAResourceBenchmarkRunner,
)
from homenet_aiss.benchmarking.resource_profiler import DevelopmentHostFingerprint


def main() -> int:
    parser = argparse.ArgumentParser(description="RQ1 Resource Benchmark CLI")
    parser.add_argument(
        "--generate-candidate-fingerprint",
        action="store_true",
        help="Capture and persist candidate development host fingerprint artifact.",
    )
    parser.add_argument(
        "--candidate-output",
        type=str,
        default="research/environments/rq1-development-host-fingerprint-candidate.json",
        help="Path for candidate fingerprint artifact.",
    )
    parser.add_argument(
        "--verify-formal-preflight",
        action="store_true",
        help="Run formal development host preflight audit.",
    )
    parser.add_argument(
        "--launch-controlled",
        nargs=argparse.REMAINDER,
        help="Launch a Python script under strict single-thread environment variables.",
    )

    args = parser.parse_args()

    if args.launch_controlled:
        return launch_with_thread_controls(args.launch_controlled)

    if args.generate_candidate_fingerprint:
        fp, sha = DevelopmentHostFingerprint.generate_candidate_fingerprint(
            output_path=args.candidate_output
        )
        print(f"Candidate development host fingerprint written to {args.candidate_output}")
        print(f"Candidate Fingerprint SHA-256: {sha}")
        return 0

    if args.verify_formal_preflight:
        runner = TrackAResourceBenchmarkRunner(
            mode=BenchmarkExecutionMode.FORMAL_DEVELOPMENT_HOST_RESOURCE
        )
        audit = runner.verify_preflight_guards()
        print("Formal preflight audit passed:")
        print(json.dumps(audit, indent=2))
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
