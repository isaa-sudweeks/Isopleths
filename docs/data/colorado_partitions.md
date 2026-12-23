# Colorado analysis partitions

## Rebuild and read the files

From the repository root with pandas, NumPy and GeoPandas installed, run
`python -m data_processing.colorado_smoke_inputs` to fetch missing PM and
boundary inputs, then `python -m data_processing.colorado_partitions` and
`python -m unittest discover -s tests`. The second command runs offline with
the saved inputs. Verify [input and output hashes](../../data/colorado/partitions/SHA256SUMS.txt)
using `shasum -a 256 -c data/colorado/partitions/SHA256SUMS.txt`.

Use the [partition summary](../../data/colorado/partitions/summary.csv) for
paths, means, counts by year and distinct dates. Each path under
`data/colorado/partitions/{summed,speciated}/` ends in .csv. For example,
`SR_CI_filtered/no_smoke/weekend/summer.csv` gives summer weekends without
confirmed smoke. Replace either grouping or the season with `all` to pool.
An empty file with a header indicates zero eligible hours. Groups overlap
across levels. Do not concatenate totals with their components.

- [Summed analysis table](../../data/colorado/partitions/summed/SR_CI_filtered/all/all/all.csv)
  uses VOC in ppbC, NOx = NO + NO2 and ozone in ppb. The
  [speciated counterpart](../../data/colorado/partitions/speciated/SR_CI_filtered/all/all/all.csv)
  retains hourly NO and NO2 and the 59 individual VOC names in the
  [AQS panel](../../data/colorado/aqs/080590006/processed/voc_panel.csv).
  Zero is measured zero. Missing species remain blank and contribute
  nothing to available-species sums. No canister interpolation.
- [Rocky Flats hourly data](colorado_aqs.md) supply the 6,003 hours with
  any VOC in `before_filters`. Of these, 5,045 have all core inputs.
  Use dt (fixed MST) for dates and weekdays, dt_utc to join forecasts.
  March–May, June–August, September–November and December–February
  define seasons. The weekend includes Saturday and Sunday.
- [Solar selection](denver_isopleths.md) ≥770 W/m² yields 453
  matched hours in `SR_filtered`. The [hourly ventilation filter](denver_ventilation.md)
  CI <1,000 yields 332 across 123 dates. This uses the manuscript
  inequality and hourly forecasts in place of Utah's daily forecast.
  Neither the PM screen nor the smoke label removes rows from the pooled fit.
  No additional quality exclusions applied. Join the source AQS table on
  dt_utc for individual qualifiers. The before-filter means use available
  values per column and are descriptive only.

## Smoke evidence and sources

- [EPA AQS sampleData/bySite](https://aqs.epa.gov/aqsweb/documents/data_api.html)
  via [download script](../../data_processing/colorado_smoke_inputs.py),
  December 23, 2026 UTC. Supply AQS_EMAIL and AQS_KEY only for downloads.
  Query 08-013-1001, parameter 88101, January 1–December 31 separately
  for 2024 and 2025. Raw responses as tables in
  `data/colorado/smoke/boulder_88101_YEAR.csv.gz`. Use only hourly POC 3
  in µg/m³ local conditions. Count numeric values, retaining qualifiers
  in the snapshots. Use all hours on the local standard date, including
  nighttime. [Boulder CU–Athens](colorado_aqs.md) is a proxy 13 km away.
- [Census Bureau TIGERweb State_County layer 1](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/State_County/MapServer/1),
  accessed December 23, 2026 UTC. Query GEOID 08059, GEOID and NAME,
  GeoJSON EPSG:4326. The saved `data/colorado/smoke/jefferson.geojson`
  contains one Jefferson County feature. Current boundary used for both
  years. Historical boundary differences and exact service vintage unknown.
  No separate redistribution terms recorded for these two public sources.
- [NOAA HMS annual polygons](colorado_hms_smoke.md) for both years.
  Match any density intersecting Jefferson County to the date label from
  the first seven characters of Start (UTC year and ordinal day). Compare
  that label to the local date, approximating Utah's daily filename lookup.
  This can differ from converting individual plume intervals to MST.
  County overlap does not establish smoke at the monitor.
- [Daily evidence](../../data/colorado/partitions/daily_smoke.csv) records
  county overlap, PM coverage, daily maximum, status and eligible hours.
  Confirm smoke when the county overlaps and any daily PM value exceeds
  9 µg/m³. No county overlap or an overlapping day with all available
  readings below 9 gives no_smoke. Missing HMS, no readings with overlap,
  or a maximum exactly at 9 with overlap gives unknown. No study date
  hits the equality boundary. The pm_uncertain group overlaps the main
  groups and identifies unknowns and incomplete unconfirmed plume days.
  An isolated elevated PM reading without HMS overlap cannot establish smoke.

## Utah reference

The [Utah smoke notebook](../../Notebooks/Smoke%20Code/SmokeFilters.ipynb)
and [weekday notebook](../../Notebooks/weekend_weekday_split.ipynb) define
the geographic and calendar comparisons. The local Utah reference under
`data/utah/data_up_to_2025/{summed,Speciated}/SR_CI_filtered/` was checked
December 23, 2026 UTC for format and membership only. Its summed
PM2.5_Smoke tables separate 1,828 hours into 503 smoke and 1,325 no smoke.
All 503 are among the original 613 HMS smoke hours. Original Utah
download versions and hashes are unknown. No Utah observations enter
the Colorado tables.

## December 23, 2026 UTC audit

Both annual HMS layers have a date label for every day (731 total). EPA
returned 8,784 rows in 2024 and 8,738 in 2025. Numeric PM coverage was
8,613/8,784 and 8,624/8,760 calendar hours. Of 332 study hours, 129
had HMS overlap, of which 70 passed confirmation. The other 59 join 203
without overlap for 262 no-smoke hours. Six of these are June 18, 2025.
Boulder reported 22 hours with a maximum of 8.7 µg/m³ and maintenance
at 15 and 16 MST. Excluding pm_uncertain leaves 256 no-smoke hours.

The 85 paired selections per format include five seasonal or pooled files
at each preliminary stage and 75 final selections (5 season choices × 3
calendar choices × 5 smoke or audit choices). Only 183 of the 332 hours
have all 59 VOCs. Counts for 58, 57, 53 and 22 species are 89, 8, 51 and
1 respectively. There are 242 rows with review flags and 76 with negative
NO, but no negative summed NOx, VOC or ozone values.
