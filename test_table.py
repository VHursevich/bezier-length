import unittest
from xml.etree import ElementTree

from arc_table import ArcTable
from path_data import parse
from stroke import compare


class Lookup(unittest.TestCase):
    def test_exact_distance_on_nonuniform_line(self):
        table = ArcTable([[0, 0, 0, 1]], 1e-6)
        for i, sample in enumerate(table.samples(41)):
            self.assertLess(abs(sample.t**3 - i / 40), 1e-6)
        self.assertIsNone(table.at(0).tangent)

    def test_analytic_integral(self):
        table = ArcTable([[0, 1j, 1 + 1j, 1]], 1e-5)
        self.assertLessEqual(table.lower, 2)
        self.assertGreaterEqual(table.upper, 2)
        for i, sample in enumerate(table.samples(99)):
            t = sample.t
            self.assertLess(abs(3 * t - 3 * t * t + 2 * t**3 - i * 2 / 98), 1e-5)
            self.assertAlmostEqual(abs(sample.tangent), 1)

    def test_reverse_direction(self):
        table = ArcTable([[0, 1, 1, 0]], 1e-6)
        self.assertEqual(table.length, 1.5)
        self.assertAlmostEqual(table.at(0.5).point, 0.5, places=5)
        self.assertAlmostEqual(table.at(1).point, 0.5, places=5)
        self.assertEqual(table.at(1).tangent, -1)

    def test_plateau_and_joins(self):
        table = ArcTable(parse("m 3,1 0,0 4,0 0,3 z"))
        self.assertAlmostEqual(table.length, 12)
        self.assertAlmostEqual(abs(table.at(6).point - (7 + 3j)), 0, places=3)
        self.assertEqual(table.at(12).point, 3 + 1j)
        stationary = ArcTable([[2, 2, 2, 2]])
        self.assertEqual([s.point for s in stationary.samples(3)], [2, 2, 2])
        with self.assertRaises(ValueError):
            stationary.at(1)

    def test_parser(self):
        c = parse("M.2 0 c 1 1 2-1 3 0 s2e0 1 3 0 Q7 1 8 0")
        self.assertEqual(c[1][1], 2 * c[0][3] - c[0][2])
        self.assertEqual(c[2][-1], 8)
        tree = ElementTree.fromstring("".join(compare(ArcTable(c), 7)))
        self.assertEqual(len(tree.findall("{*}circle")), 14)
        for text in [
            "",
            "M0 0",
            "M0 0Z L1 2",
            "L1 2",
            "M0 0 M2 3",
            "M0 1C3",
            "M1 1A9 0 0 0 2 3",
        ]:
            with self.assertRaises(ValueError):
                parse(text)
        with self.assertRaises(ValueError):
            ArcTable([[0, 1, 2, 3], [2, 3, 4, 5]])
