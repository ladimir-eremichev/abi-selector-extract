# abi-selector-extract

Pull function selectors and event topics out of an ABI JSON file. Pure stdlib Python, no RPC, no network.

## Quick start

```sh
python -m abiextract token.abi.json --selectors
```

Install the console script locally if that is easier:

```sh
python -m pip install -e .
abiextract token.abi.json --events
```

## Flags

| Flag | Default | What it does |
| --- | --- | --- |
| `abi` | required | Path to a JSON array containing ABI entries. |
| `--selectors` | on | Print function selectors. |
| `--events` | off | Print event signature topics. |
| `--json` | off | Emit structured records instead of plain lines. |
| `--help` | off | Show argparse help and exit 0. |

`--selectors` and `--events` can be combined. With neither flag the tool behaves like `--selectors`.

## Output

Plain output is one record per line:

```text
transfer(address,uint256) 0xa9059cbb
Transfer(address,address,uint256) 0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef
```

JSON output keeps the kind and named fields:

```json
[
  {
    "kind": "function",
    "name": "transfer",
    "signature": "transfer(address,uint256)",
    "selector": "0xa9059cbb"
  }
]
```

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Records were written. |
| `2` | Missing file, invalid JSON, or ABI payload is not an array. |

Malformed ABI entries are skipped; the command still exits `0` when the payload itself is valid.

## Sample input

```json
[
  {
    "type": "function",
    "name": "transfer",
    "inputs": [{"type": "address"}, {"type": "uint256"}]
  }
]
```

## Tests

```sh
python -m unittest discover -s tests -v
```

Canonical types cover tuples and tuple arrays. Known selectors are checked against transfer and the ERC-20 Transfer event topic.
