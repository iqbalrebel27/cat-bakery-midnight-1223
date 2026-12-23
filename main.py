#!/usr/bin/env python3
"""Pepper at 12:04 - CLOSED Sign Up, Three Ovens On.
Original storybook illustration rendered entirely in code.
Stdlib only. Writes entry.png 1024x1024."""
import math, os, struct, zlib

SS = 2
W = 1024 * SS
H = 1024 * SS
buf = bytearray(W * H * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

# palette
TEAL_D = C("12333b"); TEAL = C("1b4a52"); TEAL_L = C("27636a")
CREAM = C("fff3d6"); PAPER = C("f7e8c3"); INK = C("2b2118")
RED = C("c93b32"); RED_D = C("9e2a26"); PINE = C("2e6b46"); PINE_D = C("1f4d33")
AMBER = C("ffb347"); GLOW = C("ffcf7a"); WOOD = C("8a5a33"); WOOD_D = C("65401f")
CAT = C("e8933c"); CAT_L = C("f7b563"); CAT_D = C("c96f22"); BELLY = C("ffe3b3")
PINK = C("f2a0a0"); WHITE = C("ffffff"); SNOW = C("eaf4ff"); NIGHT = C("16283f")

def span(y, x0, x1, col, a=255):
    if y < 0 or y >= H: return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0: return
    i = (y * W + x0) * 3
    n = x1 - x0 + 1
    if a >= 255:
        buf[i:i + n * 3] = bytes(col) * n
    else:
        r, g, b = col; ia = 255 - a
        for k in range(n):
            j = i + k * 3
            buf[j] = (r * a + buf[j] * ia) // 255
            buf[j+1] = (g * a + buf[j+1] * ia) // 255
            buf[j+2] = (b * a + buf[j+2] * ia) // 255

def rect(x, y, w, h, col, a=255):
    x, y, w, h = x*SS, y*SS, w*SS, h*SS
    for yy in range(int(y), int(y + h)):
        span(yy, x, x + w - 1, col, a)

def rrect(x, y, w, h, r, col, a=255):
    for yy in range(int(y), int(y + h)):
        dy = 0
        if yy < y + r: dy = (y + r) - yy
        elif yy > y + h - r: dy = yy - (y + h - r)
        dx = r - math.sqrt(max(0, r*r - dy*dy)) if dy else 0
        span((yy)*SS, (x+dx)*SS, (x+w-dx)*SS - 1, col, a)
        if SS == 2:
            span((yy)*SS + 1, (x+dx)*SS, (x+w-dx)*SS - 1, col, a)

def ellipse(cx, cy, rx, ry, col, a=255):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1 - t*t)
        for s in range(SS):
            span(yy*SS + s, (cx-dx)*SS, (cx+dx)*SS - 1, col, a)

def circle(cx, cy, r, col, a=255):
    ellipse(cx, cy, r, r, col, a)

def poly(pts, col, a=255):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for s in range(SS):
                span(yy*SS + s, xs[i]*SS, xs[i+1]*SS - 1, col, a)

def line(x1, y1, x2, y2, w, col, a=255):
    n = max(2, int(math.hypot(x2-x1, y2-y1) / 3))
    for i in range(n + 1):
        t = i / n
        circle(x1 + (x2-x1)*t, y1 + (y2-y1)*t, w/2, col, a)

def ring(cx, cy, rx, ry, w, col, a=255):
    ellipse(cx, cy, rx, ry, col, a)
    # punch with bg is caller-dependent; use arc dots instead where needed

def arc(cx, cy, rx, ry, a0, a1, w, col, alpha=255):
    n = 90
    for i in range(n + 1):
        t = a0 + (a1 - a0) * i / n
        circle(cx + rx*math.cos(t), cy + ry*math.sin(t), w/2, col, alpha)

# --- tiny 5x7 font ---
FONT = {
'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
'C':"01110 10001 10000 10000 10000 10001 01110",'D':"11100 10010 10001 10001 10001 10010 11100",
'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",
'G':"01110 10001 10000 10111 10001 10001 01111",'H':"10001 10001 10001 11111 10001 10001 10001",
'I':"01110 00100 00100 00100 00100 00100 01110",'J':"00111 00010 00010 00010 00010 10010 01100",
'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",
'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",
'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",
'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",
'W':"10001 10001 10001 10101 10101 10101 01010",'X':"10001 01010 00100 00100 00100 01010 10001",
'Y':"10001 01010 00100 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
'0':"01110 10001 10011 10101 11001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",
'2':"01110 10001 00001 00110 01000 10000 11111",'3':"11110 00001 00001 01110 00001 00001 11110",
'4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",
'6':"00110 01000 10000 11110 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",
'8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00010 01100",
':':"00000 00100 00100 00000 00100 00100 00000",'!':"00100 00100 00100 00100 00100 00000 00100",
'-':"00000 00000 00000 01110 00000 00000 00000",'.':"00000 00000 00000 00000 00000 00000 00100",
'/':"00001 00010 00010 00100 01000 01000 10000",' ':"00000 00000 00000 00000 00000 00000 00000",
}
def text(s, cx, y, scale, col, align="c"):
    w = len(s) * 6 * scale - scale
    x = cx - w/2 if align == "c" else cx
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' ']).split()
        for row in range(7):
            for cc in range(5):
                if glyph[row][cc] == '1':
                    rect(x + cc*scale, y + row*scale, scale, scale, col)
        x += 6 * scale
    return w

def paw(cx, cy, s, col, a=255, rot=0):
    ellipse(cx, cy + 6*s, 11*s, 9*s, col, a)
    for dx, dy in [(-13,-4), (-5,-10), (5,-10), (13,-4)]:
        ellipse(cx + dx*s, cy + dy*s, 4.2*s, 5.5*s, col, a)

def star(cx, cy, r, col):
    poly([(cx, cy-r), (cx+r*0.28, cy-r*0.28), (cx+r, cy), (cx+r*0.28, cy+r*0.28),
          (cx, cy+r), (cx-r*0.28, cy+r*0.28), (cx-r, cy), (cx-r*0.28, cy-r*0.28)], col)

def draw():
    # wall gradient
    for yy in range(1024):
        t = yy / 1024
        col = tuple(int(TEAL[i] + (TEAL_D[i]-TEAL[i])*t) for i in range(3))
        for s in range(SS):
            span(yy*SS+s, 0, W-1, col)
    # warm glow centre / oven
    for r, a in [(520, 26), (420, 30), (320, 34)]:
        ellipse(540, 430, r, r*0.82, GLOW, a)
    ellipse(880, 430, 230, 330, AMBER, 42)

    # floor
    rect(0, 872, 1024, 152, WOOD_D)
    for i in range(7):
        rect(0, 884 + i*20, 1024, 3, C("4e3018"))
    for x in range(40, 1024, 150):
        line(x, 876, x-30, 1024, 3, C("4e3018"))

    # ---- arched snowy window (left) ----
    rrect(38, 92, 238, 430, 90, WOOD_D)
    rrect(54, 108, 206, 398, 78, NIGHT)
    # snow hills + moon + stars (kept inside the frame)
    ellipse(120, 494, 66, 26, SNOW); ellipse(206, 498, 54, 22, SNOW)
    circle(216, 176, 30, CREAM); circle(204, 168, 26, NIGHT)
    for (x, y, r) in [(92,150,4),(140,205,3),(105,270,4),(235,260,3),(175,140,3),(80,340,3),(250,350,4)]:
        circle(x, y, r, WHITE)
        star(x, y, r*2.2, WHITE)
    for i in range(46):
        x = 66 + (i*53) % 190; y = 125 + (i*97) % 360
        circle(x, y, 2.4, WHITE, 200)
    # pine silhouette outside
    for bx, bh in [(96,150),(150,190)]:
        poly([(bx,500-bh),(bx-34,500-bh+70),(bx+34,500-bh+70)], PINE_D)
        poly([(bx,500-bh+52),(bx-42,500-bh+128),(bx+42,500-bh+128)], PINE_D)
    # window cross + blinds half-down (secret)
    rect(150, 112, 10, 392, WOOD_D); rect(56, 300, 202, 10, WOOD_D)
    for i in range(6):
        rect(60, 116 + i*21, 194, 13, C("d9c49a"))
        rect(60, 127 + i*21, 194, 3, C("b39b6d"))
    rect(60, 240, 194, 8, WOOD)
    line(238, 120, 238, 300, 3, CREAM)
    circle(238, 306, 6, RED)
    # crescent moon low in the window, clear of the blinds
    circle(240, 438, 19, CREAM); circle(231, 431, 16, NIGHT)
    # redraw lower frame over the snow so nothing spills out
    rect(38, 300, 16, 222, WOOD_D); rect(260, 300, 16, 222, WOOD_D)
    rect(38, 500, 238, 22, WOOD_D)

    # CLOSED sign hanging on window (clear of the raised paw)
    line(84, 262, 104, 310, 3, INK); line(196, 262, 176, 310, 3, INK)
    rrect(58, 308, 164, 82, 12, CREAM)
    rrect(66, 316, 148, 66, 9, RED)
    text("CLOSED", 140, 330, 3.8, WHITE)
    text("NO HUMANS", 140, 366, 1.8, CREAM)

    # 12:04 pill under the CLOSED sign (the secret hour, readable)
    rrect(84, 398, 92, 34, 10, INK)
    text("12:04", 130, 406, 2.7, C("ffd93d"))

    # garland + string lights across top
    for i in range(28):
        x = 20 + i*36; y = 42 + 26*math.sin(i/27*math.pi*2.2)
        circle(x, y, 17, PINE if i % 2 else PINE_D)
    cols = [RED, AMBER, C("ffd93d"), C("7fd4c1"), PINK]
    for i in range(24):
        x = 42 + i*41; y = 58 + 30*math.sin(i/23*math.pi*2.2 + 0.4)
        ellipse(x, y, 13, 13, cols[i % 5], 70)
        circle(x, y, 7, cols[i % 5])
        circle(x-2, y-2, 2.4, WHITE)
    # wreath on the window arch
    for i in range(16):
        a = i/16*2*math.pi
        circle(157+34*math.cos(a), 128+34*math.sin(a), 14, PINE if i % 2 else PINE_D)
    for i in range(8):
        a = i/8*2*math.pi + 0.3
        circle(157+34*math.cos(a), 128+34*math.sin(a), 5, RED)
    poly([(157,168),(141,194),(157,186),(173,194)], RED)

    # ---- oven stack (right): three ovens on ----
    rrect(742, 150, 244, 560, 18, C("5b4632"))
    rrect(742, 150, 244, 560, 18, C("000000"), 0)
    rect(742, 150, 244, 26, WOOD_D)
    text("OVENS", 864, 156, 2.2, CREAM)
    for k in range(3):
        oy = 192 + k*172
        rrect(762, oy, 204, 148, 14, C("3a2c20"))
        rrect(776, oy+16, 176, 96, 12, C("ff9a2e"))
        rrect(776, oy+16, 176, 96, 12, GLOW, 90)
        ellipse(864, oy+64, 84, 44, C("ffe9a8"), 120)
        # gingerbread men inside
        for gx in (822, 864, 906):
            gy = oy + 66
            circle(gx, gy-24, 11, C("8a4f1d"))
            rrect(gx-10, gy-14, 20, 34, 8, C("a35f24"))
            line(gx-10, gy-4, gx-24, gy+8, 9, C("a35f24"))
            line(gx+10, gy-4, gx+24, gy+8, 9, C("a35f24"))
            circle(gx-4, gy-26, 2.2, WHITE); circle(gx+4, gy-26, 2.2, WHITE)
            circle(gx, gy-2, 3, RED); circle(gx, gy+9, 3, WHITE)
        # dials + handle
        for dx in (800, 864, 928):
            circle(dx, oy+130, 11, CREAM); circle(dx, oy+130, 8, INK)
            line(dx, oy+130, dx+6, oy+124, 3, RED)
        rect(776, oy+112, 176, 7, C("c9c9c9"))
    # heat shimmer dots above the ovens (not letter-shaped)
    for sx, sy in [(792,124),(828,108),(864,122),(900,106),(936,124)]:
        circle(sx, sy, 5, WHITE, 140); circle(sx+8, sy-14, 3.4, WHITE, 110)

    # shelves left-mid with jars / pies (behind counter)
    rect(36, 580, 250, 14, WOOD)
    for jx, jc in [(70, RED), (128, AMBER), (186, PINE), (240, PINK)]:
        rrect(jx-20, 528, 40, 52, 8, C("d9ecf2"), 210)
        rect(jx-20, 512, 40, 18, jc)
        circle(jx, 556, 12, jc)
    rect(36, 690, 230, 14, WOOD)
    for px in (84, 160, 232):
        ellipse(px, 672, 34, 18, C("d99a4e"))
        ellipse(px, 664, 30, 15, C("f0bc72"))
        star(px, 662, 9, RED_D)

    # ================= CAT (huge, centre) =================
    cx = 500
    # tail curling up left side
    arc(300, 560, 95, 150, math.pi*0.55, math.pi*1.75, 44, CAT)
    arc(300, 560, 95, 150, math.pi*0.55, math.pi*1.75, 44, CAT_D, 0)
    for t in (0.75, 1.0, 1.25, 1.5):
        a = math.pi*t
        circle(300+95*math.cos(a), 560+150*math.sin(a), 13, CAT_D)
    circle(300+95*math.cos(math.pi*0.58), 560+150*math.sin(math.pi*0.58), 24, BELLY)

    # body behind counter
    ellipse(cx, 640, 205, 225, CAT)
    ellipse(cx, 690, 128, 165, BELLY)
    # apron
    poly([(cx-118,560),(cx+118,560),(cx+148,830),(cx-148,830)], CREAM)
    poly([(cx-118,560),(cx+118,560),(cx+126,640),(cx-126,640)], C("f3e2ba"))
    rect(cx-148, 640, 296, 14, RED)
    # apron pocket + candy cane
    rrect(cx-52, 700, 104, 76, 12, C("f3e2ba"))
    arc(cx+18, 706, 16, 18, math.pi, math.pi*2, 11, WHITE)
    line(cx+34, 706, cx+34, 752, 11, WHITE)
    for yy in (716, 734):
        line(cx+28, yy, cx+40, yy-7, 5, RED)
    paw(cx-22, 742, 0.85, RED, 220)
    text("PEPPER", cx, 584, 3.0, RED_D)
    # neckerchief
    poly([(cx-78,516),(cx+78,516),(cx,588)], RED)
    poly([(cx-78,516),(cx+78,516),(cx,556)], RED_D)
    circle(cx, 540, 13, C("ffd93d"))

    # raised left paw: "shh / caught" (viewer left)
    line(cx-168, 600, cx-262, 470, 62, CAT)
    for t in (0.35, 0.6):
        px = cx-168 + (-94)*t; py = 600 - 130*t
        circle(px, py, 11, CAT_D)
    ellipse(cx-272, 448, 46, 52, CAT_L)
    for dx in (-30, -10, 10, 30):
        ellipse(cx-272+dx, 402, 13, 20, CAT_L)
    ellipse(cx-272, 462, 24, 18, PINK)
    for dx in (-28, 0, 28):
        ellipse(cx-272+dx, 424, 10, 13, PINK)

    # right arm holding tray of mince pies toward oven
    line(cx+168, 610, cx+252, 540, 62, CAT)
    ellipse(cx+262, 532, 42, 34, CAT_L)
    # tray
    ellipse(700, 512, 104, 24, C("c9c9c9"))
    ellipse(700, 506, 104, 24, C("e8e8e8"))
    for px in (640, 700, 760):
        ellipse(px, 492, 36, 20, C("b97a35"))
        ellipse(px, 484, 32, 17, C("e8ae5f"))
        star(px, 482, 10, RED_D)
        circle(px-14, 476, 4, WHITE); circle(px+16, 478, 3.4, WHITE)
    for sx, sy in [(650,438),(700,424),(748,440)]:
        circle(sx, sy, 5, WHITE, 165); circle(sx+7, sy-15, 3.4, WHITE, 130)

    # ears
    poly([(cx-168,300),(cx-196,150),(cx-62,216)], CAT)
    poly([(cx+168,300),(cx+196,150),(cx+62,216)], CAT)
    poly([(cx-158,272),(cx-176,182),(cx-92,226)], PINK)
    poly([(cx+158,272),(cx+176,182),(cx+92,226)], PINK)
    # head
    ellipse(cx, 368, 196, 172, CAT)
    ellipse(cx, 430, 132, 104, BELLY)
    # tabby stripes forehead + cheeks
    for dx, ln in [(-72,52),(-36,66),(0,72),(36,66),(72,52)]:
        line(cx+dx, 212, cx+dx*0.82, 212+ln, 15, CAT_D)
    for sgn in (-1, 1):
        for k in range(3):
            line(cx+sgn*178, 360+k*34, cx+sgn*128, 372+k*30, 13, CAT_D)
    # chef hat, crooked
    ellipse(cx+18, 196, 150, 62, WHITE)
    circle(cx-78, 168, 62, WHITE); circle(cx+16, 138, 76, WHITE); circle(cx+104, 166, 60, WHITE)
    rrect(cx-118, 196, 262, 52, 16, C("f1ead8"))
    rect(cx-118, 238, 262, 10, C("ddd2b8"))
    # holly on hat
    circle(cx+118, 214, 12, PINE); circle(cx+136, 202, 12, PINE_D)
    circle(cx+127, 218, 7, RED); circle(cx+140, 222, 6, RED)

    # wide caught eyes looking at viewer
    for sgn in (-1, 1):
        ex = cx + sgn*76
        ellipse(ex, 368, 46, 54, WHITE)
        circle(ex, 374, 27, C("3f7d4e"))
        circle(ex, 374, 15, INK)
        circle(ex-8, 362, 7, WHITE); circle(ex+9, 384, 4, WHITE)
        arc(ex, 330, 50, 34, math.pi*1.08, math.pi*1.92, 9, CAT_D)
    # raised brows (caught)
    arc(cx-76, 306, 44, 22, math.pi*1.1, math.pi*1.9, 8, INK)
    arc(cx+76, 306, 44, 22, math.pi*1.1, math.pi*1.9, 8, INK)
    # nose + small o mouth
    poly([(cx-17,432),(cx+17,432),(cx,452)], PINK)
    ellipse(cx, 478, 15, 19, INK)
    ellipse(cx, 484, 9, 10, C("b84a4a"))
    # whiskers with flour
    for sgn in (-1, 1):
        for dy, tilt in [(-14,-22),(2,0),(18,22)]:
            line(cx+sgn*62, 448+dy, cx+sgn*196, 448+dy+tilt, 4, WHITE, 230)
    # flour smudge on cheek + nose
    ellipse(cx-118, 446, 34, 20, WHITE, 190)
    ellipse(cx+126, 424, 26, 16, WHITE, 170)
    circle(cx+8, 438, 7, WHITE, 220)

    # ================= COUNTER (foreground) =================
    rrect(28, 748, 968, 196, 16, WOOD)
    rect(28, 748, 968, 30, C("a9743f"))
    rect(28, 774, 968, 8, WOOD_D)
    for x in range(90, 990, 128):
        rect(x, 800, 96, 116, C("7c4f28"))
        rrect(x+10, 812, 76, 92, 10, C("8a5a33"))
    # flour dust on counter top
    for (x, y, rx) in [(180,762,130),(430,758,150),(700,764,140),(910,760,90)]:
        ellipse(x, y, rx, 15, WHITE, 205)
    paw(300, 758, 0.8, WHITE, 235); paw(560, 766, 0.7, WHITE, 220); paw(820, 758, 0.8, WHITE, 235)

    # clipboard checklist (manager!) left on counter, leaning
    rrect(96, 600, 150, 196, 12, WOOD_D)
    rrect(108, 614, 126, 170, 8, PAPER)
    rrect(142, 592, 58, 30, 10, C("c9c9c9"))
    text("TONIGHT", 171, 632, 2.0, INK)
    for i, lab in enumerate(["OVENS","PIES","LOG","SHH"]):
        yy = 664 + i*30
        rrect(122, yy, 18, 18, 4, WHITE)
        line(125, yy+9, 130, yy+15, 4, PINE); line(130, yy+15, 140, yy+2, 4, PINE)
        text(lab, 150, yy+3, 1.9, INK, align="l")
    paw(208, 766, 0.55, RED, 200)

    # yule log centre-left on counter
    rrect(300, 690, 210, 58, 26, C("6e421f"))
    ellipse(508, 719, 24, 29, C("d9a05f")); ellipse(508, 719, 14, 18, C("f0c184"))
    ellipse(404, 690, 104, 20, WHITE)
    for px in (348, 404, 460):
        circle(px, 682, 10, RED); circle(px+12, 688, 7, PINE)
    star(404, 664, 13, C("ffd93d"))

    # service bell + ding (centre-right, solid dome)
    ellipse(628, 742, 54, 13, INK, 60)
    dome = [(628+46*math.cos(math.pi+i/20*math.pi), 740+42*math.sin(math.pi+i/20*math.pi)) for i in range(21)]
    poly(dome + [(674, 740), (582, 740)], C("e8c766"))
    ellipse(610, 716, 16, 10, C("fff0b3"))
    rect(578, 738, 100, 11, C("b8933d")); circle(628, 692, 9, C("b8933d"))
    text("DING!", 700, 668, 2.6, C("ffd93d"))

    # rolling pin resting on dough, on the counter top
    ellipse(842, 730, 78, 26, PAPER)
    paw(842, 728, 0.65, C("d9c49a"), 255)
    line(782, 706, 902, 706, 28, C("d9a05f"))
    line(754, 706, 786, 706, 15, WOOD_D); line(898, 706, 930, 706, 15, WOOD_D)
    # candy canes in jar far right (inside frame)
    rrect(928, 664, 58, 84, 10, C("d9ecf2"), 200)
    for dx in (-16, 0, 15):
        arc(957+dx, 642, 12, 15, math.pi, math.pi*2, 10, WHITE)
        line(969+dx, 642, 969+dx, 702, 10, WHITE)
        for yy in (658, 678, 696):
            line(963+dx, yy, 975+dx, yy-7, 5, RED)

    # gingerbread house small left foreground
    rrect(52, 826, 120, 92, 8, C("a35f24"))
    poly([(40,832),(112,766),(184,832)], C("7c4a1c"))
    line(46, 828, 112, 770, 13, WHITE); line(112, 770, 178, 828, 13, WHITE)
    rrect(92, 862, 40, 56, 16, RED_D)
    circle(72, 856, 11, GLOW); circle(152, 856, 11, GLOW)
    for px in (62, 88, 136, 162):
        circle(px, 902, 6, WHITE)

    # pawprint trail on floor (secret route)
    for (x, y, s) in [(330,952,1.0),(430,982,1.1),(540,956,1.0),(650,986,1.1),(770,958,1.0)]:
        paw(x, y, s, WHITE, 190)
    # scattered flour + sparkle
    for i in range(30):
        x = 60 + (i*137) % 900; y = 900 + (i*61) % 110
        circle(x, y, 3, WHITE, 130)
    for (x, y) in [(286,470),(716,300),(392,86),(660,120)]:
        star(x, y, 13, C("ffd93d"))

    # vignette corners
    for r, a in [(760, 26), (860, 30)]:
        arc(512, 512, r, r, 0, 2*math.pi, 190, C("08181d"), a)

def downsample():
    out = bytearray(1024*1024*3)
    for y in range(1024):
        r0 = (2*y)*W*3; r1 = (2*y+1)*W*3; o = y*1024*3
        for x in range(1024):
            i0 = r0 + 6*x; i1 = r1 + 6*x; j = o + 3*x
            out[j]   = (buf[i0]+buf[i0+3]+buf[i1]+buf[i1+3])//4
            out[j+1] = (buf[i0+1]+buf[i0+4]+buf[i1+1]+buf[i1+4])//4
            out[j+2] = (buf[i0+2]+buf[i0+5]+buf[i1+2]+buf[i1+5])//4
    return bytes(out)

def write_png(path, raw):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    scan = b"".join(b"\x00" + raw[y*3072:(y+1)*3072] for y in range(1024))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(scan, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

def main():
    draw()
    raw = downsample()
    cands = []
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env: cands.append(os.path.join(env, "entry.png"))
    cands += ["/output/entry.png", "output/entry.png", "./entry.png"]
    last = None
    for p in cands:
        try:
            d = os.path.dirname(p)
            if d: os.makedirs(d, exist_ok=True)
            n = write_png(p, raw)
            print(f"wrote {p} 1024x1024 {n} bytes")
            return
        except Exception as e:
            last = e
    raise last

if __name__ == "__main__":
    main()
