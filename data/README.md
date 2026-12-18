# Data guide

[Atlas analysis](../README.md) · [Methods](../METHODS.md) · [Explore the data](https://londonhealthatlas.org/gaps/)

The two CSV files hold the inputs for the **2019–2023** comparison of neighbouring London areas. Each area is a 2021 Middle layer Super Output Area (MSOA). The nine-character ONS code identifies the area across both files. The figures describe whole neighbourhoods.

## Estimates

[estimates.csv](estimates.csv) contains one row for each of London’s 1,002 MSOAs. The [Office for National Statistics dataset](https://www.ons.gov.uk/peoplepopulationandcommunity/healthandsocialcare/healthandlifeexpectancies/datasets/healthstatelifeexpectancyestimatesformiddlelayersuperoutputareasenglandandwales) supplies the estimates and 95% confidence limits. ONS released this edition on 30 July 2026.

| Field | Meaning | Areas with eligible estimates |
| --- | --- | ---: |
| `msoa21` | 2021 area code | 1,002 |
| `le_men`, `le_women` | Period life expectancy at birth in years | 944 per sex |
| `hle_men`, `hle_women` | Healthy life expectancy at birth in years | 941 per sex |
| `_low`, `_high` | Suffixes for the lower and upper 95% confidence limits | Same as the estimate |

Period life expectancy uses the age-specific death rates observed during 2019–2023. Healthy life expectancy estimates years spent in good or very good health and draws on self-reported health in Census 2021. Differences in how health is measured can affect comparisons with survey-based estimates.

A blank set of three cells means the Atlas has no eligible comparison for that area and series. Leave those cells empty. Replacing them with zero would create artificial differences. The analysis starts from the Atlas eligibility decisions and does not re-estimate the underlying life tables.

## Neighbours

[neighbours.csv](neighbours.csv) contains 2,837 unique pairs of MSOA codes. The Atlas identifies boundary segments shared by smaller 2021 statistical areas, maps each side to its parent MSOA and discards internal boundaries. Each remaining pair appears once, in ascending code order. A shared point alone does not count.

The pairs cover the whole geography. Whether a pair contributes to a particular test depends on the availability of both estimates for that series.

## Rebuild the tables

The [Gaps page](https://londonhealthatlas.org/gaps/) includes the eligible estimates and shared boundaries that power its interactive charts. The [downloadable results](https://londonhealthatlas.org/data/neighbouring-gaps.csv) contain only the comparisons that meet the adjusted significance threshold. Starting the analysis with that download would omit most tests.

Run these commands from the repository root to check the inputs against the current website. Use a fresh output directory.

```sh
curl -fsSL https://londonhealthatlas.org/gaps/ -o gaps.html
python3 prepare.py gaps.html rebuilt
diff data/estimates.csv rebuilt/estimates.csv
diff data/neighbours.csv rebuilt/neighbours.csv
```

[prepare.py](../prepare.py) reads the JSON data block in the saved HTML. It selects just the area codes, four sets of estimates and confidence limits, and neighbour pairs. It ignores any precomputed significance thresholds. Each edge identifier encodes two zero-based row positions. Dividing it by the number of rows gives the first position as the quotient and the second as the remainder.

The extraction depends on the page format. If the source changes, check the period, fields and geography before comparing releases. The bundled tables keep this analysis reproducible offline.

## Analysis output

The optional output of [analysis.py](../analysis.py) contains one row per eligible comparison. `series` identifies the measure and population. `lower_code` and `higher_code` order the areas by their point estimates. `gap_years` gives the difference, with approximate unadjusted 95% limits in `gap_low` and `gap_high`.

`p_upper` is the two-sided p-value bound allowing for rounding. `by_upper` is the corresponding Benjamini–Yekutieli adjusted bound. `passes` is true when that adjusted bound is at most 0.05.

## Credits

Source: Office for National Statistics licensed under the [Open Government Licence v.3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Contains OS data © Crown copyright and database right 2026. See [ONS geography licences](https://www.ons.gov.uk/methodology/geography/licences).

The neighbourhood names used in the Camden example come from the [House of Commons Library](https://houseofcommonslibrary.github.io/msoanames/). Contains Parliamentary information licensed under the [Open Parliament Licence v3.0](https://www.parliament.uk/site-information/copyright/open-parliament-licence/).

When quoting a result, cite the original ONS dataset and [The London Health Atlas](https://londonhealthatlas.org/sources/#cite). Include the neighbourhoods, measure, population, period and date accessed.
