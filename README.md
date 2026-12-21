# The London Health Atlas

[Explore the map](https://londonhealthatlas.org/map/) · [Find gaps](https://londonhealthatlas.org/gaps/) · [Compare places](https://londonhealthatlas.org/compare/) · [What do the numbers mean?](https://londonhealthatlas.org/figures/)

I built [The London Health Atlas](https://londonhealthatlas.org/) to make it easier to see how health varies from one neighbourhood to the next. The map covers life expectancy, healthy life expectancy and mortality across London. You can also look up a [neighbourhood profile](https://londonhealthatlas.org/neighbourhoods/) or explore how health varies with local living conditions.

The [statistical methods](METHODS.md) behind the [gaps page](https://londonhealthatlas.org/gaps/) account for uncertainty in each estimate, rounding in the published figures and the number of comparisons across London.

## How often do neighbours differ?

London’s 1,002 statistical neighbourhoods form 2,837 pairs that share a boundary. A pair can contribute up to four comparisons, depending on which estimates are available.

| Measure at birth, 2019–2023 | Population | Eligible comparisons | Statistically significant |
| --- | --- | ---: | ---: |
| Life expectancy | Men | 2,547 | 252 |
| Life expectancy | Women | 2,547 | 190 |
| Healthy life expectancy | Men | 2,533 | 788 |
| Healthy life expectancy | Women | 2,533 | 886 |
| **Total** | | **10,160** | **2,116** |

Those 2,116 results cover **1,118 distinct pairs**. In 74 pairs, all four comparisons met the adjusted threshold. The figures describe differences between populations. They cannot tell us how moving across a boundary would affect any one person.

## Explore living conditions

On the [Compare page](https://londonhealthatlas.org/compare/), the scatterplot shows how life expectancy or healthy life expectancy varies with a selected living condition across London. Each dot represents a neighbourhood with both estimates available. The [data guide](data/README.md#living-conditions-in-the-atlas) lists all eight living conditions, their sources and the years they cover.

## Data and methods

- [Data guide](data/README.md) covers the sources, fields, missing estimates and how the input tables were prepared.
- [Statistical methods](METHODS.md) explains the tests, assumptions and limits of interpretation.
- [How to cite the Atlas](https://londonhealthatlas.org/sources/#cite) includes the citation format and source credits.

Created by [Ahmed Hassan](https://londonhealthatlas.org/about/). Estimates from the Office for National Statistics. Neighbourhood names from the House of Commons Library. [Data credits and licences](data/README.md#credits).
