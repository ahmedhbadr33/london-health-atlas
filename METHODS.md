# Comparing neighbouring areas

[Back to the Atlas analysis](README.md) · [Data guide](data/README.md) · [Read the code](analysis.py)

## Which areas are compared?

Two neighbourhoods are neighbours when they share a boundary segment. A single point of contact does not qualify. Each pair appears once. For each measure and sex, include a comparison only when both areas have eligible estimates and confidence limits. Keep pairs with overlapping intervals.

The analysis pools the four series across all neighbouring areas. The Atlas tests non-neighbouring areas separately. A borough filter or a search changes what a reader sees and leaves the original adjustment in place.

## Uncertainty in the difference

Assume approximately normal estimation errors and independent errors for the two areas in a given comparison. For estimate $x$ with reported limits $L$ and $U$, approximate its standard error by $(U-L)/(2 \times 1.96)$. Combine the two standard errors in quadrature.

$$
SE_{gap} = \sqrt{SE_1^2 + SE_2^2}
$$

Order the areas by their point estimates. Report the higher estimate minus the lower one, with an approximate interval of $gap \pm 1.96 \times SE_{gap}$. This interval describes a single signed contrast with that ordering. It can cross zero. The interval itself has no multiple-testing adjustment.

## Rounding

ONS reports the point estimates and confidence limits to one decimal place. The underlying values can differ from the published figures by up to 0.05 years. The test allows the centre and both limits to vary within their rounding ranges while keeping the unrounded interval symmetric.

For each possible pair of centres, the widest compatible intervals give the largest standard error. The calculation finds the smallest compatible absolute Z statistic and uses it to obtain an upper bound on the two-sided p-value.

<details>
<summary>How the code checks the rounding ranges</summary>

Write $X$, $L$ and $U$ as integer tenths of a year. Set $M=L+U$. In twentieths of a year, the feasible centres run from $\max(2X,M)-1$ to $\min(2X,M)+1$. The maximum compatible half-width at centre $c$ is

$$
w(c) = U-L+1-|c-M|.
$$

The half-width is linear on each side of $M$. The endpoints and the middle give all the candidate vertices. On each rectangle formed by these segments, the numerator is linear and the denominator is the length of a vector of linear functions. For any non-negative threshold, the region where their ratio exceeds the threshold is convex. Checking the corners therefore suffices when the centres stay ordered. If the centres can meet, use zero.

For the lower and higher estimates respectively, minimise the following over those candidates.

$$
z = 1.96 \frac{\max(0,c_2-c_1)}{\sqrt{w(c_1)^2+w(c_2)^2}}
$$

The two-sided p-value bound is $\operatorname{erfc}(z/\sqrt{2})$. The function `p_upper` in [analysis.py](analysis.py) performs this calculation.

</details>

## Multiple comparisons

A neighbourhood can share a boundary with several others. Tests that reuse an estimate are dependent. The [Benjamini–Yekutieli procedure](https://doi.org/10.1214/aos/1013699998) accommodates dependence between tests. The target false discovery rate is 5% across all 10,160 eligible neighbouring comparisons.

Sort the p-value bounds from smallest to largest. With $m$ comparisons and $H_m = \sum_{k=1}^{m} 1/k$, compute the adjusted bound at each rank $i$.

$$
q_{(i)} = \min\left(1, \min_{j \geq i} \frac{m H_m}{j} p_{(j)}\right)
$$

The Atlas flags a difference when its adjusted bound is at most 0.05.

## What the result can tell us

The 5% target concerns the expected proportion of false discoveries among flagged comparisons across repeated analyses. It does not give the probability that an individual result is false. A comparison that misses the threshold can still be consistent with an important difference.

Neighbourhood composition, local institutions and other factors may contribute to a gap. This analysis cannot identify its cause. The adjustment deals with dependence across tests. It cannot correct bias in the underlying estimates or a failure of the independence assumption within a pair.
