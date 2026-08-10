'''Command line entry point for ABI selector extraction.'''

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .abi import extract_events, extract_selectors


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='abiextract',
        description='Extract function selectors and event topics from an ABI JSON array.',
    )
    parser.add_argument('abi', type=Path, help='Path to the ABI JSON file')
    parser.add_argument(
        '--selectors',
        action='store_true',
        help='Print function selectors (default)',
    )
    parser.add_argument(
        '--events',
        action='store_true',
        help='Print event signature topics',
    )
    parser.add_argument(
        '--json',
        action='store_true',
        help='Emit records as JSON instead of plain text',
    )
    return parser


def _load_abi(path: Path) -> list:
    payload = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(payload, list):
        raise ValueError('ABI must be a JSON array')
    return payload


def _print_plain(records: list[dict]) -> None:
    for record in records:
        value = record.get('selector') or record.get('topic')
        print(record['signature'] + ' ' + value)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        abi = _load_abi(args.abi)
    except OSError as exc:
        print(f'abiextract: {exc}', file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f'abiextract: invalid JSON: {exc}', file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f'abiextract: {exc}', file=sys.stderr)
        return 2

    want_events = args.events
    want_selectors = args.selectors or not want_events
    records: list[dict] = []
    if want_selectors:
        records.extend(extract_selectors(abi))
    if want_events:
        records.extend(extract_events(abi))

    if args.json:
        print(json.dumps(records, indent=2))
    else:
        _print_plain(records)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
