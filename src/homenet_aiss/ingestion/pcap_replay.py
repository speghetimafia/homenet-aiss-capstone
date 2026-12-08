"""Replay a local PCAP into deterministic passive metadata, with no model inference."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from scapy.utils import PcapReader
from homenet_aiss.ingestion.sniffer import PacketParser


def replay(pcap_path: Path, output_path: Path) -> int:
    """Write a new JSONL file containing source-hashed, timestamped packet observations."""
    pcap_path = pcap_path.resolve(strict=True)
    output_path = output_path.resolve()
    if not pcap_path.is_file():
        raise ValueError('PCAP source must be a file')
    if output_path.exists():
        raise FileExistsError(f'Replay output already exists: {output_path}')
    digest = hashlib.sha256()
    with pcap_path.open('rb') as source:
        for block in iter(lambda: source.read(65536), b''):
            digest.update(block)
    source_hash = digest.hexdigest()
    session = 'PCAP-REPLAY-' + source_hash[:16]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix='.pcap-replay-', dir=output_path.parent)
    count = 0
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as target, PcapReader(str(pcap_path)) as reader:
            for index, packet in enumerate(reader):
                metadata = PacketParser.parse(packet, interface='PCAP_REPLAY', session_id=session)
                observed = datetime.fromtimestamp(float(packet.time), tz=timezone.utc).isoformat()
                metadata = metadata.model_copy(update={'timestamp_utc': observed})
                record = {'mode':'PCAP_REPLAY', 'source_sha256':source_hash, 'packet_index':index,
                          'capture_timestamp_utc':observed, 'metadata':metadata.model_dump(),
                          'feature_extraction':'NOT_IMPLEMENTED', 'model_inference':'NOT_PERFORMED'}
                target.write(json.dumps(record, sort_keys=True) + '\n')
                count += 1
        os.link(temp_name, output_path)
    finally:
        os.unlink(temp_name)
    return count


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pcap', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        count = replay(args.pcap, args.output)
    except Exception as exc:
        parser.exit(1, f'PCAP replay failed: {exc}\n')
    print(f'Replayed {count} packet(s); no feature extraction or model inference performed.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
