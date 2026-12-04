#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news front page (1024x1024 PNG).

Build-time generator only: it runs here, with Pillow, to render entry.png.
The submitted entry program (main.py, stdlib only) just copies entry.png
to /output/entry.png, so the sandboxed run is deterministic and offline.
All 32 stories were researched from Reuters, AP, Yonhap, BBC, CNBC and
other outlets for Thursday 3 December 2026; see investigation.md.
"""

import os
import random

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (22, 22, 22)
NAVY = (22, 50, 79)
RED = (176, 42, 48)
GOLD = (184, 134, 11)
MUTED = (90, 86, 76)
RULE = (180, 172, 152)
BLUE = (38, 84, 124)
TEAL = (32, 110, 110)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF_R = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill=INK, leading=None, align="left",
               width=None):
    if leading is None:
        leading = fnt.size + 3
    for line in lines:
        if align == "center" and width is not None:
            lx = x + (width - draw.textlength(line, font=fnt)) / 2
        else:
            lx = x
        draw.text((lx, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- stories
# Six drawn scenes: (region, headline, detail, scene key)
SCENES = [
    ("UKRAINE",
     "KYIV HIT AGAIN: 6 KILLED AS MALL IS STRUCK",
     "Russian drones and missiles hit a shopping mall in Obolon on a third "
     "straight day of attacks on the capital; 53 injured.",
     "kyiv"),
    ("CHINA",
     "KIM WRAPS UP BEIJING VISIT",
     "Kim Jong Un ends his first state visit to China - the first by a "
     "North Korean leader in 44 years - after talks with Xi Jinping.",
     "beijing"),
    ("AFRICA",
     "224 DEAD AS MIGRANT BOAT CAPSIZES",
     "A boat from Senegal overturns off Mauritania near Nouadhibou; "
     "of 395 aboard, only 171 survived.",
     "mauritania"),
    ("MIDDLE EAST",
     "TANKER HITS MINE IN HORMUZ STRAIT",
     "Iran's Revolutionary Guard says a tanker struck a sea mine leaving "
     "the strait; Gulf oil exports down 61%.",
     "hormuz"),
    ("GAZA",
     "STORMS FLOOD 20,000 TENTS",
     "Winter rain swamps displacement camps; a child drowns. A US-led "
     "force could deploy up to 500 troops within 60 days.",
     "gaza"),
    ("SPACE",
     "PENTAGON: CHINA TESTED SPACE WEAPON",
     "The Pentagon confirms China tested a new space weapon in low Earth "
     "orbit, a test it says threatens US security.",
     "space"),
]

# 21 compact story cards, grouped by column region.
# Headlines fit one line (~50 chars), details one line (~57 chars).
CARDS = [
    # Column 1: Europe & Ukraine
    ("BERLIN SUMMONS RUSSIA'S ENVOY",
     "After a drone damaged its Kyiv embassy."),
    ("KYIV STRIKES REFINERY DEEP IN RUSSIA",
     "Ukraine hits Taneco refinery, 1,000+ km away."),
    ("NOBEL COMMITTEE HEAD REMOVED",
     "Labour denies a second term to peace prize chief."),
    ("DENMARK, FRANCE SIGN NUCLEAR PACT",
     "Deterrence cooperation amid Russian sabotage fears."),
    ("EU TIGHTENS VISAS FOR RUSSIANS",
     "Ministers agree tougher checks for Russian entry."),
    ("MOSCOW SUMMONS UK, FRENCH ENVOYS",
     "Over a Macron-Burnham transcript both call fake."),
    ("UK PROBES PENSIONS CYBERATTACK",
     "Investigators examine a suspected AI-powered attack."),
    # Column 2: Middle East & Asia
    ("NEPAL DECLARES ~4,000 FLOOD DEAD",
     "Missing since August's floods are now legally dead."),
    ("EISENKOT NEARS OUSTING NETANYAHU",
     "Allied lawmakers break ranks over Arab-backed deal."),
    ("INDIA VOTES TO EXPAND SEATS TO 850",
     "Bill redraws the electoral map ahead of 2029 vote."),
    ("BEIJING UNVEILS LIGHT STEALTH FIGHTER",
     "AVIC shows a single-engine jet, crewed and uncrewed."),
    ("EX-FIRST LADY'S 5-YEAR TERM UPHELD",
     "Kim Keon Hee's sentence stands on appeal in Seoul."),
    ("HOUTHI DEBRIS HITS RIYADH TOWER",
     "Four hurt; strike kills Syria's navy chief."),
    ("ISRAEL, INDIA RESTART TRADE TALKS",
     "Free-trade talks resume in Jerusalem on Sunday."),
    # Column 3: Americas, tech & world
    ("NVIDIA CHIEF GRILLED BY SENATE",
     "Jensen Huang testifies on AI chips; some reached China."),
    ("TREASURY CUTS OFF PAKISTANI LENDER",
     "UBL's UAE branches lose dollar access over Iran."),
    ("SUPREME COURT SPLIT ON GUN BANS",
     "Justices divided over state assault-weapons bans."),
    ("CANADA EXPORT SYSTEM OFFLINE",
     "Permits halted after an AI-driven cyberattack."),
    ("TECH GIANTS WARN ON ENCRYPTION",
     "Joint warning as governments push for access."),
    ("BRUSSELS CHALLENGES META ON ADS",
     "Commission says Meta failed to tackle fraudulent ads."),
    ("NOVEMBER FIRST MONTH ABOVE 2C",
     "Warming passes 2 degrees for a calendar month."),
]

COLUMN_HEADS = ["EUROPE & UKRAINE", "MIDDLE EAST & ASIA",
                "AMERICAS · TECH · WORLD"]

# Five more dated stories, carried in the "Also today" line.
ALSO = [
    "Google launches Gemini 4 Live",
    "Spotify Wrapped: Bad Bunny tops chart a record 5th time",
    "US Army review into the Kuwait attack that killed 6 soldiers",
    "Nvidia chips trained an Iranian-owned satellite AI, CNBC reports",
    "Le Pen: would reverse Palestine recognition if elected in 2027",
]

# Numbers strip: (big, label)
STATS = [
    ("6", "killed in Kyiv"),
    ("224", "dead off Mauritania"),
    ("20,000+", "tents flooded in Gaza"),
    ("~4,000", "declared dead in Nepal"),
    ("61%", "Gulf oil exports down"),
]

REGIONS = "Europe · Ukraine war · Middle East · Asia-Pacific · Africa · " \
          "North America · Tech · Climate · Space · Culture"
SOURCES = ("Sources: Reuters, AP, Yonhap, BBC, CNBC, Kyiv Independent — "
           "all events of Thursday 3 December 2026. Drawn illustration.")

# ---------------------------------------------------------------- scenes
def sky_gradient(draw, box, top, bottom, steps=24):
    x0, y0, x1, y1 = box
    for i in range(steps):
        t = i / (steps - 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        ya = y0 + (y1 - y0) * i // steps
        yb = y0 + (y1 - y0) * (i + 1) // steps
        draw.rectangle([x0, ya, x1, yb], fill=col)


def draw_kyiv(draw, box):
    """Dusk skyline, a struck shopping mall, smoke and fire glow."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, box, (58, 62, 96), (214, 132, 84))
    draw.ellipse([x1 - 90, y0 + 8, x1 - 44, y0 + 54], fill=(238, 200, 130))
    rng = random.Random(31)
    # skyline, kept low so the smoke has sky above it
    bx = x0
    while bx < x1 - 40:
        bw = rng.randint(34, 66)
        bh = rng.randint(28, 58)
        draw.rectangle([bx, y1 - bh - 26, bx + bw, y1 - 26], fill=(38, 34, 48))
        for wy in range(y1 - bh - 18, y1 - 34, 14):
            for wx in range(bx + 6, bx + bw - 6, 12):
                if rng.random() < 0.35:
                    draw.rectangle([wx, wy, wx + 5, wy + 7],
                                   fill=(240, 200, 110))
        bx += bw + 4
    # street
    draw.rectangle([x0, y1 - 26, x1, y1], fill=(30, 28, 34))
    # struck mall, centre-left, low so smoke rises inside the frame
    mx, my, mw, mh = x0 + 150, y1 - 64, 240, 38
    draw.rectangle([mx, my, mx + mw, my + mh], fill=(74, 70, 84))
    draw.rectangle([mx, my, mx + mw, my + 6], fill=(150, 52, 48))
    for wx in range(mx + 10, mx + mw - 10, 26):
        draw.rectangle([wx, my + 12, wx + 16, my + 28], fill=(210, 170, 90))
    # fire glow at the mall roof
    draw.ellipse([mx + 85, my - 10, mx + 155, my + 16], fill=(232, 120, 40))
    draw.ellipse([mx + 100, my - 2, mx + 140, my + 16], fill=(245, 190, 60))
    # smoke columns rising from the roof, inside the frame
    for sx, sw in ((mx + 60, 44), (mx + 140, 52), (mx + 200, 40)):
        for k in range(3):
            yy = my - 18 - k * 16
            draw.ellipse([sx + k * 4, yy, sx + sw - k * 3, yy + 18],
                         fill=(72, 68, 66))
    # rescue lights
    draw.ellipse([mx - 26, y1 - 40, mx - 6, y1 - 20], fill=(220, 60, 50))
    draw.ellipse([mx + mw + 8, y1 - 40, mx + mw + 28, y1 - 20],
                 fill=(70, 140, 220))


def draw_beijing(draw, box):
    """Red armoured train leaving Beijing, flags, Great Hall silhouette."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, box, (150, 190, 215), (232, 226, 205))
    draw.ellipse([x0 + 24, y0 + 10, x0 + 78, y0 + 64], fill=(240, 190, 90))
    # mountains
    draw.polygon([(x0, y1 - 60), (x0 + 150, y0 + 55), (x0 + 300, y1 - 60)],
                 fill=(120, 140, 150))
    draw.polygon([(x0 + 220, y1 - 60), (x0 + 420, y0 + 70),
                  (x0 + 640, y1 - 60)], fill=(100, 122, 134))
    # Great Hall silhouette
    hx = x0 + int((x1 - x0) * 0.62)
    draw.rectangle([hx, y0 + 62, hx + 210, y1 - 34], fill=(90, 84, 78))
    draw.rectangle([hx - 8, y0 + 52, hx + 218, y0 + 64], fill=(70, 64, 60))
    for cx in range(hx + 14, hx + 200, 26):
        draw.rectangle([cx, y0 + 66, cx + 10, y1 - 34], fill=(210, 200, 180))
    # train
    tx, ty, tw, th = x0 + 30, y1 - 78, min(560, (x1 - x0) - 60), 44
    draw.rounded_rectangle([tx, ty, tx + tw, ty + th], radius=12,
                           fill=(178, 34, 34))
    draw.rectangle([tx, ty, tx + tw, ty + 10], fill=(140, 24, 24))
    for wx in range(tx + 22, tx + tw - 22, 46):
        draw.rectangle([wx, ty + 16, wx + 30, ty + 34], fill=(250, 240, 200))
    for cx in range(tx + 30, tx + tw - 10, 56):
        draw.ellipse([cx, ty + th - 6, cx + 22, ty + th + 10], fill=(30, 30, 30))
    # flags (drawn after the train so they stay visible above it)
    for fx in (x0 + 60, x0 + 120):
        draw.line([fx, y0 + 26, fx, y0 + 76], fill=(90, 40, 40), width=3)
        draw.rectangle([fx, y0 + 26, fx + 42, y0 + 50], fill=(200, 40, 40))
        draw.ellipse([fx + 8, y0 + 34, fx + 16, y0 + 42], fill=(245, 220, 60))
    draw.rectangle([x0, y1 - 8, x1, y1], fill=(70, 66, 60))


def draw_mauritania(draw, box):
    """Capsized migrant boat at sea off Nouadhibou, rescue figures."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, box, (170, 200, 220), (235, 225, 200))
    draw.ellipse([x1 - 80, y0 + 10, x1 - 34, y0 + 56], fill=(240, 200, 110))
    sea_y = y0 + 62
    draw.rectangle([x0, sea_y, x1, y1], fill=(28, 90, 130))
    draw.rectangle([x0, sea_y, x1, sea_y + 14], fill=(52, 130, 170))
    rng = random.Random(7)
    for _ in range(26):
        wx = rng.randint(x0 + 6, x1 - 60)
        wy = rng.randint(sea_y + 22, y1 - 16)
        draw.arc([wx, wy, wx + 44, wy + 12], 180, 360, fill=(200, 225, 235))
    # capsized hull, listing, keel up and clearly above the water
    hx, hy = x0 + 100, sea_y + 26
    draw.polygon([(hx, hy), (hx + 240, hy - 20), (hx + 262, hy + 12),
                  (hx + 16, hy + 30)], fill=(120, 74, 40))
    draw.rectangle([hx + 34, hy - 10, hx + 220, hy + 2], fill=(90, 54, 30))
    draw.rectangle([hx + 60, hy - 22, hx + 200, hy - 10], fill=(70, 44, 26))
    # people in the water, orange life vests
    for px, py in ((hx - 52, hy + 30), (hx + 50, hy + 48), (hx + 150, hy + 44),
                   (hx + 250, hy + 26), (hx + 300, hy + 50),
                   (hx + 330, hy + 28)):
        draw.ellipse([px, py, px + 16, py + 12], fill=(240, 120, 30))
        draw.ellipse([px + 4, py - 8, px + 12, py + 2], fill=(60, 40, 30))
    # distant coast
    draw.polygon([(x0, sea_y), (x0 + 90, sea_y - 22), (x0 + 190, sea_y)],
                 fill=(150, 130, 100))


def draw_hormuz(draw, box):
    """Tanker at sea, a mine, and the blast that stopped it."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, box, (200, 170, 130), (240, 210, 170))
    draw.ellipse([x0 + 20, y0 + 8, x0 + 64, y0 + 52], fill=(245, 200, 110))
    sea_y = y0 + 58
    draw.rectangle([x0, sea_y, x1, y1], fill=(30, 80, 110))
    # tanker
    tx, ty = x0 + 24, sea_y + 18
    draw.rectangle([tx, ty, tx + 220, ty + 26], fill=(60, 60, 66))
    draw.rectangle([tx + 180, ty - 26, tx + 212, ty], fill=(80, 78, 74))
    for cx, col in ((tx + 30, (200, 60, 50)), (tx + 80, (60, 120, 70)),
                    (tx + 130, (50, 90, 160))):
        draw.rectangle([cx, ty - 18, cx + 40, ty], fill=col)
    # mine with spikes
    mx, my = x1 - 70, sea_y + 44
    for ang in range(0, 360, 45):
        import math
        dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        draw.line([mx + dx * 10, my + dy * 10, mx + dx * 20, my + dy * 20],
                  fill=(40, 40, 40), width=3)
    draw.ellipse([mx - 12, my - 12, mx + 12, my + 12], fill=(50, 50, 50))
    # blast burst near the bow
    bx, by = tx + 236, ty + 6
    for r, col in ((34, (240, 160, 40)), (24, (245, 200, 70)),
                   (13, (255, 240, 180))):
        draw.ellipse([bx - r, by - r, bx + r, by + r], fill=col)
    draw.ellipse([bx - 40, by - 46, bx - 8, by - 18], fill=(110, 105, 100))
    draw.ellipse([bx - 6, by - 52, bx + 30, by - 22], fill=(130, 124, 118))


def draw_gaza(draw, box):
    """Rain over rows of displacement tents."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, box, (90, 100, 115), (150, 158, 165))
    draw.ellipse([x0 + 16, y0 + 6, x0 + 110, y0 + 30], fill=(70, 76, 88))
    draw.ellipse([x0 + 130, y0 + 14, x0 + 240, y0 + 38], fill=(80, 86, 96))
    ground = y0 + 74
    draw.rectangle([x0, ground, x1, y1], fill=(96, 86, 70))
    rng = random.Random(19)
    for row, (ty, ts) in enumerate(((ground + 2, 46), (ground - 14, 58))):
        tx = x0 + 8 + row * 18
        while tx < x1 - ts:
            col = (200, 200, 195) if rng.random() < 0.6 else (150, 165, 180)
            draw.polygon([(tx, ty), (tx + ts // 2, ty - ts // 2),
                          (tx + ts, ty)], fill=col)
            draw.rectangle([tx + 4, ty - 2, tx + ts - 4, ty + 2],
                           fill=(60, 60, 60))
            tx += ts + 8
    # rain streaks
    for _ in range(60):
        rx = rng.randint(x0, x1 - 4)
        ry = rng.randint(y0 + 4, y1 - 18)
        draw.line([rx, ry, rx - 5, ry + 14], fill=(210, 220, 230), width=1)
    # puddles
    for px in (x0 + 40, x0 + 190, x0 + 280):
        draw.ellipse([px, y1 - 16, px + 60, y1 - 6], fill=(90, 120, 140))


def draw_space(draw, box):
    """Satellite above Earth, testing a weapon in low orbit."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(8, 12, 28))
    rng = random.Random(3)
    for _ in range(46):
        sx = rng.randint(x0 + 4, x1 - 4)
        sy = rng.randint(y0 + 4, y0 + 78)
        r = rng.choice((1, 1, 2))
        draw.ellipse([sx, sy, sx + r, sy + r], fill=(235, 235, 240))
    # Earth arc
    draw.ellipse([x0 - 60, y1 - 34, x1 + 60, y1 + 90], fill=(42, 100, 160))
    draw.ellipse([x0 - 60, y1 - 34, x1 + 60, y1 + 40], fill=(70, 140, 190))
    draw.ellipse([x0 + 40, y1 - 18, x0 + 130, y1 + 6], fill=(60, 140, 90))
    draw.ellipse([x0 + 200, y1 - 24, x0 + 260, y1 + 2], fill=(60, 140, 90))
    # satellite
    sx, sy = x0 + 120, y0 + 26
    draw.rectangle([sx - 46, sy + 12, sx - 16, sy + 24], fill=(40, 90, 160))
    draw.rectangle([sx + 16, sy + 12, sx + 46, sy + 24], fill=(40, 90, 160))
    draw.rectangle([sx - 16, sy + 6, sx + 16, sy + 30], fill=(180, 180, 190))
    draw.ellipse([sx - 4, sy + 12, sx + 4, sy + 20], fill=(220, 60, 50))
    # thin test beam to Earth
    draw.line([sx, sy + 30, sx + 60, y1 - 26], fill=(240, 80, 60), width=2)
    draw.ellipse([sx + 52, y1 - 34, sx + 68, y1 - 18], fill=(245, 160, 60))


SCENE_DRAW = {
    "kyiv": draw_kyiv,
    "beijing": draw_beijing,
    "mauritania": draw_mauritania,
    "hormuz": draw_hormuz,
    "gaza": draw_gaza,
    "space": draw_space,
}


def render_scene(key, w, h):
    """Render a scene at a fixed 120px reference height, then scale to
    its panel height, so scene code never spills past its box."""
    scene = Image.new("RGB", (w, 120), PAPER)
    sd = ImageDraw.Draw(scene)
    SCENE_DRAW[key](sd, (0, 0, w, 120))
    if h != 120:
        scene = scene.resize((w, h), Image.LANCZOS)
    return scene

# ---------------------------------------------------------------- layout
def draw_scene_panel(img, draw, x, y, w, scene_h, region, headline, detail,
                     key, head_size=15, det_size=12):
    box = (x, y, x + w, y + scene_h)
    img.paste(render_scene(key, w, scene_h), (x, y))
    draw.rectangle([x, y, x + w, y + scene_h], outline=(60, 56, 48), width=1)
    ty = y + scene_h + 6
    draw.text((x, ty), region, font=font(SANS_B, 11), fill=RED)
    ty += 15
    lines = wrap(draw, headline, font(SANS_B, head_size), w)
    ty = text_block(draw, x, ty, lines, font(SANS_B, head_size),
                    leading=head_size + 2)
    dlines = wrap(draw, detail, font(SANS, det_size), w)
    ty = text_block(draw, x, ty + 1, dlines, font(SANS, det_size),
                    fill=(60, 58, 52), leading=det_size + 3)
    return ty


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    m = 24                      # margin
    cw = W - 2 * m              # 976

    # top rule + kicker
    d.rectangle([0, 0, W, 6], fill=NAVY)
    d.text((m, 14), "ONE DAY  ·  ONE IMAGE  ·  THE WORLD",
           font=font(SANS_B, 12), fill=NAVY)
    d.text((W - m - d.textlength("32 STORIES — 10 REGIONS",
           font=font(SANS_B, 12)), 14), "32 STORIES — 10 REGIONS",
           font=font(SANS_B, 12), fill=RED)

    # masthead
    title = "THE WORLD IN ONE DAY"
    tf = font(SERIF, 46)
    d.text(((W - d.textlength(title, font=tf)) / 2, 34), title,
           font=tf, fill=INK)
    d.line([m, 88, W - m, 88], fill=RULE, width=2)
    date = "THURSDAY  ·  3 DECEMBER 2026"
    df = font(SANS_B, 19)
    d.text(((W - d.textlength(date, font=df)) / 2, 94), date,
           font=df, fill=NAVY)
    d.line([m, 122, W - m, 122], fill=RULE, width=1)
    reg = font(SANS, 11)
    d.text(((W - d.textlength(REGIONS, font=reg)) / 2, 126), REGIONS,
           font=reg, fill=MUTED)

    # hero: Kyiv, full width
    y = 146
    hero_h = 108
    img.paste(render_scene("kyiv", cw, hero_h), (m, y))
    d.rectangle([m, y, m + cw, y + hero_h], outline=(60, 56, 48), width=1)
    y += hero_h + 6
    d.text((m, y), "UKRAINE", font=font(SANS_B, 12), fill=RED)
    y += 16
    hf = font(SANS_B, 27)
    d.text((m, y), "KYIV HIT AGAIN: 6 KILLED AS MALL IS STRUCK",
           font=hf, fill=INK)
    y += 32
    hs = ("Russian drones hit a mall in Obolon; 53 hurt — a third straight "
          "day of attacks on the capital.")
    y = text_block(d, m, y, wrap(d, hs, font(SANS, 14), cw),
                   font(SANS, 14), fill=(60, 58, 52), leading=18)
    d.line([m, y + 4, W - m, y + 4], fill=RULE, width=1)

    # second row: Beijing + Mauritania
    y += 12
    col_w = (cw - 16) // 2
    end1 = draw_scene_panel(img, d, m, y, col_w, 80, *SCENES[1][:3],
                            "beijing", head_size=16, det_size=12)
    end2 = draw_scene_panel(img, d, m + col_w + 16, y, col_w, 80,
                            *SCENES[2][:3], "mauritania",
                            head_size=16, det_size=12)
    y = max(end1, end2) + 8
    d.line([m, y, W - m, y], fill=RULE, width=1)

    # third row: Hormuz + Gaza + Space
    y += 8
    col3 = (cw - 32) // 3
    ends = []
    for i, key in enumerate(("hormuz", "gaza", "space")):
        region, head, det, _ = SCENES[3 + i]
        ends.append(draw_scene_panel(img, d, m + i * (col3 + 16), y, col3,
                                     58, region, head, det, key,
                                     head_size=14, det_size=11))
    y = max(ends) + 6
    d.line([m, y, W - m, y], fill=RULE, width=1)

    # numbers strip
    y += 6
    seg = cw // 5
    for i, (big, label) in enumerate(STATS):
        cx = m + i * seg
        bf = font(SANS_B, 19)
        d.text((cx + (seg - d.textlength(big, font=bf)) / 2, y), big,
               font=bf, fill=NAVY)
        lf = font(SANS, 11)
        d.text((cx + (seg - d.textlength(label, font=lf)) / 2, y + 23),
               label, font=lf, fill=MUTED)
        if i:
            d.line([cx, y + 2, cx, y + 36], fill=RULE, width=1)
    y += 38
    d.line([m, y, W - m, y], fill=RULE, width=1)

    # story columns: 21 cards, 7 per column, one line each
    y += 8
    col_w = (cw - 32) // 3
    top = y
    col_y = y
    for ci in range(3):
        cx = m + ci * (col_w + 16)
        cy = top
        d.text((cx, cy), COLUMN_HEADS[ci], font=font(SANS_B, 12), fill=NAVY)
        cy += 17
        for head, det in CARDS[ci * 7:(ci + 1) * 7]:
            d.text((cx, cy), head, font=font(SANS_B, 12), fill=INK)
            cy += 15
            d.text((cx, cy), det, font=font(SANS, 11), fill=(60, 58, 52))
            cy += 16
        col_y = max(col_y, cy)
    y = col_y + 2
    d.line([m, y, W - m, y], fill=RULE, width=1)

    # also today
    y += 6
    af = font(SANS, 12)
    also = "ALSO TODAY — " + "  ·  ".join(ALSO)
    y = text_block(d, m, y, wrap(d, also, af, cw), af,
                   fill=(60, 58, 52), leading=16)
    d.line([m, y + 4, W - m, y + 4], fill=RULE, width=1)

    # footer: sources, with the edition number right-aligned on the same line
    y += 8
    sf = font(SANS, 11)
    slines = wrap(d, SOURCES, sf, cw - 110)
    y = text_block(d, m, y, slines, sf, fill=MUTED, leading=14)
    d.text((W - m - d.textlength("No. 20261203", font=font(SANS, 10)), y - 14),
           "No. 20261203", font=font(SANS, 10), fill=MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    print("final content y:", y, "canvas:", H)
    img.save(out, "PNG", optimize=True)
    print(out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
