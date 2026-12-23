"""Download Boulder hourly PM2.5 and Jefferson County geometry for smoke filtering."""
import csv
import gzip
import json
import urllib.request
from pathlib import Path

from data_processing.download_colorado_aqs import credentials, request

ROOT = Path("data/colorado/smoke")
COUNTY = ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/"
          "State_County/MapServer/1/query?where=GEOID%3D%2708059%27"
          "&outFields=GEOID,NAME&outSR=4326&f=geojson")


def main():
    ROOT.mkdir(exist_ok=True, parents=True)
    for year in (2024, 2025):
        path = ROOT / f"boulder_88101_{year}.csv.gz"
        if not path.exists():
            rows = request("sampleData/bySite", dict(state="08", county="013", site="1001",
                           param="88101", bdate=f"{year}0101", edate=f"{year}1231"), credentials())
            if not rows:
                raise ValueError("No PM samples")
            with gzip.open(path, "wt", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=sorted(set().union(*(r.keys() for r in rows))))
                writer.writeheader()
                writer.writerows(rows)
            print(year, len(rows), flush=True)
    county = ROOT / "jefferson.geojson"
    if not county.exists():
        with urllib.request.urlopen(COUNTY, timeout=60) as response:
            geo = json.load(response)
        feature, = geo["features"]
        if feature["properties"]["GEOID"] != "08059":
            raise ValueError("Wrong county")
        county.write_text(json.dumps(geo) + "\n")


if __name__ == "__main__":
    main()
