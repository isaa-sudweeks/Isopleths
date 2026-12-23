"""Build paired Denver tables from the local snapshots documented in docs/data."""
import hashlib
import itertools
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

from data_processing.colorado_ventilation import AQS, OUT as VENT

BASE = Path("data/colorado")
SMOKE = BASE / "smoke"
OUT = BASE / "partitions"
PANEL = AQS.with_name("voc_panel.csv")
YEARS = (2024, 2025)
PM = [SMOKE / f"boulder_88101_{y}.csv.gz" for y in YEARS]
HMS = [SMOKE / "hms" / f"hms_smoke{y}.zip" for y in YEARS]
COUNTY = SMOKE / "jefferson.geojson"
SEASONS = ("all", "spring", "summer", "fall", "winter")


def classify(days):
    result = pd.Series("unknown", index=days.index)
    result.loc[days.hms_county.eq(False)] = "no_smoke"
    plume = days.hms_county.eq(True)
    result.loc[plume & days.pm_max.gt(9)] = "smoke"
    result.loc[plume & days.pm_max.lt(9) & days.pm_hours.gt(0)] = "no_smoke"
    return result


def smoke_days():
    county = gpd.read_file(COUNTY).to_crs(4326)
    assert county.GEOID.tolist() == ["08059"]
    layers = pd.concat([gpd.read_file(f).to_crs(4326) for f in HMS], ignore_index=True)
    # Preserve the HMS product day label, as in the Utah daily shapefile lookup.
    dates = pd.to_datetime(layers.Start.str[:7], format="%Y%j")
    plume = layers.intersects(county.geometry.iloc[0]).groupby(dates).any()
    days = plume.rename("hms_county").reindex(pd.date_range("20240101", "20251231")).to_frame()
    pm = pd.concat([pd.read_csv(f, low_memory=False) for f in PM])
    pm = pm[(pm.poc == 3) & (pm.sample_duration == "1 HOUR")].copy()
    assert set(pm.parameter_code) == {88101} and set(pm.state_code) == {8}
    assert set(pm.county_code) == {13} and set(pm.site_number) == {1001}
    assert pm.units_of_measure.str.lower().str.contains("micrograms").all()
    local = pd.to_datetime(pm.date_local + " " + pm.time_local)
    utc = pd.to_datetime(pm.date_gmt + " " + pm.time_gmt)
    assert local.is_unique and (utc - local == pd.Timedelta(hours=7)).all()
    daily = pm.sample_measurement.groupby(local.dt.normalize()).agg(["count", "max"])
    days = days.join(daily.rename(columns={"count": "pm_hours", "max": "pm_max"}))
    days["pm_hours"] = days.pm_hours.fillna(0).astype(int)
    days["smoke_status"] = classify(days)
    days["pm_uncertain"] = days.smoke_status.eq("unknown") | (
        days.hms_county.eq(True) & days.pm_hours.lt(24) & days.pm_max.lt(9))
    return days.rename_axis("date_mst")


def selections():
    a = pd.read_csv(AQS, parse_dates=["dt", "dt_utc"])
    v = pd.read_csv(VENT)
    v["dt_utc"] = pd.to_datetime(v.valid_utc, utc=True)
    a["date_mst"] = a.dt.dt.normalize()
    a["day_type"] = np.where(a.dt.dt.dayofweek >= 5, "weekend", "weekday")
    assert (a.is_weekend == a.day_type.eq("weekend")).all()
    solar = a[a.all_inputs_available & a.solar_radiation_w_m2.ge(770)].copy()
    assert set(solar.dt_utc) == set(v.loc[v.solar_matched, "dt_utc"])
    solar = solar.merge(v[["dt_utc", "ci", "ci_lt_1000", "lead_hours"]],
                        on="dt_utc", validate="one_to_one")
    solar["issue_time_utc"] = solar.dt_utc - pd.to_timedelta(solar.lead_hours, unit="h")
    return a, solar.rename(columns={"ci": "clearing_index"}).sort_values("dt")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw, solar = selections()
    days = smoke_days()
    final = solar[solar.ci_lt_1000].copy()
    days["study_hours"] = final.groupby("date_mst").size().reindex(days.index, fill_value=0)
    days.to_csv(OUT / "daily_smoke.csv")
    final = final.join(days, on="date_mst", validate="many_to_one")
    panel = pd.read_csv(PANEL)
    names = dict(zip(panel.value_column, panel.parameter))
    assert len(set(names.values())) == len(names) == 59
    np.testing.assert_allclose(raw[list(names)].sum(axis=1, min_count=1), raw.VOC, atol=1e-6)
    common = ["dt", "dt_utc", "NOx", "Ozone", "solar_radiation_w_m2", "clearing_index",
              "issue_time_utc", "season", "day_type", "voc_species_present",
              "any_review_qualifier", "negative_NO", "any_negative_core"]
    stats = []

    def export(frame, path):
        cols = [c for c in common if c in frame] + (["smoke_status", "pm_uncertain"] if "smoke_status" in frame else [])
        for kind, fields in [("summed", ["VOC"]), ("speciated", ["NO", "NO2", *names])]:
            file = OUT / kind / (path + ".csv")
            file.parent.mkdir(parents=True, exist_ok=True)
            frame[cols[:2] + fields + cols[2:]].rename(columns=names).to_csv(file, index=False)
        stats.append(dict(partition=path, hours=len(frame), days=frame.date_mst.nunique(),
                          hours_2024=frame.year.eq(2024).sum(), hours_2025=frame.year.eq(2025).sum(),
                          **frame[["VOC", "NOx", "Ozone"]].mean().add_prefix("mean_").to_dict()))

    for season in SEASONS:
        export(raw if season == "all" else raw[raw.season == season], f"before_filters/{season}")
        export(solar if season == "all" else solar[solar.season == season], f"SR_filtered/{season}")
        selected = final if season == "all" else final[final.season == season]
        for smoke, day in itertools.product(["all", "smoke", "no_smoke", "pm_uncertain", "unknown"],
                                            ["all", "weekday", "weekend"]):
            part = selected
            if smoke == "pm_uncertain":
                part = part[part.pm_uncertain]
            elif smoke != "all":
                part = part[part.smoke_status == smoke]
            if day != "all":
                part = part[part.day_type == day]
            export(part, f"SR_CI_filtered/{smoke}/{day}/{season}")
    pd.DataFrame(stats).to_csv(OUT / "summary.csv", index=False, float_format="%.6f")
    files = [AQS, VENT, PANEL, COUNTY, *PM, *HMS, *sorted(OUT.rglob("*.csv"))]
    (OUT / "SHA256SUMS.txt").write_text("".join(
        f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f}\n" for f in files))


if __name__ == "__main__":
    main()
