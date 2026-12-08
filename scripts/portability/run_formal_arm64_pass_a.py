#!/usr/bin/env python3
"""Host-side formal launcher for ARM64 Linux Userspace Portability Validation (Pass A).

Verifies authoritative host-side Git provenance (HEAD matching authorized commit, clean working tree),
validates all governed contract and environment checksums, generates the immutable host provenance handoff file,
and initiates the emulated ARM64 Docker execution container with appropriate read-only and writable mounts.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from homenet_aiss.core.errors import ArtifactIntegrityError, ProvenanceIntegrityError


def compute_sha256(filepath: Path | str) -> str:
    h = hashlib.sha256()
    with open(Path(filepath), "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


class HostFormalPortabilityLauncher:
    """Manages host-side preflight verification and formal Docker container execution."""

    def __init__(
        self,
        repo_root: Path | str | None = None,
        authorized_commit_override: str | None = None,
        image_tag: str = "homenet-aiss-arm64-probe:latest",
    ) -> None:
        if repo_root is None:
            self.repo_root = Path(__file__).resolve().parents[2]
        else:
            self.repo_root = Path(repo_root).resolve()

        self.authorized_commit_override = authorized_commit_override
        self.image_tag = image_tag

    def verify_host_git_state(self, required_commit: str) -> tuple[str, bool]:
        """Verifies that the host repository is clean and matches the exact authorized commit."""
        if required_commit == "PENDING_HUMAN_AUTHORIZATION":
            raise ProvenanceIntegrityError(
                "FORMAL_ARM64_EXECUTION_COMMIT_PENDING_HUMAN_AUTHORIZATION: "
                "Execution commit is not yet authorized by human decision."
            )

        try:
            head_sha = subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=self.repo_root, text=True
            ).strip()
            status_output = subprocess.check_output(
                ["git", "status", "--porcelain"], cwd=self.repo_root, text=True
            ).strip()
            is_clean = len(status_output) == 0
        except Exception as exc:
            raise ProvenanceIntegrityError(f"Failed to query git repository state on host: {exc}") from exc

        if not is_clean:
            raise ProvenanceIntegrityError(
                f"Formal ARM64 execution requires a clean working tree on the host. Uncommitted changes detected:\n{status_output}"
            )

        if head_sha != required_commit:
            raise ProvenanceIntegrityError(
                f"Host Git HEAD ({head_sha}) does not match authorized formal execution commit ({required_commit})."
            )

        return head_sha, is_clean

    def verify_governed_checksums(self) -> dict[str, str]:
        """Verifies that all host-side governance files, docker files, workloads, and models match expected SHAs."""
        contract_p = self.repo_root / "research" / "contracts" / "arm64-portability-contract.json"
        if not contract_p.is_file():
            raise ArtifactIntegrityError(f"Portability contract missing at {contract_p}")

        with open(contract_p, "r", encoding="utf-8") as f:
            contract = json.load(f)

        expected_shas = contract["governed_environment_checksums"]

        # Check Dockerfile
        dockerfile_p = self.repo_root / "docker" / "arm64" / "Dockerfile"
        if not dockerfile_p.is_file() or compute_sha256(dockerfile_p) != expected_shas["dockerfile_sha256"]:
            raise ArtifactIntegrityError(f"Dockerfile SHA mismatch or missing at {dockerfile_p}")

        # Check requirements.lock
        req_p = self.repo_root / "docker" / "arm64" / "requirements.lock"
        if not req_p.is_file() or compute_sha256(req_p) != expected_shas["requirements_sha256"]:
            raise ArtifactIntegrityError(f"Requirements lock SHA mismatch or missing at {req_p}")

        # Check fixture
        fixture_p = self.repo_root / "research" / "workloads" / "arm64-portability" / "portability_fixture_100.npz"
        if not fixture_p.is_file() or compute_sha256(fixture_p) != expected_shas["fixture_sha256"]:
            raise ArtifactIntegrityError(f"Portability fixture SHA mismatch or missing at {fixture_p}")

        # Check x86 reference outputs
        ref_p = self.repo_root / "research" / "workloads" / "arm64-portability" / "x86_reference_outputs.json"
        if not ref_p.is_file() or compute_sha256(ref_p) != expected_shas["x86_reference_sha256"]:
            raise ArtifactIntegrityError(f"x86 Reference outputs SHA mismatch or missing at {ref_p}")

        # Check Track A freeze manifest
        freeze_p = self.repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
        if not freeze_p.is_file() or compute_sha256(freeze_p) != expected_shas["freeze_manifest_sha256"]:
            raise ArtifactIntegrityError(f"Track A Freeze Manifest SHA mismatch or missing at {freeze_p}")

        # Check Danmini Doorbell model artifacts
        with open(freeze_p, "r", encoding="utf-8") as f:
            freeze_man = json.load(f)
        dev_spec = freeze_man["devices"]["Danmini_Doorbell"]
        exp_track_a = self.repo_root / "experiments" / "track_a" / "HN-AISS-P1B-20260816-001" / "attempt_001"

        prep_p = exp_track_a / dev_spec["preprocessor"]["relative_path"]
        if not prep_p.is_file() or compute_sha256(prep_p) != dev_spec["preprocessor"]["sha256"]:
            raise ArtifactIntegrityError(f"Preprocessor SHA mismatch at {prep_p}")

        if_p = exp_track_a / dev_spec["isolation_forest_primary"]["relative_path"]
        if not if_p.is_file() or compute_sha256(if_p) != dev_spec["isolation_forest_primary"]["sha256"]:
            raise ArtifactIntegrityError(f"Isolation Forest SHA mismatch at {if_p}")

        for s in [42, 1337, 2026, 7, 99]:
            seed_info = dev_spec["autoencoder"]["retained_seed_models"][str(s)]
            ckpt_p = exp_track_a / seed_info["checkpoint_relative_path"]
            if not ckpt_p.is_file() or compute_sha256(ckpt_p) != seed_info["checkpoint_sha256"]:
                raise ArtifactIntegrityError(f"Autoencoder seed {s} checkpoint SHA mismatch at {ckpt_p}")

        return expected_shas

    def inspect_docker_image_identity(self) -> tuple[str, str]:
        """Inspects Docker daemon for the target image and retrieves its immutable ID/RepoDigest."""
        try:
            image_id = subprocess.check_output(
                ["docker", "inspect", "-f", "{{.Id}}", self.image_tag], text=True
            ).strip()
            repo_digests = subprocess.check_output(
                ["docker", "inspect", "-f", "{{json .RepoDigests}}", self.image_tag], text=True
            ).strip()
        except Exception as exc:
            image_id = "UNAVAILABLE"
            repo_digests = "[]"

        return image_id, repo_digests

    def generate_host_provenance_handoff(
        self,
        authorized_commit: str,
        observed_head: str,
        is_clean: bool,
        image_id: str,
        governed_shas: dict[str, str],
        output_path: Path | str,
    ) -> Path:
        """Generates immutable host-to-container provenance handoff artifact."""
        out_p = Path(output_path).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)

        handoff_data = {
            "handoff_schema_version": "1.0.0",
            "source_provenance": {
                "authorized_git_commit": authorized_commit,
                "observed_host_git_commit": observed_head,
                "host_git_clean": is_clean,
            },
            "container_image_provenance": {
                "image_tag": self.image_tag,
                "image_id": image_id,
            },
            "governed_input_hashes": governed_shas,
        }

        with open(out_p, "w", encoding="utf-8") as f:
            json.dump(handoff_data, f, indent=2)

        return out_p

    def build_docker_run_command(self, handoff_path: Path | str) -> list[str]:
        """Constructs the container execution command with read-only inputs and writable output evidence mount."""
        handoff_p = Path(handoff_path).resolve()
        models_track_a = (self.repo_root / "experiments" / "track_a").resolve()
        contracts_dir = (self.repo_root / "research" / "contracts").resolve()
        workloads_dir = (self.repo_root / "research" / "workloads" / "arm64-portability").resolve()
        output_exp_dir = (self.repo_root / "experiments" / "portability").resolve()
        output_exp_dir.mkdir(parents=True, exist_ok=True)

        cmd = [
            "docker", "run", "--rm",
            "--platform", "linux/arm64",
            "-v", f"{models_track_a}:/app/experiments/track_a:ro",
            "-v", f"{contracts_dir}:/app/research/contracts:ro",
            "-v", f"{workloads_dir}:/app/research/workloads/arm64-portability:ro",
            "-v", f"{output_exp_dir}:/app/experiments/portability:rw",
            self.image_tag,
            "--mode", "FORMAL_ARM64_PASS_A",
            "--repo-root", "/app",
            "--handoff-path", "/app/research/workloads/arm64-portability/host_provenance_handoff.json",
        ]
        return cmd

    def run_host_preflight(self) -> dict[str, Any]:
        """Executes full host-side preflight and writes handoff file."""
        contract_p = self.repo_root / "research" / "contracts" / "arm64-portability-contract.json"
        with open(contract_p, "r", encoding="utf-8") as f:
            contract = json.load(f)

        authorized_commit = (
            self.authorized_commit_override
            if self.authorized_commit_override is not None
            else contract.get("authorized_formal_arm64_execution_commit", "PENDING_HUMAN_AUTHORIZATION")
        )

        # 1. Verify Host Git State
        head_sha, is_clean = self.verify_host_git_state(authorized_commit)

        # 2. Verify Governed Checksums
        governed_shas = self.verify_governed_checksums()

        # 3. Inspect Image Identity
        image_id, repo_digests = self.inspect_docker_image_identity()

        # 4. Generate Handoff File
        handoff_p = self.repo_root / "research" / "workloads" / "arm64-portability" / "host_provenance_handoff.json"
        self.generate_host_provenance_handoff(
            authorized_commit=authorized_commit,
            observed_head=head_sha,
            is_clean=is_clean,
            image_id=image_id,
            governed_shas=governed_shas,
            output_path=handoff_p,
        )

        return {
            "authorized_commit": authorized_commit,
            "observed_head": head_sha,
            "is_clean": is_clean,
            "image_id": image_id,
            "handoff_path": str(handoff_p),
            "governed_shas": governed_shas,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description="Host-side formal launcher for ARM64 portability validation.")
    parser.add_argument("--repo-root", type=str, default=None, help="Repository root path.")
    parser.add_argument("--authorized-commit", type=str, default=None, help="Authorized commit override.")
    parser.add_argument("--image-tag", type=str, default="homenet-aiss-arm64-probe:latest", help="Target Docker image tag.")
    parser.add_argument("--dry-run-preflight", action="store_true", help="Run host preflight checks only, do not launch container.")
    args = parser.parse_args()

    launcher = HostFormalPortabilityLauncher(
        repo_root=args.repo_root,
        authorized_commit_override=args.authorized_commit,
        image_tag=args.image_tag,
    )

    print("=== Host-Side Formal ARM64 Launcher Preflight ===")
    try:
        preflight_info = launcher.run_host_preflight()
        print("Host preflight PASSED.")
        print(f"  Authorized Commit: {preflight_info['authorized_commit']}")
        print(f"  Observed Git HEAD: {preflight_info['observed_head']}")
        print(f"  Host Working Tree Clean: {preflight_info['is_clean']}")
        print(f"  Docker Image ID: {preflight_info['image_id']}")
    except (ProvenanceIntegrityError, ArtifactIntegrityError) as err:
        print(f"HOST PREFLIGHT FAILED: {err}", file=sys.stderr)
        return 1

    if args.dry_run_preflight:
        print("Dry-run preflight complete. Container not launched.")
        return 0

    cmd = launcher.build_docker_run_command(preflight_info["handoff_path"])
    print(f"Launching Docker Container:\n{' '.join(cmd)}")
    result = subprocess.run(cmd)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
