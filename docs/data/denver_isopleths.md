# Denver ozone isopleths

## Solar cutoff decision

Use **hourly solar radiation ≥ 770 W/m²** at Rocky Flats North (08-059-0006)
for the first Denver plots. The team approved this starting point on December 22, 2026 (Mountain time). The goal is
to match Utah’s rule of taking 70% of the local maximum. Utah’s 710 W/m²
remains an option for a sensitivity check if coverage is sparse.

Use the peak hourly mean from both full years (2024–2025, AQS 63301)
before restricting by month or VOC availability. The peak of 1.58 langleys/min
× 41,840 / 60 gives 1,101.79 W/m². Its 70% value is 771.25 W/m².
Rounding to 770 retains the same matched hours. Apply one threshold to both years.

| Minimum W/m² | All matched hours | June–July 2024 | June–July 2025 | June–July combined |
| ---: | ---: | ---: | ---: | ---: |
| 770 | 453 | 170 | 134 | 304 |
| 710 | 555 | 193 | 159 | 352 |

Counts use `all_inputs_available` and `solar_radiation_w_m2` in
`data/colorado/aqs/080590006/processed/colorado_080590006_2024_2025_hourly.csv`
before smoke, ventilation or additional quality filters. Partial VOC sums qualify.
The higher cutoff costs 48 June–July hours. Solar is a proxy for sunlight
relevant to photochemistry. Local hourly UV was unavailable from AQS and
Golden SRRL UV served only as a regional cross-check.

## Study coverage

Start from both full calendar years. June–July was the overlapping VOC
window used to compare cutoffs. The processed
table has VOC observations in March and May–July 2024 and June–July and
September–December 2025. Check for updated AQS coverage before final fits.

| Season | Matched hours | ≥770 W/m² | Weekday | Weekend |
| --- | ---: | ---: | ---: | ---: |
| Spring | 933 | 104 | 73 | 31 |
| Summer | 2,002 | 304 | 218 | 86 |
| Fall | 1,631 | 45 | 35 | 10 |
| Winter | 479 | 0 | 0 | 0 |
| Combined | 5,045 | 453 | 326 | 127 |

Weekday and weekend counts follow solar filtering. All 453 hours fall
within 08–17 local time. Spring is 2024 only and fall is 2025 only, so
year and season are confounded. Report unsupported groups explicitly.

The [paired partitions](colorado_partitions.md) include pooled, seasonal,
weekday/weekend and smoke comparisons. See [Colorado TODOs](../../COLORADO_TODOS.md)
for remaining work. Season and daytime definitions follow the Utah
manuscript proof, printed pp. 5–7, lines 155–156 and 208–229.

## Solar comparison sources

- [EPA AQS](colorado_aqs.md) hourly 63301, 08-059-0006, 2024–25,
  fixed MST. Use the raw files in `data/colorado/aqs/080590006/raw/`
  before VOC matching. The factor 41,840/60 converts langleys/min to W/m².
  The Dec 22, 2026 AQS check for hourly UV (63302) returned no data.
- [Golden SRRL Baseline Measurement System](https://doi.org/10.7799/1052221)
  (39.7423, −105.1785), accessed Dec 22, 2026. Download the
  [monthly reports](https://midcdmz.nlr.gov/apps/go2data.pl?site=srrl_bms&type=report&year=2024&month=01)
  for months 01–12 in 2024 and 2025. Local ignored files are
  `outputs/colorado_uv/YYYYMM.txt`. Use Global Total Ultraviolet, MST
  hours ending 1–24, converting hourly Wh/m² totals to mean W/m².
  The local analysis excluded 34 flagged hours. Of 453 solar-selected
  hours, 450 had paired UV, and 301 reached 70% of Golden's own peak.
  Golden is approximately 19 km south, so cloud cover may differ. No
  UV values enter the Denver filter. Original file hashes and redistribution
  terms were not recorded.
