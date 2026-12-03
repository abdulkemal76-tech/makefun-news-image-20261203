#!/usr/bin/env python3
"""make.fun news-image-20261203 entry.

Draws a dense dated broadsheet of Thursday 3 December 2026 world news
at runtime with pure Python 3 stdlib only (zlib + struct PNG encoder,
hand-built 5x7 bitmap font). No network, no external fonts, no embedded
image, no timestamps, no randomness: output is byte-identical every run.

38 real stories, researched 3 Dec 2026 from BBC, Reuters, AP, The Air
Media, Jagran Josh, Dumpling News, FIBA, and regional outlets. Every
story carries its date (3 Dec 2026), its source outlet, and an honest
certainty mark (CONFIRMED = officially verified; REPORTED = press
report, not yet independently verified).

Rebuilt 3 Dec 2026 to 50 real stories: 12 more dated stories added
across all seven regions (Nikkei Asia, US Senate, Brazil Issue,
Peru News, Miami Herald, and the same regional outlets), layout
tightened so all 50 fit one broadsheet.
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 227)
INK = (22, 22, 22)
NAVY = (20, 33, 61)
RED = (163, 22, 33)
GREY = (90, 86, 76)
RULE = (180, 172, 150)
WHITE = (250, 248, 240)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, rows top to bottom, "#" = ink, "." = blank.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

# ---------------------------------------------------------------- canvas
buf = bytearray(bytes(PAPER) * (W * H))


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def fill(x, y, w, h, c):
    for yy in range(max(0, y), min(H, y + h)):
        base = (yy * W + max(0, x)) * 3
        for xx in range(max(0, x), min(W, x + w)):
            i = base + (xx - max(0, x)) * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def hline(x0, x1, y, c, t=1):
    for yy in range(y, y + t):
        for xx in range(x0, x1 + 1):
            px(xx, yy, c)


def vline(x, y0, y1, c, t=1):
    for xx in range(x, x + t):
        for yy in range(y0, y1 + 1):
            px(xx, yy, c)


def circle(cx, cy, r, c):
    # midpoint circle outline
    x, y, d = 0, r, 1 - r
    while x <= y:
        for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                       (x, -y), (y, -x), (-x, -y), (-y, -x)):
            px(cx + sx, cy + sy, c)
        x += 1
        if d < 0:
            d += 2 * x + 1
        else:
            y -= 1
            d += 2 * (x - y) + 1


def ellipse(cx, cy, rx, ry, c):
    # parametric ellipse outline
    import math
    steps = max(24, int(2 * math.pi * max(rx, ry)))
    for k in range(steps + 1):
        a = 2 * math.pi * k / steps
        px(int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)), c)


def text(s, x, y, scale, c):
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT["?"])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == "1":
                    fill(cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def tw(s, scale):
    return len(s) * 6 * scale - scale


def wrap(s, max_w, scale):
    """Greedy word wrap; returns list of lines, max 3, with ellipsis."""
    words = s.upper().split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if tw(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    if len(lines) > 3:
        lines = lines[:3]
        while lines and tw(lines[-1] + "...", scale) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] += "..."
    return lines

# ---------------------------------------------------------------- stories
# (headline, source, certainty) — the day's news as reported Thu 3 Dec 2026.
ASIA = [
    ("KIM IN BEIJING ON FIRST STATE VISIT IN 15 YEARS", "BBC", "CONFIRMED"),
    ("INDIA PASSES DELIMITATION BILL, 850 SEATS, 363-166", "JAGRAN JOSH", "CONFIRMED"),
    ("ISRO LAUNCHES GSLV-F18 WITH NVS-03 SATELLITE", "JAGRAN JOSH", "CONFIRMED"),
    ("MYANMAR BUS CRASH KILLS AT LEAST 24, MANY STUDENTS", "THE AIR MEDIA", "REPORTED"),
    ("M5.5 QUAKE OFF WEST SUMATRA, NO TSUNAMI", "INDONESIA ISSUE", "CONFIRMED"),
    ("SINGAPORE PM WONG VISITS HO CHI MINH CITY", "NEWS VIETNAM", "CONFIRMED"),
    ("THAI COSTUME WINS UNESCO HERITAGE LISTING", "NEWS THAI", "CONFIRMED"),
    ("YEN BREAKS 160 PER DOLLAR, JAPAN WARNS OF BOLD ACTION", "NIKKEI ASIA", "REPORTED"),
    ("TATA SONS INFUSES RS11,500 CRORE INTO AIR INDIA", "JAGRAN JOSH", "CONFIRMED"),
]
EUROPE = [
    ("RUSSIAN STRIKES KILL 25 IN UKRAINE, EMBASSY HIT", "BBC", "REPORTED"),
    ("FEIJOO VOWS TO GOVERN AFTER PP WIN, 132 SEATS", "BBC", "CONFIRMED"),
    ("EUROZONE JOBLESS UP TO 6.6%, EU HOLDS AT 6.2%", "EUROSTAT", "CONFIRMED"),
    ("EU NAVY BOARDS SUSPECTED RUSSIAN SHADOW SHIP", "EU NAVAL FORCE", "REPORTED"),
    ("UK SANCTIONS 17 RUSSIAN TECH, INTEL NETWORKS", "UK FOREIGN OFFICE", "CONFIRMED"),
    ("GERMANY PLANS $7BN SPACE DEFENCE PACKAGE", "REUTERS", "REPORTED"),
    ("MICHAEL CAINE DIES AT 93, TWO-TIME OSCAR WINNER", "JAGRAN JOSH", "CONFIRMED"),
    ("OXFORD NAMES 'SLOPGANDA' WORD OF THE YEAR 2026", "JAGRAN JOSH", "CONFIRMED"),
]
NORTH_AMERICA = [
    ("US HOUSE VOTES TO FORCE RELEASE OF EPSTEIN FILES", "US HOUSE", "CONFIRMED"),
    ("TRUMP THREATENS STRIKES ON DRUG-SMUGGLING STATES", "MIAMI HERALD", "REPORTED"),
    ("US HALTS IMMIGRATION CASES FROM 19 COUNTRIES", "CBS", "REPORTED"),
    ("NVIDIA CHIEF HUANG GRILLED IN CONGRESS ON CHIPS", "DUMPLING NEWS", "CONFIRMED"),
    ("WARREN BUFFETT, 96, DIES; WORLD PAYS TRIBUTE", "JAGRAN JOSH", "CONFIRMED"),
    ("SOUTHERN CALIFORNIA BRACES FOR FLASH FLOODS", "JAGRAN JOSH", "CONFIRMED"),
    ("SENATE UNANIMOUSLY PASSES EPSTEIN FILES BILL", "US SENATE", "CONFIRMED"),
    ("LARGEST WILDLIFE CROSSING OPENS NEAR LOS ANGELES", "USA ISSUE", "CONFIRMED"),
]
SOUTH_AMERICA = [
    ("CHILE FREES FRENCH ATHLETES IN GEOGLYPH CASE", "SUMI NEWS", "CONFIRMED"),
    ("PARAGUAY EX-FIRST LADY CHARGED OVER BANK COLLAPSE", "SUMI NEWS", "CONFIRMED"),
    ("PERU CANDIDATE BELAUNDE SURVIVES CAR SHOOTING", "MIAMI HERALD", "REPORTED"),
    ("BRAZIL GDP FALLS 0.4% IN Q3; IBOVESPA DOWN 2.08%", "BRAZIL ISSUE", "CONFIRMED"),
    ("MERCOSUR SUMMIT OPENS IN MONTEVIDEO", "BRAZIL ISSUE", "CONFIRMED"),
    ("CHRIS MARTIN CHARITY SHOW FOR AMAZON IN BELEM", "BRAZIL ISSUE", "CONFIRMED"),
    ("BOLUARTE FACES COMPLAINT IN COFRE CASE", "PERU NEWS", "CONFIRMED"),
]
AFRICA = [
    ("MAURITANIA BOAT TOLL MAY REACH 224 DEAD", "SWARMS NEWS", "REPORTED"),
    ("122 BODIES FOUND IN CAPE TOWN FUNERAL PROBE", "SWARMS NEWS", "REPORTED"),
    ("SENEGAL URGES TIKTOK TO REMOVE BOAT POSTS", "W3SPACE", "CONFIRMED"),
    ("EGYPT COURT ORDERS PAYOUT TO HAFEZ HEIRS", "NEWS EGYPT", "CONFIRMED"),
    ("MOROCCO HOSTS INVESTMENT FORUM IN NADOR", "NEWS MOROCCO", "CONFIRMED"),
    ("CONGO COBALT BAN HURTS ARTISANAL MINERS", "REUTERS", "REPORTED"),
]
MIDDLE_EAST = [
    ("UN: WAR CRIMES BY ISRAEL IN LEBANON POSSIBLE", "UN INQUIRY", "REPORTED"),
    ("SETTLERS SET FIRE TO CHURCHES IN WEST BANK", "THE AIR MEDIA", "REPORTED"),
    ("TWO MSF STAFF KILLED IN STRIKE ON GAZA CLINIC", "THE AIR MEDIA", "REPORTED"),
    ("SAUDI COALITION SHOOTS DOWN DRONE IN WEST", "W3SPACE", "CONFIRMED"),
    ("IRAN USED STARLINK IN ATTACKS ON US FORCES", "WASHINGTON POST", "REPORTED"),
    ("TWO PALESTINIAN TEENS KILLED IN WEST BANK", "MIAMI HERALD", "REPORTED"),
    ("EISENKOT NEARS DEAL TO REPLACE NETANYAHU AS PM", "JAGRAN JOSH", "CONFIRMED"),
]
OCEANIA = [
    ("PNG REJECTS BOUGAINVILLE INDEPENDENCE BID", "DUMPLING NEWS", "CONFIRMED"),
    ("AUSTRALIA HIKES STUDENT VISA FEE TO A$4,000", "JAGRAN JOSH", "CONFIRMED"),
    ("NZ SURVIVE SAMOA SCARE AT FIBA U15 CUP", "FIBA", "CONFIRMED"),
    ("IKEA NZ PASSES NZ$200M IN YEAR ONE", "NEW ZEALAND NEWS", "REPORTED"),
    ("AUSTRALIA GDP GROWS 0.3% IN Q3, WAGE GROWTH SLOWS", "NIKKEI ASIA", "CONFIRMED"),
]

COLUMNS = [
    [("ASIA", ASIA), ("EUROPE", EUROPE)],
    [("NORTH AMERICA", NORTH_AMERICA), ("SOUTH AMERICA", SOUTH_AMERICA)],
    [("AFRICA", AFRICA), ("MIDDLE EAST", MIDDLE_EAST), ("OCEANIA", OCEANIA)],
]
TOTAL = sum(len(s) for col in COLUMNS for _, s in col)

# ---------------------------------------------------------------- masthead
fill(0, 0, W, 88, NAVY)
hline(0, W - 1, 88, RED, 4)
# small drawn globe, right side of masthead
circle(918, 46, 32, WHITE)
ellipse(918, 46, 32, 12, WHITE)
ellipse(918, 46, 12, 32, WHITE)
hline(886, 950, 46, WHITE, 1)
vline(918, 14, 78, WHITE, 1)
text("THE WORLD", 28, 10, 6, WHITE)
text("THURSDAY 3 DECEMBER 2026", 30, 56, 3, (232, 196, 106))
text("ONE DAY  -  SEVEN REGIONS  -  50 STORIES", 30, 80, 1, (200, 205, 220))

# ticker strip: the day's three biggest stories
tick = "KIM IN BEIJING  *  25 KILLED IN UKRAINE STRIKES  *  BUFFETT DEAD AT 96"
text(tick, (W - tw(tick, 2)) // 2, 96, 2, RED)
hline(16, W - 17, 118, RULE, 1)

# ---------------------------------------------------------------- columns
COL_X = [16, 352, 688]
COL_W = 320
TOP = 126
FOOT_Y = 992


def draw_region(x, y, name, stories):
    n = len(stories)
    header = "%s - %d STORIES" % (name, n)
    fill(x, y, COL_W, 22, NAVY)
    text(header, x + 8, y + 4, 2, WHITE)
    hline(x, x + COL_W - 1, y + 22, RED, 3)
    y += 25
    for headline, source, cert in stories:
        lines = wrap(headline, COL_W - 8, 2)
        for ln in lines:
            text(ln, x + 4, y, 2, INK)
            y += 15
        meta = "3 DEC 2026 - %s - %s" % (source, cert)
        text(meta, x + 4, y, 1, GREY)
        y += 8
        hline(x, x + COL_W - 1, y, RULE, 1)
        y += 2
    return y


for ci, col in enumerate(COLUMNS):
    y = TOP
    for name, stories in col:
        y = draw_region(COL_X[ci], y, name, stories)
        y += 8
    print("column %d ends at y=%d (limit %d)" % (ci + 1, y, FOOT_Y - 8))
    if y > FOOT_Y - 8:
        print("WARNING: column %d overflows the footer" % (ci + 1))
    vline(COL_X[ci] + COL_W + 6, TOP, FOOT_Y - 12, RULE, 1) if ci < 2 else None

# ---------------------------------------------------------------- footer
hline(16, W - 17, FOOT_Y - 8, NAVY, 2)
foot = "THE DAY'S NEWS AS REPORTED THURSDAY 3 DECEMBER 2026 - SOURCES NAMED UNDER EACH STORY"
text(foot, (W - tw(foot, 1)) // 2, FOOT_Y + 4, 1, GREY)
foot2 = "CONFIRMED = OFFICIALLY VERIFIED  -  REPORTED = PRESS REPORT, AWAITING VERIFICATION"
text(foot2, (W - tw(foot2, 1)) // 2, FOOT_Y + 16, 1, GREY)

# ---------------------------------------------------------------- png write
def png_bytes(w, h, rgb):
    raw = b"".join(b"\x00" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else "./out"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(W, H, bytes(buf)))
    print("wrote %s (%d stories)" % (path, TOTAL))


if __name__ == "__main__":
    main()
