'''ABI helpers: canonical signatures and Keccak-256 selectors.'''

from __future__ import annotations

MASK = (1 << 64) - 1

ROTATION = [
    [0, 36, 3, 41, 18],
    [1, 44, 10, 45, 2],
    [62, 6, 43, 15, 61],
    [28, 55, 25, 21, 56],
    [27, 20, 39, 8, 14],
]

ROUND_CONSTANTS = [
    0x0000000000000001,
    0x0000000000008082,
    0x800000000000808a,
    0x8000000080008000,
    0x000000000000808b,
    0x0000000080000001,
    0x8000000080008081,
    0x8000000000008009,
    0x000000000000008a,
    0x0000000000000088,
    0x0000000080008009,
    0x000000008000000a,
    0x000000008000808b,
    0x800000000000008b,
    0x8000000000008089,
    0x8000000000008003,
    0x8000000000008002,
    0x8000000000000080,
    0x000000000000800a,
    0x800000008000000a,
    0x8000000080008081,
    0x8000000000008080,
    0x0000000080000001,
    0x8000000080008008,
]


def _rol(value: int, shift: int) -> int:
    if shift == 0:
        return value & MASK
    return ((value << shift) | (value >> (64 - shift))) & MASK


def _keccak_f(state: list[int]) -> None:
    for rc in ROUND_CONSTANTS:
        columns = [
            state[x] ^ state[x + 5] ^ state[x + 10] ^ state[x + 15] ^ state[x + 20]
            for x in range(5)
        ]
        delta = [
            columns[(x - 1) % 5] ^ _rol(columns[(x + 1) % 5], 1)
            for x in range(5)
        ]
        for x in range(5):
            for y in range(5):
                state[x + 5 * y] ^= delta[x]

        lanes = [0] * 25
        for x in range(5):
            for y in range(5):
                lanes[y + 5 * ((2 * x + 3 * y) % 5)] = _rol(
                    state[x + 5 * y], ROTATION[x][y]
                )

        for x in range(5):
            for y in range(5):
                state[x + 5 * y] = (
                    lanes[x + 5 * y]
                    ^ ((~lanes[(x + 1) % 5 + 5 * y]) & lanes[(x + 2) % 5 + 5 * y])
                ) & MASK
        state[0] ^= rc


def _pad(data: bytes, rate: int) -> bytes:
    missing = rate - (len(data) % rate)
    if missing == 1:
        return data + bytes([0x81])
    return data + bytes([0x01]) + bytes([0x00]) * (missing - 2) + bytes([0x80])


def keccak256(data: bytes) -> bytes:
    rate = 136
    state = [0] * 25
    padded = _pad(data, rate)
    for offset in range(0, len(padded), rate):
        block = padded[offset : offset + rate]
        for lane in range(rate // 8):
            state[lane] ^= int.from_bytes(block[lane * 8 : lane * 8 + 8], 'little')
        _keccak_f(state)

    output = bytearray()
    while len(output) < 32:
        for lane in range(rate // 8):
            output.extend(state[lane].to_bytes(8, 'little'))
        if len(output) < 32:
            _keccak_f(state)
    return bytes(output[:32])


def canonical_type(param: dict) -> str:
    if not isinstance(param, dict):
        return ''
    type_name = param.get('type', '')
    if not isinstance(type_name, str):
        return ''
    if type_name.startswith('tuple'):
        components = param.get('components', [])
        inner = ','.join(canonical_type(component) for component in components)
        return f'({inner}){type_name[5:]}'
    return type_name


def signature(name: str, inputs: list[dict]) -> str:
    args = ','.join(canonical_type(item) for item in inputs)
    return name + '(' + args + ')'


def _records(abi: list, entry_type: str) -> list[dict]:
    records = []
    for entry in abi:
        if not isinstance(entry, dict) or entry.get('type') != entry_type:
            continue
        name = entry.get('name')
        if not isinstance(name, str) or not name:
            continue
        inputs = entry.get('inputs', [])
        if not isinstance(inputs, list):
            inputs = []
        sig = signature(name, inputs)
        digest = '0x' + keccak256(sig.encode('utf-8')).hex()
        if entry_type == 'function':
            records.append(
                {
                    'kind': 'function',
                    'name': name,
                    'signature': sig,
                    'selector': digest[:10],
                }
            )
        else:
            records.append(
                {
                    'kind': 'event',
                    'name': name,
                    'signature': sig,
                    'topic': digest,
                }
            )
    return records


def extract_selectors(abi: list) -> list[dict]:
    return _records(abi, 'function')


def extract_events(abi: list) -> list[dict]:
    return _records(abi, 'event')
