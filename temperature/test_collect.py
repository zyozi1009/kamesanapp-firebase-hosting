import datetime as dt
import gzip
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from collect import publish, DAY


class ComparisonTest(unittest.TestCase):
    def test_past_only_per_slot_and_thresholds(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            history = root/'history'
            history.mkdir()
            keys = list(range(7132000, 7132500))
            grid = '\n'.join(map(str, keys)).encode()
            digest = hashlib.sha256(grid).hexdigest()
            (history/(digest+'.grid')).write_bytes(grid)
            today = dt.date(2027, 1, 2)
            for hour, ages in [(0, range(15)), (3, range(2, 6)), (6, range(1, 4)), (9, range(8, 15))]:
                for age in ages:
                    record = digest.encode() + bytes([90-age if age else 140])*len(keys)
                    (history/f'{today-age*DAY}-{hour:02d}.gz').write_bytes(gzip.compress(record))
            publish(root, today)
            key = keys[0]
            name = str(((key*2654435761) >> 25) & 127)+'.tsv'
            legacy = (root/name).read_text().splitlines()[1].split('\t')
            row = (root/'v2'/name).read_text().splitlines()[1].split('\t')
            self.assertEqual(row[1:6], ['-1,-28/7,-105/14', '-,-14/4,-', '-1,-,-', '-,-,-77/7', '-,-,-'])
            self.assertEqual([v.split(',')[2] for v in row[1:]], legacy[1:])
