"""Draw "The World in One Day -- Friday 27 November 2026".

Pure standard library: a small bitmap font, a hand-rolled PNG encoder
(zlib + struct), and a simple canvas. No network, no files read, no
timestamps anywhere, so two runs produce byte-identical output.
"""

import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
BG = (13, 27, 46)
HEADER_BG = (10, 20, 32)
TILE_BG = (21, 42, 68)
TILE_LINE = (38, 66, 96)
HERO_BG = (24, 48, 76)
GOLD = (245, 179, 1)
INK = (242, 245, 249)
MUTED = (159, 176, 195)
WHITE = (255, 255, 255)

CAT_COLORS = {
    "EUROPE": (91, 141, 239),
    "MIDDLE EAST": (230, 126, 34),
    "UNITED STATES": (231, 76, 60),
    "OCEANIA": (26, 188, 156),
    "AFRICA": (241, 196, 15),
    "MARKETS": (155, 89, 182),
    "ASIA": (46, 204, 113),
    "SPORT": (253, 121, 168),
    "SPACE": (162, 155, 254),
    "ECONOMY": (0, 206, 201),
    "HUMANITARIAN": (255, 118, 117),
    "LATIN AMERICA": (85, 239, 196),
}

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 bits, written as strings of 0/1.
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
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}

CHAR_W, CHAR_H = 5, 7


def text_width(text, scale):
    """Pixel width of text at the given integer scale."""
    return len(text) * (CHAR_W * scale + scale) - scale


def wrap_text(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(text, max_chars, max_lines):
    """Wrap text and clip to max_lines, adding ... when clipped."""
    lines = wrap_text(text, max_chars)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while len(last) > max_chars - 3:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = last + "..."
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set_px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def rect_outline(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.fill_rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=False):
        x, y, d = 0, r, 3 - 2 * r
        while y >= x:
            for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                           (cx + x, cy - y), (cx - x, cy - y),
                           (cx + y, cy + x), (cx - y, cy + x),
                           (cx + y, cy - x), (cx - y, cy - x)):
                self.set_px(px, py, color)
            if fill:
                for xx in range(cx - x, cx + x + 1):
                    self.set_px(xx, cy + y, color)
                    self.set_px(xx, cy - y, color)
                for xx in range(cx - y, cx + y + 1):
                    self.set_px(xx, cy + x, color)
                    self.set_px(xx, cy - x, color)
            if d < 0:
                d += 4 * x + 6
            else:
                d += 4 * (x - y) + 10
                y -= 1
            x += 1

    def draw_text(self, x, y, text, scale, color):
        text = text.upper()  # the bitmap font only carries capitals
        cx = x
        for ch in text:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += (CHAR_W + 1) * scale
                continue
            for row in range(CHAR_H):
                bits = glyph[row]
                for col in range(CHAR_W):
                    if bits[col] == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += (CHAR_W + 1) * scale
        return cx

    def draw_text_centered(self, cx, y, text, scale, color):
        x = cx - text_width(text, scale) // 2
        self.draw_text(x, y, text, scale, color)


# ------------------------------------------------------------- PNG encoder
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, canvas):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.buf[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n"
           + _chunk(b"IHDR", ihdr)
           + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ----------------------------------------------------------------- stories
# 30 stories, each verified from news reported on Friday 27 November 2026.
# (headline, category, fact line)
STORIES = [
    # --- hero: the three biggest stories of the day ---
    ("EUROPE", "EU SUMMIT FAILS ON UKRAINE CASH",
     "Leaders end 12 hours of talks with no deal on the 2028-34 budget "
     "or a 45bn-euro loan for Kyiv."),
    ("MIDDLE EAST", "GULF TENSIONS FLARE",
     "Houthi missiles hit a Saudi refinery, killing one; Iran says two "
     "tankers were mined."),
    ("UNITED STATES", "US AIR FORCE CLOUD HACKED",
     "Hackers breached the Cloud One service used by the US Air Force, "
     "sources tell Reuters."),
    # --- the rest of the day ---
    ("EUROPE", "RUSSIA FIRES 155 DRONES AT UKRAINE",
     "Air defences down 110; strikes hit 27 sites and one man is killed "
     "in Zaporizhzhia."),
    ("MIDDLE EAST", "GAZA STRIKES KILL 10 PALESTINIANS",
     "Hospital officials say Hamas figure Khaled Abu Nada is among the "
     "dead in Deir al-Balah."),
    ("OCEANIA", "NEW ZEALAND PARLIAMENT DEADLOCKED",
     "The coalition holds 65 of 130 seats, one short; the Opportunity "
     "Party holds the balance."),
    ("AFRICA", "EBOLA CASES PASS 12,000 IN CONGO",
     "Cases reach 12,021 and deaths 5,904 as fighting in Ituri forces "
     "responders out."),
    ("MARKETS", "BRENT OIL NEARS 98 DOLLARS A BARREL",
     "Crude climbs after tanker attacks in the Gulf; gold steadies near "
     "3,565 dollars an ounce."),
    ("EUROPE", "UK MIGRATION FALLS TO 30-YEAR LOW",
     "Net migration drops to 77,000, the lowest figure in three decades."),
    ("ASIA", "KARACHI BUILDING COLLAPSE KILLS 7",
     "Rescuers pull more bodies from the rubble; 14 people are still "
     "missing."),
    ("ASIA", "INDONESIA MINE FLOOD KILLS 13",
     "Thirteen more are missing after flooding at an unlicensed gold "
     "mine; the search goes on."),
    ("AFRICA", "CAIRO TANKER FIRE KILLS 31",
     "Police arrest the driver blamed for a fuel tanker crash and blaze "
     "in the capital."),
    ("EUROPE", "TRUMP SOFTENS NATO STATEMENT",
     "Trump is reported to have softened the wording of a joint NATO "
     "statement shared with Rutte."),
    ("MIDDLE EAST", "TURKEY RATIFIES MECCA DEFENCE PACT",
     "Erdogan approves the joint defence deal with Pakistan and Saudi "
     "Arabia."),
    ("ASIA", "KIM JONG UN VOWS MORE NUCLEAR ARMS",
     "North Korea's leader says he will build more nuclear weapons and "
     "rejects Trump's offer."),
    ("EUROPE", "SPAIN WRAPS UP ELECTION CAMPAIGN",
     "Parties close their campaigns as voters prepare to choose the next "
     "government."),
    ("EUROPE", "LONDON HIT BY 24-HOUR TUBE STRIKE",
     "A day-long Underground strike disrupts travel across the capital."),
    ("EUROPE", "UK PUTS 100,000 RESERVISTS ON ALERT",
     "Reservists are told to prepare for combat amid Russian threats, a "
     "first since the Cold War."),
    ("UNITED STATES", "THANKSGIVING STORMS CUT US POWER",
     "Storms disrupt electricity supplies across the United States over "
     "the holiday."),
    ("SPORT", "EAGLES STUN COWBOYS IN NFL THRILLER",
     "Eagles rally past Dallas 39-38; the Bears edge the Lions 39-35; "
     "the Bills beat the Chiefs."),
    ("SPORT", "FOREST BEAT CHELSEA 3-2",
     "Forest edge Chelsea in the Premier League; Arsenal face Manchester "
     "City on Sunday."),
    ("SPACE", "FCC CLEARS 1 MILLION SPACEX SATELLITES",
     "SpaceX wins approval for its Starmind constellation to power AI "
     "data centres in orbit."),
    ("SPACE", "NASA TO FLY FIRST SPACE CROP SYSTEM",
     "A prototype crop chamber heads to the station on the NG-25 cargo "
     "flight, launching 29 November."),
    ("ASIA", "MYANMAR DEFIES UN GENOCIDE ORDER",
     "The government says it will not comply with the UN court's order."),
    ("EUROPE", "RUSSIAN SABOTAGE IN EUROPE UP 16%",
     "Sabotage linked to Moscow rose 16 percent in a year; Germany and "
     "Poland are the main targets."),
    ("LATIN AMERICA", "VENEZUELA MAY EASE OPPOSITION CURBS",
     "Caracas considers removing restrictions on opposition politicians."),
    ("EUROPE", "SERBIA SETS PRESIDENTIAL VOTE DATE",
     "The presidential election is set for 27 December after students "
     "won the parliamentary vote."),
    ("ASIA", "SEOUL SENDS SIX NORTH KOREANS HOME",
     "South Korea repatriates six people found in a drifting fishing "
     "boat."),
    ("ECONOMY", "US GROWTH REVISED UP TO 4.3 PERCENT",
     "Trump questions the figures and calls for a probe after the "
     "estimate is raised."),
    ("HUMANITARIAN", "UN NAMES 16 HUNGER HOTSPOTS",
     "The United Nations flags 16 places where hunger is set to worsen."),
]

HERO = STORIES[:3]
GRID = STORIES[3:]
assert len(STORIES) == 30 and len(GRID) == 27


# ------------------------------------------------------------------ render
def draw_globe(c, cx, cy, r, color):
    c.circle(cx, cy, r, color)
    c.circle(cx, cy, r - 6, color)
    c.line(cx - r, cy, cx + r, cy, color)
    c.line(cx, cy - r, cx, cy + r, color)
    c.line(cx - r + 6, cy - r + 6, cx + r - 6, cy + r - 6, color)
    c.line(cx + r - 6, cy - r + 6, cx - r + 6, cy + r - 6, color)


def draw_hero_tile(c, x, y, w, h, story):
    cat, head, fact = story
    accent = CAT_COLORS[cat]
    c.fill_rect(x, y, w, h, HERO_BG)
    c.fill_rect(x, y, w, 4, accent)
    c.rect_outline(x, y, w, h, TILE_LINE)
    pad = 12
    tx = x + pad
    tw = w - 2 * pad
    c.draw_text(tx, y + 14, cat, 1, accent)
    max_chars = tw // (CHAR_W * 3 + 3)
    lines = fit_lines(head, max_chars, 2)
    yy = y + 30
    for ln in lines:
        c.draw_text(tx, yy, ln, 3, INK)
        yy += 3 * CHAR_H + 4
    max_chars = tw // (CHAR_W * 2 + 2)
    lines = fit_lines(fact, max_chars, 4)
    yy += 4
    for ln in lines:
        c.draw_text(tx, yy, ln, 2, MUTED)
        yy += 2 * CHAR_H + 3


def draw_grid_tile(c, x, y, w, h, story):
    cat, head, fact = story
    accent = CAT_COLORS[cat]
    c.fill_rect(x, y, w, h, TILE_BG)
    c.fill_rect(x, y, 4, h, accent)
    pad = 10
    tx = x + pad + 4
    tw = w - 2 * pad - 4
    c.draw_text(tx, y + 7, cat, 1, accent)
    max_chars = tw // (CHAR_W * 2 + 2)
    lines = fit_lines(head, max_chars, 2)
    yy = y + 19
    for ln in lines:
        c.draw_text(tx, yy, ln, 2, INK)
        yy += 2 * CHAR_H + 2
    max_chars = tw // (CHAR_W * 1 + 1)
    lines = fit_lines(fact, max_chars, 2)
    yy += 1
    for ln in lines:
        c.draw_text(tx, yy, ln, 1, MUTED)
        yy += CHAR_H + 1


def render(path):
    c = Canvas(W, H, BG)

    # --- header ------------------------------------------------------
    c.fill_rect(0, 0, W, 104, HEADER_BG)
    draw_globe(c, 64, 52, 30, GOLD)
    c.draw_text_centered(W // 2 + 20, 18, "THE WORLD IN ONE DAY", 4, INK)
    c.draw_text_centered(W // 2 + 20, 58, "FRIDAY 27 NOVEMBER 2026", 3, GOLD)
    c.fill_rect(0, 104, W, 3, GOLD)

    # --- hero: the three biggest stories ----------------------------
    hero_y, hero_h = 118, 158
    margin, gutter = 24, 12
    col_w = (W - 2 * margin - 2 * gutter) // 3
    for i, story in enumerate(HERO):
        draw_hero_tile(c, margin + i * (col_w + gutter), hero_y,
                       col_w, hero_h, story)

    # --- divider ------------------------------------------------------
    div_y = hero_y + hero_h + 14
    c.draw_text(margin, div_y, "THE REST OF THE DAY", 2, GOLD)
    c.hline(margin + text_width("THE REST OF THE DAY", 2) + 12, div_y + 9,
            W - margin - (margin + text_width("THE REST OF THE DAY", 2) + 12),
            TILE_LINE)

    # --- grid: 27 stories, 3 columns x 9 rows -----------------------
    grid_top = div_y + 28
    grid_bottom = H - 30
    row_h = (grid_bottom - grid_top - 8 * 8) // 9
    for r in range(9):
        for col in range(3):
            story = GRID[r * 3 + col]
            draw_grid_tile(c, margin + col * (col_w + gutter),
                           grid_top + r * (row_h + 8), col_w, row_h, story)

    # --- footer -------------------------------------------------------
    foot = "ALL EVENTS HAPPENED OR WERE FIRST REPORTED ON 27 NOVEMBER 2026"
    c.draw_text_centered(W // 2, H - 24, foot, 1, MUTED)
    src = "SOURCES: AP - REUTERS - AFP - BBC - KYIV POST - NASA - 30 STORIES"
    c.draw_text_centered(W // 2, H - 13, src, 1, MUTED)

    return write_png(path, c)


if __name__ == "__main__":
    import sys
    render(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
