from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from bands import LEVELS, classify
from verify import already_published
from collect import band_columns, stage, shard

# Two adjacent rows and columns with a hole at the north east.
KEY = 7002240
GRID = {KEY, KEY+1, KEY+10000, KEY+10001}
SQUARE = [[140, 35], [140.125, 35], [140.125, 35.1], [140, 35.1]]
HOLE = [[140.062, 35.05], [140.125, 35.05], [140.125, 35.1], [140.062, 35.1]]
OUTSIDE = [[100, 20], [101, 20], [101, 21], [100, 21]]


def obj(parts):
    return {"type": "FeatureCollection", "features": [
        {"geometry": {"type": "Polygon", "coordinates": rings}, "properties": {"level": level}}
        for level, rings in parts.items()]}


def data(layer, level, rings):
    return obj({**dict.fromkeys(LEVELS[layer], []), level: rings, "NoData": [OUTSIDE]})


class TestBands(unittest.TestCase):
    def test_codes_holes_and_no_data(self):
        mask = obj({"NoData": [OUTSIDE]})
        for layer in LEVELS:
            for level, code in LEVELS[layer].items():
                payload = data(layer, level, [SQUARE, HOLE])
                result = classify(layer, payload, mask, GRID)
                self.assertEqual(result[KEY], code)
                self.assertEqual(result.get(KEY+10001), None if layer == "wm" else "0")
                payload["features"][-1]["geometry"]["coordinates"] = [HOLE]
                with self.assertRaises(ValueError):
                    classify(layer, payload, mask, GRID)
                result = classify(layer, payload, obj({"NoData": [HOLE]}), GRID)
                self.assertNotIn(KEY+10001, result)

    def test_unknown_and_overlap_are_never_zero(self):
        mask = obj({"NoData": [OUTSIDE]})
        for payload in (data("r3", "unexpected", [SQUARE]),
                        obj({"NoData": [OUTSIDE]}), {"type": "FeatureCollection", "notes": "NoData"}):
            with self.assertRaises(ValueError):
                classify("r3", payload, mask, GRID)
        payload = data("wm", "Clear", [SQUARE])
        payload["features"][1]["geometry"]["coordinates"] = [HOLE]
        with self.assertRaises(ValueError):
            classify("wm", payload, mask, GRID)

    def test_missing_layer_keeps_other_layers_and_legacy_temperatures(self):
        base = "20261228200000"
        times = ["20261228210000", "20261229000000"]
        index = [dict(member="none", basetime=base, validtime=times[1],
                      elements=["wm", "wm_nd", "r3", "r3_nd", "s3", "s3_nd"])]
        def read(path):
            if "/s3/" in path:
                raise OSError("test")
            if "_nd/" in path:
                return obj({"NoData": [OUTSIDE]})
            return data("wm", "Cloudy", [SQUARE]) if "/wm/" in path else data("r3", "15<=mm<20", [SQUARE])
        with patch("builtins.print"):
            bands, failed = band_columns(base, times, GRID, index, read, lambda: None)
        self.assertEqual(failed, 1)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "assets"
            temps = {k: 0 for k in range(KEY, KEY+1024)}
            stage(base, times, [temps, temps], out, bands)
            def read_row(version):
                return (out / version / base / f"{shard(KEY)}.txt").read_text().splitlines()[1]
            self.assertEqual(read_row("v1"), f"{KEY}\t0\t0")
            self.assertEqual(read_row("v2"), f"{KEY}\t0\t0\t-2\t-4\t--")
            self.assertFalse((out / "v2" / base / "ready.txt").exists())

    @patch("verify.current", return_value=(("20261228200000", []), []))
    @patch("verify.urlopen")
    def test_skip_only_matching_published_issue(self, request, _):
        marker = request.return_value.__enter__.return_value
        marker.status = 200
        marker.read.return_value = b"20261228080000"
        self.assertFalse(already_published())
        marker.read.return_value = b"20261228200000\n"
        self.assertTrue(already_published())
        self.assertIn("HolidayAlarmMesh", request.call_args.args[0].get_header("User-agent"))
        request.side_effect = OSError("unavailable")
        self.assertFalse(already_published())
