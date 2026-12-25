"""A tiny pen: wobbly lines, loose circles, hatching and handwriting, as SVG."""
import html
import json
import math
import random
from pathlib import Path

HAND = json.loads((Path(__file__).parent / "handwriting.json").read_text())


class Page:
    def __init__(self, width, height, colors):
        self.w, self.h, self.out, self.r = width, height, [], random.Random(1)
        self.ink, self.soft, self.mark = colors["ink"], colors["soft"], colors["marker"]

    def start(self, name):
        """Each drawing gets its own steady hand, so editing one never moves another."""
        self.r.seed(name)

    def j(self, amount):
        return self.r.uniform(-amount, amount)

    def path(self, d, color=None, width=2.6, fill="none", opacity=1):
        self.out.append(f'<path d="{d}" fill="{fill}" stroke="{color or self.ink}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"' + (f' opacity="{opacity}"' if opacity != 1 else "") + "/>")

    def line(self, x1, y1, x2, y2, color=None, width=2.6, twice=False, loose=1.0):
        length = math.hypot(x2 - x1, y2 - y1) or 1
        bow, wob = min(length * 0.012, 5) * loose, min(1.6, length * 0.03) * loose
        nx, ny = -(y2 - y1) / length, (x2 - x1) / length
        for _ in range(2 if twice else 1):
            a, b = self.j(bow), self.j(bow)
            p = [x1 + self.j(wob), y1 + self.j(wob), x1 + (x2 - x1) * .33 + nx * a, y1 + (y2 - y1) * .33 + ny * a,
                 x1 + (x2 - x1) * .7 + nx * b, y1 + (y2 - y1) * .7 + ny * b, x2 + self.j(wob), y2 + self.j(wob)]
            self.path("M{:.1f} {:.1f}C{:.1f} {:.1f} {:.1f} {:.1f} {:.1f} {:.1f}".format(*p), color, width)

    def poly(self, pts, close=True, **k):
        for a, b in zip(pts, pts[1:] + (pts[:1] if close else [])):
            self.line(*a, *b, **k)

    def box(self, x, y, w, h, **k):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], **k)

    def curve(self, pts, close=False, **k):
        """Smooth line through points, each nudged a little."""
        p = [(x + self.j(1.1), y + self.j(1.1)) for x, y in pts]
        q = [p[-1]] + p + p[:2] if close else [p[0]] + p + [p[-1]]
        d = f"M{q[1][0]:.1f} {q[1][1]:.1f}"
        for a, b, c, e in zip(q, q[1:], q[2:], q[3:]):
            d += f"C{b[0] + (c[0] - a[0]) / 6:.1f} {b[1] + (c[1] - a[1]) / 6:.1f} {c[0] - (e[0] - b[0]) / 6:.1f} {c[1] - (e[1] - b[1]) / 6:.1f} {c[0]:.1f} {c[1]:.1f}"
        self.path(d, **k)

    def ring(self, x, y, rx, ry=None, turns=1.08, **k):
        ry, n, start = ry or rx, 12, self.r.uniform(-2.2, -1.2)
        grow = self.r.uniform(-.05, .05)
        self.curve([(x + rx * (1 + grow * i / n) * math.cos(start + i * 2 * math.pi / n), y + ry * (1 + grow * i / n) * math.sin(start + i * 2 * math.pi / n)) for i in range(int(n * turns) + 1)], **k)

    def hatch(self, x, y, w, h, gap=8, color=None, width=2):
        """Diagonal shading inside a box."""
        t = gap * .6
        while t < w + h:
            x1, y1 = (x + t, y) if t < w else (x + w, y + t - w)
            x2, y2 = (x, y + t) if t < h else (x + t - h, y + h)
            self.line(x1, y1, x2, y2, color=color, width=width)
            t += gap + self.j(gap * .22)

    def arrow(self, pts, color=None, width=2.4):
        self.curve(pts, color=color, width=width)
        (x0, y0), (x, y) = pts[-2], pts[-1]
        a = math.atan2(y - y0, x - x0)
        for s in (2.6, -2.55):
            self.line(x, y, x + 13 * math.cos(a + s), y + 13 * math.sin(a + s), color=color, width=width)

    @staticmethod
    def width(s, size, weight=400):
        f = HAND[str(weight)]
        return sum(f["g"].get(c, f["g"]["?"])[0] for c in s) * size / f["u"]

    def write(self, s, x, y, size=28, weight=400, color=None, anchor="start", turn=None, up=False):
        f = HAND[str(weight)]
        k, w = size / f["u"], self.width(s, size, weight)
        x0 = {"start": 0, "middle": -w / 2, "end": -w}[anchor]
        turn = -90 if up else (self.j(.8) if turn is None else turn)
        parts = []
        for c in s:
            adv, d = f["g"].get(c, f["g"]["?"])
            if d:
                parts.append(f'<path transform="translate({x0:.1f} {self.j(size * .018):.1f}) rotate({self.j(1.3):.1f}) scale({k:.4f} -{k:.4f})" d="{d}"/>')
            x0 += adv * k
        self.out.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({turn:.1f})" fill="{color or self.ink}">{"".join(parts)}</g>')

    def fit(self, s, room, size, weight=400):
        """Largest size, up to the one asked for, at which the text fits."""
        return min(size, size * room / max(self.width(s, size, weight), 1))

    def note(self, lines, x, y, room, size=27, gap=31, **k):
        if lines:
            size = min(self.fit(t, room, size, k.get("weight", 400)) for t in lines)
        for i, t in enumerate(lines):
            self.write(t, x, y + i * gap, size, **k)

    def save(self, path, label):
        Path(path).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{html.escape(label)}">{"".join(self.out)}</svg>\n')
