import unittest

from abiextract.abi import canonical_type, extract_events, extract_selectors, signature


class CanonicalTypeTest(unittest.TestCase):
    def test_tuple_array(self):
        param = {'type': 'tuple[]', 'components': [{'type': 'bytes32'}]}
        self.assertEqual(canonical_type(param), '(bytes32)[]')

    def test_nested_tuple(self):
        param = {
            'type': 'tuple',
            'components': [
                {'type': 'uint256'},
                {'type': 'tuple', 'components': [{'type': 'address'}]},
            ],
        }
        self.assertEqual(canonical_type(param), '(uint256,(address))')


class SignatureTest(unittest.TestCase):
    def test_signature(self):
        inputs = [{'type': 'address'}, {'type': 'uint256'}]
        self.assertEqual(signature('transfer', inputs), 'transfer(address,uint256)')


class SelectorTest(unittest.TestCase):
    def test_transfer_selector(self):
        abi = [
            {
                'type': 'function',
                'name': 'transfer',
                'inputs': [{'type': 'address'}, {'type': 'uint256'}],
            }
        ]
        records = extract_selectors(abi)
        self.assertEqual(records[0]['selector'], '0xa9059cbb')
        self.assertEqual(records[0]['signature'], 'transfer(address,uint256)')

    def test_skips_non_functions(self):
        abi = [
            {'type': 'constructor', 'inputs': []},
            {'type': 'function', 'name': 'pause', 'inputs': []},
        ]
        records = extract_selectors(abi)
        self.assertEqual([record['name'] for record in records], ['pause'])

    def test_skips_malformed_entries(self):
        abi = [None, {'type': 'function', 'name': 'pause', 'inputs': []}]
        records = extract_selectors(abi)
        self.assertEqual([record['name'] for record in records], ['pause'])


class EventTest(unittest.TestCase):
    def test_transfer_event_topic(self):
        abi = [
            {
                'type': 'event',
                'name': 'Transfer',
                'inputs': [
                    {'type': 'address', 'indexed': True},
                    {'type': 'address', 'indexed': True},
                    {'type': 'uint256', 'indexed': False},
                ],
            }
        ]
        records = extract_events(abi)
        self.assertEqual(
            records[0]['topic'],
            '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef',
        )


if __name__ == '__main__':
    unittest.main()
