# Data source register

Document every source used in this repository here or in a linked record.
This includes manual downloads and inputs that are too large or restricted
to distribute. Add a record when introducing a source and update it when
refreshing, transforming or reusing data with different settings. Backfill
legacy records as those inputs are used.

## Required details

- Name the provider and product. Include a stable URL or DOI, version or
  issue cycle, access date, and any attribution or redistribution terms.
- Identify the station, coordinates, zone or grid selection. Give dates,
  time basis, frequency, variables, units and quality flags.
- Give retrieval instructions, query parameters, input and output paths,
  and a checksum or manifest where available. Describe required credentials
  by name only.
- Link derived files to upstream sources and processing code. Explain joins,
  filters, conversions, missing values and any cutoff or proxy decisions.
- Report expected and observed coverage, validation checks and limitations.
  Distinguish measurements, forecasts and derived estimates. Mark unknown
  information explicitly.

## Denver and Rocky Flats North

| Source or decision | Record |
| --- | --- |
| Boulder hourly PM2.5, Census Jefferson County, HMS day labels and paired analysis files | [Partition methods and audit](colorado_partitions.md) · [Analysis TODOs](../../COLORADO_TODOS.md) |
| EPA AQS hourly observations and site inventory | [Acquisition](colorado_aqs.md) · [Parameters](colorado_aqs_parameters.json) · [Coverage](../../data/colorado/aqs/080590006/processed/coverage_report.md) |
| NOAA Hazard Mapping System smoke polygons | [Archive](colorado_hms_smoke.md) · [Provenance](colorado_hms_provenance.json) |
| Rocky Flats irradiance and Golden SRRL UV cross-check | [Solar cutoff and study groups](denver_isopleths.md) |
| NOAA National Blend of Models and NWS Boulder fire forecasts | [Ventilation data and Utah comparison](denver_ventilation.md) |

## Utah

The following legacy entries identify the source and workflow. Original
retrieval dates, exact per-run queries and checksums require verification.

- [EPA Air Quality System](https://aqs.epa.gov/aqsweb/documents/data_api.html)
  for Utah monitoring data. See [the processing workflow](../../README.md#step-3-filter-by-clearing-index)
  for how the hourly observations are filtered.
- [Synoptic Data](https://synopticdata.com/) for solar radiation and
  station metadata in the [solar notebook](../../Notebooks/Download_SR_Data.ipynb).
- [NOAA HMS](https://www.ospo.noaa.gov/products/land/hms.html) for
  [Utah smoke classification](../../Notebooks/Smoke%20Code/SmokeFilters.ipynb).
- [NWS Salt Lake City clearing index via Iowa Environmental Mesonet](../../documentation/clearingIndex.md).
  See [the threshold comparison](denver_ventilation.md) for the difference
  between the manuscript and notebook.
- [Canister VOC comparison audit](../../documentation/canister_voc_comparison_audit.md).

This register is being populated as sources are verified. It is not yet a
complete inventory of historical Utah inputs.
