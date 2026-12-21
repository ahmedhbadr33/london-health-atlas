# The London Health Atlas

[Explore the map](https://londonhealthatlas.org/map/) · [Find gaps](https://londonhealthatlas.org/gaps/) · [Compare places](https://londonhealthatlas.org/compare/) · [What do the numbers mean?](https://londonhealthatlas.org/figures/)

Chalk Farm and Primrose Hill share a boundary in Camden. Between 2019 and 2023, estimated life expectancy at birth for men was **76.4 years** in Chalk Farm and **82.3 years** in Primrose Hill. How much confidence can we have in that 5.9-year gap?

[![Estimated life expectancy for men in Chalk Farm, 76.4 years (95% CI 74.3 to 78.4), and Primrose Hill, 82.3 years (79.7 to 84.8).](figures/camden.svg)](https://londonhealthatlas.org/compare/?areas=E02000177,E02000183&sex=male&metric=le)

I built [The London Health Atlas](https://londonhealthatlas.org/) to make it easier to see how health varies from one neighbourhood to the next. The map covers life expectancy, healthy life expectancy and mortality across London. You can also look up a [neighbourhood profile](https://londonhealthatlas.org/neighbourhoods/) or explore how health varies with local living conditions.

Here you can reproduce the analysis behind [Find gaps](https://londonhealthatlas.org/gaps/). It accounts for uncertainty in each estimate, rounding in the published figures and the number of comparisons across London. The [worked example](METHODS.md) follows the two Camden neighbourhoods through each step.

## How often do neighbours differ?

London’s 1,002 statistical neighbourhoods form 2,837 pairs that share a boundary. A pair can contribute up to four comparisons, depending on which estimates are available.

| Measure at birth, 2019–2023 | Population | Eligible comparisons | Statistically significant |
| --- | --- | ---: | ---: |
| Life expectancy | Men | 2,547 | 252 |
| Life expectancy | Women | 2,547 | 190 |
| Healthy life expectancy | Men | 2,533 | 788 |
| Healthy life expectancy | Women | 2,533 | 886 |
| **Total** | | **10,160** | **2,116** |

Those 2,116 results cover **1,118 distinct pairs**. In 74 pairs, including Chalk Farm and Primrose Hill, all four comparisons met the adjusted threshold. The figures describe differences between populations. They cannot tell us how moving across a boundary would affect any one person.

## Explore living conditions

The 2025 income deprivation index estimates that **39.0%** of residents in Chalk Farm and **21.7%** in Primrose Hill experience deprivation related to low income. [See both areas on the London scatterplot](https://londonhealthatlas.org/compare/?areas=E02000177,E02000183&sex=male&metric=le&chart=deprivation). Each dot represents a neighbourhood with both estimates available.

Choose a different living condition to explore housing, education, employment, access to nature or air pollution alongside life expectancy or healthy life expectancy. These area-level measures cover different years. They provide context for the Camden gap, but cannot establish what caused it. The [data guide](data/README.md#living-conditions-in-the-atlas) lists all eight measures, their sources and periods.

## Reproduce the results

From the repository folder, run the following commands with Python 3.10 or later. The analysis works offline and uses only the standard library.

```sh
python3 analysis.py
python3 -m unittest -v
```

To inspect all 10,160 comparisons, including those that do not meet the adjusted threshold, write them to a new file.

```sh
python3 analysis.py --output comparisons.csv
```

To check the results against the [Atlas download](https://londonhealthatlas.org/data/neighbouring-gaps.csv), save it as `neighbouring-gaps.csv` and run the command below. The download contains only significant comparisons, so the analysis calculates the adjustment before checking the file.

```sh
python3 analysis.py --check neighbouring-gaps.csv
```

## Data and methods

- [Data guide](data/README.md) covers the sources, fields, missing estimates and how to rebuild the input tables.
- [Statistical methods](METHODS.md) explains the tests, assumptions and limits of interpretation.
- [How to cite the Atlas](https://londonhealthatlas.org/sources/#cite) includes the citation format and source credits.

Created by [Ahmed Hassan](https://londonhealthatlas.org/about/). Estimates from the Office for National Statistics. Neighbourhood names from the House of Commons Library. [Data credits and licences](data/README.md#credits).
