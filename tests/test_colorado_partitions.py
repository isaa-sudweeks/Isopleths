"""Offline readback checks for the paired analysis files."""
import unittest

import pandas as pd

from data_processing.colorado_partitions import OUT, PANEL, classify


class PartitionTests(unittest.TestCase):
    def test_smoke_evidence(self):
        cases = pd.DataFrame(dict(hms_county=[True, True, True, False, None, True],
                                  pm_hours=[1, 24, 23, 24, 24, 24],
                                  pm_max=[12, 8, 8, 15, 17, 9]))
        self.assertEqual(classify(cases).tolist(),
                         ["smoke", "no_smoke", "no_smoke", "no_smoke", "unknown", "unknown"])

    def test_partitions(self):
        panel = pd.read_csv(PANEL).parameter.tolist()
        summary = pd.read_csv(OUT / "summary.csv")
        self.assertEqual(len(summary), 85)
        full = pd.read_csv(OUT / "summed/SR_CI_filtered/all/all/all.csv")
        self.assertEqual(len(full), 332)
        self.assertEqual(full.dt.nunique(), 332)
        self.assertTrue((full.solar_radiation_w_m2 >= 770).all())
        self.assertTrue((full.clearing_index < 1000).all())
        for row in summary.itertuples():
            with self.subTest(partition=row.partition):
                a, b = [pd.read_csv(OUT / kind / (row.partition + ".csv"))
                        for kind in ("summed", "speciated")]
                self.assertEqual(len(a), row.hours)
                self.assertEqual(a.dt.tolist(), b.dt.tolist())
                self.assertTrue(a.dt.is_unique)
                if len(a):
                    pd.testing.assert_series_equal(a.VOC, b[panel].sum(axis=1, min_count=1),
                                                   check_names=False, atol=1e-6)
                    pd.testing.assert_series_equal(a.NOx, b.NO + b.NO2, check_names=False,
                                                   check_dtype=False, atol=1e-6)
                if row.partition.startswith("SR_CI_filtered/"):
                    _, smoke, day, season = row.partition.split("/")
                    expected = full
                    for col, value in [("smoke_status", smoke), ("day_type", day), ("season", season)]:
                        if value == "pm_uncertain":
                            expected = expected[expected.pm_uncertain]
                        elif value != "all":
                            expected = expected[expected[col] == value]
                    self.assertEqual(a.dt.tolist(), expected.dt.tolist())
