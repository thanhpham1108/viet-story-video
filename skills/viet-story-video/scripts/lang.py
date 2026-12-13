"""Ngoại cảnh Việt Nam. Tách độ sâu, đường chân trời, mặt nước, mái đình và tiền cảnh."""

from math import cos, sin

from ve import (
    box,
    dot,
    glow,
    grad,
    group,
    hg,
    line,
    o,
    p,
    plate,
    poly,
    q,
    rgba,
    rng,
    sat,
    txt,
    vg,
)


def bamboo(t, x, y, z=1, rot=0, night=False, seed=11, fore=False):
    R = rng(seed)
    dark = "061b27" if night else "123135" if fore else "204443"
    mid = "103140" if night else "1c4442" if fore else "37605a"
    light = "1c4650" if night else "416548" if fore else "7b8c52"
    with group(x, y, z, rot + 0.9 * sin(t * 0.77 + seed)):
        poly([(-5, 5), (-3, -487), (1, -491), (6, 2)], dark)
        for j in range(1, 9):
            yy = -56 * j
            line(-5, yy, 5, yy, mid, 3)
            if j < 2:
                continue
            side = (-1) ** j
            angle = side * (45 + R.uniform(-18, 15) + 3.5 * sin(j * 0.8 + t * 1.8))
            with group(0, yy, 0.8 + R.random() * 0.3, angle):
                q((0, 0), (18, -58), (6, -133), dark, 2.5)
                for j2 in range(8):
                    a = R.randint(-33, 44) + (-1) ** j2 * 47
                    with group(11, -34 - j2 * 13, R.uniform(0.65, 1.2), a + sin(t * 2.6 + j2) * 4):
                        p("M0 0 Q-14 -22 13 -69 C9 -46 9 -22 0 0Z", R.choice([dark, mid, light]))


def luma(t):
    return 1 + 0.051 * sin(t * 8) + 0.04 * sin(t * 13.1 + 2.6) + 0.029 * sin(3.2 * t + 1.8)


def lamp(t, x, y, z=1):
    with group(x, y, z):
        v = luma(t)
        glow(0, -30, 174 * v, "ff9a38", 0.33)
        glow(0, -30, 79 * v, "ffb141", 0.48)
        o(0, 2, 28, 4, "0a161e", 0.55)
        p(
            "M-17 0 Q-19 -6 -10 -9 L-8 -17 L9 -17 L10 -10 Q18 -9 17 0Z",
            hg(-16, 16, "572922", "d08c40", "49221d"),
        )
        o(0, -3, 19, 3.8, "5a302a")
        o(0, -4, 18.7, 2.1, "f8b556")
        p(
            "M-11 -17 C-24 -35 -6 -37 -10 -61 L9 -61 C6 -37 24 -35 11 -17Z",
            hg(-12, 15, rgba("ffb64d", 0.72), rgba("ffdf82", 0.24), rgba("fffdb2", 0.85)),
        )
        p("M-11 -17 C-24 -35 -6 -37 -10 -61 L9 -61 C6 -37 24 -35 11 -17", "ffe388", 0.96, 1.48)
        o(0, -60, 9.8, 1.9, "ffe58a", 1, 1.6)
        box(-13, -19, 26, 6, "763d1d", 1, 2)
        box(-8, -23, 16, 4, "4b2b25", 1, 1)
        line(-10, -16, 9, -16, "f9cf6d", 1.7)
        line(-11, -33, -9, -40, "fff5be", 1.36)
        with group(0, -22, 1, 6 * sin(9 * t), v):
            p("M0 0 Q-10 -3 1 -24 C0 -12 11 -5 0 0Z", "ffdb60")
            o(0.25, -6, 3.1, 6.5, "ffffd1")
        glow(0, -33, 36 * v, "ffdd5e", 0.61)
        glow(0, -31, 16 * v, "fff791", 0.66)


def dinh(t, x, y, z, lit=0.8):
    with group(x, y, z):
        glow(0, -73, 220, "feb450", lit * 0.36)
        box(-178, -105, 356, 105, vg(-108, 0, "221f28", "763526", "923720"))
        box(-208, 0, 416, 14, "182932")
        for j in range(-3, 4):
            xx = j * 48
            strength = 0.05 + sat(lit * 1.65 + 0.36 - 0.23 * abs(j)) * 0.95
            if lit < 0.025:
                strength = 0.04
            box(xx - 21, -89, 42, 81, vg(-90, -2, "ffd97d", "f69d3f", "b44524"), strength)
            for d in [0, 1, 2]:
                box(xx - 12 + d * 12, -89, 2.7, 81, "622e21")
            box(xx - 21, -66, 42, 3, "672920")
            box(xx - 21, -31, 42, 3, "672920")
            box(xx + 21, -101, 9, 103, "281d23")
            box(xx + 20, -94, 1.9, 88, "ee9046", 0.81)
            if j in (-2, 0, 2):
                with group(xx + sin(0.64 * t + j) * 2, -30 + 1.5 * cos(0.7 * t + j)):
                    o(0, -8, 7, 8, "39202a")
                    o(0, 11, 13, 16, "39202a")
            if lit > 0:
                glow(xx, -48 + sin(j), 64, "ffbf57", 0.5 * strength * luma(t + j))
        for j in [1, -1]:
            with group(0, 0, j, 0, 1):
                p(
                    "M0 -166 L119 -160 Q192 -106 247 -133 Q241 -105 214 -93 L0 -91Z",
                    vg(-166, -90, "262c3a", "434047", "172734"),
                )
                p("M0 -90 Q218 -84 247 -128 Q221 -107 0 -118Z", "101f2e")
                p(
                    "M0 -166 Q77 -165 119 -160 Q216 -93 252 -145 C247 -112 180 -118 117 -153 L0 -159Z",
                    "794539",
                )
                p("M0 -166 Q77 -165 119 -160 Q216 -93 252 -145", "efa765", 0.9, 2.9)
                p("M0 -101 Q219 -92 245 -125", "bd7955", 0.89, 2.5)
                p("M97 -166 Q123 -165 126 -186 Q130 -170 118 -160 L96 -163Z", "2b2834")
                for u in range(1, 15):
                    line(
                        u * 7, -158 + u * 0.34, 12.5 * u, -112 + 1.7 * cos(u * 0.3), "857260", 1.04, 0.45
                    )
                p("M0 -192 Q111 -189 147 -219 Q136 -181 113 -179 L0 -174Z", "26303e")
                p("M0 -192 Q111 -189 147 -219", "dda15d", 0.8, 2.8)
                box(0, -179, 113, 19, "753025")
                box(0, -178, 110, 2.3, "d89247")
                for j2 in range(6):
                    box(5 + j2 * 18, -175, 6, 17, "281f26")
        o(0, -195, 9, 11, "45303a")
        dot(0, -195, 5, "ce7a3c")
        for j in [-185, 185]:
            with group(j, -95, 1, 4.5 * sin(t * 1.4 + j)):
                line(0, 0, 0, 25, "28161f", 2)
                o(0, 25, 8.7, 12, "ca4420")
                dot(0, 23, 5.5, "ffce66")
                glow(0, 25, 29, "ff8f35", 0.8)
                line(0, 37, 0, 48, "be4120", 2)
        for h in range(3):
            box(-78 - 10 * h, 4 + 6 * h, 156 + 20 * h, 6, "534244")
            box(-77 - 10 * h, 4 + 6 * h, 155 + 20 * h, 1.5, "ba7751")


def crowns(t, x, y, z, seed=47, night=False):
    R = rng(seed)
    main = "0e313d" if night else "244543"
    with group(x, y, z):
        p(
            "M-15 3 Q-9 -59 -28 -128 L-18 -135 L1 -92 L13 -155 L18 -148 L11 -75 L48 -125 L54 -118 Q10 -45 16 3Z",
            main,
        )
        for j in range(43):
            u = R.uniform(-1, 1)
            xx = 100 * u + sin(t * 0.91 + 2 * u) * 2
            yy = -97 - R.random() * 97 * (1 - 0.70 * u * u)
            w = R.uniform(15, 39)
            col = (
                R.choice(["143340", "1b3f4c", "112c3c"])
                if night
                else R.choice(["33584e", "4d674c", "2a5146"])
            )
            o(xx, yy - 7, w, w * 0.75, col)
            o(xx - 2, yy, w, w * 0.72, main)


def landscape(t, drift=0, night=False, dawn=False, light=0, near=False):
    plate(
        ("landscape", night, dawn, light, near),
        lambda: far_land(0, 0, night, dawn, light, near),
        -73,
        -54,
        1464,
        790,
        1.28,
        tx=-0.39 * drift,
    )
    if not near:
        for j in range(16):
            xx = (56 + j * 71 + 13 * sin(t * 0.81 + j) - 0.42 * drift) % 1305
            yy = 427 + 19 * sin(j * 0.52) ** 2
            line(xx, yy, xx + 20 + 9 * cos(t + j), yy, "ffecbf", 1.32, 0.33 + 0.22 * sin(t + j))
        glow(680 - 0.39 * drift, 391, 57, "ffe788", 0.31 * luma(t))
    if not night:
        for j in range(6):
            x = (t * 31 + 166 + j * 27) % 1510 - 70
            y = 167 + 12 * sin(t * 1.6 + j) + j * 6
            h = 7 * sin(t * 7.7 + j * 1.4)
            q((x - 9, y - h), (x - 2, y - 6), (x, y), "473944", 1.88)
            q((x, y), (x + 2, y - 7), (x + 9, y - h), "473944", 1.88)


def far_land(t, drift=0, night=False, dawn=False, light=0, near=False):
    R = rng(122)
    sky = (
        ["0c2441", "174968", "517688", "bc8074"]
        if night
        else ["386a81", "809c93", "f5be80", "ffcb84"]
        if dawn
        else ["27475f", "71627a", "f99567", "fbd179"]
    )
    box(-100, -100, 1550, 820, vg(-80, 395, *sky))
    sx = 739 - drift * 0.08 if night else 381 - drift * 0.08
    sy = 131 if night else 246 if dawn else 227
    if night:
        for j in range(91):
            x = R.uniform(-50, 1320)
            y = R.uniform(0, 330)
            dot(x, y, R.uniform(0.4, 1.5), "fffbd2", 0.55 + 0.3 * sin(t * 2 + j))
    glow(
        sx,
        sy,
        254 if not night else 152,
        "ffb34b" if not night else "b3dcf4",
        0.86 if not night else 0.37,
    )
    dot(sx, sy, 27 if night else 54, "fff6cc" if night else "fff0ac")
    for j in range(19):
        xx = R.uniform(-170, 1350) + 1.6 * t
        yy = R.uniform(68, 287)
        with group(xx, yy, R.uniform(0.42, 1.5)):
            p(
                "M-125 0 Q-62 -3 -44 -9 Q-22 -10 -11 -16 Q5 -21 41 -12 L85 -7 L145 1 L13 -1 L-50 4Z",
                "fbdabd" if not night else "548097",
                0.13 if night else 0.23,
            )
    for j in range(3):
        path = []
        col = (
            ["315975", "224966", "183850"]
            if night
            else ["b27464", "695869", "3b5360"]
            if not dawn
            else ["99917c", "638184", "3d646a"]
        )[j]
        for ii in range(-11, 56):
            m = ii * 29
            y = (
                300
                + j * 42
                + (28 - 6 * j) * sin(m * 0.012 + j * 2.3)
                + 22 * cos(m * 0.018 - j)
                + R.uniform(-8, 8)
            )
            path.append((m - drift * (0.11 + j * 0.07), y))
        poly(path + [(1520, 545), (-197, 545)], col)
    for j in range(72):
        m = j * 22 - 140 - drift * 0.31
        h = R.uniform(11, 39)
        o(m, 421 - h, 19, h, "162f40" if night else "2b4d49")
        if j % 3 == 1:
            p0 = R.uniform(380, 411)
            box(m, p0, 43, 41, "4c4740" if not night else "253342")
            poly([(m - 6, p0), (m + 9, p0 - 14), (m + 36, p0 - 14), (m + 54, p0 + 2)], "422d34")
            box(m + 5, p0 + 5, 9, 9, "efad58", 0.74)
    if near:
        crowns(t, 215, 470, 1.42, 117, True)
        crowns(t, 1115, 467, 1.66, 16, True)
        dinh(t, 656, 438, 1.52, light)
        for i in range(2):
            crowns(t, 68 + i * 1170, 472, 1.38, 358 + i, True)
        box(-180, 479, 1590, 282, vg(480, 720, "35323b", "0c2330"))
        poly(
            [(498, 465), (827, 465), (1100, 720), (160, 720)],
            vg(460, 724, "f7a339", "98572d"),
            0.41 * light,
        )
        for j in range(114):
            x = R.uniform(-80, 1370)
            y = R.uniform(486, 725)
            line(x, y, x + R.uniform(6, 34), y - 0.2, "ddae76", 1.4, R.random() * 0.32)
        return
    dinh(t, 683 - drift * 0.34, 412, 0.53, 0.55 if not dawn else 0.05)
    crowns(t, 1047 - drift * 0.47, 443, 0.87, 21, night)
    crowns(t, 143 - drift * 0.48, 422, 0.74, 77, night)
    box(
        -190,
        423,
        1660,
        163,
        vg(423, 578, "527982" if dawn else "856f6b", "edac73" if not dawn else "c8d1a3", "3e6869"),
    )
    for j in range(137):
        xx = R.uniform(-20, 1320) + sin(0.94 * t + j) * 4
        yy = R.uniform(424, 501)
        line(xx, yy, xx + R.uniform(4, 54), yy, "416569", 1.63, R.uniform(0.25, 0.72))
    for j in range(40):
        xx = sx + R.uniform(-72, 72) + sin(2 * t + j) * 5
        yy = R.uniform(424, 499)
        line(xx, yy, xx + R.uniform(4, 61), yy, "ffe9a3", R.uniform(1.1, 3.6), 0.67 + 0.16 * sin(t + j))
    poly(
        [(-160, 459), (278, 498), (573, 495), (1034, 478), (1460, 475), (1460, 741), (-160, 741)],
        "384c3e",
    )
    box(-90, 515, 1640, 231, vg(498, 742, "c09562" if dawn else "b57b4f", "604841", "202f36"))
    for j in range(144):
        v = R.uniform(466, 534)
        x = R.uniform(-170, 1510) - drift * 0.62
        if v < 491 and x > 100 and x < 800:
            continue
        q((x - 16, v), (x, v - 2), (x + 23, v - 1), "76854c", 4, 0.74)
        for dx in (-12, 0, 9):
            line(x, v, x + dx + 3 * sin(t + j), v - R.uniform(6, 21), "344b3a", 1.9, 0.94)
    for j in range(129):
        x = R.uniform(-170, 1610) - drift
        y = R.uniform(523, 694)
        line(
            x,
            y,
            x + R.uniform(3, 46),
            y + R.uniform(-2, 1),
            "ffcb83" if j % 3 else "473939",
            R.uniform(0.7, 2.4),
            0.25,
        )


def wood(x, y, w, h, seed=312, base="75452e", side="412929", vert=False):
    if w * h >= 15000:
        return plate(
            ("wood", seed, base, side, vert),
            lambda: grain(0, 0, w, h, seed, base, side, vert),
            0,
            0,
            w,
            h,
            1.05,
            tx=x,
            ty=y,
        )
    grain(x, y, w, h, seed, base, side, vert)


def grain(x, y, w, h, seed, base, side, vert):
    R = rng(seed)
    box(x, y, w, h, grad(x, y, x + w if vert else x, y if vert else y + h, base, side))
    for i in range(max(3, int((w if vert else h) * 0.48))):
        lo = R.uniform(0, 0.77)
        hi = min(1.0, lo + R.uniform(0.11, 0.55))
        if vert:
            xx = x + w * R.random()
            a = (xx, y + lo * h)
            b = (xx + R.uniform(-1.5, 1.5), y + h * (hi + lo) * 0.5)
            c = (xx, y + h * hi)
        else:
            yy = y + h * R.random()
            a = (x + lo * w, yy)
            b = (x + w * (hi + lo) * 0.5, yy + R.uniform(-1.5, 1.5))
            c = (x + w * hi, yy)
        q(a, b, c, "f4b569" if i % 3 else "291e22", R.uniform(0.4, 1.6), R.uniform(0.11, 0.43))


def sign(t, words):
    plate(("notice", tuple(words)), lambda: draw_sign(words), 650, 151, 460, 454, 1.7)


def draw_sign(words):
    with group(879, 298, 1):
        for x in [-128, 106]:
            wood(x, -137, 22, 408, round(383 + x), "865034", "312627", True)
        o(0, 255, 218, 14, "19202a", 0.36)
        with group(0, 0, 1, -1.5):
            box(-177, -116, 360, 245, "311f20", 1, 5)
            wood(-176, -117, 352, 16, 76, "d48a4d")
            wood(-176, -101, 16, 212, 78, "aa6841", "583929", True)
            wood(160, -101, 16, 212, 79, "77462a", "42262a", True)
            wood(-176, 111, 352, 16, 75, "a26437")
            box(-160, -101, 320, 212, grad(-160, -100, 160, 120, "375246", "203835", "142e31"))
            R = rng(555)
            for j in range(175):
                x = R.uniform(-154, 115)
                y = R.uniform(-93, 106)
                line(x, y, x + R.uniform(4, 34), y - 2, "d4e6b9", R.uniform(0.8, 3), 0.027)
            for x in [-168, 168]:
                for y in [-109, 118]:
                    dot(x, y, 2.8, "2f2423")
                    dot(x - 1, y - 0.6, 1.1, "f6b678")
            p("M-157 -101 L-100 67 L-61 5 L-60 -101Z", "ead7a3", 0.073)
            for i, word in enumerate(words):
                txt(word, 0, 17 + (i - (len(words) - 1) * 0.5) * 67, 52, "fff2ce", 1, "chalk", maxw=284)
            q((-107, 72), (13, 66), (111, 70), "e0e0b5", 1.7, 0.9)


def nearfield(t, xshift, night=False):
    for j in range(3):
        bamboo(t, 70 + j * 35 - xshift, 683, 1.39, [-8, 5, -17][j], night, 271 + j, True)
    for j in range(2):
        bamboo(t, 1272 + j * 108 - xshift * 0.4, 637, 1.44, -7 - 9 * j, night, 335 + j, True)
    p("M-7 546 Q202 659 525 672 Q853 707 1071 629 Q1198 604 1286 554 L1282 727 L-7 733Z", "0a2731", 0.67)
    R = rng(5)
    for i in range(130):
        x = R.uniform(-181, 1510) - xshift
        y = 682 - 97 * (abs(636 - x) / 670) ** 2 + R.uniform(-6, 28)
        h = R.uniform(7, 51)
        u = x + R.uniform(-27, 27) + sin(t * 1.22 + x) * 4
        poly(
            [(x - 5, y + 12), (u, y - h), (x + 6, y + 10)],
            R.choice(["12363b", "082631", "12393a", "23453f"]),
        )
