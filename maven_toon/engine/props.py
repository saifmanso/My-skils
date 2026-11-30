"""In-world explanation props: everything that explains lives inside the set (no floating cards).

Every prop draws centred on (x, y) at size scale s (1.0 ~ 300 px wide) and works both baked into a set and live
(animated) in a layer. Text props take short strings.
"""
import math

import skia

from .paint import (fill, stroke, ink, shade, mix, path_poly, path_smooth, rrect, ellipse, blurred, lin_grad, rad_grad,
                    argb, rng, INK)
from .text import draw_text, text_width


def planet(cv, x, y, r, base='#4f8ad8', bands=None, land=None, ring=None, seed=0, craters=0, lit=(-0.5, -0.6)):
    """A cartoon planet: bands or continents, craters, terminator shade, highlight, optional ring."""
    rr = rng(seed)
    if ring:
        rp = skia.Path(); rp.addOval(skia.Rect.MakeLTRB(x - r * 1.9, y - r * 0.45, x + r * 1.9, y + r * 0.45))
        hole = skia.Path(); hole.addOval(skia.Rect.MakeLTRB(x - r * 1.35, y - r * 0.25, x + r * 1.35, y + r * 0.25))
        ringp = skia.Op(rp, hole, skia.PathOp.kDifference_PathOp)
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(x - r * 3, y - r * 3, x + r * 3, y))
        cv.drawPath(ringp, fill(shade(ring, -0.2))); cv.drawPath(ringp, ink(max(1.5, r * 0.035)))
        cv.restore()
    body = ellipse(x, y, r, r)
    cv.drawPath(body, fill(base))
    cv.save(); cv.clipPath(body, doAntiAlias=True)
    if bands:
        for k, col in enumerate(bands):
            yy = y - r + (k + 0.5) * 2 * r / len(bands)
            cv.drawPath(path_smooth([(x - r * 1.2, yy - r * 0.08), (x, yy + r * 0.06), (x + r * 1.2, yy - r * 0.05),
                                     (x + r * 1.2, yy + r * 0.12), (x, yy + r * 0.22), (x - r * 1.2, yy + r * 0.1)]), fill(col))
    if land:
        for k in range(5):
            cx, cy = x + rr.uniform(-0.7, 0.7) * r, y + rr.uniform(-0.7, 0.7) * r
            pts = [(cx + math.cos(a) * r * rr.uniform(0.15, 0.32), cy + math.sin(a) * r * rr.uniform(0.12, 0.28)) for a in [i * 0.9 for i in range(7)]]
            cv.drawPath(path_smooth(pts), fill(land))
        cv.drawPath(ellipse(x, y - r * 0.92, r * 0.5, r * 0.16), fill('#f4f8ff'))
    for k in range(craters):
        cx, cy, cr = x + rr.uniform(-0.6, 0.6) * r, y + rr.uniform(-0.6, 0.6) * r, r * rr.uniform(0.08, 0.16)
        cv.drawPath(ellipse(cx, cy, cr, cr * 0.8), fill(shade(base, -0.25)))
        cv.drawPath(ellipse(cx - cr * 0.15, cy - cr * 0.15, cr * 0.7, cr * 0.5), fill(shade(base, 0.12)))
    sh = skia.Path(); sh.addCircle(x + r * 0.45, y + r * 0.4, r * 1.05)
    lit_ = skia.Path(); lit_.addCircle(x - r * 0.1, y - r * 0.1, r * 0.95)
    cv.drawPath(skia.Op(sh, lit_, skia.PathOp.kDifference_PathOp), fill('#2a1e48', 0.45))
    cv.drawPath(ellipse(x + lit[0] * r * 0.6, y + lit[1] * r * 0.6, r * 0.22, r * 0.14), fill('#ffffff', 0.55))
    cv.restore()
    cv.drawPath(body, ink(max(2, r * 0.05)))
    if ring:
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(x - r * 3, y, x + r * 3, y + r * 3))
        cv.drawPath(ringp, fill(ring)); cv.drawPath(ringp, ink(max(1.5, r * 0.035)))
        cv.restore()


PLANETS = {
    'earth': dict(base='#3f7ad8', land='#5ab04a'),
    'gas': dict(base='#e0a050', bands=['#c87a3a', '#f0c070', '#d8904a', '#f4d090', '#c06a30']),
    'ringed': dict(base='#e8c87a', bands=['#d8b060', '#f0d890', '#caa050'], ring='#c8a0e8'),
    'shiny': dict(base='#8fd8f0', craters=0, bands=['#a8e8ff', '#7ac8e8']),
    'moon': dict(base='#b8b0c8', craters=7),
    'red': dict(base='#d8603a', craters=5),
    'purple': dict(base='#9a6ad8', bands=['#b88af0', '#7a4ab8', '#a87ae0'], ring='#f2c640'),
}


def planet_kind(cv, x, y, r, kind, seed=0):
    planet(cv, x, y, r, seed=seed, **PLANETS[kind])


def price_tag(cv, x, y, text, s=1.0, col='#f8f2e2', ink_col='#c8343c', angle=-8):
    cv.save(); cv.translate(x, y); cv.rotate(angle); cv.scale(s, s)
    w = max(120, text_width(text, 64) + 60)
    tag = path_poly([(-w / 2 + 30, -46), (w / 2, -46), (w / 2, 46), (-w / 2 + 30, 46), (-w / 2, 0)])
    cv.drawPath(tag, fill(col)); cv.drawPath(tag, ink(5))
    cv.drawCircle(-w / 2 + 28, 0, 8, fill('#2a1e28'))
    cv.drawLine(-w / 2 + 28, 0, -w / 2 - 30, -60, stroke('#c8a050', 3))
    draw_text(cv, text, 15, 22, 64, ink_col)
    cv.restore()


def register(cv, x, y, s=1.0, display='0.99', E=None):
    """Retro cash register with a glowing display (E receives an emitter)."""
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    body = path_poly([(-160, 0), (160, 0), (130, -170), (-130, -170)])
    cv.drawPath(body, fill('#c8603a')); cv.drawPath(body, ink(5))
    for k in range(3):
        for j in range(4):
            kx, ky = -90 + j * 50, -130 + k * 40
            cv.drawPath(rrect(kx - 18, ky - 13, 36, 26, 6), fill('#f4f0e8')); cv.drawPath(rrect(kx - 18, ky - 13, 36, 26, 6), ink(2.5))
    cv.drawPath(rrect(-110, -290, 220, 110, 14), fill('#7a3a2a')); cv.drawPath(rrect(-110, -290, 220, 110, 14), ink(5))
    cv.drawPath(rrect(-90, -270, 180, 70, 8), fill('#2a1e28'))
    draw_text(cv, display, 0, -215, 56, '#8fffa0')
    cv.drawPath(rrect(-170, 0, 340, 50, 8), fill('#a04a2a')); cv.drawPath(rrect(-170, 0, 340, 50, 8), ink(5))
    cv.drawCircle(0, 25, 9, fill('#e6c25a'))
    cv.restore()
    if E is not None:
        E.append(dict(kind='glowrect', rect=(x - 90 * s, y - 270 * s, 180 * s, 70 * s), col=(140, 255, 160)))


def newspaper(cv, x, y, s=1.0, title='TOWN GAZETTE', headline='BIG NEWS!', angle=0):
    cv.save(); cv.translate(x, y); cv.rotate(angle); cv.scale(s, s)
    pg = rrect(-210, -280, 420, 560, 6)
    cv.drawPath(pg, fill('#f4ecd8')); cv.drawPath(pg, ink(5))
    draw_text(cv, title, 0, -220, 44, '#2a2232')
    cv.drawLine(-180, -200, 180, -200, ink(3)); cv.drawLine(-180, -192, 180, -192, ink(1.5))
    lines = headline.split('\n')
    for k, ln in enumerate(lines):
        draw_text(cv, ln, 0, -130 + k * 62, 56, '#2a2232')
    top = -130 + len(lines) * 62
    cv.drawRect(skia.Rect.MakeLTRB(-180, top - 10, 180, top + 130), stroke('#2a2232', 3))
    cv.drawPath(path_smooth([(-150, top + 110), (-60, top + 30), (40, top + 90), (150, top + 20)], close=False), stroke('#2a2232', 4))
    for k in range(5):
        cv.drawLine(-180, top + 160 + k * 22, 180 - (k % 2) * 60, top + 160 + k * 22, stroke('#8a8090', 5))
    cv.restore()


def sign_board(cv, x, y, text, s=1.0, col='#2f4a3a', txt='#f2c640', post=True, anchor='center'):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    w = max(260, text_width(text, 70) + 80)
    if post:
        cv.drawPath(rrect(-14, 0, 28, 260, 6), fill('#7a5a3a')); cv.drawPath(rrect(-14, 0, 28, 260, 6), ink(4))
    if anchor == 'left':
        # board starts at x (left edge) instead of centred on x: for a held sign
        # that must sit fully clear of the holder's body, not half behind it
        bd = rrect(0, -130, w, 130, 16)
        cv.drawPath(bd, fill(col)); cv.drawPath(rrect(12, -118, w - 24, 106, 10), stroke(shade(txt, -0.2), 4)); cv.drawPath(bd, ink(5))
        draw_text(cv, text, w / 2, -42, 70, txt)
    else:
        bd = rrect(-w / 2, -130, w, 130, 16)
        cv.drawPath(bd, fill(col)); cv.drawPath(rrect(-w / 2 + 12, -118, w - 24, 106, 10), stroke(shade(txt, -0.2), 4)); cv.drawPath(bd, ink(5))
        draw_text(cv, text, 0, -42, 70, txt)
    cv.restore()


def thought_bubble(cv, x, y, text, s=1.0, face=None, alpha=0.94):
    """A classic thought bubble floating above a character's head: semi-transparent
    white cloud with a trail of small circles leading down toward the thinker.
    (x, y) = bubble centre in plane coords. text = short line inside (Poppins
    ExtraBold, ink). face='ember' draws a mini Ember head above the text.
    Reusable: scenes declare bubbles in storyboard.json, render.py draws them."""
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    size = 62
    w = text_width(text, size)
    while w > 700 and size > 34:
        size -= 4
        w = text_width(text, size)
    bw = w + 120
    bh = 300 if face else 170
    white = fill('#ffffff', alpha)
    # cloud body: rounded rect + bumps on top so it reads as a cloud, not a box
    body = rrect(-bw / 2, -bh / 2, bw, bh, 70)
    cv.drawPath(body, white); cv.drawPath(body, ink(6))
    for dx, dy, rr in ((-bw / 2 + 90, -bh / 2 - 6, 52), (-bw / 2 + 240, -bh / 2 - 26, 60),
                       (bw / 2 - 220, -bh / 2 - 22, 56), (bw / 2 - 90, -bh / 2 - 4, 48)):
        cv.drawCircle(dx, dy, rr, white)
        cv.drawPath(skia.Path().addCircle(dx, dy, rr), ink(5))
    # trail of circles down toward the thinker's head
    for dx, dy, rr in ((0, bh / 2 + 34, 24), (8, bh / 2 + 84, 16), (14, bh / 2 + 122, 10)):
        cv.drawCircle(dx, dy, rr, white); cv.drawCircle(dx, dy, rr, ink(4.5))
    if face == 'ember':
        # mini Ember head: bigger face, silver hair as a cap over the top of the
        # face (never covering the eyes), a thin ponytail sweeping up-right, blue eyes
        hy = -bh / 2 + 102
        cv.drawPath(ellipse(0, hy, 64, 66), fill('#f6f1ea')); cv.drawPath(ellipse(0, hy, 64, 66), ink(5))
        # no ponytail at this size: every sweep read as an ear/antenna. Silver hair
        # cap + blue eyes + the name below identify her; her full ponytail shows
        # on the real Ember in the classroom scenes.
        hair = path_smooth([(-64, hy + 6), (-60, hy - 52), (-22, hy - 70), (22, hy - 70), (60, hy - 52),
                            (64, hy + 6), (40, hy - 14), (0, hy - 22), (-40, hy - 14)])
        cv.drawPath(hair, fill('#d8dce6')); cv.drawPath(hair, ink(4.5))
        for ex in (-23, 23):
            cv.drawCircle(ex, hy + 12, 9, fill('#2563eb'))
            cv.drawCircle(ex, hy + 12, 5, fill(INK))
            cv.drawCircle(ex - 3, hy + 8, 2.5, fill('#ffffff', 0.95))
        cv.drawPath(path_smooth([(-16, hy + 40), (0, hy + 48), (16, hy + 40)], close=False), stroke(INK, 4))
        draw_text(cv, text, 0, bh / 2 - 26, size, '#1b1220')
    else:
        draw_text(cv, text, 0, 22, size, '#1b1220')
    cv.restore()


def counter_display(cv, x, y, digits='318', s=1.0, label=None):
    """Chalk number slate in a wooden frame (the 'number' prop)."""
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    n = len(digits)
    w = n * 96 + 90
    cv.drawLine(-w / 2 + 40, -110, 0, -190, stroke('#5a3a2a', 4)); cv.drawLine(w / 2 - 40, -110, 0, -190, stroke('#5a3a2a', 4))
    cv.drawCircle(0, -190, 9, fill('#e6b43c')); cv.drawCircle(0, -190, 9, ink(2.4))
    body = rrect(-w / 2, -110, w, 220, 14)
    cv.drawPath(body, fill('#a8703a')); cv.drawPath(body, ink(5))
    cv.drawPath(rrect(-w / 2 + 22, -88, w - 44, 176, 8), fill('#2f4a3e'))
    cv.drawPath(rrect(-w / 2 + 22, -88, w - 44, 176, 8), ink(3))
    for k in range(3):
        cv.drawLine(-w / 2 + 50 + k * 70, 60 - k * 9, -w / 2 + 120 + k * 70, 52 - k * 9, stroke('#e8f0e8', 3, 0.25))
    for k, d in enumerate(digits):
        xx = -w / 2 + 45 + k * 96
        draw_text(cv, d, xx + 48, 40, 120, '#f2f4ea')
    if label:
        draw_text(cv, label, 0, 170, 48, '#2a2232')
    cv.restore()


def cross_section(cv, x, y, w, h, layers=(('#6ab04a', 0.1), ('#8a5a3a', 0.35), ('#6a4030', 0.3), ('#4a3a40', 0.25)), seed=0):
    """Ground cut-away: stacked strata with pebbles (things can be drawn inside afterwards)."""
    rr = rng(seed)
    yy = y
    for col, frac in layers:
        hh = h * frac
        cv.drawRect(skia.Rect.MakeXYWH(x, yy, w, hh), fill(col))
        for _ in range(int(w * hh / 2500)):
            px, py = x + rr.uniform(5, w - 5), yy + rr.uniform(5, hh - 5)
            cv.drawPath(ellipse(px, py, rr.uniform(4, 10), rr.uniform(3, 7)), fill(shade(col, rr.uniform(-0.3, 0.2))))
        cv.drawLine(x, yy, x + w, yy, ink(3))
        yy += hh
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), ink(5))


def calendar_page(cv, x, y, month, day, s=1.0):
    from .setkit import calendar
    calendar(cv, x - 110 * s, y - 140 * s, 220 * s, 280 * s, month, day)


def bike(cv, x, y, s=1.0, col='#c8343c', note=None):
    """A side-view cartoon bicycle standing on the ground at (x, y) (ground contact),
    facing right. ~440 px wide at s=1.0. Drawn from scratch for the kindness story
    (Manso's bike, fixed overnight — the chain is visibly back on). If note is given,
    a little white note card sits on the saddle with the text on it."""
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    R = 90.0
    WB = 130.0
    rear = (-WB, -R); front = (WB, -R)
    for hx, hy in (rear, front):
        cv.drawPath(ellipse(hx, hy, R, R), fill('#2a2a3a'))
        cv.drawPath(ellipse(hx, hy, R, R), ink(5))
        cv.drawPath(ellipse(hx, hy, R - 14, R - 14), fill('#f2ede0'))
        cv.drawPath(ellipse(hx, hy, R - 14, R - 14), ink(3))
        for k in range(6):
            a = math.pi * k / 3.0
            cv.drawLine(hx, hy, hx + (R - 18) * math.cos(a), hy + (R - 18) * math.sin(a), stroke('#8a8a9a', 3))
        cv.drawPath(ellipse(hx, hy, 10, 10), fill('#3a3a4a'))
        cv.drawPath(ellipse(hx, hy, 10, 10), ink(2.5))
    seat = (-40.0, -200.0); head = (108.0, -172.0); crank = (0.0, -88.0)
    for p0, p1 in ((rear, seat), (seat, head), (head, front), (seat, crank), (crank, head), (crank, rear)):
        cv.drawLine(p0[0], p0[1], p1[0], p1[1], ink(13))
        cv.drawLine(p0[0], p0[1], p1[0], p1[1], stroke(col, 9))
    cv.drawLine(crank[0], crank[1] - 16, rear[0], rear[1] - 8, stroke('#3a3a4a', 4))
    cv.drawLine(crank[0], crank[1] + 16, rear[0], rear[1] + 8, stroke('#3a3a4a', 4))
    cv.drawPath(ellipse(crank[0], crank[1], 24, 24), fill('#e8b040'))
    cv.drawPath(ellipse(crank[0], crank[1], 24, 24), ink(3))
    cv.drawLine(crank[0], crank[1], crank[0] + 26, crank[1] + 30, stroke('#3a3a4a', 6))
    cv.drawLine(crank[0], crank[1], crank[0] - 26, crank[1] - 30, stroke('#3a3a4a', 6))
    cv.drawLine(seat[0], seat[1], seat[0], seat[1] + 10, stroke('#3a3a4a', 6))
    cv.drawPath(rrect(seat[0] - 42, seat[1] - 18, 84, 20, 9), fill('#5a3a2a'))
    cv.drawPath(rrect(seat[0] - 42, seat[1] - 18, 84, 20, 9), ink(3))
    cv.drawLine(head[0], head[1], head[0] + 6, head[1] - 34, stroke('#3a3a4a', 8))
    cv.drawLine(head[0] - 26, head[1] - 38, head[0] + 30, head[1] - 30, stroke('#3a3a4a', 8))
    if note:
        # little white note card tucked on the saddle, tilted, two lines
        cv.save(); cv.translate(seat[0], seat[1] - 78); cv.rotate(-6)
        cv.drawPath(rrect(-105, -52, 210, 104, 12), fill('#f8f4e8'))
        cv.drawPath(rrect(-105, -52, 210, 104, 12), ink(4))
        lines = note.split('|') if '|' in note else [note]
        for i, ln in enumerate(lines[:2]):
            draw_text(cv, ln, 0, -14 + i * 34, 30, '#2a2a3a')
        cv.restore()
    cv.restore()


def _star_points(cx, cy, r_out, r_in, rot=-math.pi / 2):
    pts = []
    for k in range(10):
        r = r_out if k % 2 == 0 else r_in
        a = rot + k * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def star(cv, x, y, s=1.0, col='#f2d48a', trail=False):
    """A big glowing five-point cartoon star centred on (x, y), ~150 px at s=1.0.
    trail=True adds motion streaks (a falling star). Drawn from scratch for the
    stars story (a star that falls into the town square and fits in a pocket)."""
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    if trail:
        for k in range(3):
            cv.drawLine(-30 - k * 46, 26 + k * 18, -70 - k * 46, 44 + k * 18,
                        stroke('#f2d48a', 7 - k * 2, 0.75 - k * 0.2))
    cv.drawCircle(0, 0, 105, fill('#f2d48a', 0.25))
    cv.drawCircle(0, 0, 80, fill('#f2d48a', 0.35))
    pts = _star_points(0, 0, 72, 30)
    cv.drawPath(path_poly(pts), fill(col))
    cv.drawPath(path_poly(pts), ink(4))
    cv.drawPath(path_poly(_star_points(-14, -14, 22, 9)), fill('#ffffff', 0.7))
    cv.restore()


def bird(cv, x, y, s=1.0, col='#2a2a3a', dir=1, wing=0.35):
    """A small cartoon bird in flight, ~140 px at s=1.0, facing dir.
    col: dark '#2a2a3a' for the mean-word bird, white '#f8f6f0' for the sorry bird.
    wing 0..1 raises the wings (0.35 = mid-flap). Drawn from scratch for the
    words-become-birds story."""
    cv.save(); cv.translate(x, y); cv.scale(s * dir, s)
    body = path_smooth([(-58, 0), (-30, -26), (20, -28), (56, -6), (40, 14), (-10, 20), (-48, 12)])
    cv.drawPath(body, fill(col)); cv.drawPath(body, ink(4))
    wy = -30 - wing * 34
    wpath = path_smooth([(-34, -8), (-10, wy), (26, wy + 6), (6, -2), (-16, 2)])
    cv.drawPath(wpath, fill(shade(col, -0.18))); cv.drawPath(wpath, ink(3))
    tpath = path_poly([(-52, -4), (-84, -18), (-78, 2), (-86, 10), (-50, 8)])
    cv.drawPath(tpath, fill(shade(col, -0.12))); cv.drawPath(tpath, ink(3))
    cv.drawCircle(44, -18, 20, fill(col)); cv.drawCircle(44, -18, 20, ink(3.5))
    cv.drawPath(path_poly([(60, -24), (84, -14), (60, -8)]), fill('#e8a83a'))
    cv.drawPath(path_poly([(60, -24), (84, -14), (60, -8)]), ink(3))
    cv.drawCircle(48, -24, 4.5, fill('#ffffff' if col != '#f8f6f0' else '#2a2a3a'))
    cv.restore()


def cake(cv, x, y, s=1.0, angle=0):
    """A whole frosted layer cake on a plate, centred on (x, y) (plate contact),
    ~210 px wide at s=1.0. Drawn from scratch for the stars story (the biggest
    cake in the world, then a whole room full of them)."""
    cv.save(); cv.translate(x, y); cv.rotate(angle); cv.scale(s, s)
    cv.drawPath(ellipse(0, 0, 105, 16), fill('#f8f4ec')); cv.drawPath(ellipse(0, 0, 105, 16), ink(4))
    cv.drawPath(rrect(-80, -96, 160, 96, 10), fill('#f2c9d8')); cv.drawPath(rrect(-80, -96, 160, 96, 10), ink(4))
    cv.drawPath(rrect(-80, -96, 160, 26, 10), fill('#ffffff')); cv.drawPath(rrect(-80, -96, 160, 26, 10), ink(3))
    for kx in (-52, -18, 16, 50):
        cv.drawCircle(kx, -66, 9, fill('#e8a83a')); cv.drawCircle(kx, -66, 9, ink(2.5))
    cv.drawPath(path_smooth([(-80, -70), (-60, -58), (-40, -70), (-20, -58), (0, -70), (20, -58), (40, -70), (60, -58), (80, -70)],
                close=False), stroke('#c8343c', 4))
    for cx_ in (-56, 0, 56):
        cv.drawLine(cx_, -96, cx_, -128, stroke('#f2ece0', 6))
        cv.drawPath(path_poly([(cx_ - 9, -128), (cx_, -152), (cx_ + 9, -128)]), fill('#f2a0c8'))
        cv.drawPath(path_poly([(cx_ - 9, -128), (cx_, -152), (cx_ + 9, -128)]), ink(3))
    cv.restore()
