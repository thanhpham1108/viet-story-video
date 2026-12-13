"""Nhân vật người lớn hư cấu. Khớp vai, khuỷu, đầu gối và cổ tay tính riêng."""

from math import atan2, cos, exp, hypot, pi, sin, sqrt

import skia as sk
from ve import dot, draw, grad, group, line, o, p, poly, q, smooth, space, tau, tint, vg

SKIN = "de8755"
SHADOW = "9d4736"
LIT = "ffbd7b"
DARK = "0a222d"
BIAS = "253843"
FABRICS = [
    ("a94732", "722e28", "df7750", "ffd481"),
    ("35676a", "1e3b48", "5d9791", "f9c77b"),
    ("cd8341", "80432a", "f4b35b", "ffd779"),
    ("405065", "232e43", "638094", "d5a860"),
]


def blink(t, offset=0):
    return max(
        (
            exp(-(((t - u - offset) / 0.064) ** 2))
            for u in [
                1.5,
                3.8,
                5.9,
                8.8,
                11.8,
                14.4,
                17.4,
                19.2,
                21.8,
                24.25,
                27.5,
                30.95,
                34.4,
                36.8,
                40.25,
                43.1,
                46.78,
                50.7,
            ]
        ),
        default=0,
    )


def head(t, tilt=0, smile=0, gaze=0, person=0, talk=0):
    # Local origin just below the ear. The leading edge of the portrait faces right.
    skin = SKIN if person in (0, 2) else "bb6748" if person == 1 else "c07d4e"
    hair = "0d2430" if person != 3 else "414955"
    eyec = "411e22"
    with group(0, 0, 1, tilt):
        if person != 1:
            o(-23, -12, 13.6, 14.4, hair)
            p("M-34 -17 C-30 -27 -20 -30 -15 -20 Q-24 -24 -34 -17Z", "372c36")
            p("M-33 -11 C-30 -18 -27 -20 -22 -20", "695045", 0.7, 0.8)
            p("M-15 -20 L-27 -34 L-21 -31 L-14 -22Z", "70372e")
        p("M-17 6 C-33 -14 -22 -34 -9 -37 C15 -45 28 -28 26 -12 C23 2 14 12 3 13Z", hair)
        p(
            "M-10 -21 Q6 -34 20 -25 C25 -20 24 -16 25 -12 L24 -9 Q24 -7 29 -1 Q30 1 25 2 L24 7 L23 11 Q23 16 18 17 C11 18 4 14 -4 8 L-12 1Z",
            grad(3, 8, 22, -22, skin, LIT),
        )
        p("M-5 5 Q1 12 17 16 Q10 19 -3 13 L-6 9Z", SHADOW, 0.62)
        p(
            "M-21 -6 C-28 -33 -7 -42 13 -35 Q25 -33 27 -20 Q23 -26 9 -20 Q6 -9 -5 -4 Q-10 0 -10 9 L-17 11Z",
            hair,
        )
        p("M-14 -30 Q5 -42 21 -29 Q6 -33 -14 -19 Q-9 -25 -4 -28 Q-9 -28 -14 -30Z", "405262", 0.66)
        p("M-7 -35 Q15 -42 23 -28 Q10 -37 -7 -35Z", "b57d50")
        if person == 0 or person == 3:
            p("M-21 -2 C-16 -18 2 -31 15 -32 Q13 -35 9 -36 C-7 -37 -21 -18 -24 -10Z", "27384a")
            p("M-22 -7 Q-11 -31 10 -35", "bf613e", 1, 1.3)
            p("M-19 -6 C-16 8 -18 11 -24 18 L-13 14 L-9 1Z", hair)
        elif person == 2:
            p("M-25 -8 Q-25 -42 3 -41 Q15 -41 23 -29 Q-8 -38 -25 -8Z", "d49b58")
        p("M6 -18 Q6 -9 -3 -2 L-5 8 L-8 -8Z", hair)
        p("M-1 -4 C-9 -11 -12 -1 -6 5 Q-2 9 0 6Z", skin)
        p("M-6 1 Q-6 -5 -3 -1 Q-2 3 -4 4", SHADOW, 0.8, 0.85)
        if person == 0:
            dot(-3.5, 6.2, 1.1, "ffdb87")
        p("M9 -1 Q12 -6 19 -3 L19 1 Q14 3 9 -1Z", "dd6341", 0.45)
        line(25, 1, 27, 1, "884737", 0.8)
        a = blink(t, person * 0.28)
        with group(17, -8 + gaze * 0.7, 1, 0):
            d = 1 - a
            o(0, 0, 4.1, 1.66 * d, "fff2ce")
            o(1.59 + 0.42 * gaze, 0.23, 1.68, 1.95 * d, "241c25")
            dot(1.84 + 0.45 * gaze, -0.32, 0.42 * d, "fff7cd")
            q((-4.5, 0.2), (-0.3, -3 * d + 1.1 * a), (4, 0.1), eyec, 1.1)
            line(-4.5, 0.3, -6, -0.6, eyec, 0.77)
        p("M10 -13 Q15 -16 21 -13 L20 -14 Q16 -17 11 -15Z", eyec, 0.96)
        if talk > 0.05:
            o(21, 6.3, 2.85, talk * 1.32, "631f20")
        q((16, 6.7 - 2.6 * smile), (19.5, 7.5 + talk * 0.7), (24, 5.9), "8d352d", 1.25)
        line(19, 8.3, 22, 8, "fb9961", 0.8, 0.8)
        p("M24 -13 L24 -8 L29 -1 M23 12 Q23 16 18 16", "ffd38b", 0.94, 0.85)
        if person == 3:
            line(10, -4, 7, -3, SHADOW, 0.7)
            line(16, 3, 14, 6, SHADOW, 0.55)


def tunic(t, person=0, turn=0):
    fabric, shade, hi, rim = FABRICS[person]
    p("M-14 -126 L5 -133 Q6 -109 17 -105 L12 -88 L-18 -101Z", grad(-6, -122, 9, -102, SHADOW, SKIN))
    p(
        "M-15 -113 C-37 -106 -39 -90 -35 -62 L-31 -15 L-47 34 Q-27 41 1 34 L6 22 L12 39 L42 34 C37 11 30 -30 31 -52 C33 -63 39 -72 28 -90 Q26 -104 11 -108 Q6 -91 -15 -113Z",
        grad(-37, 0, 35, -8, shade, fabric, hi),
    )
    p(
        "M-27 -90 Q-3 -81 2 -63 L-15 -33 L11 -8 L-4 -11 L14 34 L-5 28 L-15 16 L-23 35 L-43 34 L-31 -14Z",
        shade,
        0.66,
    )
    p("M3 -61 L24 -40 L7 -48 L24 -31 L1 -43Z", shade, 0.54)
    p("M-15 -112 L-14 -118 L13 -109 L16 -102 Q-9 -102 -15 -112Z", shade)
    p("M13 -107 Q29 -75 24 -45 L33 32", rim, 0.72, 1.5)
    p("M-13 -117 Q-6 -111 13 -109 L17 -102", hi, 0.86, 1.5)
    p("M-31 -14 L-14 8 L-26 2 L-35 23Z", hi, 0.46)
    for j in range(5):
        dot([19, 23, 25.2, 25.7, 26.6][j], -94 + 18 * j, 1.6, rim, 0.74)
    q((-42, 29), (-20, 36), (2, 28), hi, 1.1, 0.7)
    line(14, 34, 38, 29, shade, 1.3, 0.75)


def joint(a, b, k, lower, side=1):
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    dist = max(0.001, hypot(dx, dy))
    base = max(0, min(k, (k * k - lower * lower + dist * dist) / (2 * dist)))
    off = sqrt(max(0, k * k - base * base)) * side
    return (a[0] + (base * dx - off * dy) / dist, a[1] + (base * dy + off * dx) / dist)


def link(a, b, r, h, col, shade, rim, fold=1):
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    length = hypot(dx, dy)
    with group(a[0], a[1], 1, atan2(dy, dx) * 180 / pi):
        z = sk.Path()
        z.moveTo(0, -r)
        z.quadTo(length * 0.46, -r - 1.5, length, -h)
        z.lineTo(length, h)
        z.quadTo(length * 0.65, r + 2.3, 1, r)
        z.cubicTo(-1.27 * r, r, -1.25 * r, -r, 0, -r)
        z.close()
        draw(z, vg(-r, r, col, col, shade))
        poly(
            [
                (length * 0.42, r * 0.9),
                (length - 5, -h * 0.33),
                (length * 0.58, h * 0.54),
                (length, h * 0.23),
                (length, h),
                (length * 0.54, r * 0.9),
            ],
            shade,
            0.64 * fold,
        )
        q((0, -r + 0.5), (length * 0.48, -r - 1.5), (length, -h + 1), rim, 1.55, 0.77)
        if fold:
            line(length - 9, -h + 1, length - 6, h - 1, shade, 1.1, 0.8)
            line(length - 7, -h, length - 4, h - 1, rim, 0.84, 0.58)


def hand(x, y, r=0, point=False, pen=False):
    with group(x, y, 1, r):
        p("M-5 -4 Q0 -5 6 -6 L15 -4 Q17 -3 15 0 L13 4 L9 6 Q2 6 -4 4Z", SKIN)
        p("M0 2 Q8 4 14 0 L11 6 L5 6Z", SHADOW, 0.6)
        if point:
            line(7, -4.3, 24, -5.4, LIT, 3.8)
            line(7, -3.6, 21, -4.5, SKIN, 2.3)
            line(6, 0, 13, 0, SHADOW, 0.93)
            line(7, 2.4, 12, 2.4, SHADOW, 0.93)
        if pen:
            line(12, -13, 18, 4, "fff3c2", 3.25)
            line(5, -5, 14, -2, LIT, 5.2)
        else:
            line(0, -4, 9, -5.8, LIT, 3.7)


def sleeve(t, shoulder, wrist, person=0, far=False, pointer=False, pen=False, roll=None, side=1):
    fabric, shade, hi, _ = FABRICS[person]
    if far:
        hi = fabric
        fabric = shade
        shade = tint(shade, DARK, 0.36)
    elbow = joint(shoulder, wrist, 57, 55, side)
    link(shoulder, elbow, 17, 15, fabric, shade, hi)
    cuff = space(elbow, wrist, 0.74)
    link(cuff, wrist, 6.8, 4.2, SKIN, SHADOW, LIT, 0)
    link(elbow, cuff, 15.5, 10.8, fabric, shade, hi)
    w = atan2(wrist[1] - elbow[1], wrist[0] - elbow[0]) * 180 / pi
    hand(*wrist, w if roll is None else roll, pointer, pen)


def hat(x, y, r=0):
    with group(x, y, 1, r):
        p(
            "M-43 4 Q-35 -4 0 -30 Q24 -12 47 3 C41 18 -25 18 -43 4Z",
            vg(-32, 12, "f9cd78", "d6984c", "96532f"),
        )
        for j in range(6):
            dx = 6 + 7.2 * j
            y = -27 + j * 5.63
            q((-dx, y), (2, y + j * 1.35), (dx, y - 1), "99532c", 0.8, 0.74)
        for j in range(-4, 5):
            line(0, -29, j * 10, 6 + 7 * (1 - abs(j) / 5), "f7db90", 0.62, 0.66)
        o(2, 5, 45.7, 9.4, "77402d")
        o(2, 4, 45.5, 9.2, "fadd89", 1, 1.75)
        p("M-25 6 Q2 35 28 4", "e48856", 1, 1.8)
        line(-43, 3, -0.1, -30, "ffe49d", 1.6)


def walk(t, x, y, z, dist, step=1, tilt=0, grin=0, person=0, hatful=True, talk=0, indicate=0):
    # Each supporting foot traverses half a stride with exactly the speed of the pelvis.
    cycle = dist / 168
    sway = step * sin(cycle * tau)
    bob = step * 3.5 * cos(cycle * tau * 2) + 1.15 * sin(t * 2)
    with group(x, y, z, 0, abs(z)):
        o(0, 0, 71, 8, "091624", 0.36)
        pelvis = -192 + step * 7.3 + bob * 0.64
        for side in (1, 0):
            f = (cycle + 0.5 * side) % 1
            move = 42 - 168 * f if f <= 0.5 else -42 + 84 * smooth((f - 0.5) * 2)
            ankle = (
                step * move + (1 - step) * (11 - 24 * side),
                -12 - 19 * step * (sin(tau * (f - 0.5)) if f > 0.5 else 0),
            )
            hip = (6 - 12 * side, pelvis + 1)
            knee = joint(hip, ankle, 91, 88.1, -1)
            pal = ("112331", "081524", "253844") if side else ("243445", "0e1d2b", "3a4956")
            link(hip, knee, 23, 18, *pal)
            link(knee, ankle, 19, 14.3, *pal)
            with group(*ankle, 1, step * (14 * sin(tau * f) if f > 0.5 else 0)):
                p("M-10 0 L6 -3 Q9 3 19 5 Q27 8 26 11 L-11 11Z", SKIN if not side else SHADOW)
                line(-11, 10, 26, 10, DARK, 4)
                line(6, 4, 14, 9, DARK, 3)
        with group(0, pelvis, 1, 1.3 + 2.5 * step):
            pos = space((43 + 31 * sway, 3), (105, -115 + 3 * sin(t * 2.3)), indicate)
            sleeve(
                t, (15, -92), pos, person, True, indicate > 0.6, False, (-9 if indicate > 0.52 else None)
            )
            tunic(t, person)
            # The near arm crosses the tunic and the strap of the hat.
            with group(-3, -142):
                head(t, tilt + 1.6 * sway, grin, 0, person, talk)
            wx = 4 - 31 * sway
            if hatful:
                hat(wx - 3, 40, 14 + 6 * sway)
            sleeve(t, (-19, -86), (wx, 1 + 6 * abs(sway)), person, False, False, False, 68 + 10 * sway)


def seated(t, x, y, z, person=0, tilt=6, smile=0, write=False, point=False, reverse=False, talk=0):
    with group(x, y, -z if reverse else z, 0, z):
        beat = sin(t * 2.2 + person * 0.5)
        sleeve(t, (19, -89), (84, -31 + beat), person, True, False, False, 7)
        with group(0, 1.4 * beat, 1, 6 + 1.5 * beat):
            tunic(t, person)
            with group(-1, -142 + 1.0 * beat):
                head(t, tilt + beat * 1.6, smile, 1 if write else 0, person, talk)
        if point:
            handpos = (74 + 6 * sin(t * 3.3), -45 + 7 * sin(2 * t))
            sleeve(t, (-10, -86), handpos, person, False, True, False, 13)
        elif write:
            handpos = (63 + 7 * sin(2.4 * t), -31 + 1.25 * sin(10.4 * t))
            sleeve(t, (-10, -83), handpos, person, False, False, True, -20)
        else:
            sleeve(t, (-10, -84), (48, -22 + beat * 1.2), person, False, False, False, 2)
