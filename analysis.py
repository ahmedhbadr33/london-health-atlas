"""Reproduce The London Health Atlas comparison of neighbouring areas, 2019–2023."""

import argparse
import csv
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

DATA = Path(__file__).resolve().parent / 'data'
GROUPS = {
    'le_men': ('Life expectancy at birth', 'Men'),
    'le_women': ('Life expectancy at birth', 'Women'),
    'hle_men': ('Healthy life expectancy at birth', 'Men'),
    'hle_women': ('Healthy life expectancy at birth', 'Women'),
}
FDR = 0.05


def bounds(reading):
    """Feasible centre and maximum half-width in twentieths of a year."""
    if any(not math.isfinite(v) or v != round(v, 1) for v in reading):
        raise ValueError('Expected estimates and limits rounded to tenths')
    x, lo, hi = (round(v * 10) for v in reading)
    mid = lo + hi
    if not lo < x < hi or abs(2 * x - mid) > 1:
        raise ValueError('Interval is inconsistent with symmetric limits before rounding')
    start = max(2 * x, mid) - 1
    stop = min(2 * x, mid) + 1
    for centre in range(start, stop + 1):
        yield centre, hi - lo + 1 - abs(centre - mid)


def p_upper(a, b):
    """Conservative two-sided normal test allowing for ONS rounding."""
    a, b = sorted((a, b))
    left, right = list(bounds(a)), list(bounds(b))
    z = min(1.96 * max(0, y - x) / math.hypot(wx, wy)
            for x, wx in left for y, wy in right)
    return math.erfc(z / math.sqrt(2))


def adjust(p_values):
    """Benjamini–Yekutieli adjustment in the input order, including ties."""
    m = len(p_values)
    factor = m * math.fsum(1 / k for k in range(1, m + 1))
    order = sorted(range(m), key=p_values.__getitem__)
    adjusted = [1.0] * m
    running = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        running = min(running, factor * p_values[i] / rank)
        adjusted[i] = running
    return adjusted


@dataclass
class Result:
    series: str
    lower_code: str
    higher_code: str
    gap_years: float
    gap_low: float
    gap_high: float
    p_upper: float
    by_upper: float = 1.0

    @property
    def passes(self):
        return self.by_upper <= FDR


def compare(group, first, second, a, b):
    if a[0] > b[0]:
        first, second, a, b = second, first, b, a
    gap = round(b[0] - a[0], 1)
    margin = math.hypot(a[2] - a[1], b[2] - b[1]) / 2
    return Result(group, first, second, gap, gap - margin, gap + margin, p_upper(a, b))


def load_data(directory):
    areas = {}
    with (directory / 'estimates.csv').open(encoding='utf-8', newline='') as stream:
        for row in csv.DictReader(stream):
            code = row['msoa21']
            if not re.fullmatch(r'E02[0-9]{6}', code) or code in areas:
                raise ValueError('Invalid or duplicate area code')
            areas[code] = {}
            for key in GROUPS:
                cells = [row[key + suffix] for suffix in ('', '_low', '_high')]
                if all(v == '' for v in cells):
                    continue
                areas[code][key] = tuple(map(float, cells))

    pairs = set()
    with (directory / 'neighbours.csv').open(encoding='utf-8', newline='') as stream:
        for row in csv.DictReader(stream):
            a, b = row['msoa21_a'], row['msoa21_b']
            if a not in areas or b not in areas or a >= b or (a, b) in pairs:
                raise ValueError(f'Invalid or duplicate pair {a}, {b}')
            pairs.add((a, b))
    if (len(areas), len(pairs)) != (1002, 2837):
        raise ValueError('Unexpected number of areas or boundaries for the 2019–2023 release')
    coverage = Counter(k for readings in areas.values() for k in readings)
    if coverage != {'le_men': 944, 'le_women': 944, 'hle_men': 941, 'hle_women': 941}:
        raise ValueError('Check eligibility against the 2019–2023 release')
    return areas, sorted(pairs)


def analyse(areas, pairs):
    results = []
    for a, b in pairs:
        for key in GROUPS:
            if key in areas[a] and key in areas[b]:
                results.append(compare(key, a, b, areas[a][key], areas[b][key]))
    # Adjust the complete family once, before selecting any results.
    for result, q in zip(results, adjust([r.p_upper for r in results])):
        result.by_upper = q
    return results


def check_download(results, path):
    """Check identifiers and statistics against the Atlas's filtered download."""
    remaining = {(*GROUPS[r.series], r.lower_code, r.higher_code): r
                 for r in results if r.passes}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            key = (row['Measure'], row['Population'], row['Lower estimate - MSOA21'],
                   row['Higher estimate - MSOA21'])
            if key not in remaining or row['Period'].replace('–', '-') != '2019-2023':
                raise ValueError(f'Unexpected release, duplicate or extra comparison: {key}')
            result = remaining.pop(key)
            for column, expected, tolerance in [
                ('Estimate gap (years)', result.gap_years, 0),
                ('Gap lower 95% CI (approximate, years)', result.gap_low, 0.00501),
                ('Gap upper 95% CI (approximate, years)', result.gap_high, 0.00501),
                ('Two-sided p-value upper bound', result.p_upper, 0),
                ('BY-adjusted p-value upper bound', result.by_upper, 0),
            ]:
                if not math.isclose(float(row[column]), expected, rel_tol=1e-9, abs_tol=tolerance):
                    raise ValueError(f'{column} differs for {key}')
    if remaining:
        raise ValueError(f'{len(remaining)} comparisons missing from download')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', type=Path, help='Check a neighbouring-gaps.csv download')
    parser.add_argument('--output', type=Path, help='Write all eligible tests to a new CSV')
    args = parser.parse_args()
    areas, pairs = load_data(DATA)
    results = analyse(areas, pairs)
    passing = [r for r in results if r.passes]
    distinct = Counter(tuple(sorted((r.lower_code, r.higher_code))) for r in passing)
    print(f'{len(areas):,} areas, {len(pairs):,} neighbouring pairs')
    for key, (measure, population) in GROUPS.items():
        group = [r for r in results if r.series == key]
        print(f'{measure}, {population.lower()}: {sum(r.passes for r in group):,} of {len(group):,}')
    print(f'{len(passing):,} of {len(results):,} comparisons pass across {len(distinct):,} pairs.')
    print(f'{sum(n == len(GROUPS) for n in distinct.values())} pairs pass all four tests.')
    if args.check:
        check_download(results, args.check)
        print('All passing comparisons match the download.')
    if args.output:
        with args.output.open('x', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=[*Result.__annotations__, 'passes'])
            writer.writeheader()
            for r in results:
                writer.writerow({**vars(r), 'passes': r.passes})


if __name__ == '__main__':
    main()
