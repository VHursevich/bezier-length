"""Read one SVG path data string from stdin. Emit points at equal arc lengths."""

import argparse
import csv
import sys
from pathlib import Path

from arc_table import ArcTable
from path_data import parse


def compare(table, n):
    controls = [p for c in table.curves for p in c]
    x0 = min(z.real for z in controls)
    y0 = min(z.imag for z in controls)
    w = max(z.real for z in controls) - x0
    h = max(z.imag for z in controls) - y0
    scale = min(640 / (w or 1), 134 / (h or 1))
    count = len(table.curves)

    def parameter(i):
        u = (i / (n - 1)) * count
        index = min(int(u), count - 1)
        return table.at_parameter(index, u - index)

    yield '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="360" viewBox="0 0 760 360">'
    yield '<rect width="760" height="360" fill="#fffcf5"/>'
    for k, (label, samples, color) in enumerate(
        [
            ("Uniform parameter", (parameter(i) for i in range(n)), "#9c391e"),
            ("Uniform distance", table.samples(n), "#086261"),
        ]
    ):

        def xy(p, row=k):
            x = 380 + scale * (p.real - x0 - w / 2)
            y = 100 + 180 * row + scale * (p.imag - y0 - h / 2)
            return f"{x:.3f}", f"{y:.3f}"

        yield f'<text x="20" y="{24 + k * 180}" fill="{color}" font-family="monospace" font-size="15">{label}</text>'
        path = "M" + " ".join(xy(controls[0]))
        for c in table.curves:
            path += " C" + " ".join(" ".join(xy(p)) for p in c[1:])
        yield f'<path d="{path}" stroke="#626258" stroke-width="1.5" fill="none"/>'
        for sample in samples:
            x, y = xy(sample.point)
            yield f'<circle cx="{x}" cy="{y}" r="4.25" fill="{color}"/>'
    yield "</svg>"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=25)
    parser.add_argument("--tolerance", type=float, default=0.001)
    parser.add_argument("--svg", type=Path)
    args = parser.parse_args()
    try:
        table = ArcTable(parse(sys.stdin.read()), args.tolerance)
        if not 2 <= args.samples <= 100000:
            parser.error("use 2..100000 samples")
        if args.svg:
            args.svg.write_text(
                "\n".join(compare(table, args.samples)) + "\n", encoding="utf-8"
            )
        else:
            output = csv.writer(sys.stdout)
            output.writerow(["distance", "segment", "t", "x", "y", "tx", "ty"])
            for i, sample in enumerate(table.samples(args.samples)):
                tangent = sample.tangent
                output.writerow(
                    [
                        table.length * (i / (args.samples - 1)),
                        sample.segment,
                        sample.t,
                        sample.point.real,
                        sample.point.imag,
                        tangent.real if tangent else "",
                        tangent.imag if tangent else "",
                    ]
                )
    except (ValueError, ArithmeticError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
