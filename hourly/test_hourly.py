import unittest
from unittest.mock import patch
from generate import WIND, HOURLY_RAIN, select_cycle, station
from holidays.hourly_feed import check

NOW = 1798448400


class HourlyTest(unittest.TestCase):
    def test_reject_invalid_data(self):
        lines = [f'HA2\t130010\t{NOW}\t{NOW - 10800}\t{NOW}'] + ['37\t100\tcloudy'] * 48
        self.assertEqual(check(lines, '130010', NOW), (NOW, NOW - 10800))
        for batch, code, now in [(lines[:-1], '130010', NOW), (lines, '123456', NOW),
                                 (lines, '130010', NOW + 7201), (lines[:-1]+['2\t101\t-'], '130010', NOW)]:
            with self.assertRaises(ValueError):
                check(batch, code, now)

    @patch('generate.inventory')
    def test_partial_new_run_uses_complete_previous_run(self, inventory):
        inventory.side_effect = [{(NOW, HOURLY_RAIN): 'r'}, {}, {(NOW, HOURLY_RAIN): 'r'}, {(NOW, WIND): 'w'}]
        cycle, tasks = select_cycle(NOW, [NOW])
        self.assertEqual(cycle, NOW - 32400)
        self.assertEqual(tasks, [(cycle, NOW, HOURLY_RAIN, 'r'), (cycle, NOW, WIND, 'w')])

    def test_reject_old_format_and_bad_wind(self):
        lines = [f'HA2\t130010\t{NOW}\t{NOW - 10800}\t{NOW}'] + ['37\t100\tcloudy'] * 48
        for last in ['-1\t1\t-', '1501\t100\t-', '10\t3\t44\t-']:
            with self.assertRaises(ValueError):
                check(lines[:-1] + [last], '130010', NOW)
        with self.assertRaises(ValueError):
            check([lines[0].replace('HA2', 'HA1')] + lines[1:], '130010', NOW)

    def test_no_interpolation(self):
        stamp = '2026-12-28T09:00:00Z'
        data = {'meta': {'updated_at': stamp, 'units': {'wind_speed':'m/s','air_temperature':'celsius'}},
                'timeseries': [{'time': stamp, 'data': {'next_1_hours': {}, 'instant': {'details': {
                    'air_temperature': -2.9, 'wind_speed': 7.2}}}}]}
        self.assertEqual(station(data, [NOW]), (NOW, {NOW: '-'}))
        with self.assertRaises(ValueError):
            station(data, [NOW, NOW+3600])
        del data['timeseries'][0]['data']['next_1_hours']
        with self.assertRaises(ValueError):
            station(data, [NOW])
