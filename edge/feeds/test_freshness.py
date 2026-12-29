import unittest
from freshness import recovery, deadlines


class RecoveryTest(unittest.TestCase):
    def test_recheck_under_lock(self):
        values = deadlines()
        self.assertEqual(set(values), {"hourly", "outlook", "coastal", "temperature"})
        for kind, cutoff in values.items():
            self.assertEqual(recovery(kind, values, cutoff, lambda: self.fail()), kind)
            self.assertEqual(recovery(kind, values, cutoff - 1, lambda: values), "skip")
            self.assertEqual(recovery(kind, values, cutoff - 1, lambda: {}), "publish")
            self.assertEqual(recovery(kind, values, cutoff - 1, lambda: {kind: cutoff-1}), "publish")
        with self.assertRaises(ValueError):
            recovery("holidays", values, 0)
