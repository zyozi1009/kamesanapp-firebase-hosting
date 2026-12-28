import datetime as dt
import unittest
import collect as c


class CoastalTest(unittest.TestCase):
    def test_times_units_and_no_symbol_guessing(self):
        base = 1798441200 // 3600 * 3600
        def iso(n):
            return dt.datetime.fromtimestamp(base + n*3600, dt.timezone.utc).isoformat()
        meta = {"updated_at": iso(0), "units": {"wind_speed":"m/s", "air_temperature":"celsius"}}
        data = {"instant":{"details":{"air_temperature":-2.5,"wind_speed":8.7}}}
        slots = [{"time":iso(n),"data":data} for n in range(52)]
        obj = {"properties":{"meta":meta,"timeseries":slots}}
        self.assertEqual([str(base),str(base)] + ["-25,87,-"]*48, c.extract(obj,base))
        slots[10]["time"] = iso(11)
        with self.assertRaises(ValueError):
            c.extract(obj,base)

    def test_cache(self):
        for check, expected in [(8000,False),(11000,False),(12000,True)]:
            self.assertEqual(expected,c.due(["0","0","0","1","12000"],check))
