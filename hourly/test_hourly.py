import unittest
from unittest.mock import patch
from generate import HOURLY_RAIN, select_cycle, station
from holidays.hourly_feed import check

NOW = 1798448400


class HourlyTest(unittest.TestCase):
    def test_reject_invalid_data(self):
        lines = [f'HA1\t130010\t{NOW}\t{NOW - 10800}\t{NOW}'] + ['-4\t37\t100\tcloudy'] * 48
        self.assertEqual(check(lines, '130010', NOW), (NOW, NOW - 10800))
        for batch, code, now in [(lines[:-1], '130010', NOW), (lines, '123456', NOW),
                                 (lines, '130010', NOW + 7201), (lines[:-1]+['0\t2\t101\t-'], '130010', NOW)]:
            with self.assertRaises(ValueError):
                check(batch, code, now)

    @patch('generate.inventory')
    def test_partial_new_run_uses_complete_previous_run(self, inventory):
        inventory.side_effect = [{}, {(NOW, HOURLY_RAIN): 'test'}]
        self.assertEqual(select_cycle(NOW, [NOW])[0], NOW - 32400)

    def test_no_interpolation(self):
        stamp = '2026-12-28T09:00:00Z'
        data = {'meta': {'updated_at': stamp, 'units': {'wind_speed':'m/s','air_temperature':'celsius'}},
                'timeseries': [{'time': stamp, 'data': {'next_1_hours': {}, 'instant': {'details': {
                    'air_temperature': -2.9, 'wind_speed': 7.2}}}}]}
        self.assertEqual(station(data, [NOW]), (NOW, {NOW: (-3, 72, '-')}))
        with self.assertRaises(ValueError):
            station(data, [NOW, NOW+3600])
        del data['timeseries'][0]['data']['next_1_hours']
        with self.assertRaises(ValueError):
            station(data, [NOW])
