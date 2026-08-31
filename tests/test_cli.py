import json
import tempfile
import unittest
from pathlib import Path

from abiextract.cli import main


ABI = [
    {
        'type': 'function',
        'name': 'transfer',
        'inputs': [{'type': 'address'}, {'type': 'uint256'}],
    },
    {
        'type': 'event',
        'name': 'Transfer',
        'inputs': [
            {'type': 'address'},
            {'type': 'address'},
            {'type': 'uint256'},
        ],
    },
]


class CliTest(unittest.TestCase):
    def _write_abi(self, directory: str) -> Path:
        path = Path(directory) / 'token.abi.json'
        path.write_text(json.dumps(ABI), encoding='utf-8')
        return path

    def test_selectors_default(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self._write_abi(directory)
            self.assertEqual(main([str(path)]), 0)

    def test_json_events(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self._write_abi(directory)
            self.assertEqual(main([str(path), '--events', '--json']), 0)

    def test_bad_json_returns_two(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'bad.json'
            path.write_text('{', encoding='utf-8')
            self.assertEqual(main([str(path)]), 2)


if __name__ == '__main__':
    unittest.main()
