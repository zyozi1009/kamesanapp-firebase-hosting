from datetime import datetime, timedelta
from pathlib import Path
import tempfile
import unittest
from collect import JST, STEP, STAMP, mesh_index, plan, shard, stage, temperatures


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

    def test_index_includes_only_the_published_times_and_run(self):
        issue = "20261228200000"
        times = ["20261228210000", "20261229000000"]
        rows = [dict(basetime=issue, member="none", validtime=t, elements=["temp_point"]) for t in times]
        rows[1]["elements"] += ["wm","wm_nd","r3","s3"]
        extra = [dict(rows[0], member="immed"), dict(rows[1], basetime="20261228080000")]
        self.assertEqual(mesh_index(issue, times, extra + rows[::-1]),
                         [rows[0], dict(rows[1], elements=["temp_point","wm","r3","s3"])])
        with self.assertRaises(KeyError):
            mesh_index(issue, times, extra + rows[:1])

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
