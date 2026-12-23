"""Rocky Flats North forecasts. Run from the repository root with eccodes installed."""
import csv
import datetime as dt
import hashlib
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CACHE = Path("outputs/colorado_ci/cache")
OUT = Path("data/colorado/ventilation/nbm_ventilation.csv")
AQS = Path("data/colorado/aqs/080590006/processed/colorado_080590006_2024_2025_hourly.csv")
BASE = "https://noaa-nbm-grib2-pds.s3.amazonaws.com"
GRID_INDEX = 1825344
M2S_PER_KNOT_FT = 0.3048 * 1852 / 3600
COLUMNS = ("valid_utc lead_hours vrate_m2_s knot_ft ci ci_lt_1000 url "
           "first_byte last_byte grib_sha256 solar_matched snapshot_13_mst").split()


def convert(value):
    """Keep the strict manuscript test independent of displayed precision."""
    if not 0 <= value < 1e6:
        raise ValueError(f"Invalid ventilation rate {value}")
    rate = value / M2S_PER_KNOT_FT
    return round(rate, 3), round(rate / 100, 5), value < 100000 * M2S_PER_KNOT_FT


def targets():
    with AQS.open() as f:
        times = [dt.datetime.fromisoformat(r["dt_utc"]) for r in csv.DictReader(f)
                 if r["all_inputs_available"] == "True" and float(r["solar_radiation_w_m2"]) >= 770]
    matched = {(t.strftime("%Y%m%d"), t.hour) for t in times}
    if len(times) != len(matched) or any(t.utcoffset() != dt.timedelta() or t.minute or t.second
                                        or not 12 < t.hour < 24 for t in times):
        raise ValueError("Expected unique whole UTC study hours after the 12Z cycle")
    daily = {((dt.date(2024, 1, 1) + dt.timedelta(days=i)).strftime("%Y%m%d"), 20)
             for i in range(731)}
    return matched, daily


def source(key):
    date, hour = key
    return f"{BASE}/blend.{date}/12/core/blend.t12z.core.f{hour-12:03d}.co.grib2"


def get(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=45) as response:
        if headers and response.status != 206:
            raise ValueError("Expected a partial response")
        return response.read()


def decode(raw, key, check_point=False):
    import eccodes as ec

    date, hour = key
    g = ec.codes_new_from_message(raw)
    try:
        expected = dict(shortName="VRATE", units="m**2 s**-1", typeOfLevel="atmosphereSingleLayer",
                        dataDate=int(date), dataTime=1200, forecastTime=hour-12,
                        validityDate=int(date), validityTime=hour*100, gridType="lambert",
                        Nx=2345, Ny=1597, scanningMode=80, radius=6371200,
                        latitudeOfFirstGridPointInDegrees=19.229,
                        longitudeOfFirstGridPointInDegrees=233.7234,
                        DxInMetres=2539.703, DyInMetres=2539.703,
                        LoVInDegrees=265, Latin1InDegrees=25, Latin2InDegrees=25,
                        LaDInDegrees=25, bitmapPresent=0)
        for field, target in expected.items():
            if ec.codes_get(g, field) != target:
                raise ValueError(f"{key}: unexpected {field}")
        ec.codes_set(g, "missingValue", -9999)
        value = ec.codes_get_double_element(g, "values", GRID_INDEX)
        if check_point:
            point, = ec.codes_grib_find_nearest(g, 39.912795, -105.188575)
            if point.index != GRID_INDEX or point.value != value:
                raise ValueError(f"Grid point changed: {point}")
        return value
    finally:
        ec.codes_release(g)


def cache_path(key):
    return CACHE / f"{key[0]}_{key[1]}.csv"


def fetch(key):
    path = cache_path(key)
    if path.exists():
        return
    url = source(key)
    for attempt in range(4):
        try:
            lines = get(url + ".idx").decode().splitlines()
            i, = [i for i, line in enumerate(lines) if ":VRATE:" in line]
            start, end = [int(line.split(":")[1]) for line in lines[i:i+2]]
            raw = get(url, {"Range": f"bytes={start}-{end-1}"})
            if len(raw) != end-start or not raw.endswith(b"7777"):
                raise ValueError("Incomplete field")
            break
        except (OSError, ValueError):
            if attempt == 3:
                raise
            time.sleep(2**attempt)
    date, hour = key
    value = decode(raw, key, check_point=date.endswith("0101") and hour == 20)
    stamp = dt.datetime.strptime(date, "%Y%m%d").replace(hour=hour)
    with path.with_suffix(".tmp").open("w", newline="") as f:
        csv.writer(f).writerow([stamp, hour-12, value, *convert(value), url, start, end-1,
                                hashlib.sha256(raw).hexdigest()])
    path.with_suffix(".tmp").replace(path)


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    matched, daily = targets()
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(fetch, sorted(matched | daily)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.with_suffix(".tmp").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(COLUMNS)
        for key in sorted(matched | daily):
            row, = csv.reader(cache_path(key).read_text().splitlines())
            stamp = dt.datetime.strptime(key[0], "%Y%m%d").replace(hour=key[1])
            if (row[:2] != [str(stamp), str(key[1]-12)] or row[6] != source(key)
                    or row[3:6] != list(map(str, convert(float(row[2]))))
                    or len(row[9]) != 64 or int(row[8]) <= int(row[7])):
                raise ValueError(f"Invalid cache entry for {key}")
            writer.writerow(row + [key in matched, key in daily])
    OUT.with_suffix(".tmp").replace(OUT)


if __name__ == "__main__":
    main()
