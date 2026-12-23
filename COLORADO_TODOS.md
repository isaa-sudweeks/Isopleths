# Colorado isopleths

Start with the [summed files](data/colorado/partitions/summed/SR_CI_filtered)
for surfaces and the [speciated files](data/colorado/partitions/speciated/SR_CI_filtered)
for species-level analysis. The [summary](data/colorado/partitions/summary.csv)
and [methods](docs/data/colorado_partitions.md) describe the 332 retained
hours on 123 dates. Keep the paired files synchronized when changing filters.

## Before fitting

- [ ] Confirm the hourly CI approach with Alexis. Record the agreed
  timing method. Check which Utah inputs produced the published comparisons
  given the notebook's treatment of 1000+. The [timing audit](docs/data/denver_ventilation.md)
  documents the 13 MST sensitivity check. Do not present it as the daily maximum.
- [ ] Check AQS for missing VOC months and review qualifiers, negative NO,
  the 22-species hour and seasonal panel changes. Compare available-species
  totals with a common panel on matched hours. Repeat checks for speciated
  analyses without filling missing readings with zero.
- [ ] Check smoke sensitivity to excluding June 18, 2025, county versus
  monitor overlap, UTC date boundaries and Boulder as the surface proxy.
- [ ] Plot VOC–NOx support by season, weekday/weekend and smoke group.
  Check unique days and spatial coverage before fitting. Winter and spring
  smoke have no rows. Fall smoke has only nine hours over four days.
  Spring is 2024 only and fall is 2025 only. Explain those limits.

## Fit and compare

- [ ] Adapt the [Utah RBF notebook](Notebooks/RBF_Isopleth_Surface.ipynb)
  to the summed CSVs. Verify units, axis limits, grid, scaling, smoothing,
  spatial cross-validation and masking outside supported regions.
- [ ] Produce fixed-condition pooled and supported subgroup plots first.
  Report hourly and day counts, means, held-out RMSE and uncertainty.
  Compare split groups on common axes. Keep unsupported groups in the
  coverage table with reasons for omitting contours.
- [ ] If coverage warrants a 710 W/m² sensitivity run, first retrieve
  ventilation forecasts for the additional hours and rebuild both formats.
- [ ] Add Rocky Flats humidity and wind speed after the baseline. Compare
  held-out errors on identical rows and folds, then plot representative
  fixed values and vary one predictor at a time. Defer meteorological bins.
- [ ] Export figures, comparison tables, model settings and reproducible
  input manifests. Update the [source register](docs/data/README.md) for
  any new inputs or derivatives.
