# How long is a pen stroke?

![Two copies of the same three cubic segments. Dots bunch up at the start with equal parameter increments and spread evenly with arc-length sampling.](spacing.svg)

Both strokes use 25 dots. The top assigns eight parameter steps to each cubic. The bottom spaces the dots by distance along the entire path, useful for dashed lines, brush stamps and constant-speed motion.

```sh
python3 stroke.py --samples 25 --svg spacing.svg < flourish.path
python3 stroke.py --samples 120 < flourish.path > track.csv
```

The input is one SVG path data string, such as `M0 0 C0 1 1 1 1 0`. Use M, L, Q, C, S and a final Z, in absolute or relative form. The parser converts lines and quadratics to cubic segments. It accepts a single connected subpath. No XML document or transforms are needed.

CSV columns give cumulative distance, zero-based segment, local parameter, position and unit tangent. A stationary point has blank tangent fields. A closed path includes its starting point again at the end.

## Using the table

```py
from arc_table import ArcTable
from bezier import bounds

arch = [0j, 1j, 1+1j, 1+0j]
print(bounds(arch, tolerance=1e-4))  # brackets the exact length of 2
table = ArcTable([arch], tolerance=1e-4)
print(table.at(table.length / 2))
```

Points are complex numbers in drawing units. A chord cuts corners and the control polygon overshoots. Subdivide with de Casteljau until the two lengths are close enough, distributing the tolerance across segments and their descendants. Floating-point rounding still applies.

The lookup table stores the cumulative midpoint estimates. Binary search locates the subcurve containing a requested distance. The final step bisects that curve again. This matters even for a straight line. With control points `[0, 0, 0, 1]`, the position follows *t*³. Half the parameter takes the pen only one eighth of the way.

Run `python3 -m unittest` on Python 3.10+ for the analytic arch, a reversing stroke, repeated points, connected segments and the path parser.
