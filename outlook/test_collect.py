import unittest
from collect import met_symbols


class TestSymbols(unittest.TestCase):
    def test_night_and_six_hour_coverage(self):
        source = {'meta': {'updated_at': '2026-12-01T00:00:00Z'}, 'timeseries': [
            {'time': '2026-12-01T00:00:00Z', 'data': {
                'next_1_hours': {'summary': {'symbol_code': 'clearsky_night'}},
                'next_6_hours': {'summary': {'symbol_code': 'rain'}}
            }}
        ]}
        issued, icons = met_symbols(source, [1796083200 + n * 10800 for n in range(3)])
        self.assertEqual(icons, {issued: '1:clearsky_night', issued + 10800: '6:rain'})
