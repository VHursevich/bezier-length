import unittest
from bezier import bounds


class Arcs(unittest.TestCase):
    def test_arch(self):
        a, b = bounds([0, 1j, 1 + 1j, 1], 1e-4)
        self.assertTrue(a <= 2 <= b and b - a <= 1e-4)

    def test_flat(self):
        self.assertEqual(bounds([0, 1, 1, 4]), (4, 4))
        self.assertEqual(bounds([0, 1, 1, 0]), (1.5, 1.5))

    def test_closed(self):
        self.assertGreater(bounds([0, 1j, 1, 0])[0], 0)
