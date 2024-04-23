# How long is a pen stroke?

A chord cuts corners. A control polygon overshoots. Subdivide a cubic until the gap between the two lengths fits your error budget.

```py
from bezier import bounds
low, high = bounds([0j, 1j, 1+1j, 1+0j], tolerance=1e-4)
print(low, high)  # brackets 2
```

Points are complex numbers in drawing units. The function halves the error budget at each split. The geometric bounds are subject to floating-point rounding. Run `python3 -m unittest` for curves with cusps, straight segments and a known analytic length.
