from datetime import datetime, timedelta
from pathlib import Path
import tempfile
import unittest
from collect import JST, STEP, STAMP, plan, shard, stage, temperatures


class TestCollector(unittest.TestCase):
    def test_issue_and_valid_times(self):
        for hour, count in ((5, 15), (11, 13), (17, 11)):
            issue = datetime(2026, 12, 31, hour, tzinfo=JST)
            base = (issue - timedelta(hours=9)).strftime(STAMP)
            times = [(issue - timedelta(hours=8) + STEP*i).strftime(STAMP) for i in range(count)]
            rows = [dict(basetime=base, validtime=t, member="none", elements=["temp_point"]) for t in times]
            self.assertEqual(plan(rows[::-1], issue + timedelta(minutes=6)), (base, times))
            for broken in (rows[1:], rows[:-1], rows + rows[:1]):
                with self.assertRaises(ValueError):
                    plan(broken, issue)
            for now in (issue - timedelta(minutes=1), issue + timedelta(hours=12)):
                with self.assertRaises(ValueError):
                    plan(rows, now)

    def test_validation(self):
        with self.assertRaisesRegex(ValueError, "invalid or duplicate"):
            temperatures(dict(type="FeatureCollection", features=[
                dict(geometry=dict(type="Point", coordinates=[141.344, 43.075]), properties=dict(value=66))]))

    def test_shards(self):
        temps = {k: k % 32 - 16 for k in range(7000000, 7001024)}
        other = temps.copy()
        del other[7000000]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "assets"
            issue = "20261228080000"
            stage(issue, ["20261228090000", "20261228120000"], [temps, other], folder)
            rows = (folder / "v1" / issue / f"{shard(7000000)}.txt").read_text().splitlines()
            self.assertIn(f"7000000\t{temps[7000000]}\t-", rows)
