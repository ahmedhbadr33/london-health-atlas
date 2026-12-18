"""Independent examples and regression checks for the 2019–2023 release."""

import unittest
from collections import Counter

import analysis
import prepare


class StatisticalTests(unittest.TestCase):
    def test_rounding(self):
        chalk_farm = (76.4, 74.3, 78.4)
        primrose_hill = (82.3, 79.7, 84.8)
        for a, b in ((chalk_farm, primrose_hill), (primrose_hill, chalk_farm)):
            self.assertAlmostEqual(analysis.p_upper(a, b), 0.000540089128435929, places=14)
        self.assertEqual(analysis.p_upper(chalk_farm, chalk_farm), 1)

    def test_invalid_intervals(self):
        for values in [(70.02, 68, 72), (70, 68, 73), (70, 70, 72)]:
            with self.assertRaises(ValueError):
                analysis.p_upper(values, (75, 74, 76))

    def test_adjustment_preserves_ties_and_order(self):
        # With three tests the two tied results use rank two and H_3 = 11/6.
        adjusted = analysis.adjust([0.01, 0.8, 0.01])
        self.assertEqual(adjusted[0], adjusted[2])
        self.assertAlmostEqual(adjusted[0], 0.0275)
        self.assertEqual(adjusted[1], 1)
        self.assertEqual(analysis.adjust([]), [])

    def test_table_selection(self):
        page = """<script type="application/json" data-gaps-input>
        {"rows":[{"code":"E02000177","lemale":[76.4,74.3,78.4],
        "lefemale":null,"hlemale":null,"hlefemale":null,"extra":"ignore"}],
        "edges":[]}</script>"""
        row = prepare.tables(page)['estimates.csv'][1]
        self.assertEqual(row, ['E02000177', '76.4', '74.3', '78.4'] + [''] * 9)
        with self.assertRaises(ValueError):
            prepare.tables(page.replace('E02000177', 'invalid'))


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.areas, cls.pairs = analysis.load_data(analysis.DATA)
        cls.results = analysis.analyse(cls.areas, cls.pairs)

    def test_coverage(self):
        self.assertEqual((len(self.areas), len(self.pairs)), (1002, 2837))
        coverage = Counter(k for area in self.areas.values() for k in area)
        self.assertEqual(coverage, {'le_men': 944, 'le_women': 944, 'hle_men': 941, 'hle_women': 941})

    def test_all_neighbours(self):
        expected = {'le_men': (2547, 252), 'le_women': (2547, 190),
                    'hle_men': (2533, 788), 'hle_women': (2533, 886)}
        for group, counts in expected.items():
            matched = [r for r in self.results if r.series == group]
            self.assertEqual((len(matched), sum(r.passes for r in matched)), counts)
        pairs = Counter(tuple(sorted((r.lower_code, r.higher_code))) for r in self.results if r.passes)
        self.assertEqual((len(pairs), sum(count == 4 for count in pairs.values())), (1118, 74))

    def test_camden(self):
        result, = [r for r in self.results if r.series == 'le_men' and
                   (r.lower_code, r.higher_code) == ('E02000177', 'E02000183')]
        self.assertEqual(result.gap_years, 5.9)
        self.assertEqual((round(result.gap_low, 2), round(result.gap_high, 2)), (2.63, 9.17))
        self.assertAlmostEqual(result.by_upper, 0.02846279495727, places=12)
        self.assertTrue(result.passes)

    def test_below_unadjusted_cutoff_only(self):
        result, = [r for r in self.results if r.series == 'le_men' and
                   {r.lower_code, r.higher_code} == {'E02000960', 'E02000962'}]
        self.assertLess(result.p_upper, 0.05)
        self.assertAlmostEqual(result.by_upper, 0.077447355160002, places=12)
        self.assertFalse(result.passes)


if __name__ == '__main__':
    unittest.main()
