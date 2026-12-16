"""Sterna HELLO lettering. The parent SVG defines the bag panel and its clip."""

from html import escape
from math import hypot, isfinite


def _xy(x, y):
    return f"{x:.4f} {y:.4f}"


def _rounded(points, radius=9.5):
    """Round the outside corners and inside notches with cubic segments."""
    commands = []
    for i, (x, y) in enumerate(points):
        def towards(index):
            u, v = points[index % len(points)]
            length = hypot(u - x, v - y)
            fraction = min(radius / length, 0.49)
            return (u - x) * fraction, (v - y) * fraction

        a, b = towards(i - 1)
        c, d = towards(i + 1)
        commands.append(("L" if i else "M") + _xy(x + a, y + b))
        commands.append("C" + _xy(x + .448*a, y + .448*b) + " " +
                        _xy(x + .448*c, y + .448*d) + " " + _xy(x + c, y + d))
    return " ".join(commands) + " Z"


def _ellipse(a, b):
    """One closed ellipse centered on the O's origin."""
    k = .552285
    return (f"M{a} 0 C{_xy(a, k*b)} {_xy(k*a, b)} 0 {b} "
            f"C{_xy(-k*a, b)} {_xy(-a, k*b)} {-a} 0 "
            f"C{_xy(-a, -k*b)} {_xy(-k*a, -b)} 0 {-b} "
            f"C{_xy(k*a, -b)} {_xy(a, -k*b)} {a} 0 Z")


# Each line contains ID, center, rotation, share of extra width, local origin,
# and outline. The sloped terminals preserve white gaps between adjacent letters.
_GLYPHS = (
    ("H", 44, 386, 4.3, 0, 70, 101.5, _rounded([
        (0, 0), (47, 0), (47, 80), (91, 80), (91, 0), (139, 0),
        (137, 171), (124, 203), (91, 203), (91, 123), (47, 123),
        (47, 203), (0, 203)])),
    ("E", 196, 301, -18, .25, 68.5, 106, _rounded([
        (1, 0), (137, 0), (137, 42), (47, 42), (47, 85),
        (130, 85), (130, 126), (47, 126), (47, 171), (134, 171),
        (111, 212), (1, 212)])),
    ("L1", 154, 539, 28.5, .25, 75, 106, _rounded([
        (0, 0), (48, 0), (52, 157), (150, 164), (150, 223), (3, 218)])),
    ("L2", 326, 425, 12.5, .59, 55.5, 98, _rounded([
        (0, 0), (47, 0), (48, 149), (113, 149), (100, 196), (1, 196)])),
    ("O", 460, 539, 43, 1, 0, 0, _ellipse(95, 124) + " " + _ellipse(51, 78)),
)


def lettering(width, height, color="#0075C9") -> str:
    """Return five editable groups in panel mm, measured from top left.

    The composition is anchored to the lower edge. A landscape panel adds
    space between letters. A tall panel opens the space above the lower L.
    Apply the actual panel clip to the returned groups, including corner cuts.
    """
    if not all(isfinite(v) and v > 0 for v in (width, height)):
        raise ValueError("Panel dimensions must be finite positive numbers.")
    scale = min(width / 567, height / 535)
    extra_x = width - 567 * scale
    extra_y = height - 636 * scale
    groups = []
    for name, cx, cy, tilt, share, ox, oy, path in _GLYPHS:
        x = cx * scale + share * extra_x
        y = cy * scale + extra_y
        if name in ("H", "E"):
            y -= .18 * max(extra_y, 0)
        transform = (f"translate({_xy(x, y)}) scale({scale:.9f}) "
                     f"rotate({tilt}) translate({_xy(-ox, -oy)})")
        groups.append(f'<g id="letter-{name}" transform="{transform}">'
                      f'<path fill="{escape(color, quote=True)}" '
                      f'fill-rule="evenodd" d="{path}"/></g>')
    return "\n".join(groups)
