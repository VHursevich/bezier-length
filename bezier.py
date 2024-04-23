from math import isfinite


def split(a, b, c, d):
    e, f, g = (a + b) / 2, (b + c) / 2, (c + d) / 2
    h, i = (e + f) / 2, (f + g) / 2
    mid = (h + i) / 2
    return (a, e, h, mid), (mid, i, g, d)


def bounds(points, tolerance=0.001):
    if (
        len(points) != 4
        or not all(isfinite(abs(p)) for p in points)
        or not isfinite(tolerance)
        or tolerance <= 0
    ):
        raise ValueError("four finite points and a positive tolerance required")
    stack = [(points, tolerance)]
    low = high = 0.0
    for _ in range(500000):
        if not stack:
            return low, high
        p, budget = stack.pop()
        lower = abs(p[-1] - p[0])
        upper = sum(abs(a - b) for a, b in zip(p, p[1:]))
        if upper - lower <= budget:
            low += lower
            high += upper
        else:
            stack.extend((part, budget / 2) for part in split(*p))
    raise ArithmeticError("subdivision limit reached")
