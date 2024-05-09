"""One SVG subpath with M, L, C, S, Q and Z commands."""

import re
from math import isfinite

TOKEN = re.compile(r"[A-Za-z]|[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")


def tokens(text):
    end = 0
    for match in TOKEN.finditer(text):
        if text[end : match.start()].strip(", \n\t\r"):
            raise ValueError("unexpected path data")
        yield match.group()
        end = match.end()
    if text[end:].strip(", \n\t\r"):
        raise ValueError("unexpected path data")


def parse(text):
    parts = list(tokens(text))
    if not parts or parts[0] not in ("M", "m"):
        raise ValueError("path must start with M or m")
    i = 0
    here = 0j
    first = None
    handle = None
    command = None
    curves = []
    while i < len(parts):
        if parts[i].isalpha():
            command = parts[i]
            i += 1
        op = command.upper()

        def point(origin=here, cmd=command):
            nonlocal i
            if i + 2 > len(parts):
                raise ValueError("missing coordinate")
            result = complex(float(parts[i]), float(parts[i + 1]))
            i += 2
            if not isfinite(abs(result)):
                raise ValueError("nonfinite coordinate")
            return result + origin if cmd.islower() else result

        if op == "M":
            if first is not None:
                raise ValueError("use a single connected subpath")
            first = here = point()
            command = "l" if command == "m" else "L"
            continue
        if op in ("L", "Z"):
            end = first if op == "Z" else point()
            if op == "Z" and i != len(parts):
                raise ValueError("Z must end the subpath")
            a = here + (end - here) / 3
            b = end + (here - end) / 3
        elif op == "Q":
            control, end = point(), point()
            a = here + (control - here) * 2 / 3
            b = end + (control - end) * 2 / 3
        elif op in ("C", "S"):
            a = point() if op == "C" else here if handle is None else 2 * here - handle
            b, end = point(), point()
        else:
            raise ValueError(f"unsupported command {command}")
        curves.append((here, a, b, end))
        handle = b if op in ("C", "S") else None
        here = end
    if not curves:
        raise ValueError("path has no segments")
    return curves
