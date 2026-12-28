import unittest
from unittest.mock import patch
from collect import HOUR, FIELDS, met_symbols, select_cycle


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

    def test_overnight_buffer_and_incomplete_latest_run(self):
        cycle = 1798416000
        start = cycle + 39 * HOUR

        def listing(kind, issue):
            count = 36 if issue == cycle else 56
            return {(start + i * 3 * HOUR, k): None for i in range(count) for k in FIELDS}

        with patch('collect.inventory', side_effect=listing):
            chosen, _, times = select_cycle(cycle + 3 * HOUR)
        self.assertEqual(chosen, cycle - 12 * HOUR)
        self.assertEqual(times[0], start)
        self.assertEqual(times[-1], start + 165 * HOUR)
        self.assertEqual(len(times), 56)
