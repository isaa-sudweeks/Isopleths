"""Offline checks for the Rocky Flats North extract and strict Utah cutoff."""
import csv
import datetime as dt
import unittest

from data_processing.colorado_ventilation import OUT, convert, source, targets


class VentilationTests(unittest.TestCase):
    def test_cutoff(self):
        # 100,000 knot-ft, converted using exact definitions of foot and knot.
        threshold = 100000 * (0.3048 * 1852 / 3600)
        self.assertEqual(convert(threshold), (100000, 1000, False))
        self.assertTrue(convert(threshold - 1e-7)[2])
        self.assertFalse(convert(threshold + 1e-7)[2])
        with self.assertRaises(ValueError):
            convert(-9999)

    def test_study_coverage(self):
        matched, daily = targets()
        self.assertEqual((len(matched), len(daily)), (453, 731))
        seen = set()
        passed = 0
        with OUT.open() as f:
            for row in csv.DictReader(f):
                t = dt.datetime.fromisoformat(row["valid_utc"])
                key = t.strftime("%Y%m%d"), t.hour
                self.assertNotIn(key, seen)
                seen.add(key)
                self.assertEqual(row["solar_matched"], str(key in matched))
                self.assertEqual(row["snapshot_13_mst"], str(key in daily))
                self.assertEqual(row["url"], source(key))
                self.assertEqual(int(row["lead_hours"]), t.hour - 12)
                self.assertRegex(row["grib_sha256"], "^[a-f0-9]{64}$")
                v = float(row["vrate_m2_s"])
                self.assertNotEqual(v, 9999)  # Original decoder's missing sentinel
                rate = v * 3600 / 1852 / 0.3048
                self.assertAlmostEqual(float(row["knot_ft"]), rate, delta=0.00051)
                self.assertAlmostEqual(float(row["ci"]), rate / 100, delta=0.0000051)
                self.assertEqual(row["ci_lt_1000"], str(rate < 100000))
                passed += int(key in matched and rate < 100000)
        self.assertEqual(seen, matched | daily)
        self.assertEqual(passed, 332)
