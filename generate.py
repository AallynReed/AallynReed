import json
import math
import os
import random
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

LOGIN = "AallynReed"
OUT = Path(__file__).parent / "assets"
WIDTH = 212
SCALE = 4

NIGHT = "#14142b"
PANEL = "#1b1b36"
GRID = "#2e2e52"
INK = "#f6ead2"
MUTED = "#a9a6c8"
FIRE = "#f08030"
FIRE_LIGHT = "#ffc95c"

FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01110",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "111 010 010 010 010 010 111",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001",
    "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "010 110 010 010 010 010 111",
    "2": "01110 10001 00001 00110 01000 10000 11111",
    "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "01110 10000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00001 01110",
    "#": "01010 01010 11111 01010 11111 01010 01010",
    "+": "000 000 010 111 010 000 000",
    ",": "00 00 00 00 00 01 10",
    "-": "000 000 000 111 000 000 000",
    ".": "0 0 0 0 0 0 1",
    " ": "000 000 000 000 000 000 000",
}

FOX = """
.o.........o.........
.oo.......oo.........
.oko.....oko.........
.okoo...ooko.........
.ooooooooooo.........
ooooooooooooo.....oo.
ooookoooookoo....oooo
wooookoookooow..ooooo
wwwooooooooww...ooooo
.wwwwwkwwwww...ooooo.
..wwwwwwwww....ooooo.
....ooooo.....ooooo..
...ooowooo....ooooo..
..ooowwwooo..ooooo...
..oowwwwwoo.oooodd...
..oowwwwwooooooow....
..ooowwwoooooooww....
..ooowwwooodooww.....
..okkoookkodwww......
"""

FIRES = [
    """
.....y.....
....yy.....
....yoy....
..y.oooy...
..yooooy.y.
.yoorrooyy.
.yorrrrooy.
.yorrrrroy.
..yorrroy..
""",
    """
......y....
.....yy....
..y.yooy...
..yyoooy...
.y.ooooyy..
.yyorrooy..
.yorrrrooy.
.yorrrrroy.
..yorrroy..
""",
    """
....y......
....yy..y..
...yoy.yy..
...yooyoy..
.yyooooooy.
.yoorrrooy.
.yorrrrooy.
.yorrrrroy.
..yorrroy..
""",
]


class Canvas:
    def __init__(self, height):
        self.height = height
        self.layers = [("", {})]

    def layer(self, css=""):
        self.layers.append((css, {}))

    def px(self, x, y, color):
        if 0 <= x < WIDTH and 0 <= y < self.height:
            self.layers[-1][1][(x, y)] = color

    def rect(self, x, y, w, h, color):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.px(i, j, color)

    def sprite(self, x, y, art, colors):
        for j, row in enumerate(art.strip("\n").split("\n")):
            for i, char in enumerate(row):
                if char in colors:
                    self.px(x + i, y + j, colors[char])

    def text(self, x, y, value, color, size=1):
        for char in value.upper():
            rows = FONT[char].split()
            for j, row in enumerate(rows):
                for i, bit in enumerate(row):
                    if bit == "1":
                        self.rect(x + i * size, y + j * size, size, size, color)
            x += (len(rows[0]) + 1) * size

    def save(self, name, title):
        body = []
        for css, pixels in self.layers:
            rows = defaultdict(list)
            for (x, y), color in pixels.items():
                rows[(color, y)].append(x)
            paths = defaultdict(list)
            for (color, y), xs in sorted(rows.items()):
                xs.sort()
                start = xs[0]
                for x, following in zip(xs, xs[1:] + [WIDTH + 1]):
                    if following != x + 1:
                        n = x - start + 1
                        paths[color].append(f"M{start} {y}h{n}v1h-{n}z")
                        start = following
            attr = f' class="{css}"' if css else ""
            shapes = "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in paths.items())
            body.append(f"<g{attr}>{shapes}</g>")
        style = (
            "<style>"
            ".f0,.f1,.f2{animation:f .6s steps(1) infinite;opacity:0}"
            ".f1{animation-delay:-.4s}.f2{animation-delay:-.2s}"
            "@keyframes f{0%{opacity:1}33.4%,100%{opacity:0}}"
            ".t0{animation:t 4s steps(1) infinite}.t1{animation:t 5s steps(1) -2s infinite}"
            "@keyframes t{0%,100%{opacity:1}70%{opacity:.25}85%{opacity:1}}"
            ".s0{animation:s 4s steps(8) infinite}.s1{animation:s 4s steps(8) -2s infinite}"
            "@keyframes s{0%{transform:translate(0,0);opacity:.8}100%{transform:translate(5px,-10px);opacity:0}}"
            "@media(prefers-reduced-motion:reduce){*{animation:none!important}.f0{opacity:1}}"
            "</style>"
        )
        OUT.mkdir(exist_ok=True)
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {self.height}" '
            f'width="{WIDTH * SCALE}" height="{self.height * SCALE}" shape-rendering="crispEdges" role="img">'
            f"<title>{title}</title>{style}{''.join(body)}</svg>\n"
        )
        (OUT / name).write_bytes(svg.encode())


def text_width(value, size=1):
    return sum(len(FONT[c].split()[0]) + 1 for c in value.upper()) * size - size


def fetch():
    query = """query($login:String!){user(login:$login){
      contributionsCollection{contributionCalendar{totalContributions
        weeks{contributionDays{date contributionCount}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){
        nodes{name isArchived primaryLanguage{name}}}}}"""
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"login": LOGIN}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-graphs"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        raise SystemExit(result["errors"])
    return result["data"]["user"]


def banner():
    c = Canvas(64)
    rng = random.Random(7)
    for y, color in [(0, "#14142b"), (16, "#1b1b3a"), (28, "#26234a"), (38, "#372c5a"), (45, "#4e3565")]:
        c.rect(0, y, WIDTH, 64 - y, color)
    for x in range(WIDTH):
        far = 43 + round(4 * math.sin(x / 17) + 2 * math.sin(x / 7))
        c.rect(x, far, 1, 64 - far, "#221f42")
        near = 51 + round(2 * math.sin(x / 23 + 2))
        c.rect(x, near, 1, 64 - near, "#16301f" if near % 2 else "#183522")
    c.rect(0, 56, WIDTH, 8, "#1d4028")
    for _ in range(90):
        c.px(rng.randrange(WIDTH), rng.randrange(57, 64), "#2c5a38")
    for y in range(-6, 7):
        for x in range(-6, 7):
            if x * x + y * y <= 38 and (x - 3) ** 2 + (y + 2) ** 2 > 30:
                c.px(196 + x, 11 + y, "#f6ead2")

    for x, base, size in [(4, 57, 15), (15, 58, 11), (88, 56, 9), (99, 57, 13), (203, 58, 15)]:
        c.rect(x - 1, base - 2, 2, 3, "#4a2f27")
        for j in range(size):
            half = 1 + (j % 5) + j // 4
            c.rect(x - half, base - 2 - size + j, half * 2, 1, "#1f4a35" if j % 5 < 3 else "#173a2a")

    c.rect(164, 42, 28, 16, "#6b4030")
    for y in range(44, 58, 3):
        c.rect(164, y, 28, 1, "#533024")
    c.rect(183, 29, 4, 9, "#7a7590")
    for j in range(10):
        c.rect(168 - j, 33 + j, 20 + j * 2, 1, "#a3423c" if j % 3 else "#85332f")
    c.rect(168, 48, 6, 10, "#3a211b")
    c.px(172, 53, FIRE_LIGHT)
    c.rect(180, 46, 8, 7, "#3a211b")
    c.rect(181, 47, 6, 5, FIRE_LIGHT)
    c.rect(184, 47, 1, 5, "#3a211b")

    c.text(12, 13, LOGIN[:6], "#7c3126", 3)
    c.text(12, 12, LOGIN[:6], FIRE_LIGHT, 3)
    c.sprite(136, 41, FOX, {"o": FIRE, "d": "#b85420", "w": INK, "k": "#1a1423"})
    c.rect(117, 58, 13, 2, "#6b4030")
    c.rect(119, 60, 9, 1, "#3a211b")

    for name in ("t0", "t1"):
        c.layer(name)
        for _ in range(22):
            x, y = rng.randrange(WIDTH), rng.randrange(2, 34)
            clear = x > 186 or (8 < x < 118 and 8 < y < 36) or (155 < x and y > 26)
            if not clear:
                c.px(x, y, rng.choice([INK, MUTED]))
    for index, art in enumerate(FIRES):
        c.layer(f"f{index}")
        c.sprite(118, 49, art, {"y": FIRE_LIGHT, "o": FIRE, "r": "#d8452e"})
    for name, x in (("s0", 184), ("s1", 185)):
        c.layer(name)
        c.rect(x, 26, 2, 2, MUTED)
    c.save("banner.svg", "Pixel art fox by a campfire next to a cabin at night")


def panel(height, title, note):
    c = Canvas(height)
    c.rect(0, 0, WIDTH, height, GRID)
    c.rect(1, 1, WIDTH - 2, height - 2, PANEL)
    c.text(7, 6, title, INK)
    c.text(WIDTH - 7 - text_width(note), 6, note, MUTED)
    return c


def bar_color(row, column):
    return FIRE_LIGHT if row == 0 or column == 0 else FIRE


def activity(calendar):
    months = defaultdict(int)
    for week in calendar["weeks"]:
        for day in week["contributionDays"]:
            months[day["date"][:7]] += day["contributionCount"]
    recent = sorted(months.items())[-12:]
    names = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
    current = names[int(recent[-1][0][5:]) - 1]
    c = panel(76, "Contributions", f"By month, {current} so far")
    top = max(max(n for _, n in recent), 1)
    base, tall = 62, 34
    labelled = set()
    for i in sorted(range(len(recent)), key=lambda i: -recent[i][1]):
        if len(labelled) < 4 and recent[i][1] and not labelled & {i - 1, i + 1}:
            labelled.add(i)
    c.rect(6, base, 200, 1, MUTED)
    for i, (month, count) in enumerate(recent):
        left = 6 + round(i * 200 / 12)
        height = max(1, round(count / top * tall)) if count else 0
        for row in range(height):
            for column in range(10):
                c.px(left + 3 + column, base - height + row, bar_color(row, column))
        if i in labelled:
            label = str(count)
            c.text(left + 8 - text_width(label) // 2, base - height - 9, label, INK)
        name = names[int(month[5:]) - 1]
        c.text(left + 8 - text_width(name[0]) // 2, base + 4, name[0], MUTED)
    c.save("activity.svg", "Contributions per month: " + ", ".join(f"{m} {n}" for m, n in recent))


def languages(repositories):
    count = Counter(
        r["primaryLanguage"]["name"]
        for r in repositories
        if r["primaryLanguage"] and not r["isArchived"] and r["name"] != LOGIN
    )
    ranked = sorted(count.items(), key=lambda item: (-item[1], item[0]))
    rows = [item for item in ranked if item[1] > 1][:6]
    other = sum(count.values()) - sum(n for _, n in rows)
    if other:
        rows.append(("Other", other))
    c = panel(20 + 12 * len(rows), "Languages", "By project")
    left = 10 + max(text_width(name) for name, _ in rows)
    unit = min(11, (WIDTH - left - 24) // max(n for _, n in rows))
    for i, (name, n) in enumerate(rows):
        y = 19 + i * 12
        c.text(7, y, name, INK)
        for block in range(n):
            for row in range(7):
                for column in range(unit - 1):
                    c.px(left + 2 + block * unit + column, y + row, bar_color(row, column))
        c.text(left + 5 + n * unit, y, str(n), INK)
    c.save("languages.svg", "Projects by main language: " + ", ".join(f"{a} {n}" for a, n in rows))


if __name__ == "__main__":
    user = fetch()
    banner()
    activity(user["contributionsCollection"]["contributionCalendar"])
    languages(user["repositories"]["nodes"])
