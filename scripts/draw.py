"""Draws the profile: reads profile.toml, writes the pictures in ./assets.

GitHub runs this for you after every edit (.github/workflows/draw.yml).
To run it yourself:  python scripts/draw.py      (Python 3.11 or newer)

Every drawing is one function below. Coordinates are x (left to right) and
y (top to bottom) on a page 1000 wide. The desk top is at y = 640.
"""
import json
import os
import tomllib
from datetime import datetime
from pathlib import Path

from sketch import Page

ROOT = Path(__file__).resolve().parent.parent
SAVED = ROOT / "scripts" / "stats.json"
DESK = 640


# ── things on the desk ───────────────────────────────────────
def wall_paper(p, c):
    p.poly([(44, 196), (168, 190), (173, 306), (50, 312)], twice=True)
    p.ring(108, 196, 5, color=p.mark, width=4)
    for i, h in enumerate((8, 20, 34, 14, 26, 10)):
        p.line(64 + i * 10, 238 - h / 2, 64 + i * 10, 238 + h / 2, width=3.4, color=p.mark)
    p.arrow([(128, 238), (138, 238), (150, 238)], width=2)
    for i, w in enumerate((92, 80, 88)):
        p.line(64, 266 + i * 13, 64 + w, 265 + i * 13, color=p.soft, width=2.2)
    p.note(c["note"], 190, 236, 345, 28, 32)


def search_page(p, c):
    p.poly([(792, 186), (948, 180), (952, 292), (797, 298)], twice=True)
    p.line(794, 206, 949, 200)
    p.ring(806, 196, 3.5, width=2)
    p.ring(819, 195.5, 3.5, width=2)
    page = c.get("page", [])[:3]
    for i, t in enumerate(page):
        last = i == len(page) - 1
        p.write(t, 812, 232 + i * 26, p.fit(t, 110, 23), 700 if last else 400, p.mark if last else p.ink, turn=-2)
    p.ring(912, 262, 33, width=4)
    p.line(935, 287, 966, 322, width=8)
    p.note(c["note"], 772, 216, 235, 27, 32, anchor="end")


def package(p, c):
    p.box(38, 552, 122, 86, twice=True)
    p.line(38, 580, 160, 578)
    p.line(92, 552, 92, 579)
    p.line(106, 552, 106, 579)
    p.box(78, 598, 44, 34, width=3.4, color=p.mark)
    p.curve([(86, 597), (86, 580), (100, 572), (114, 581), (114, 597)], width=3.6, color=p.mark)
    p.line(100, 611, 100, 621, width=4, color=p.mark)
    if c["note"]:
        p.note(c["note"], 22, 478, 186)
        p.arrow([(104, 517), (110, 530), (102, 545)])


def telephone(p, c):
    p.curve([(206, 638), (214, 600), (232, 584), (300, 584), (318, 600), (328, 638)])
    p.ring(266, 612, 19)
    p.ring(266, 612, 6, color=p.soft)
    for dx, dy in ((0, -12), (11, -4), (8, 9), (-8, 9), (-11, -4)):
        p.ring(266 + dx, 612 + dy, 1.6, width=2)
    p.curve([(204, 580), (200, 562), (216, 553), (266, 550), (318, 553), (333, 562), (329, 580), (306, 579),
             (303, 569), (266, 567), (230, 569), (227, 580)], close=True, width=3)
    for ring in ((190, 556, 176, 544), (188, 572, 170, 572), (343, 556, 357, 543), (345, 572, 363, 571)):
        p.line(*ring, color=p.mark, width=3)
    if c["note"]:
        p.note(c["note"], 208, 430, 178)
        p.arrow([(268, 472), (262, 500), (268, 540)])


def laptop(p, c):
    p.poly([(398, 452), (648, 449), (652, 606), (394, 608)], twice=True)
    p.poly([(394, 610), (652, 608), (684, 637), (362, 638)])
    p.line(486, 626, 562, 625, color=p.soft)
    thin = {"width": 1.7, "color": p.soft}
    for i in range(12):
        x, y = 410 + (i % 4) * 59, 463 + (i // 4) * 46
        p.box(x, y, 51, 37, width=1.9, color=p.soft)
        if i == 6:  # the camera that spotted a fall
            continue
        if i % 5 == 0:  # corridor
            p.poly([(x + 5, y + 31), (x + 18, y + 19), (x + 45, y + 19)], close=False, **thin)
            p.line(x + 18, y + 19, x + 18, y + 5, **thin)
        elif i % 5 == 1:  # stairs
            p.poly([(x + 5, y + 30), (x + 15, y + 30), (x + 15, y + 22), (x + 26, y + 22), (x + 26, y + 14),
                    (x + 38, y + 14), (x + 38, y + 7)], close=False, **thin)
        elif i % 5 == 2:  # door
            p.box(x + 16, y + 9, 14, 23, **thin)
            p.line(x + 4, y + 32, x + 46, y + 32, **thin)
        elif i % 5 == 3:  # person
            p.ring(x + 25, y + 11, 4, width=1.8)
            p.line(x + 25, y + 15, x + 25, y + 25, width=1.8)
            p.line(x + 25, y + 25, x + 20, y + 33, width=1.8)
            p.line(x + 25, y + 25, x + 30, y + 33, width=1.8)
        else:  # room
            p.poly([(x + 4, y + 4), (x + 18, y + 13), (x + 33, y + 13), (x + 47, y + 4)], close=False, **thin)
            p.line(x + 18, y + 13, x + 18, y + 25, **thin)
            p.line(x + 33, y + 13, x + 33, y + 25, **thin)
    x, y = 528, 509
    p.ring(x + 11, y + 25, 4.5, width=2.4)
    p.curve([(x + 16, y + 26), (x + 28, y + 27), (x + 36, y + 22), (x + 45, y + 28)], width=2.6)
    p.box(x + 1, y + 13, 50, 23, color=p.mark, width=3.6, twice=True)
    if c["note"]:
        p.note(c["note"], 398, 372, 250, gap=32)
        p.arrow([(630, 392), (652, 404), (636, 440)])


def jar(p, c):
    p.curve([(712, 548), (708, 570), (708, 622), (716, 637), (772, 637), (781, 622), (781, 570), (777, 548)])
    p.ring(744, 547, 33, 6)
    for i in range(3):
        p.ring(738 + i % 2 * 12, 626 - i * 12, 17, 5, width=2.4)
    p.line(698, 582, 792, 579, color=p.mark, width=4, twice=True)
    if c["note"]:
        p.note(c["note"], 694, 452, 176)
        p.arrow([(806, 488), (822, 530), (800, 574)], color=p.mark)


def folders(p, c):
    for i in range(4):
        x, y = 820 + (i % 2) * 5, 634 - i * 17
        p.poly([(x, y), (x + 82, y - 1), (x + 82, y - 14), (x, y - 14)], width=2.5)
    p.line(828, 569, 850, 561)
    p.line(850, 561, 858, 568)
    if c["note"]:
        p.note(c["note"], 884, 724, 480, 28, anchor="end")
        p.arrow([(896, 714), (922, 700), (888, 665)])


def plant(p, c):
    p.poly([(932, 602), (980, 601), (973, 637), (939, 638)], twice=True)
    p.curve([(956, 600), (953, 570), (958, 535)], width=3)
    for s, y in ((1, 588), (-1, 572), (1, 556)):
        p.curve([(955, y), (955 + s * 12, y - 14), (955 + s * 25, y - 13), (955 + s * 17, y - 2), (955, y)], width=2.4)
    p.ring(958, 526, 5, color=p.mark, width=3)
    for dx, dy in ((0, -12), (11, -4), (7, 9), (-7, 9), (-11, -4)):
        p.ring(958 + dx, 526 + dy, 5, color=p.mark, width=2.5)
    if c["note"]:
        p.note(c["note"], 884, 448, 106, weight=700)
        p.arrow([(944, 460), (964, 474), (960, 502)])


def under_the_desk(p, c):
    p.note(c["note"], 96, 722, 300, 25, color=p.soft)


def desk(p, cfg):
    p.start("name")
    size = p.fit(cfg["name"], 625, 104, 700)
    p.write(cfg["name"], 28, 100, size, 700, turn=-1.2)
    end = 58 + p.width(cfg["name"], size, 700)
    p.curve([(36, 122), (36 + end * .25, 114), (36 + end * .5, 118), (end * .9, 106), (end, 109)], color=p.mark, width=6)
    for i, word in enumerate(cfg.get("crossed", [])[:2]):
        x, y, size = 735 + i * 17, 52 + i * 40, p.fit(word, 150, 34)
        w = p.width(word, size)
        p.write(word, x, y, size, turn=1 - 2 * i)
        p.line(x - 7, y - 7, x + w + 9, y - 12, width=3, twice=True)
    if cfg.get("circled"):
        size = p.fit(cfg["circled"], 150, 42, 700)
        w = p.width(cfg["circled"], size, 700)
        p.write(cfg["circled"], 980 - w, 140, size, 700, turn=-2)
        p.ring(980 - w / 2, 126, w / 2 + 16, 31, color=p.mark, width=3.4, turns=1.2)
    p.start("desk")
    p.line(8, DESK, 992, DESK + 3, width=4, twice=True)
    p.line(10, DESK + 17, 990, DESK + 19)
    for x in (46, 948):
        p.line(x, DESK + 20, x - 4, 768, width=3.4)
        p.line(x + 20, DESK + 20, x + 16, 768, width=3.4)
    # To add your own drawing: write a function above, add it here, add [desk.its_name] to profile.toml
    for thing in (wall_paper, search_page, package, telephone, laptop, jar, folders, plant, under_the_desk):
        settings = cfg["desk"].get(thing.__name__, {})
        if settings.get("show", False):
            p.start(thing.__name__)
            thing(p, {"note": [], **settings})


# ── bookshelf ────────────────────────────────────────────────
def cup(p, x, base):
    p.curve([(x, base - 44), (x + 3, base - 3), (x + 34, base - 3), (x + 38, base - 44)], width=3)
    p.ring(x + 19, base - 44, 19, 5)
    p.line(x + 4, base - 26, x + 35, base - 27, color=p.mark, width=3)
    p.curve([(x + 13, base - 58), (x + 8, base - 68), (x + 15, base - 78), (x + 11, base - 88)], color=p.soft)
    p.curve([(x + 25, base - 58), (x + 20, base - 69), (x + 27, base - 80)], color=p.soft)


def cat(p, x, y):
    p.curve([(x + 22, y), (x + 12, y - 38), (x + 22, y - 78), (x + 34, y - 100)], width=3)
    p.curve([(x + 98, y), (x + 106, y - 36), (x + 96, y - 72), (x + 82, y - 100)], width=3)
    p.curve([(x + 34, y - 98), (x + 24, y - 118), (x + 26, y - 150), (x + 42, y - 138), (x + 74, y - 138),
             (x + 90, y - 151), (x + 93, y - 118), (x + 82, y - 98), (x + 58, y - 91), (x + 34, y - 98)], width=3)
    for eye in (44, 73):
        p.curve([(x + eye - 6, y - 119), (x + eye, y - 115), (x + eye + 6, y - 119)], width=3)
    p.line(x + 55, y - 109, x + 62, y - 109, width=3, color=p.mark)
    for side in (-1, 1):
        for k in (-4, 3):
            p.line(x + 58 + side * 20, y - 107, x + 58 + side * 48, y - 107 + k * 2, width=1.8, color=p.soft)
    p.curve([(x + 98, y - 4), (x + 134, y - 8), (x + 140, y + 24), (x + 128, y + 52), (x + 142, y + 66)], width=4)
    p.line(x + 44, y, x + 44, y - 22)
    p.line(x + 74, y, x + 74, y - 22)


def books(p, names, x, base, room):
    sizes = []
    for name in names:
        p.start("book" + name)
        sizes.append((60, 0) if name == "cup" else (p.r.randint(52, 64), p.r.randint(172, 226)))
    squeeze = min(1, room / max(sum(w for w, _ in sizes), 1))
    for i, (name, (w, h)) in enumerate(zip(names, sizes)):
        p.start("book" + name)
        w *= squeeze
        if name == "cup":
            cup(p, x + (w - 38) / 2, base)
        else:
            marked, title = name.startswith("*"), name.lstrip("*")
            size, bottom = min(30, w * .62), 34 if marked else 26
            h = min(max(h, p.width(title, size, 700) + bottom + 42), 230)
            size = p.fit(title, h - bottom - 38, size, 700)
            p.poly([(x, base), (x + p.j(2), base - h), (x + w, base - h + p.j(3)), (x + w, base)], width=2.8)
            if marked:
                p.hatch(x + 4, base - h + 5, w - 8, 24, 7, p.mark, 2.4)
                p.hatch(x + 4, base - 26, w - 8, 20, 7, p.mark, 2.4)
            elif i % 3 == 1:
                p.line(x + 3, base - h + 18, x + w - 3, base - h + 18, color=p.mark, width=6)
            elif i % 3 == 2:
                for up in (h - 16, h - 23, 16):
                    p.line(x + 3, base - up, x + w - 3, base - up - 1)
            p.write(title, x + w / 2 + size / 3, base - bottom, size, 700 if marked or i % 4 == 3 else 400, up=True)
        x += w + 1.5
    return x


def shelf(p, cfg):
    s, top, low = cfg["shelf"], 252, 520
    for base in (top, low):
        p.start(f"plank{base}")
        p.line(14, base + 2, 986, base, width=4, twice=True)
        p.line(14, base + 14, 986, base + 13)
    end = books(p, s["top"], 36, top, 740 if s.get("cat") else 915)
    if s.get("cat"):
        p.start("cat")
        cat(p, end + 20, top)
    lean = s.get("leaning_book", "")
    end = books(p, s["bottom"], 52, low, 800 if lean else 900)
    if lean:
        p.start("lean")
        p.poly([(end + 8, low - 6), (end + 44, low - 186), (end + 88, low - 176), (end + 54, low)], width=2.8)
        p.write(lean, end + 50, low - 40, p.fit(lean, 125, 30, 700), 700, turn=-78)


# ── chart ────────────────────────────────────────────────────
def chart(p, cfg, d):
    p.start("chart")
    base, peak = 300, max([n for _, n in d["months"]] + [1])
    p.write(cfg["chart"]["title"], 28, 44, p.fit(cfg["chart"]["title"], 640, 32, 700), 700)
    for i, (month, count) in enumerate(d["months"]):
        x, h, best = 34 + i * 54, max(170 * count / peak, 4), count == peak
        p.box(x, base - h, 38, h)
        if h > 14:
            p.hatch(x + 3, base - h + 4, 32, h - 7, 8 if best else 10, p.mark if best else p.soft, 2.6 if best else 1.8)
        p.write(str(count), x + 19, base - h - 11, 24, anchor="middle")
        p.write(datetime.strptime(month, "%Y-%m").strftime("%b"), x + 19, base + 32, 24, color=p.soft, anchor="middle")
    p.line(20, base + 2, 684, base, width=3.4, twice=True)
    p.write(str(d["repos"]), 744, 128, 88, 700, p.mark)
    p.write("public repos", 748, 166, 30)
    p.write(f"{d['contributions']:,} contributions", 748, 232, 30)
    p.write(f"in {d['years']} years", 748, 266, 30)


def main():
    cfg = tomllib.loads((ROOT / "profile.toml").read_text(encoding="utf-8"))
    if os.environ.get("GITHUB_TOKEN"):
        try:
            from github_stats import fetch
            SAVED.write_text(json.dumps(fetch(cfg["chart"]["github_user"])) + "\n")
        except Exception as problem:  # keep the last good numbers
            print(f"::warning::Could not refresh the GitHub numbers: {problem}")
    stats = json.loads(SAVED.read_text())
    (ROOT / "assets").mkdir(exist_ok=True)
    for mode, name in (("dark", "night"), ("light", "day")):
        for file, height, label, paint in (
            ("desk", 792, f"Sketch of {cfg['name']}'s desk. Each thing on it is a project.", lambda p: desk(p, cfg)),
            ("shelf", 560, "Sketch of two bookshelves. The books are tools.", lambda p: shelf(p, cfg)),
            ("stats", 350, f"{stats['repos']} public repos and {stats['contributions']} contributions", lambda p: chart(p, cfg, stats)),
        ):
            page = Page(1000, height, cfg["colors"][mode])
            paint(page)
            page.save(ROOT / "assets" / f"{file}-{name}.svg", label)
    print("Done. The pictures are in the assets folder.")


if __name__ == "__main__":
    main()
