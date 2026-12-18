"""Rebuild the two analysis tables from a saved copy of the public Gaps page."""

import argparse
import csv
import json
import math
import re
from html.parser import HTMLParser
from pathlib import Path

SERIES = {
    'le_men': 'lemale',
    'le_women': 'lefemale',
    'hle_men': 'hlemale',
    'hle_women': 'hlefemale',
}


class GapsPage(HTMLParser):
    """Read the data block without running scripts or loading page resources."""

    def __init__(self):
        super().__init__()
        self.collect = False
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.collect = (tag == 'script' and attrs.get('type') == 'application/json'
                        and 'data-gaps-input' in attrs)

    def handle_data(self, text):
        if self.collect:
            self.blocks.append(text)

    def handle_endtag(self, tag):
        if tag == 'script':
            self.collect = False


def reading(values):
    if values is None:
        return ['', '', '']
    if (not isinstance(values, list) or len(values) != 3 or
            any(type(x) not in (float, int) or not math.isfinite(x) or
                not 0 < x < 130 or x != round(x, 1) for x in values)):
        raise ValueError('Expected three figures in years, rounded to tenths')
    x, lo, hi = values
    if not lo < x < hi:
        raise ValueError('Invalid interval')
    return [f'{v:.1f}' for v in values]


def tables(page):
    parser = GapsPage()
    parser.feed(page)
    parser.close()
    if len(parser.blocks) != 1:
        raise ValueError('Expected one comparison dataset in the Gaps page')
    data = json.loads(parser.blocks[0])
    rows = data['rows']
    codes = [r['code'] for r in rows]
    n = len(codes)
    if not n or len(set(codes)) != n or not all(re.fullmatch(r'E02[0-9]{6}', c) for c in codes):
        raise ValueError('Expected unique 2021 MSOA codes')

    header = ['msoa21'] + [s + suffix for s in SERIES for suffix in ('', '_low', '_high')]
    estimates = [[r['code']] + [v for k in SERIES.values() for v in reading(r[k])]
                 for r in rows]
    edges = set()
    for edge in data['edges']:
        if type(edge) is not int:
            raise ValueError('Expected an integer edge identifier')
        i, j = divmod(edge, n)
        if not 0 <= i < j < n:
            raise ValueError('Invalid neighbour indices')
        edges.add(tuple(sorted((codes[i], codes[j]))))
    if len(edges) != len(data['edges']):
        raise ValueError('Duplicate neighbour pair')
    return {'estimates.csv': [header, *sorted(estimates)],
            'neighbours.csv': [['msoa21_a', 'msoa21_b'], *sorted(edges)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('page', type=Path, help='HTML saved from https://londonhealthatlas.org/gaps/')
    parser.add_argument('directory', type=Path, help='New output directory')
    args = parser.parse_args()
    outputs = tables(args.page.read_text(encoding='utf-8'))
    if len(outputs['estimates.csv']) != 1003 or len(outputs['neighbours.csv']) != 2838:
        raise ValueError('Unexpected release size. Check the source and geography.')
    args.directory.mkdir()
    for name, records in outputs.items():
        with (args.directory / name).open('x', newline='', encoding='utf-8') as out:
            csv.writer(out, lineterminator='\n').writerows(records)
        print(f'{name}: {len(records) - 1:,} rows')


if __name__ == '__main__':
    main()
