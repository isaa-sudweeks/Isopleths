# Rocky Flats North ventilation, 2024–2025

Use **CI < 1,000** (Utah manuscript proof vg-2026-00264m_Proof_hi-3.pdf,
printed p. 6, lines 175–189). This excludes rapid dispersion. The paper
tested 500 as a sensitivity case. The [Utah notebook](../../Notebooks/Filter_By_Clearing_Index.ipynb)
strips the plus from 1000+ and keeps ≤1,000. The local Utah file
SR_clearing_nonmax_all_1000.csv has 324 of 859 records at 1,000.
Check which input produced the manuscript figures before claiming exact replication.

[Utah NWS](https://www.weather.gov/slc/clearingindex) uses mixing height
(ft AGL) times transport wind (knots) divided by 100. Thus the equivalent
[Colorado NWS ventilation rate](https://www.weather.gov/bou/Smoke_mgmt)
must be **below 100,000 knot-ft**. Convert mph to knots by dividing by
1.15078. Use mixed-layer transport wind, never surface wind.

## Regional forecast cross-check

Accessed December 23, 2026 UTC. The [NWS point lookup](https://api.weather.gov/points/39.9128,-105.1886)
returns COZ239. Iowa State AFOS returned no SMFBOU for the two years.
[FWFBOU sample](https://mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py?pil=FWFBOU&sdate=2024-07-01&edate=2024-07-02&limit=5)
contains zone forecasts. Local outputs/colorado_ci/archive.py caches monthly
bulletins and extracts the latest complete daytime forecast by local valid
date into COZ239_daily.csv. These are regional forecasts, not station readings.
The May 31, 2025 entry uses the May 29 forecast.

To reproduce the cross-check, retrieve the IEM AFOS endpoint above with
`pil=FWFBOU`, `fmt=text`, `limit=9999` and monthly UTC start and end
dates from December 2023 through December 2025. Within COZ239 use the
latest complete daytime period for each valid Mountain date, including
named holidays. The local file covers 731/731 dates. Raw bulletins remain
in `outputs/colorado_ci/FWFBOU_YYYY-MM-DD.gz`. Archive-specific
redistribution terms and checksums were not recorded. Zone ranges and
time-dependent wind descriptions do not give a unique numerical rate.
The numerical extract below uses no zone midpoints or imputed light winds.

## Numerical point forecasts

Use [NOAA National Blend of Models (NBM)](https://registry.opendata.aws/noaa-nbm/)
CONUS core GRIB2 from the NOAA Open Data Dissemination archive, accessed
December 23, 2026 UTC. NOAA makes this product openly available. The
[NBM algorithm description](https://vlab.noaa.gov/documents/6609493/7858320/Description_of_Field-Selected_Algorithms_for_National_Blend_of_Models.pdf)
defines ventilation from mixing height and transport wind. We extract the
published [VRATE field, parameter 0/2/224](https://www.nco.ncep.noaa.gov/pmb/docs/grib2/grib2_doc/grib2_table4-2-0-2.shtml)
directly. These are blended forecasts, distinct from station observations
and local forecaster-edited daily air-shed values.

- [Point extract](../../data/colorado/ventilation/nbm_ventilation.csv).
  The target is AQS 08-059-0006 (39.912795, −105.188575).
  The nearest 2.54 km Lambert grid point is 39.915869, −105.179966,
  about 810 m away (ecCodes zero-based index 1825344). No interpolation.
- For each study date use the 12 UTC cycle (05 MST), before daytime
  sampling. This choice keeps issue time fixed. Match the forecast valid
  time to the [AQS table](colorado_aqs.md) using the UTC timestamp of the
  hourly record. No daylight-saving shift, interval averaging or lag.
  The instantaneous forecast approximates conditions at the labeled hour.
- Select `solar_matched=True` for all matched study hours ≥770 W/m².
  Independently, `snapshot_13_mst=True` selects one forecast at 20 UTC
  each day (13 MST, 14 MDT), near the Utah proof's reported ozone peak.
  This is a consistent reference time for coverage checks only. A snapshot
  is neither a daily maximum nor a replacement for the hourly match.
  The two selections overlap, and each unique valid time appears once.
- Convert m²/s to knot-ft by dividing by (0.3048 × 1852 / 3600).
  Divide by 100 for CI. Keep only rates strictly below 100,000 knot-ft
  (15,680.2667 m²/s approximately). Apply the test before rounding.
  Missing data are never interpreted as low ventilation.
- Hourly comparison before smoke or additional quality screening yields
  69/104 spring, 225/304 summer and 38/45 fall hours, or 332/453
  across 123 of 149 dates. There are no qualifying winter hours after
  the solar step. On 22 dates, different hours fall on opposite sides
  of the cutoff. The Utah daily join and this hourly comparison can
  therefore produce different samples even at the same threshold.

### Reproduction

From the repository root, install `eccodes==2.51.0` (tested with Python
3.12 and ecCodes library 2.50.2) and run
`python data_processing/colorado_ventilation.py`. No credentials required.
The [extractor](../../data_processing/colorado_ventilation.py) retrieves
the .idx inventory at each CSV URL plus the suffix `.idx`, then requests
only the inclusive GRIB byte range recorded in that row. SHA-256 covers
the exact downloaded GRIB message. Cached point rows in
`outputs/colorado_ci/cache/` avoid repeat downloads (~4 GB for a fresh
run). Use a fresh cache when changing the grid or forecast selection.
Run `python -m unittest discover -s tests` to verify the saved extract.

### Coverage audit

The saved CSV contains 1,111 distinct valid times with no missing values.
It covers 731/731 snapshots and 453/453 study hours, including 73 records
shared by both selections. Independent downloads for 2024-03-01 19 UTC
and 2025-07-31 17 UTC reproduced the GRIB hashes and nearest-point values.
As a timing check, assigning each date's 13 MST snapshot to all study hours
would retain 289 hours and change 47 classifications compared with hourly
matching. This comparison does not reconstruct the Utah daily forecast.
