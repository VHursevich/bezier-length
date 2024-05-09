"""Distance lookup for a connected sequence of planar cubics."""

from bisect import bisect_left
from dataclasses import dataclass
from itertools import pairwise
from math import isfinite

from bezier import split


def evaluate(curve, t):
    a, b, c, d = curve
    u = 1 - t
    return u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d


def speed_vector(curve, t):
    a, b, c, d = curve
    return 3 * ((1 - t) ** 2 * (b - a) + 2 * t * (1 - t) * (c - b) + t * t * (d - c))


def bracket(curve):
    return abs(curve[-1] - curve[0]), sum(abs(a - b) for a, b in pairwise(curve))


@dataclass(frozen=True)
class Sample:
    segment: int
    t: float
    point: complex
    tangent: complex | None


class ArcTable:
    def __init__(self, curves, tolerance=0.001):
        self.curves = tuple(tuple(c) for c in curves)
        if not self.curves or tolerance <= 0 or not isfinite(tolerance):
            raise ValueError("use at least one cubic and a positive tolerance")
        for curve in self.curves:
            if len(curve) != 4 or not all(isfinite(abs(p)) for p in curve):
                raise ValueError("each cubic needs four finite control points")
        if any(a[-1] != b[0] for a, b in pairwise(self.curves)):
            raise ValueError("disconnected path")
        self.lower = self.upper = 0.0
        self.leaves = []
        self.distances = []
        self.tolerance = tolerance
        # Reserve part of the error allowance for inversion.
        budget = tolerance / (4 * len(self.curves))
        for index, c in enumerate(self.curves):
            pending = [(c, 0.0, 1.0, budget)]
            while pending:
                curve, t0, t1, error = pending.pop()
                lo, hi = bracket(curve)
                if hi - lo > error:
                    left, right = split(*curve)
                    mid = (t0 + t1) / 2
                    if t0 == mid or mid == t1 or len(self.leaves) > 250000:
                        raise ArithmeticError("subdivision precision exhausted")
                    pending.extend(
                        [(right, mid, t1, error / 2), (left, t0, mid, error / 2)]
                    )
                elif hi > 0:
                    self.lower += lo
                    self.upper += hi
                    self.distances.append((self.lower + self.upper) * 0.5)
                    self.leaves.append((index, curve, t0, t1))
        self.length = (self.lower + self.upper) * 0.5

    def at_parameter(self, index, t):
        c = self.curves[index]
        v = speed_vector(c, t)
        return Sample(index, t, evaluate(c, t), v / abs(v) if abs(v) > 0 else None)

    def at(self, distance):
        if not 0 <= distance <= self.length:
            raise ValueError("distance outside the path")
        if distance == 0:
            return self.at_parameter(0, 0.0)
        if distance == self.length:
            return self.at_parameter(len(self.curves) - 1, 1.0)
        k = bisect_left(self.distances, distance)
        index, curve, start, stop = self.leaves[k]
        goal = distance - (self.distances[k - 1] if k else 0)
        # Even a perfectly straight cubic can have x(t)=t³. Linear interpolation
        # in t would place the midpoint at one eighth of the segment length.
        for _ in range(64):
            mid = (start + stop) / 2
            left, right = split(*curve)
            if bracket(curve)[1] <= self.tolerance * 0.25:
                return self.at_parameter(index, mid)
            estimate = sum(bracket(left)) * 0.5
            if goal < estimate:
                curve, stop = left, mid
            else:
                goal -= estimate
                curve, start = right, mid
        raise ArithmeticError("distance inversion precision exhausted")

    def samples(self, n):
        if not isinstance(n, int) or n < 2:
            raise ValueError("choose two or more samples")
        for i in range(n):
            yield self.at(self.length * (i / (n - 1)))
