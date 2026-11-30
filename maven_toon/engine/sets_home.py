"""Town/home sets for Maven Toon (added 2026-11-26 for Saif): bedroom, bathroom, front-door entry,
main street, town aerial (dusk), house exterior/garden, moon surface, school classroom, park.

Same plane conventions as sets.py: subject plane z = 1.0, far planes 2-14, sky ~30 (grade=False),
blurred near plane 0.55-0.65. Interiors use interiors.room_box; exteriors use the Ground + depth-band
pattern from outdoor.py. All original — no copied channel art.
Copyright (c) 2026 Maven. See rights/MAVEN-RIGHTS.txt.
"""
import math

import skia

from .paint import (fill, stroke, ink, shade, mix, path_poly, path_smooth, rrect, ellipse, lin_grad, rad_grad,
                    argb, rng, surface, draw_tex_quad, draw_in_quad, INK)
from . import textures as tx
from . import setkit as sk
from . import props as pr
from .light import MOODS, halo, pool, god_rays, window_slash
from .text import draw_text
from .sets import Ground, red_line_layer
from .outdoor import _band_painter, _sky_band
from .interiors import room_box

NIGHT = ('night',)


# =============================================================================== BEDROOM
def bedroom(mood, mirror_text=None, tally=False, cakes=None):
    """A kid's bedroom: beige walls, dark-blue curtains, window onto a brick building, wooden bed with a
    blue blanket, bedside table with a lamp, posters, rug. Actors stand y 1500-1750, z 1.0.
    set_args {"mirror_text": "..."} hangs a wall mirror above the bed with the text written on the
    glass in black smoke (the "See you soon" beat).
    set_args {"tally": true} covers the back wall in hundreds of tally marks in Manso's handwriting
    (the "I Only Exist While You're Watching" proof beat)."""
    m = MOODS[mood]
    night = mood in NIGHT
    E = []
    back = (120, 260, 960, 1180)

    def room(cv):
        room_box(cv, back,
                 back_tex=tx.wallpaper(840, 920, base='#e8dcc0', motif='#d8c8a0', stripe='#f0e4c8', step=90),
                 left_tex=tx.wallpaper(1300, 1700, base='#ddd0b2', motif='#c8b890', stripe='#e0d2b2', step=90),
                 right_tex=tx.wallpaper(1300, 1700, base='#d8cbab', motif='#c2b28a', stripe='#dccfae', step=90),
                 floor_tex=tx.wood_planks(1400, 1400, plank=120, base='#c8925a', seed=31, nails=False),
                 ceil_tex=tx.ceiling_tiles(1400, 1200, size=170, base='#f2ecdc'))
        if tally:
            # hundreds of tally marks in Manso's handwriting, covering the back wall —
            # the proof he has lived this same video hundreds of times and forgotten each one
            tr = rng(77)
            for gx in range(150, 1040, 62):
                for gy in range(300, 820, 64):
                    jx, jy = gx + tr.uniform(-8, 8), gy + tr.uniform(-8, 8)
                    for k in range(4):
                        x = jx + k * 9
                        cv.drawLine(x, jy, x + tr.uniform(-2, 2), jy + 34, stroke('#2a2232', 3.2))
                    cv.drawLine(jx - 3, jy + 26, jx + 34, jy + 6, stroke('#2a2232', 3.2))
        # window with dark-blue curtains (brick building outside, drawn as the view)
        wx, wy, ww, wh = 620, 380, 260, 300
        sk.window(cv, wx, wy, ww, wh, frame='#f2ece0', glass='#9cc4e8', curtain='#2a3a7a', E=E, lit=night, panes=(2, 2))
        # bed: wooden headboard, mattress, blue blanket, pillow
        cv.drawPath(rrect(160, 860, 280, 330, 10), fill('#8a5a32')); cv.drawPath(rrect(160, 860, 280, 330, 10), ink(4))
        cv.drawPath(rrect(180, 880, 240, 60, 8), fill('#6a4022')); cv.drawPath(rrect(180, 880, 240, 60, 8), ink(3))
        cv.drawPath(rrect(150, 1060, 560, 120, 14), fill('#f8f4ec')); cv.drawPath(rrect(150, 1060, 560, 120, 14), ink(4))
        cv.drawPath(path_smooth([(150, 1120), (710, 1120), (710, 1180), (150, 1180)]), fill('#3a6ab0'))
        cv.drawPath(path_smooth([(150, 1120), (710, 1120), (710, 1180), (150, 1180)]), ink(3.5))
        cv.drawPath(rrect(180, 990, 150, 80, 20), fill('#ffffff')); cv.drawPath(rrect(180, 990, 150, 80, 20), ink(3))
        cv.drawPath(rrect(210, 1010, 90, 40, 12), fill('#e8f0f8'))
        for k in range(3):                                   # blanket stripes
            cv.drawLine(360 + k * 110, 1124, 360 + k * 110, 1176, stroke('#2a4a8a', 5))
        # striped rug in front of the bed
        rug = surface(420, 700, '#c8343c')
        rc = rug.getCanvas()
        for k, col in enumerate(('#f2e6c8', '#e0a83a', '#f2e6c8', '#3a6ab0', '#f2e6c8')):
            rc.drawRect(skia.Rect.MakeXYWH(0, 90 + k * 120, 420, 52), fill(col))
        draw_tex_quad(cv, rug.makeImageSnapshot(), [(400, 1330), (700, 1330), (820, 1900), (280, 1900)])
        cv.drawPath(path_poly([(400, 1330), (700, 1330), (820, 1900), (280, 1900)]), ink(2.6, 0.6))
        # bedside table with a lamp and a stack of books
        cv.drawPath(rrect(760, 1000, 150, 180, 8), fill('#9a6232')); cv.drawPath(rrect(760, 1000, 150, 180, 8), ink(4))
        cv.drawPath(rrect(775, 1040, 120, 50, 4), fill('#7a4a26')); cv.drawPath(rrect(775, 1040, 120, 50, 4), ink(3))
        cv.drawCircle(835, 1065, 7, fill('#e6c25a')); cv.drawCircle(835, 1065, 7, ink(2.2))
        cv.drawLine(880, 1000, 880, 930, stroke('#2a2232', 7))
        lp = path_poly([(840, 930), (920, 930), (900, 870), (860, 870)])
        cv.drawPath(lp, fill('#f8e2a0')); cv.drawPath(lp, ink(3))
        E.append(dict(kind='lamp', pos=(880, 900), r=260, lit=True, ground=None))
        for k, bc in enumerate(('#c8343c', '#3a6ab0', '#2f9a5a')):
            cv.drawPath(rrect(768, 960 - k * 18, 80, 16, 3), fill(bc)); cv.drawPath(rrect(768, 960 - k * 18, 80, 16, 3), ink(2.2))
        # poster: a rocket over green hills, and a wall clock
        def poster_art(c, rect):
            c.drawRect(rect, fill('#2a3a6a'))
            c.drawCircle(rect.centerX(), rect.centerY() - 20, 26, fill('#f2c640'))
            c.drawPath(path_poly([(rect.left() + 10, rect.bottom() - 30), (rect.centerX(), rect.bottom() - 60),
                                  (rect.right() - 10, rect.bottom() - 30), (rect.right() - 10, rect.bottom()),
                                  (rect.left() + 10, rect.bottom())]), fill('#3f9a4c'))
            c.drawPath(path_poly([(rect.centerX() - 12, rect.top() + 8), (rect.centerX(), rect.top() - 14),
                                  (rect.centerX() + 12, rect.top() + 8), (rect.centerX() + 8, rect.top() + 26),
                                  (rect.centerX() - 8, rect.top() + 26)]), fill('#f4f0e8'))
        sk.frame_pic(cv, 170, 420, 150, 190, col='#7a4a2a', art=poster_art)
        sk.wall_clock(cv, 860, 350, 44)
        if mirror_text:
            # wall mirror above the bed (between the poster and the window), with the text
            # written on the glass in black smoke — two centred lines, fully inside the glass
            mx, my, mw, mh = 330, 360, 280, 420
            cv.drawPath(rrect(mx - 10, my - 10, mw + 20, mh + 20, 70), fill('#8a6a2a'))
            cv.drawPath(rrect(mx - 10, my - 10, mw + 20, mh + 20, 70), ink(4))
            p = skia.Paint(AntiAlias=True)
            p.setShader(lin_grad((mx, my), (mx, my + mh),
                                 [argb('#c8d8e8'), argb('#5a6a8a')]))
            cv.drawPath(rrect(mx, my, mw, mh, 62), p)
            cv.drawPath(rrect(mx, my, mw, mh, 62), ink(3))
            cv.drawPath(path_poly([(mx + mw * 0.15, my + mh), (mx + mw * 0.55, my), (mx + mw * 0.75, my),
                                   (mx + mw * 0.35, my + mh)]), fill('#ffffff', 0.35))
            for (sx, sy, sr, sa) in ((mx + 42, my + 62, 26, 0.30), (mx + mw - 52, my + 92, 20, 0.25),
                                     (mx + 56, my + mh - 72, 22, 0.28), (mx + mw - 46, my + mh - 52, 26, 0.30)):
                cv.drawCircle(sx, sy, sr, fill('#1a1426', sa))
            words = mirror_text.split()
            line1 = ' '.join(words[:-1]) if len(words) > 1 else mirror_text
            line2 = words[-1] if len(words) > 1 else ''
            mcx = mx + mw / 2
            ly = my + mh * 0.44
            if line2:
                draw_text(cv, line1, mcx + 3, ly + 3, 58, col='#1a1426')
                draw_text(cv, line2, mcx + 3, ly + 75, 58, col='#1a1426')
                draw_text(cv, line1, mcx, ly, 58, col='#16121e')
                draw_text(cv, line2, mcx, ly + 72, 58, col='#16121e')
            else:
                draw_text(cv, line1, mcx + 3, ly + 3, 58, col='#1a1426')
                draw_text(cv, line1, mcx, ly, 58, col='#16121e')
        # a football under the bed
        cv.drawCircle(330, 1220, 34, fill('#f8f8f4')); cv.drawCircle(330, 1220, 34, ink(3.5))
        cv.drawPath(path_poly([(330, 1196), (352, 1212), (344, 1238), (316, 1238), (308, 1212)]), fill('#2a2232'))
        for (cx_, cy_, cs, ca) in (cakes or []):
            pr.cake(cv, cx_, cy_, s=cs, angle=ca)

    def lights_room(cv, mm):
        wx, wy = 750, 530
        god_rays(cv, (wx, wy), 90, 30, 1400, n=6, col=mm['key'], a=0.2 if not night else 0.08)
        sk.draw_emitters(cv, [e for e in E if e['kind'] == 'lamp'], mm, night)
        sk.draw_emitters(cv, [e for e in E if e['kind'] == 'window'], mm, night)

    def near(cv):
        # blurred dresser corner with a book on it
        cv.drawPath(path_poly([(-300, 1900), (520, 1840), (700, 2600), (-300, 2600)]), fill('#9a5a32'))
        cv.drawPath(path_poly([(-300, 1900), (520, 1840)], close=False), ink(4))
        cv.drawPath(rrect(60, 1760, 200, 90, 8), fill('#c8343c')); cv.drawPath(rrect(60, 1760, 200, 90, 8), ink(4))
        cv.drawRect(skia.Rect.MakeXYWH(80, 1772, 160, 12), fill('#f2e6c8'))

    return [
        ('room', 1.4, room, dict(lights=lights_room)),
        ('near', 0.6, near, dict(blur=10)),
    ], dict(ground_y=1500, bed=(420, 1050))


# =============================================================================== BATHROOM
def bathroom(mood):
    """A bathroom: green wall tiles, white tub with feet, mirror over a pedestal sink, towel rail,
    small high window, bath mat. Actors stand y 1500-1750, z 1.0."""
    m = MOODS[mood]
    night = mood in NIGHT
    E = []
    back = (120, 260, 960, 1180)

    def room(cv):
        room_box(cv, back,
                 back_tex=tx.checker_tiles(840, 920, size=110, c1='#d8ece2', c2='#5a9a80', seed=12, gloss=True),
                 left_tex=tx.checker_tiles(1300, 1700, size=110, c1='#c8dcd2', c2='#4a8a70', seed=13, gloss=True),
                 right_tex=tx.checker_tiles(1300, 1700, size=110, c1='#c2d6cc', c2='#458a6e', seed=14, gloss=True),
                 floor_tex=tx.checker_tiles(1400, 1400, size=140, c1='#e8f0f4', c2='#7a9ab0', seed=15),
                 ceil_tex=tx.ceiling_tiles(1400, 1200, size=170, base='#f2f6f2'))
        # small high window with frosted glass
        cv.drawPath(rrect(430, 300, 220, 150, 6), fill('#f2ece0')); cv.drawPath(rrect(430, 300, 220, 150, 6), ink(4))
        cv.drawPath(rrect(446, 314, 188, 122, 4), fill('#cfe4f0' if not night else '#2a3a6a'))
        cv.drawLine(540, 314, 540, 436, stroke('#f2ece0', 8))
        cv.drawPath(path_poly([(446, 436), (560, 314), (600, 314), (486, 436)]), fill('#ffffff', 0.25))
        # mirror over the sink (right)
        cv.drawPath(rrect(700, 420, 220, 260, 8), fill('#c8a06a')); cv.drawPath(rrect(700, 420, 220, 260, 8), ink(4))
        cv.drawPath(rrect(716, 436, 188, 228, 4), fill('#bfe0f0'))
        cv.drawPath(path_poly([(716, 664), (830, 436), (870, 436), (756, 664)]), fill('#ffffff', 0.3))
        cv.drawLine(716, 550, 904, 550, stroke('#8ab0c8', 2))
        # pedestal sink under the mirror
        cv.drawPath(ellipse(810, 760, 110, 26), fill('#f8f8f4')); cv.drawPath(ellipse(810, 760, 26, 26), fill('#e8e4dc'))
        cv.drawPath(ellipse(810, 760, 110, 26), ink(3.5))
        tp = skia.Path(); tp.moveTo(810, 756); tp.lineTo(810, 700); tp.quadTo(810, 676, 836, 672); tp.lineTo(844, 688)
        cv.drawPath(tp, stroke('#c8ccd8', 10)); cv.drawPath(tp, ink(2.4))
        cv.drawPath(rrect(790, 780, 40, 220, 6), fill('#f8f8f4')); cv.drawPath(rrect(790, 780, 40, 220, 6), ink(3))
        cv.drawPath(ellipse(810, 1000, 70, 14), fill('#e8e4dc')); cv.drawPath(ellipse(810, 1000, 70, 14), ink(3))
        # the tub (left): white body, feet, faucet, bubbles
        cv.drawPath(rrect(150, 980, 480, 200, 40), fill('#f8f8f4')); cv.drawPath(rrect(150, 980, 480, 200, 40), ink(4.5))
        cv.drawPath(ellipse(390, 990, 230, 34), fill('#d8f0f8')); cv.drawPath(ellipse(390, 990, 230, 34), ink(3))
        for k, (bx_, by_, br) in enumerate(((260, 985, 16), (330, 975, 12), (420, 988, 18), (500, 978, 11), (570, 990, 14))):
            cv.drawCircle(bx_, by_, br, fill('#ffffff', 0.85)); cv.drawCircle(bx_, by_, br, ink(2))
        for fx_ in (190, 590):
            cv.drawPath(ellipse(fx_, 1180, 26, 12), fill('#8a6a3a')); cv.drawPath(ellipse(fx_, 1180, 26, 12), ink(3))
        tp2 = skia.Path(); tp2.moveTo(200, 980); tp2.lineTo(200, 900); tp2.quadTo(200, 872, 232, 868); tp2.lineTo(240, 884)
        cv.drawPath(tp2, stroke('#c8ccd8', 12)); cv.drawPath(tp2, ink(2.6))
        cv.drawCircle(180, 950, 10, fill('#e6c25a')); cv.drawCircle(180, 950, 10, ink(2.4))
        # towel rail + striped towel (left wall)
        cv.drawLine(150, 700, 330, 700, stroke('#c8ccd8', 8)); cv.drawLine(150, 700, 330, 700, ink(2.5))
        cv.drawPath(rrect(180, 700, 120, 190, 6), fill('#f4f0e8')); cv.drawPath(rrect(180, 700, 120, 190, 6), ink(3.5))
        for k in range(3):
            cv.drawRect(skia.Rect.MakeXYWH(180, 730 + k * 50, 120, 16), fill('#c8343c'))
        # bath mat in front of the tub
        cv.drawPath(rrect(260, 1330, 320, 120, 10), fill('#e8a83a')); cv.drawPath(rrect(260, 1330, 320, 120, 10), ink(3))
        for k in range(4):
            cv.drawLine(280 + k * 70, 1330, 280 + k * 70, 1450, stroke('#f2e6c8', 4))

    def lights_room(cv, mm):
        sk.draw_emitters(cv, E, mm, night)

    def near(cv):
        # blurred towel hanging at the near edge
        cv.drawPath(rrect(900, 1500, 260, 900, 20), fill('#3a6ab0')); cv.drawPath(rrect(900, 1500, 260, 900, 20), ink(5))
        for k in range(3):
            cv.drawRect(skia.Rect.MakeXYWH(900, 1600 + k * 180, 260, 30), fill('#f4f0e8'))

    return [
        ('room', 1.4, room, dict(lights=lights_room)),
        ('near', 0.6, near, dict(blur=10)),
    ], dict(ground_y=1500, tub=(500, 1100))


# =============================================================================== FRONT-DOOR ENTRY
def front_door(mood, door_open=False, birds=None):
    """The front-door entry: wooden walls, red/white checkered floor, the front door with a glass
    pane, coat hooks with coats, doormat, potted plant. Actors stand y 1500-1750, z 1.0.
    set_args {"door_open": true} swings the door open (warm light spills out, no lock visible)."""
    m = MOODS[mood]
    night = mood in NIGHT
    E = []
    back = (200, 260, 880, 1200)

    def room(cv):
        room_box(cv, back,
                 back_tex=tx.wood_planks(680, 940, plank=110, base='#a8703a', vertical=True, seed=21, nails=False),
                 left_tex=tx.wood_planks(1300, 1700, plank=110, base='#96602e', vertical=True, seed=22, nails=False),
                 right_tex=tx.wood_planks(1300, 1700, plank=110, base='#8a5526', vertical=True, seed=23, nails=False),
                 floor_tex=tx.checker_tiles(1400, 1400, size=160, c1='#e8e0d0', c2='#c8343c', seed=24),
                 ceil_tex=tx.ceiling_tiles(1400, 1200, size=170, base='#e8dcc0'))
        # the front door, centre of the back wall (glass glows at night)
        if door_open:
            # open doorway: warm evening light spills in, the leaf swung inward — no lock, no knob
            cv.drawPath(rrect(408, 408, 264, 804, 3), fill('#f2ece0')); cv.drawPath(rrect(408, 408, 264, 804, 3), ink(4))
            cv.drawPath(rrect(420, 420, 240, 780, 3), fill('#f2c860'))
            cv.save(); cv.clipPath(rrect(420, 420, 240, 780, 3), doAntiAlias=True)
            cv.drawPath(path_smooth([(420, 1200), (660, 1200), (660, 700), (540, 420), (420, 560)]), fill('#e8a040', 0.55))
            cv.drawPath(ellipse(540, 480, 60, 60), fill('#f8e8b0'))
            cv.restore()
            cv.drawPath(rrect(420, 420, 240, 780, 3), ink(3.5))
            leaf = path_poly([(420, 420), (300, 470), (300, 1170), (420, 1200)])
            cv.drawPath(leaf, fill('#7a3a2e')); cv.drawPath(leaf, ink(3.5))
            cv.drawPath(path_poly([(330, 480), (400, 450), (400, 1150), (330, 1140)]), fill(shade('#7a3a2e', -0.15)))
        else:
            sk.door(cv, 420, 420, 240, 780, col='#7a3a2e', frame='#f2ece0', knob='#e6c25a', glass=True, E=E, lit=night)
        # doormat in front of the door
        cv.drawPath(rrect(400, 1260, 280, 90, 8), fill('#8a5a3a')); cv.drawPath(rrect(400, 1260, 280, 90, 8), ink(3.5))
        draw_text(cv, 'WELCOME', 540, 1310, 34, '#f2e6c8')
        # coat hooks + two coats and a hat on the left wall
        cv.drawLine(230, 620, 380, 620, stroke('#5a3a2a', 8))
        for k, (hx_, hc) in enumerate(((260, '#c8343c'), (330, '#3a6ab0'))):
            cv.drawCircle(hx_, 620, 7, fill('#e6c25a')); cv.drawCircle(hx_, 620, 7, ink(2.2))
            coat = path_smooth([(hx_ - 34, 640), (hx_ + 34, 640), (hx_ + 44, 900), (hx_ - 44, 900)])
            cv.drawPath(coat, fill(hc)); cv.drawPath(coat, ink(3.5))
            cv.drawPath(path_smooth([(hx_ - 20, 640), (hx_, 664), (hx_ + 20, 640)], close=False), ink(3))
        hat = path_smooth([(395, 640), (395, 610), (430, 596), (465, 610), (465, 640)])
        cv.drawPath(hat, fill('#2f6a4a')); cv.drawPath(hat, ink(3))
        cv.drawPath(ellipse(430, 642, 46, 10), fill('#2f6a4a')); cv.drawPath(ellipse(430, 642, 46, 10), ink(3))
        # framed picture + potted plant on the right
        sk.frame_pic(cv, 700, 480, 130, 160, col='#7a4a2a')
        sk.plant_pot(cv, 800, 1180, s=1.3, col='#c8603a', leaf='#3f8a46', seed=5)
        # a small key hook board
        cv.drawPath(rrect(700, 700, 130, 110, 6), fill('#8a5a3a')); cv.drawPath(rrect(700, 700, 130, 110, 6), ink(3))
        for k in range(3):
            cv.drawCircle(730 + k * 35, 740, 6, fill('#e6c25a')); cv.drawCircle(730 + k * 35, 740, 6, ink(2))
            cv.drawPath(path_poly([(730 + k * 35 - 8, 748), (730 + k * 35 + 8, 748), (730 + k * 35, 772)]), fill('#c8ccd8'))
        for (bx, by, bs, bc, bd) in (birds or []):
            pr.bird(cv, bx, by, s=bs, col=bc, dir=bd)

    def lights_room(cv, mm):
        sk.draw_emitters(cv, [e for e in E if e['kind'] == 'window'], mm, night)

    def near(cv):
        # blurred shoe rack with shoes at the near edge
        cv.drawPath(rrect(-200, 1900, 700, 160, 10), fill('#7a4a2a')); cv.drawPath(rrect(-200, 1900, 700, 160, 10), ink(4))
        for k, sc_ in enumerate(('#c8343c', '#3a6ab0', '#2f9a5a')):
            sh = path_smooth([(20 + k * 150, 1890), (120 + k * 150, 1890), (130 + k * 150, 1840), (30 + k * 150, 1840)])
            cv.drawPath(sh, fill(sc_)); cv.drawPath(sh, ink(3.5))

    return [
        ('room', 1.4, room, dict(lights=lights_room)),
        ('near', 0.6, near, dict(blur=10)),
    ], dict(ground_y=1500, door=(540, 800))


# =============================================================================== MAIN STREET
def main_street(mood):
    """The town's main street: cobblestones, brick shopfronts both sides (bakery with a striped awning,
    bookshop, cafe, toy shop), a big round tree, lamp posts, a parked car, a suspension bridge far away.
    Actors stand y 1500-1850 on the cobbles, z 1.0."""
    m = MOODS[mood]
    night = mood in NIGHT
    vx, h0 = 540, 900
    G = Ground(vx, h0, 1.45)
    E = {}
    r = rng(17)

    cobble = tx.checker_tiles(600, 600, size=70, c1='#8a8496', c2='#6a6478', seed=18, gloss=False)
    walk = tx.checker_tiles(600, 600, size=100, c1='#b8b0c0', c2='#a8a0b8', seed=19, gloss=False)
    tiles = [(cobble, 2.4, 2.4, (-2.9, 2.9), {}), (walk, 2.4, 2.4, (-5.4, -2.9), {}), (walk, 2.4, 2.4, (2.9, 5.4), {})]
    objs = []

    def shopfront(cv, X, Z, wall, awn, sign, win_col, seed):
        """One shop face at world (X, Z): brick wall, door, lit window, striped awning, sign board."""
        x, y = G.proj(X, Z)
        s = G.scale(Z)
        w, h = 6.0 * s, 4.4 * s
        Ek = E.setdefault(Z, [])
        brick = tx.bricks(720, 720, bw=120, bh=60, base=wall, mortar='#c9a88a', seed=seed, ink_a=0.35)
        cv.drawImageRect(brick, skia.Rect.MakeXYWH(0, 0, 720, 720), skia.Rect.MakeXYWH(x - w / 2, y - h, w, h))
        cv.drawRect(skia.Rect.MakeXYWH(x - w / 2, y - h, w, h), ink(max(1.5, 3.2 * s / 100)))
        # shop window (lit at night) + door
        wx_, wy_, ww, wh = x - w * 0.32, y - h * 0.62, w * 0.34, h * 0.4
        cv.drawPath(rrect(wx_, wy_, ww, wh, 4), fill(win_col if not night else '#ffd890'))
        cv.drawPath(rrect(wx_, wy_, ww, wh, 4), ink(3))
        cv.drawLine(wx_ + ww / 2, wy_, wx_ + ww / 2, wy_ + wh, stroke('#f2ece0', 4))
        if night:
            Ek.append(dict(kind='window', rect=(wx_, wy_, ww, wh)))
        dx, dw, dh = x + w * 0.12, w * 0.2, h * 0.55
        cv.drawPath(rrect(dx, y - dh, dw, dh, 4), fill('#7a3a2e')); cv.drawPath(rrect(dx, y - dh, dw, dh, 4), ink(3))
        cv.drawCircle(dx + dw * 0.8, y - dh * 0.45, max(3, s * 0.02), fill('#e6c25a'))
        # striped awning over the window
        ax0, ay0, aw_, ah = x - w * 0.42, y - h * 0.68, w * 0.5, h * 0.16
        for k in range(6):
            cv.drawRect(skia.Rect.MakeXYWH(ax0 + k * aw_ / 6, ay0, aw_ / 6, ah), fill(awn if k % 2 == 0 else '#f4f0e8'))
        cv.drawPath(rrect(ax0, ay0, aw_, ah, 4), ink(2.6))
        # sign board above
        pr.sign_board(cv, x, y - h - 0.35 * s, sign, s=max(0.3, s / 700), col='#2f4a3a', txt='#f2c640', post=False)

    shops = [(-6.2, 8.0, '#a86048', '#c8343c', 'BAKERY', '#f2d8a0', 21),
             (6.2, 12.0, '#8a6a9a', '#3a6ab0', 'BOOKS', '#bfe0f0', 22),
             (-6.2, 20.0, '#7a8a5a', '#2f9a5a', 'CAFE', '#f8e8a0', 23),
             (6.2, 30.0, '#b0785a', '#e8a83a', 'TOYS', '#f4a0c8', 24),
             (-6.2, 34.0, '#6a7a8a', '#c8343c', 'FLOWERS', '#f8e8a0', 25),
             (6.2, 48.0, '#9a8a6a', '#3a6ab0', 'BAKERY', '#f2d8a0', 26)]
    for (X, Z, wall, awn, sign, wc, sd) in shops:
        objs.append((Z, lambda cv, X=X, Z=Z, wall=wall, awn=awn, sign=sign, wc=wc, sd=sd:
                     shopfront(cv, X, Z, wall, awn, sign, wc, sd)))

    def big_tree(cv, X= -4.8, Z=11.0):
        x, y = G.proj(X, Z)
        sk.tree(cv, x, y, 3.4 * G.scale(Z), col='#4f9a3c', seed=7)
    objs.append((11.0, big_tree))

    def parked_car(cv, X=2.1, Z=7.5):
        x, y = G.proj(X, Z)
        s = G.scale(Z)
        body = path_smooth([(x - 1.1 * s, y), (x - 1.05 * s, y - 0.55 * s), (x - 0.6 * s, y - 0.85 * s),
                            (x + 0.5 * s, y - 0.85 * s), (x + 1.05 * s, y - 0.5 * s), (x + 1.1 * s, y)])
        cv.drawPath(body, fill('#c8343c')); cv.drawPath(body, ink(max(2, 3 * s / 100)))
        cv.drawPath(path_smooth([(x - 0.5 * s, y - 0.78 * s), (x + 0.42 * s, y - 0.78 * s),
                                 (x + 0.55 * s, y - 0.52 * s), (x - 0.55 * s, y - 0.52 * s)]), fill('#bfe0f0'))
        cv.drawPath(path_smooth([(x - 0.5 * s, y - 0.78 * s), (x + 0.42 * s, y - 0.78 * s),
                                 (x + 0.55 * s, y - 0.52 * s), (x - 0.55 * s, y - 0.52 * s)]), ink(2))
        for wx_ in (-0.62, 0.62):
            cv.drawCircle(x + wx_ * s, y - 0.05 * s, 0.24 * s, fill('#2a2232')); cv.drawCircle(x + wx_ * s, y - 0.05 * s, 0.24 * s, ink(2.5))
            cv.drawCircle(x + wx_ * s, y - 0.05 * s, 0.1 * s, fill('#c8ccd8'))
        cv.drawCircle(x + 1.02 * s, y - 0.3 * s, 0.07 * s, fill('#fff4c0'))
    objs.append((7.5, parked_car))

    for k, Z in enumerate((4.0, 14.0, 26.0, 42.0)):
        sgn = 1 if k % 2 == 0 else -1
        objs.append((Z, lambda cv, Z=Z, sgn=sgn: sk.lamp_post(cv, *G.proj(sgn * 3.3, Z), 3.2 * G.scale(Z),
                                                             E=E.setdefault(Z, []), scale=G.scale(Z) / 230, lit=night)))

    def far_extra(cv):
        # suspension bridge across the horizon + distant rooftops
        by = h0 + 6
        cv.drawLine(-600, by, 1700, by, stroke('#6a4a5a', 10))
        for tx_ in (-80, 1180):
            cv.drawPath(rrect(tx_, by - 130, 26, 130, 4), fill('#8a5a6a')); cv.drawPath(rrect(tx_, by - 130, 26, 130, 4), ink(2.4))
        cv.drawPath(path_poly([(-80, by - 130), (590, by + 26), (1180, by - 130)], close=False), stroke('#6a4a5a', 4))
        for k in range(9):
            fx_ = -80 + k * 157
            cv.drawLine(fx_, by - 130 + abs(fx_ - 550) / 550 * 110, fx_, by, stroke('#6a4a5a', 2.4))
        for k in range(5):
            rx_ = 150 + k * 260
            cv.drawPath(path_poly([(rx_, by - 4), (rx_ + 130, by - 4), (rx_ + 65, by - 60)]), fill(shade('#5b5f8a', -0.1 * k)))
            cv.drawPath(path_poly([(rx_, by - 4), (rx_ + 130, by - 4), (rx_ + 65, by - 60)]), ink(2.2))

    bands = [('ground', 1.0, 0.35, 4.2), ('mid', 3.0, 3.8, 30.0), ('far', 10.0, 26.0, 900.0)]

    def lights(name):
        def f(cv, mm):
            for Z, lst in E.items():
                sk.draw_emitters(cv, lst, mm, night)
            if name == 'mid' and not night:
                god_rays(cv, (1250, 60), 125, 40, 2400, n=7, col=mm['key'], a=0.13)
        return f

    layers = [('sky', 30.0, _sky_band(G, m, seed=9, clouds=6, cloud_band=(-450, 560), cloud_scale=1.2,
                                       sun=(1150, 180, 70) if not night else None,
                                       moon=(840, 160, 60) if night else None, stars=140 if night else 0),
               dict(grade=False))]
    for name, pz, z0, z1 in bands:
        ob = list(objs)
        if name == 'far':
            ob.append((899.0, far_extra))
        layers.append((name, pz, _band_painter(G, tiles, ob, z0, z1, fog=('#e8d8c0', 0.3, 220)), dict(lights=lights(name))))

    def near(cv):
        sk.crate(cv, 60, 1980, 260, 200, col='#b07a45')
        sk.foliage(cv, 1020, 2050, 220, '#3f8a46', seed=4)
    layers.append(('near', 0.55, near, dict(blur=9)))
    return layers, dict(ground=G, ground_y=1600, h0=h0, vx=vx)


# =============================================================================== TOWN AERIAL (dusk)
def town_aerial(mood):
    """The whole town from above at dusk: purple-orange sky, low sun, green hills, a winding river,
    rows of small houses with lit windows, a market square. Best in sunset/night/dawn.
    Small figures stand in the square; use scale ~0.3."""
    m = MOODS[mood]
    night = mood in NIGHT
    E = []
    cx, cy = 540, 960

    def aerial(cv):
        # dusk sky
        p = skia.Paint(AntiAlias=True)
        p.setShader(lin_grad((0, -700), (0, 500), [argb((58, 42, 110)), argb((150, 80, 130)), argb((240, 150, 90))],
                             [0, 0.55, 1]))
        cv.drawRect(skia.Rect.MakeLTRB(-600, -700, 1700, 500), p)
        r = rng(19)
        for _ in range(90):
            cv.drawCircle(r.uniform(-500, 1600), r.uniform(-650, 300), r.uniform(1.5, 3.5), fill('#ffffff', r.uniform(0.3, 0.9)))
        cv.drawCircle(880, 240, 64, fill('#f8c860')); cv.drawCircle(880, 240, 64, ink(3))
        cv.drawCircle(880, 240, 150, fill('#f8c860', 0.25))
        # ground below the horizon (everything under the sky is town land)
        cv.drawRect(skia.Rect.MakeLTRB(-600, 480, 1700, 2500), fill('#3f7a4a'))
        # green hills
        sk.hills(cv, 520, -600, 1700, 120, '#3f7a4a', seed=8, wav=300)
        sk.hills(cv, 560, -600, 1700, 70, '#2f6a3e', seed=9, wav=240)
        # winding river
        river = path_smooth([(-500, 700), (-100, 900), (300, 1100), (650, 1350), (1000, 1500), (1400, 1750), (1700, 1900)], close=False)
        cv.drawPath(river, stroke('#c8b48a', 130)); cv.drawPath(river, stroke('#3a7ac0', 100))
        cv.drawPath(river, stroke('#7ab8e8', 40, 0.6))
        # rows of little houses with lit windows
        roofs = ['#c8402e', '#3f5fb8', '#2f8a7a', '#d87a2a', '#6a4ab0']
        walls = ['#f2e0c0', '#e8c87a', '#c8a0c8', '#a8c8a0', '#f0e0c0']
        k = 0
        for row, y in enumerate((700, 850, 1000, 1150, 1300, 1450, 1600, 1750)):
            for x in range(-100, 1300, 190):
                if abs(x - 300 - (y - 700) * 0.5) < 120 and y > 900:      # keep the river clear
                    continue
                xx = x + (row % 2) * 60 + r.uniform(-14, 14)
                hw, hd = 86, 64
                cv.drawPath(rrect(xx - hw / 2, y - hd / 2, hw, hd, 6), fill(walls[k % len(walls)]))
                cv.drawPath(rrect(xx - hw / 2, y - hd / 2, hw, hd, 6), ink(2.2))
                cv.drawPath(path_poly([(xx - hw / 2 - 8, y - hd / 2 + 8), (xx, y - hd / 2 - 34), (xx + hw / 2 + 8, y - hd / 2 + 8)]),
                            fill(roofs[k % len(roofs)]))
                cv.drawPath(path_poly([(xx - hw / 2 - 8, y - hd / 2 + 8), (xx, y - hd / 2 - 34), (xx + hw / 2 + 8, y - hd / 2 + 8)]), ink(2))
                wy_ = y - 4
                cv.drawRect(skia.Rect.MakeXYWH(xx - 22, wy_, 18, 14), fill('#ffd890'))
                cv.drawRect(skia.Rect.MakeXYWH(xx + 6, wy_, 18, 14), fill('#ffd890'))
                E.append(dict(kind='lamp', pos=(xx, wy_), r=70, lit=True, ground=None))
                k += 1
        # market square with striped stalls
        sq = (380, 1500, 760, 1750)
        cv.drawRect(skia.Rect.MakeLTRB(*sq), fill('#d8ccb8')); cv.drawRect(skia.Rect.MakeLTRB(*sq), ink(3))
        for k, (sx_, col) in enumerate(((440, '#c8343c'), (560, '#3f6ac8'), (680, '#2f8a6a'))):
            cv.drawRect(skia.Rect.MakeXYWH(sx_, 1560, 70, 50), fill(col)); cv.drawRect(skia.Rect.MakeXYWH(sx_, 1560, 70, 50), ink(2.4))
            cv.drawRect(skia.Rect.MakeXYWH(sx_, 1560, 70, 14), fill('#f4f0e8'))
        # trees
        for (tx_, ty_) in ((120, 900), (980, 800), (1120, 1400), (180, 1650)):
            sk.foliage(cv, tx_, ty_, 54, '#2f6a3e', seed=int(tx_ + ty_))
        # a little bridge over the river
        cv.drawPath(path_poly([(620, 1330), (700, 1330), (700, 1420), (620, 1420)]), fill('#b07a45'))
        cv.drawPath(path_poly([(620, 1330), (700, 1330), (700, 1420), (620, 1420)]), ink(2.6))

    def lights_aerial(cv, mm):
        for e in E:
            halo(cv, *e['pos'], e['r'], mm['key'], 0.35)
        god_rays(cv, (880, 240), 60, 40, 1200, n=6, col=mm['key'], a=0.16)

    def near(cv):
        sk.foliage(cv, 60, 2200, 260, '#2a5a34', seed=11)
        sk.foliage(cv, 1020, 2250, 280, '#2a5a34', seed=12)

    return [
        ('aerial', 1.0, aerial, dict(lights=lights_aerial)),
        ('near', 0.55, near, dict(blur=10)),
    ], dict(center=(cx, cy))


# =============================================================================== HOUSE EXTERIOR / GARDEN
def house_exterior(mood, line_x=None):
    """A house from the front garden: orange roof, cream walls, lawn, stone path, picket fence,
    flower beds, a big tree. Actors stand on the path/lawn, y 1500-1850, z 1.0.
    set_args {"line_x": <set px>} adds the erasing red line (void on its right)."""
    m = MOODS[mood]
    night = mood in NIGHT
    vx, h0 = 540, 880
    G = Ground(vx, h0, 1.45)
    E = {}
    r = rng(23)
    tiles = [(tx.grass(800, 800, base='#4f9a3c', seed=24, density=0.8), 4.0, 4.0, (-400, 400), {})]
    objs = []

    def house_main(cv):
        x, y = G.proj(0.0, 9.0)
        s = G.scale(9.0)
        sk.house(cv, x - 3.75 * s, y, 7.5 * s, 4.6 * s, wall='#f2e0c0', roof='#e8703a', door_col='#8a3a3a',
                 seed=13, E=E.setdefault(9.0, []), lit=night, side=0.3, curtain='#c8343c')
    objs.append((9.0, house_main))

    def neighbours(cv):
        for (X, Z, wall, roof) in ((-14.0, 16.0, '#9fc3c8', '#4f5a8a'), (15.0, 20.0, '#e8c87a', '#c8402e')):
            x, y = G.proj(X, Z)
            s = G.scale(Z)
            sk.house(cv, x - 3.0 * s, y, 6.0 * s, 3.8 * s, wall=wall, roof=roof, door_col='#7a3a2e', seed=int(X * 3 + Z),
                     E=E.setdefault(Z, []), lit=night, side=0.3)
    objs.append((20.0, neighbours))

    def big_tree(cv):
        x, y = G.proj(-5.2, 7.0)
        sk.tree(cv, x, y, 3.6 * G.scale(7.0), col='#4f9a3c', seed=15)
        # soft tree shadow on the lawn
        cv.drawPath(ellipse(x + 1.2 * G.scale(7.0), y + 30, 2.4 * G.scale(7.0), 0.35 * G.scale(7.0)),
                    fill(m['shadow'], 0.3))
    objs.append((7.0, big_tree))

    def fence_and_path(cv):
        # picket fence across the front at Z=4, with a gap for the path
        for (x0, x1) in ((-9.0, -0.9), (0.9, 9.0)):
            pts = []
            X = x0
            while X <= x1:
                px, py = G.proj(X, 4.0)
                pts.append((px, py, G.scale(4.0) / 1000))
                X += 0.8
            # draw pickets manually along the projected line
            for (px, py, ss) in pts:
                pk = path_poly([(px - 8 * ss * 10, py), (px - 8 * ss * 10, py - 110 * ss * 10),
                                (px, py - 126 * ss * 10), (px + 8 * ss * 10, py - 110 * ss * 10), (px + 8 * ss * 10, py)])
                cv.drawPath(pk, fill('#f2ece0')); cv.drawPath(pk, ink(max(1.2, 2.4 * ss * 10)))
            for hh in (0.35, 0.7):
                line_pts = [(px, py - hh * 110 * ss * 10) for (px, py, ss) in pts]
                cv.drawPath(path_poly(line_pts, close=False), stroke('#d8d0c0', max(2, 5 * G.scale(4.0) / 300)))
        # stone path from the fence gap to the door
        for k in range(7):
            Z = 3.6 + k * 0.9
            x, y = G.proj(0.0, Z)
            s = G.scale(Z)
            cv.drawPath(ellipse(x, y, 0.55 * s, 0.2 * s), fill('#d8ccb8')); cv.drawPath(ellipse(x, y, 0.55 * s, 0.2 * s), ink(2.4))
        # flower beds along the path
        for sgn in (-1, 1):
            for k in range(6):
                Z = 4.2 + k * 0.8
                x, y = G.proj(sgn * (1.1 + r.uniform(-0.2, 0.2)), Z)
                s = G.scale(Z)
                for j, fc in enumerate(('#e8703a', '#f2c640', '#c8343c', '#e87a9a')):
                    cv.drawCircle(x + (j - 1.5) * 0.16 * s, y - 0.1 * s + (j % 2) * 0.06 * s, 0.09 * s, fill(fc))
                cv.drawCircle(x, y, 0.05 * s, fill('#2f6a3e'))
    objs.append((4.0, fence_and_path))

    def far_extra(cv):
        sk.hills(cv, h0 + 14, -600, 1700, 40, mix(m['fog'], '#4f9a3c', 0.5), seed=6, wav=280)

    bands = [('ground', 1.0, 0.35, 4.2), ('mid', 3.0, 3.8, 30.0), ('far', 10.0, 26.0, 900.0)]

    def lights(name):
        def f(cv, mm):
            for Z, lst in E.items():
                sk.draw_emitters(cv, lst, mm, night)
            if name == 'mid' and not night:
                god_rays(cv, (1150, 120), 120, 40, 2200, n=6, col=mm['key'], a=0.12)
        return f

    layers = [('sky', 30.0, _sky_band(G, m, seed=10, clouds=7, cloud_band=(-450, 560), cloud_scale=1.3,
                                       sun=(1150, 160, 70) if not night else None,
                                       moon=(840, 160, 60) if night else None, stars=140 if night else 0),
               dict(grade=False))]
    for name, pz, z0, z1 in bands:
        ob = list(objs)
        if name == 'far':
            ob.append((899.0, far_extra))
        layers.append((name, pz, _band_painter(G, tiles, ob, z0, z1, fog=('#dce8c8', 0.3, 220)), dict(lights=lights(name))))

    def near(cv):
        sk.foliage(cv, 80, 2150, 240, '#3f8a46', seed=16)
        for k, fc in enumerate(('#e8703a', '#f2c640', '#c8343c')):
            cv.drawCircle(900 + k * 70, 2080 + (k % 2) * 40, 26, fill(fc))
            cv.drawCircle(900 + k * 70, 2080 + (k % 2) * 40, 26, ink(3))
    layers.append(('near', 0.55, near, dict(blur=9)))
    if line_x is not None:
        layers.append(red_line_layer(line_x))
    return layers, dict(ground=G, ground_y=1600, h0=h0, vx=vx)


# =============================================================================== MOON SURFACE
def moon_surface(mood):
    """The Moon: black starry sky with a big blue Earth, grey cratered ground, distant grey hills,
    a wooden fence and a planted flag. Actors stand y 1500-1850, z 1.0."""
    m = MOODS[mood]
    night = mood in NIGHT
    vx, h0 = 540, 880
    G = Ground(vx, h0, 1.45)
    r = rng(29)
    tiles = [(tx.gravel(800, 800, palette=('#8d8f96', '#a7a9ae', '#6f7178', '#bfc0c2', '#5d5f66'), seed=30), 4.0, 4.0, (-400, 400), {})]
    objs = []

    def craters(cv):
        for (X, Z, cr) in ((-2.5, 6.0, 0.9), (1.8, 9.0, 1.3), (-4.0, 14.0, 1.6), (3.5, 18.0, 1.1), (0.5, 26.0, 2.0), (-1.5, 40.0, 2.6)):
            x, y = G.proj(X, Z)
            s = G.scale(Z)
            cv.drawPath(ellipse(x, y, cr * s, cr * s * 0.32), fill('#5d5f66'))
            cv.drawPath(ellipse(x, y - cr * s * 0.08, cr * s * 0.85, cr * s * 0.24), fill('#7a7c84'))
            cv.drawPath(ellipse(x, y, cr * s, cr * s * 0.32), ink(max(1.5, 2.6 * s / 100)))
    objs.append((40.0, craters))

    def fence_and_flag(cv):
        pts = []
        for k in range(6):
            X = -3.0 + k * 1.2
            px, py = G.proj(X, 12.0)
            pts.append((px, py, G.scale(12.0) / 1000))
        sk.post_fence(cv, pts, 1.1, col='#9a8a7a', rails=2)
        x, y = G.proj(2.2, 6.0)
        s = G.scale(6.0)
        cv.drawLine(x, y, x, y - 2.2 * s, stroke('#c8ccd8', max(2, 0.06 * s)))
        fl = path_poly([(x, y - 2.2 * s), (x + 0.9 * s, y - 1.95 * s), (x, y - 1.7 * s)])
        cv.drawPath(fl, fill('#c8343c')); cv.drawPath(fl, ink(2.6))
        cv.drawCircle(x, y - 2.25 * s, 0.08 * s, fill('#e6c25a'))
    objs.append((12.0, fence_and_flag))

    def far_extra(cv):
        sk.hills(cv, h0 + 14, -600, 1700, 50, '#6f7178', seed=7, wav=300)
        sk.hills(cv, h0 + 20, -600, 1700, 30, '#5d5f66', seed=8, wav=220)

    bands = [('ground', 1.0, 0.35, 4.2), ('mid', 3.0, 3.8, 30.0), ('far', 10.0, 26.0, 900.0)]

    def sky_moon(cv):
        cv.drawRect(skia.Rect.MakeLTRB(-700, -800, 1800, h0 + 40), fill('#0a0a1e'))
        rr = rng(31)
        for _ in range(220):
            cv.drawCircle(rr.uniform(-600, 1700), rr.uniform(-750, h0), rr.uniform(1.5, 4), fill('#ffffff', rr.uniform(0.4, 1.0)))
        pr.planet_kind(cv, 860, 300, 130, 'earth', seed=2)
        cv.drawCircle(860, 300, 130, ink(3))
        cv.drawCircle(860, 300, 200, fill('#7ab8e8', 0.12))

    layers = [('sky', 30.0, sky_moon, dict(grade=False))]
    for name, pz, z0, z1 in bands:
        ob = list(objs)
        if name == 'far':
            ob.append((899.0, far_extra))
        layers.append((name, pz, _band_painter(G, tiles, ob, z0, z1, fog=('#3a3a52', 0.3, 220)), dict()))

    def near(cv):
        sk.rock(cv, 90, 2150, 420, col='#7a7c84', seed=32)
        sk.rock(cv, 1000, 2200, 520, col='#6f7178', seed=33)
    layers.append(('near', 0.55, near, dict(blur=9)))
    return layers, dict(ground=G, ground_y=1600, h0=h0, vx=vx)


# =============================================================================== SCHOOL CLASSROOM (bright, English)
def school_classroom(mood, board='Welcome!', birds=None):
    """A bright modern classroom: whiteboard with English marker writing (set_args {"board": "..."}),
    rows of desks, teacher's desk, big sunny windows, alphabet and number posters, wall clock.
    Teachers stand x 500-850 y 1300-1360 scale 0.85; students y 1700-1900 scale 1.0."""
    m = MOODS[mood]
    night = mood in NIGHT
    E = []
    back = (40, 260, 1040, 1230)

    def room(cv):
        wall_t = surface(1000, 970, '#f2ecd8')
        wc = wall_t.getCanvas()
        wc.drawImage(tx.wallpaper(1000, 970, base='#f2ecd8', motif='#e0d2b2', stripe='#f8f2e2', step=90), 0, 0)
        wc.drawRect(skia.Rect.MakeXYWH(0, 640, 1000, 330), fill('#b8d8c0'))
        wc.drawRect(skia.Rect.MakeXYWH(0, 630, 1000, 14), fill('#8ab89a'))
        room_box(cv, back, back_tex=wall_t.makeImageSnapshot(),
                 left_tex=tx.wallpaper(1300, 1700, base='#efe6d0', motif='#ddd0b2', stripe='#f6f0e0', step=90),
                 right_tex=tx.wallpaper(1300, 1700, base='#e8dfc8', motif='#d5c6a8', stripe='#f0e6d0', step=90),
                 floor_tex=tx.wood_planks(1400, 1400, plank=130, base='#d8b48a', seed=34, nails=False),
                 ceil_tex=tx.ceiling_tiles(1400, 1200, size=170, base='#f6f2e8'))
        # whiteboard with English marker writing
        cv.drawPath(rrect(150, 380, 780, 420, 8), fill('#c8ccd8')); cv.drawPath(rrect(150, 380, 780, 420, 8), ink(4))
        cv.drawPath(rrect(170, 398, 740, 384, 4), fill('#ffffff'))
        draw_text(cv, board, 540, 540, 92, '#2a4a9a')
        cv.drawLine(320, 580, 760, 580, stroke('#c8343c', 4, 0.8))
        draw_text(cv, '2 + 2 = 4', 540, 700, 64, '#2f9a5a')
        cv.drawPath(rrect(170, 782, 740, 18, 3), fill('#9a7a5a')); cv.drawPath(rrect(170, 782, 740, 18, 3), ink(2.5))
        for k, mc in enumerate(('#2a4a9a', '#c8343c', '#2f6a2a')):
            cv.drawPath(rrect(240 + k * 44, 774, 30, 9, 3), fill(mc))
        sk.wall_clock(cv, 540, 320, 44)
        # alphabet + numbers posters, world map
        cv.drawPath(rrect(60, 870, 200, 150, 4), fill('#f4ecd8')); cv.drawPath(rrect(60, 870, 200, 150, 4), ink(3))
        draw_text(cv, 'A B C', 160, 940, 44, '#c8343c')
        draw_text(cv, '1 2 3', 160, 990, 40, '#3a6ab0')
        cv.drawPath(rrect(820, 870, 180, 150, 4), fill('#bfe0f0')); cv.drawPath(rrect(820, 870, 180, 150, 4), ink(3))
        for k in range(5):
            cv.drawPath(path_smooth([(840 + k * 30, 900 + (k % 2) * 20), (858 + k * 30, 920), (848 + k * 30, 960 - (k % 3) * 10)]), fill('#3f9a4c'))
        # windows on the right wall with sunlight
        q = [(1060, 420), (1260, 270), (1260, 940), (1060, 840)]
        cv.drawPath(path_poly(q), fill('#9cc4e8' if not night else '#1c2a6a')); cv.drawPath(path_poly(q), ink(4))
        cv.drawLine(1160, 345, 1160, 890, stroke('#f2ece0', 10))
        # teacher's desk
        cv.drawPath(rrect(330, 1000, 420, 240, 6), fill('#b07a45')); cv.drawPath(rrect(330, 1000, 420, 240, 6), ink(4))
        cv.drawPath(rrect(310, 980, 460, 30, 6), fill('#d8a860')); cv.drawPath(rrect(310, 980, 460, 30, 6), ink(4))
        cv.drawPath(rrect(400, 940, 90, 40, 4), fill('#3a6ab0')); cv.drawPath(rrect(400, 940, 90, 40, 4), ink(3))
        sk.plant_pot(cv, 680, 980, s=0.9)
        for (bx, by, bs, bc, bd) in (birds or []):
            pr.bird(cv, bx, by, s=bs, col=bc, dir=bd)

    def desks(cv):
        for row, (y, s) in enumerate(((1560, 0.8), (1820, 1.0))):
            for k, x in enumerate((-60, 620) if row == 0 else (-260, 760)):
                w, h = 460 * s, 60 * s
                cv.drawPath(path_poly([(x, y), (x + w, y), (x + w - 30 * s, y - 70 * s), (x + 30 * s, y - 70 * s)]), fill('#d8a860'))
                cv.drawPath(path_poly([(x, y), (x + w, y), (x + w - 30 * s, y - 70 * s), (x + 30 * s, y - 70 * s)]), ink(3.5))
                cv.drawPath(rrect(x, y, w, h, 4), fill('#a8703a')); cv.drawPath(rrect(x, y, w, h, 4), ink(3.5))
                for lx in (x + 20 * s, x + w - 36 * s):
                    cv.drawRect(skia.Rect.MakeXYWH(lx, y + h, 16 * s, 160 * s), fill('#5a5a6a')); cv.drawRect(skia.Rect.MakeXYWH(lx, y + h, 16 * s, 160 * s), ink(2.5))
                cv.drawPath(rrect(x + 80 * s, y - 60 * s, 90 * s, 50 * s, 4), fill(['#3a6ab0', '#e8a83a', '#2f9a5a', '#c8343c'][(row * 2 + k) % 4]))
                cv.drawPath(rrect(x + 80 * s, y - 60 * s, 90 * s, 50 * s, 4), ink(2.5))

    def lights(cv, mm):
        if not night:
            window_slash(cv, [(1060, 470), (1240, 360), (900, 1500), (520, 1500)], col=mm['key'], a=0.22)
        sk.draw_emitters(cv, E, mm, night)

    def near(cv):
        cv.drawPath(path_poly([(-500, 2240), (560, 2200), (640, 2600), (-500, 2600)]), fill('#d8a860'))
        cv.drawPath(path_poly([(-500, 2240), (560, 2200)], close=False), ink(5))
        cv.drawPath(rrect(20, 2120, 300, 90, 8), fill('#f4f0e6')); cv.drawPath(rrect(20, 2120, 300, 90, 8), ink(4))
        cv.drawLine(170, 2120, 170, 2210, ink(3))
        cv.drawPath(rrect(380, 2160, 220, 22, 10), fill('#e8a83a')); cv.drawPath(rrect(380, 2160, 220, 22, 10), ink(3))

    return [
        ('room', 1.6, room, dict(lights=lights)),
        ('desks', 1.05, desks, dict()),
        ('near', 0.6, near, dict(blur=12)),
    ], dict(ground_y=1500, board=(540, 590))


# =============================================================================== PARK
def park(mood, line_x=None, cakes=None):
    """A town park: lawn, a winding dirt path, a pond with lily pads, a wooden bench, a big round tree,
    swings, flower beds, a lamp post. Actors stand y 1500-1900, z 1.0.
    set_args {"line_x": <set px>} adds the erasing red line (void on its right)."""
    m = MOODS[mood]
    night = mood in NIGHT
    vx, h0 = 540, 880
    G = Ground(vx, h0, 1.45)
    E = {}
    r = rng(41)
    tiles = [(tx.grass(800, 800, base='#4f9a3c', seed=42, density=0.9), 4.0, 4.0, (-400, 400), {})]
    objs = []

    def big_tree(cv):
        x, y = G.proj(-3.8, 9.0)
        sk.tree(cv, x, y, 4.2 * G.scale(9.0), col='#4f9a3c', seed=43)
    objs.append((9.0, big_tree))

    def pond(cv):
        x, y = G.proj(3.2, 15.0)
        s = G.scale(15.0)
        cv.drawPath(ellipse(x, y, 2.2 * s, 0.7 * s), fill('#5aa0d8')); cv.drawPath(ellipse(x, y, 2.2 * s, 0.7 * s), ink(3))
        cv.drawPath(ellipse(x - 0.4 * s, y - 0.1 * s, 1.6 * s, 0.45 * s), fill('#7ab8e8', 0.6))
        for k, (lx_, ly_) in enumerate(((-0.9, -0.1), (0.3, 0.15), (1.0, -0.2), (-0.1, 0.25))):
            cv.drawPath(ellipse(x + lx_ * s, y + ly_ * s, 0.28 * s, 0.1 * s), fill('#3f9a4c'))
            cv.drawPath(ellipse(x + lx_ * s, y + ly_ * s, 0.28 * s, 0.1 * s), ink(2))
            cv.drawCircle(x + lx_ * s, y + ly_ * s - 0.12 * s, 0.09 * s, fill('#f2a0c8'))
    objs.append((15.0, pond))

    def bench(cv):
        x, y = G.proj(-2.4, 6.5)
        s = G.scale(6.5)
        for k in range(3):
            cv.drawPath(rrect(x - 0.9 * s, y - (0.75 + k * 0.22) * s, 1.8 * s, 0.16 * s, 4), fill('#b07a45'))
            cv.drawPath(rrect(x - 0.9 * s, y - (0.75 + k * 0.22) * s, 1.8 * s, 0.16 * s, 4), ink(2.6))
        cv.drawPath(rrect(x - 0.9 * s, y - 0.28 * s, 1.8 * s, 0.14 * s, 4), fill('#8a5a32'))
        for lx_ in (-0.75, 0.75):
            cv.drawRect(skia.Rect.MakeXYWH(x + lx_ * s - 0.05 * s, y - 0.28 * s, 0.1 * s, 0.28 * s), fill('#5a3a2a'))
    objs.append((6.5, bench))

    def swings(cv):
        x, y = G.proj(3.0, 8.5)
        s = G.scale(8.5)
        for sx_ in (-1, 1):
            cv.drawLine(x + sx_ * 1.1 * s, y, x + sx_ * 0.85 * s, y - 2.2 * s, stroke('#7a4a2a', max(3, 0.08 * s)))
        cv.drawLine(x - 1.1 * s, y - 2.2 * s, x + 1.1 * s, y - 2.2 * s, stroke('#7a4a2a', max(3, 0.1 * s)))
        for sx_ in (-0.55, 0.55):
            cv.drawLine(x + sx_ * s, y - 2.2 * s, x + sx_ * s - 0.08 * s, y - 0.9 * s, stroke('#3a3a4a', max(2, 0.04 * s)))
            cv.drawLine(x + sx_ * s, y - 2.2 * s, x + sx_ * s + 0.08 * s, y - 0.9 * s, stroke('#3a3a4a', max(2, 0.04 * s)))
            cv.drawPath(rrect(x + sx_ * s - 0.32 * s, y - 0.9 * s, 0.64 * s, 0.1 * s, 3), fill('#c8343c'))
    objs.append((8.5, swings))

    def path_and_flowers(cv):
        # winding dirt path from the near edge to the pond
        pts = []
        for k in range(9):
            Z = 3.0 + k * 1.6
            X = -0.8 + math.sin(k * 0.9) * 0.9
            pts.append(G.proj(X, Z))
        for (x, y), (x2, y2) in zip(pts[:-1], pts[1:]):
            cv.drawLine(x, y, x2, y2, stroke('#d8c8a0', 60))
        cv.drawPath(path_poly(pts, close=False), stroke('#c8b48a', 3, 0.5))
        # flower dots scattered on the lawn
        for k in range(40):
            X = r.choice([-1, 1]) * r.uniform(2.0, 12)
            Z = 2.5 * (1.12 ** r.uniform(0, 30))
            x, y = G.proj(X, Z)
            s = G.scale(Z)
            fc = r.choice(['#e8703a', '#f2c640', '#c8343c', '#e87a9a', '#f4f0e8'])
            cv.drawCircle(x, y - 0.06 * s, max(2, 0.07 * s), fill(fc))
    objs.append((15.0, path_and_flowers))

    def lamp(cv):
        x, y = G.proj(1.6, 5.0)
        sk.lamp_post(cv, x, y, 3.0 * G.scale(5.0), E=E.setdefault(5.0, []), scale=G.scale(5.0) / 230, lit=night)
    objs.append((5.0, lamp))

    def far_extra(cv):
        sk.hills(cv, h0 + 14, -600, 1700, 50, mix(m['fog'], '#4f9a3c', 0.5), seed=6, wav=280)
        for k in range(9):
            tx_ = -500 + k * 260
            sk.foliage(cv, tx_, h0 + 30, 90, '#3f7a3e', seed=50 + k)

    bands = [('ground', 1.0, 0.35, 4.2), ('mid', 3.0, 3.8, 30.0), ('far', 10.0, 26.0, 900.0)]

    def lights(name):
        def f(cv, mm):
            for Z, lst in E.items():
                sk.draw_emitters(cv, lst, mm, night)
            if name == 'mid' and not night:
                god_rays(cv, (1150, 120), 120, 40, 2200, n=6, col=mm['key'], a=0.12)
        return f

    layers = [('sky', 30.0, _sky_band(G, m, seed=12, clouds=7, cloud_band=(-450, 560), cloud_scale=1.3,
                                       sun=(1150, 160, 70) if not night else None,
                                       moon=(840, 160, 60) if night else None, stars=140 if night else 0),
               dict(grade=False))]
    for name, pz, z0, z1 in bands:
        ob = list(objs)
        if name == 'far':
            ob.append((899.0, far_extra))
        layers.append((name, pz, _band_painter(G, tiles, ob, z0, z1, fog=('#dce8c8', 0.3, 220)), dict(lights=lights(name))))

    def near(cv):
        sk.foliage(cv, 90, 2150, 240, '#3f8a46', seed=51)
        for k, fc in enumerate(('#e8703a', '#f2c640', '#c8343c', '#e87a9a')):
            cv.drawCircle(880 + k * 60, 2080 + (k % 2) * 40, 24, fill(fc))
            cv.drawCircle(880 + k * 60, 2080 + (k % 2) * 40, 24, ink(3))
    layers.append(('near', 0.55, near, dict(blur=9)))
    if cakes:
        def cakes_paint(cv, _cakes=cakes):
            for (cx_, cy_, cs, ca) in _cakes:
                pr.cake(cv, cx_, cy_, s=cs, angle=ca)
        # z=1.0: same depth as the ground+actors, so stable-sort keeps list order
        # (ground, cakes, actors) and the lawn no longer paints over the cakes.
        layers.append(('cakes', 1.0, cakes_paint, dict()))
    if line_x is not None:
        layers.append(red_line_layer(line_x))
    return layers, dict(ground=G, ground_y=1700, h0=h0, vx=vx)


# =============================================================================== MIRROR MAZE
def mirror_maze(mood, dark=False):
    """A fairground mirror maze at night: dark indigo hall, checkered floor, tall arched mirrors
    on the back and side walls, warm fair bulbs, a MIRROR MAZE sign. set_args {"dark": true} makes
    all the mirrors go near-black (the "mirrors went dark" beat). Actors stand y 1500-1750, z 1.0."""
    m = MOODS[mood]
    night = mood in NIGHT
    E = []
    back = (120, 260, 960, 1180)

    def mirror_panel(cv, x, y, w, h, silhouette=False):
        cv.drawPath(rrect(x - 10, y - 10, w + 20, h + 20, 70), fill('#8a6a2a'))
        cv.drawPath(rrect(x - 10, y - 10, w + 20, h + 20, 70), ink(4))
        p = skia.Paint(AntiAlias=True)
        p.setShader(lin_grad((x, y), (x, y + h),
                             [argb('#1a1a26' if dark else '#c8d8e8'), argb('#0c0c14' if dark else '#5a6a8a')]))
        cv.drawPath(rrect(x, y, w, h, 62), p)
        cv.drawPath(rrect(x, y, w, h, 62), ink(3))
        sa = 0.06 if dark else 0.45
        cv.drawPath(path_poly([(x + w * 0.15, y + h), (x + w * 0.55, y), (x + w * 0.75, y), (x + w * 0.35, y + h)]),
                    fill('#ffffff', sa))
        if silhouette and not dark:
            cx = x + w / 2
            cv.drawCircle(cx, y + h * 0.30, 32, fill('#1a1426', 0.55))
            cv.drawPath(path_smooth([(cx - 50, y + h), (cx - 44, y + h * 0.50), (cx + 44, y + h * 0.50), (cx + 50, y + h)]),
                        fill('#1a1426', 0.55))

    def mirror_quad(cv, q):
        glass = '#14141e' if dark else '#7a8ab0'
        cv.drawPath(path_poly(q), fill(glass))
        cv.drawPath(path_poly(q), ink(3.5))
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = q
        mx0, my0 = (x0 + x3) / 2, (y0 + y3) / 2
        mx1, my1 = (x1 + x2) / 2, (y1 + y2) / 2
        cv.drawLine(mx0, my0, mx1, my1, stroke('#ffffff', 12, 0.06 if dark else 0.4))

    def room(cv):
        room_box(cv, back,
                 back_tex=tx.wallpaper(840, 920, base='#2a2440', motif='#3a3055', stripe='#241f38', step=90),
                 left_tex=tx.wallpaper(1300, 1700, base='#241f38', motif='#322a4a', stripe='#201b32', step=90),
                 right_tex=tx.wallpaper(1300, 1700, base='#201b32', motif='#2e2646', stripe='#1c1730', step=90),
                 floor_tex=tx.checker_tiles(1400, 1400, size=140, c1='#4a4468', c2='#2a2440'),
                 ceil_tex=tx.ceiling_tiles(1400, 1200, size=170, base='#1e1930'))
        # MIRROR MAZE sign at the top of the back wall
        pr.sign_board(cv, 540, 292, 'MIRROR MAZE', s=0.45, col='#1a1426', txt='#f8d878', post=False)
        # three arched mirrors on the back wall (middle one holds the monster's shadow)
        mirror_panel(cv, 170, 360, 220, 720, silhouette=False)
        mirror_panel(cv, 440, 360, 200, 720, silhouette=True)
        mirror_panel(cv, 700, 360, 220, 720, silhouette=False)
        # side-wall mirrors (receding quads inside the wall planes)
        for quad in ([(-500, -180), (60, 390), (60, 900), (-500, 1880)],
                     [(-760, -560), (-430, 60), (-430, 1450), (-760, 2650)]):
            mirror_quad(cv, quad)
        for quad in ([(1020, 390), (1580, -180), (1580, 1880), (1020, 900)],
                     [(1510, 60), (1840, -560), (1840, 2650), (1510, 1450)]):
            mirror_quad(cv, quad)
        # warm fair bulbs strung across the ceiling
        for k in range(7):
            bx = 240 + k * 100
            cv.drawCircle(bx, 130, 9, fill('#f8d878')); cv.drawCircle(bx, 130, 9, ink(2.5))
            E.append(dict(kind='lamp', pos=(bx, 130), r=60, lit=True))

    def lights_room(cv, mm):
        god_rays(cv, (540, 130), 90, 30, 1400, n=6, col=mm['key'], a=0.08 if night else 0.2)
        sk.draw_emitters(cv, [e for e in E if e['kind'] == 'lamp'], mm, night)

    def near(cv):
        # blurred dark mirror frame edge at the bottom
        cv.drawPath(path_poly([(-300, 1900), (520, 1840), (700, 2600), (-300, 2600)]), fill('#1a1426'))
        cv.drawPath(path_poly([(-300, 1900), (520, 1840)], close=False), stroke('#8a6a2a', 10))

    return [
        ('room', 1.4, room, dict(lights=lights_room)),
        ('near', 0.6, near, dict(blur=10)),
    ], dict(ground_y=1500)


# =============================================================================== BILLBOARD (screen-time counter)
def billboard(mood):
    """A giant glowing billboard on the town's main street at night: a huge digital counter
    reading 3:47:12 under a SCREEN TIME header. Added 2026-11-27 for "We Can See You".
    Actors stand y 1500-1850, z 1.0."""
    m = MOODS[mood]
    night = mood in NIGHT
    E = []

    def sky(cv):
        p = skia.Paint(AntiAlias=True)
        p.setShader(lin_grad((0, 0), (0, 1100), [argb('#0e0e22'), argb('#23234a')]))
        cv.drawRect(skia.Rect.MakeXYWH(-200, -200, 1500, 1400), p)
        r = rng(5)
        for k in range(90):
            sx, sy = r.uniform(0, 1080), r.uniform(0, 700)
            cv.drawCircle(sx, sy, r.uniform(1.5, 3.5), fill('#ffffff', r.uniform(0.4, 0.95)))
        cv.drawCircle(880, 170, 55, fill('#f2ead0')); cv.drawCircle(880, 170, 55, ink(3))
        cv.drawCircle(860, 155, 12, fill('#d8cba8', 0.7)); cv.drawCircle(895, 185, 8, fill('#d8cba8', 0.7))

    def main(cv):
        # far building silhouettes with a few lit windows
        for (bx, bw, bh, col) in ((40, 180, 420, '#232338'), (260, 200, 520, '#1c1c30'),
                                  (760, 190, 460, '#232338'), (940, 140, 380, '#1c1c30')):
            cv.drawPath(rrect(bx, 1180 - bh, bw, bh, 6), fill(col))
            cv.drawPath(rrect(bx, 1180 - bh, bw, bh, 6), ink(3))
            for wy in range(1180 - bh + 60, 1160, 110):
                for wx in (bx + 30, bx + bw - 60):
                    cv.drawPath(rrect(wx, wy, 30, 44, 3), fill('#ffd890' if night else '#3a3a55', 0.9))
        # street ground
        cv.drawPath(rrect(-200, 1180, 1500, 900, 0), fill('#38324a'))
        for k in range(12):
            cv.drawLine(-200 + k * 130, 1180, -140 + k * 130, 2080, stroke('#2c2740', 4))
        for k in range(6):
            cv.drawLine(-200, 1300 + k * 130, 1300, 1300 + k * 130, stroke('#2c2740', 4))
        # billboard posts
        for px in (300, 780):
            cv.drawPath(rrect(px - 14, 1060, 28, 430, 6), fill('#5a3a2a'))
            cv.drawPath(rrect(px - 14, 1060, 28, 430, 6), ink(4))
        # the glowing billboard board
        cv.drawPath(rrect(120, 330, 840, 640, 24), fill('#141428'))
        cv.drawPath(rrect(120, 330, 840, 640, 24), ink(6))
        cv.drawPath(rrect(140, 350, 800, 600, 16), stroke('#f2c640', 5))
        draw_text(cv, 'SCREEN TIME', 540, 440, 62, '#f2c640')
        pr.counter_display(cv, 540, 700, digits='3:47:12', s=1.0)
        draw_text(cv, "YOU'VE BEEN SCROLLING", 540, 900, 38, '#e8e8f0')
        # lamp post left, small tree right
        sk.lamp_post(cv, 90, 1520, 380, E=E, scale=1.0, lit=night)
        sk.tree(cv, 1010, 1580, 260, col='#2f6a34', seed=3)

    def lights_main(cv, mm):
        sk.draw_emitters(cv, E, mm, night)

    def near(cv):
        cv.drawPath(path_poly([(-300, 1920), (500, 1840), (700, 2600), (-300, 2600)]), fill('#14141e'))
        cv.drawPath(path_poly([(1380, 1920), (760, 1880), (900, 2600), (1700, 2600)]), fill('#14141e'))

    return [
        ('sky', 30.0, sky, dict(grade=False)),
        ('main', 1.0, main, dict(lights=lights_main)),
        ('near', 0.6, near, dict(blur=10)),
    ], dict(ground_y=1600)


# =============================================================================== VIEWER WINDOW (the viewer's room)
def viewer_window(mood):
    """Night: the town's rooftops below, and a big glowing window floating in the sky above them —
    a little window into the viewer's dark room: a ceiling with a crack, a charger held together
    with tape, a phone glow. Added 2026-11-27 for "We Can See You". Actors stand y 1500-1850, z 1.0."""
    m = MOODS[mood]
    night = mood in NIGHT
    E = []

    def sky(cv):
        p = skia.Paint(AntiAlias=True)
        p.setShader(lin_grad((0, 0), (0, 1100), [argb('#0c0c20'), argb('#1e1e44')]))
        cv.drawRect(skia.Rect.MakeXYWH(-200, -200, 1500, 1400), p)
        r = rng(11)
        for k in range(110):
            sx, sy = r.uniform(0, 1080), r.uniform(0, 800)
            cv.drawCircle(sx, sy, r.uniform(1.5, 3.5), fill('#ffffff', r.uniform(0.4, 0.95)))
        cv.drawCircle(140, 150, 48, fill('#f2ead0')); cv.drawCircle(140, 150, 48, ink(3))
        cv.drawCircle(125, 138, 10, fill('#d8cba8', 0.7)); cv.drawCircle(155, 165, 7, fill('#d8cba8', 0.7))

    def main(cv):
        # town rooftops along the bottom
        for (bx, bw, bh, col, win) in ((20, 240, 260, '#1e1c30', True), (300, 220, 320, '#232338', False),
                                       (560, 260, 280, '#1e1c30', True), (860, 220, 340, '#232338', True)):
            cv.drawPath(rrect(bx, 1500 - bh, bw, bh + 500, 6), fill(col))
            cv.drawPath(path_poly([(bx - 10, 1500 - bh), (bx + bw / 2, 1500 - bh - 130), (bx + bw + 10, 1500 - bh)]),
                        fill(shade(col, -0.25)))
            cv.drawPath(path_poly([(bx - 10, 1500 - bh), (bx + bw / 2, 1500 - bh - 130), (bx + bw + 10, 1500 - bh)]), ink(3))
            if win:
                cv.drawPath(rrect(bx + bw / 2 - 25, 1500 - bh + 80, 50, 66, 4), fill('#ffd890', 0.95))
        # the glowing window frame
        cv.drawPath(rrect(170, 220, 740, 900, 28), fill('#8a6a2a'))
        cv.drawPath(rrect(170, 220, 740, 900, 28), ink(6))
        # inside the window: the viewer's dark room
        cv.drawPath(rrect(195, 245, 690, 850, 18), fill('#241f38'))
        # ceiling strip at the top of the room + the crack in it
        cv.drawPath(rrect(195, 245, 690, 130, 0), fill('#3a3050'))
        cv.drawPath(path_poly([(300, 250), (360, 300), (330, 330), (420, 355), (470, 320), (560, 360), (640, 335),
                               (700, 365)], close=False), stroke('#14101e', 9))
        cv.drawPath(path_poly([(470, 320), (500, 355), (540, 350)], close=False), stroke('#14101e', 5))
        # charger cable hanging from the ceiling, taped together in the middle
        cv.drawPath(path_smooth([(540, 375), (505, 520), (575, 660), (540, 800)], close=False), stroke('#14101e', 13))
        cv.drawPath(path_smooth([(540, 375), (505, 520), (575, 660), (540, 800)], close=False), stroke('#55555f', 5))
        for (tx_, ty, tw, th, rot) in ((495, 560, 96, 36, -12), (505, 660, 96, 36, 10)):
            cv.save(); cv.translate(tx_ + tw / 2, ty + th / 2); cv.rotate(rot)
            cv.drawPath(rrect(-tw / 2, -th / 2, tw, th, 8), fill('#9aa0a8'))
            cv.drawPath(rrect(-tw / 2, -th / 2, tw, th, 8), ink(3))
            cv.restore()
        # plug at the end of the cable
        cv.drawPath(rrect(520, 800, 42, 62, 8), fill('#e8e8ea')); cv.drawPath(rrect(520, 800, 42, 62, 8), ink(3))
        cv.drawLine(532, 862, 532, 884, stroke('#c8ccd8', 5)); cv.drawLine(552, 862, 552, 884, stroke('#c8ccd8', 5))
        # bed corner (bottom-left of the room) + phone glow (bottom-right)
        cv.drawPath(rrect(195, 960, 300, 135, 10), fill('#3a6ab0')); cv.drawPath(rrect(195, 960, 300, 135, 10), ink(3))
        cv.drawPath(rrect(215, 925, 120, 55, 16), fill('#ffffff')); cv.drawPath(rrect(215, 925, 120, 55, 16), ink(3))
        cv.drawCircle(770, 1010, 70, fill('#bfe0f0', 0.30))
        cv.drawPath(rrect(735, 960, 70, 110, 10), fill('#101018')); cv.drawPath(rrect(735, 960, 70, 110, 10), ink(3))
        cv.drawPath(rrect(745, 972, 50, 86, 6), fill('#9fd0e8', 0.85))
        # label under the window
        draw_text(cv, 'YOUR ROOM', 540, 1210, 46, '#f2c640')

    def lights_main(cv, mm):
        sk.draw_emitters(cv, E, mm, night)

    def near(cv):
        cv.drawPath(path_poly([(-300, 1920), (520, 1840), (700, 2600), (-300, 2600)]), fill('#101018'))
        cv.drawPath(path_poly([(1380, 1920), (740, 1880), (900, 2600), (1700, 2600)]), fill('#101018'))

    return [
        ('sky', 30.0, sky, dict(grade=False)),
        ('main', 1.0, main, dict(lights=lights_main)),
        ('near', 0.6, near, dict(blur=10)),
    ], dict(ground_y=1600)


def screen_edge(mood):
    """Inside the video looking out at the viewer: a huge glass pane fills the frame — the
    screen edge between Manso's world and the viewer. On the far side of the glass, high up
    and out of reach, floats the red like-button heart. Added 2026-11-27 for 'I Only Exist
    While You're Watching'. Actors stand y 1500-1850, z 1.0."""
    def back(cv):
        p = skia.Paint(AntiAlias=True)
        p.setShader(lin_grad((0, 0), (0, 1920), [argb('#0e0c1e'), argb('#1a1426')]))
        cv.drawRect(skia.Rect.MakeXYWH(-200, -200, 1500, 2400), p)
        r = rng(5)
        for k in range(60):
            cv.drawCircle(r.uniform(0, 1080), r.uniform(0, 900), r.uniform(1.5, 3),
                          fill('#ffffff', r.uniform(0.15, 0.5)))

    def main(cv):
        # the floor Manso stands on
        cv.drawPath(rrect(-200, 1480, 1500, 500, 0), fill('#14101e'))
        cv.drawLine(-200, 1480, 1300, 1480, stroke('#2a2232', 4))
        # the glass pane: pale-blue tint, bright frame, diagonal glare streaks
        cv.drawPath(rrect(70, 130, 940, 1330, 26), fill('#9cc4e8', 0.45))
        cv.drawPath(rrect(70, 130, 940, 1330, 26), ink(5))
        cv.drawPath(rrect(84, 144, 912, 1302, 20), stroke('#cfe4f8', 3))
        # small glass-shine marks so the pane reads as glass, not flat sky
        for sx, sy, sr in [(240, 420, 26), (300, 900, 18), (880, 760, 22), (180, 1180, 16)]:
            cv.drawPath(ellipse(sx, sy, sr, sr * 0.45), fill('#ffffff', 0.22))
        cv.drawPath(path_poly([(180, 1460), (520, 130), (620, 130), (280, 1460)]), fill('#ffffff', 0.14))
        cv.drawPath(path_poly([(420, 1460), (700, 130), (750, 130), (470, 1460)]), fill('#ffffff', 0.08))
        # on the far side of the glass, high up and out of reach: the like-button heart
        hx, hy = 740, 590
        cv.drawCircle(hx, hy, 150, fill('#c8343c', 0.20))
        cv.drawCircle(hx - 45, hy - 25, 58, fill('#e8352e'))
        cv.drawCircle(hx + 45, hy - 25, 58, fill('#e8352e'))
        cv.drawPath(path_poly([(hx - 100, hy - 5), (hx + 100, hy - 5), (hx, hy + 115)]), fill('#e8352e'))
        cv.drawPath(path_poly([(hx, hy + 115), (hx + 100, hy - 5), (hx + 98, hy - 60), (hx + 55, hy - 92),
                               (hx, hy - 52), (hx - 55, hy - 92), (hx - 98, hy - 60), (hx - 100, hy - 5)]),
                    stroke('#1b1220', 4))
        cv.drawPath(ellipse(hx - 45, hy - 45, 22, 12), fill('#ffffff', 0.55))
        draw_text(cv, 'LIKE', hx, hy + 185, 44, col='#f4f0e8')

    def near(cv):
        cv.drawPath(path_poly([(-300, 1920), (520, 1840), (700, 2600), (-300, 2600)]), fill('#0c0a14'))
        cv.drawPath(path_poly([(1380, 1920), (740, 1880), (900, 2600), (1700, 2600)]), fill('#0c0a14'))

    return [
        ('back', 2.0, back, dict(grade=False)),
        ('main', 1.0, main, dict()),
        ('near', 0.6, near, dict(blur=10)),
    ], dict(ground_y=1700)


REGISTRY = {
    'bedroom': bedroom,
    'bathroom': bathroom,
    'front_door': front_door,
    'main_street': main_street,
    'town_aerial': town_aerial,
    'house_exterior': house_exterior,
    'moon_surface': moon_surface,
    'school_classroom': school_classroom,
    'park': park,
    'mirror_maze': mirror_maze,
    'billboard': billboard,
    'viewer_window': viewer_window,
    'screen_edge': screen_edge,
}
