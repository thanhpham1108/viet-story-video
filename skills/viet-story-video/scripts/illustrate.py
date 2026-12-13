"""Bối cảnh vẽ theo lớp. Vật ở gần đi nhanh hơn, máy quay có điểm dừng."""

from math import cos, pi, sin

import ve as v
from lang import bamboo, lamp, landscape, nearfield, sign, wood
from nhan_vat import seated, walk
from ve import (
    box,
    curve,
    dot,
    glow,
    grad,
    group,
    hg,
    line,
    motes,
    o,
    p,
    poly,
    q,
    rgba,
    rng,
    sat,
    slow,
    smooth,
    txt,
    vg,
)

INK, GOLD, MILK = "061723", "ffd375", "fff4d5"


def village(s, t, d):
    u = slow(t / d)
    night = s["time"] == "night"
    dawn = s["time"] == "dawn"
    # Constant walking speed until the last half-step. The ankle follows actual distance.
    stop = min(3.3, d * 0.61)
    f = sat(t / stop)
    move = f if f < 0.78 else 0.78 + 0.22 * (1 - (1 - (f - 0.78) / 0.22) ** 2) * 0.5
    dist = 445 * move / 0.89
    with group(640, 360, 1.02 + 0.34 * u):
        with group(-640 - 100 * u, -360 + 36 * u):
            landscape(t, 84 * u, night, dawn, light=0.6)
            sign(t, s["sign"])
            walk(
                t,
                111 + dist,
                604,
                1.055,
                dist / 1.055,
                1 - smooth((f - 0.78) / 0.22),
                3 - 9 * smooth(f) + 4 * sin(t * 1.6) * u,
                0.36 * u,
                s.get("character", 0),
                True,
                0,
                0.57 * smooth((t - stop - 0.26) / 0.76),
            )
            nearfield(t, 64 * u, night)
    motes(t, 33, not dawn)


def study(s, t, d):
    u = slow(t / d)
    box(0, 0, 1280, 720, vg(0, 720, "0b1425", "59342c", "0a1926"))
    with group(640, 350, 1 + 0.125 * u):
        with group(-640 - 43 * u, -350 - 12 * u):
            for j in range(17):
                x = j * 90 - 74
                wood(x, -70, 88, 720, 15 + j, "6d4636", "2e2727", True)
            with v.window(315, 65, 882, 356):
                with group(182 - 12 * u, 32, 0.77):
                    landscape(t, 12 * u, night=True, light=0.73)
            for x in [304, 535, 771, 997, 1190]:
                wood(x, 25, 20, 425, x, "513124", "1b1820", True)
            wood(286, 43, 960, 29, 830)
            wood(286, 419, 974, 28, 835)
            box(286, 72, 916, 352, vg(70, 408, rgba("121d29", 0), rgba("221822", 0.62)))
            glow(864, 438, 448, "ffab42", 0.53)
            for z in [510, 1029]:
                wood(z, 493, 30, 270, z, "653525", "211a1d", True)
            wood(410, 467, 751, 78, 489, "ac6a38", "46221e")
            poly(
                [(480, 438), (1110, 438), (1161, 493), (405, 493)],
                hg(480, 1161, "673826", "c17c45", "70462b"),
            )
            # Giấy và các dòng mực nằm đúng dưới ngòi bút.
            poly([(772, 455), (933, 455), (991, 485), (800, 485)], "efd49d")
            for j in range(5):
                line(
                    793 + 4 * j,
                    458 + j * 5,
                    862 + j * 4 + 30 * min(1, t * 0.64),
                    458 + j * 5,
                    "73382d",
                    1.28,
                    0.81,
                )
            # Chân ghế chịu trọng lượng cơ thể, vạt áo phủ lên mép ghế.
            for cx in (568, 721):
                wood(cx, 550, 21, 270, cx, "9e583b", "241821", True)
            wood(541, 551, 226, 37, 132, "9e583b", "241821")
            p(
                "M626 493 Q714 451 812 527 L818 733 L772 735 L749 559 L664 554Z",
                vg(485, 715, "202e3a", "0e1822"),
            )
            p(
                "M642 516 Q752 488 774 541 L771 739 L712 739 L703 566 Q633 568 642 516Z",
                vg(500, 655, "334451", "0f1f2a"),
            )
            with group(712, 521, 1.63):
                seated(t, 0, 0, 1, s.get("character", 0), 11 + 4 * sin(t * 1.25), 0.23, write=True)
            lamp(t, 1047, 475, 1.96)
            glow(1036, 349, 207, "ffae38", 0.27)
            for i in range(3):
                with group(492 + i * 8, 466 - i * 17, 1, -1 + i * 1.4):
                    box(-64, -15, 159, 19, "753d2a" if i == 0 else "153537", 1, 2)
                    box(-59, -13, 148, 13, "d7b586", 1, 2)
                    line(-56, -6, 87, -6, "826342", 0.7)
            box(-90, 511, 1460, 298, vg(511, 724, rgba("011622", 0.1), INK))
    motes(t, 53, True)


def ferry(t, x, y, z, night):
    w = sin(1.52 * t)
    with group(x, y + 2.1 * w, z, -1.4 * w):
        o(0, 11, 241, 16, "162c32", 0.54)
        for j in range(14):
            dx = -153 + 26 * j + 6 * sin(2 * t + j)
            line(dx, 17 + 6 * sin(j * 0.9), dx + 55, 17 + 6 * sin(j * 0.9), "ffd493", 2, 0.44)
        p(
            "M-229 -45 Q-119 -1 0 -8 Q177 -16 235 -57 Q204 -1 140 3 Q0 18 -137 5 Q-196 0 -229 -45Z",
            vg(-47, 14, "ae5c31", "633329", "20202a"),
        )
        p("M-229 -45 Q-141 -5 4 -12 Q170 -18 235 -57", "f5ac5e", 1, 5)
        p("M-210 -28 Q0 30 214 -35", "e8a563", 0.7, 1.8)
        for i in [-115, -51, 60, 125]:
            line(i, -102, i, -17, "2d2526", 7)
            line(i + 2, -98, i + 2, -22, "b27942", 1.3)
        p(
            "M-143 -93 Q-135 -148 -89 -149 L91 -149 Q130 -149 145 -99 Q43 -82 -143 -93Z",
            vg(-150, -82, "ffcc77", "b87547", "42292a"),
        )
        for j in range(31):
            dx = -139 + j * 9.27
            curve(
                (dx, -94 - 4 * cos(j * 0.22)),
                (dx * 0.85, -131),
                (dx * 0.74, -146),
                (dx * 0.63, -147),
                "ffde86" if j % 2 else "432c26",
                1.63,
                0.67,
            )
        p("M-143 -93 Q0 -84 145 -100", "ffe791", 0.9, 2.6)
        for i in [-106, -52, 17, 76]:
            o(i, -49, 16, 19, "142532")
            p(f"M{i - 20} -10 Q{i - 27} -44 {i} -44 Q{i + 22} -44 {i + 22} -14Z", "142532")
        with group(165, -27, 1, -22 + 13 * sin(2.15 * t)):
            line(0, -43, 0, 72, "352026", 4)
            o(0, 54, 6, 24, "2e2022")
        line(126, -98, 126, -82, "351d1b", 1.5)
        with group(126, -77, 1, 5 * w):
            o(0, 3, 10, 15, "e05327")
            glow(0, 3, 72, "ffb22f", 0.9 if night else 0.54)
            o(0, 2, 5, 12, "ffe584")
            line(0, 19, 0, 29, "ac3923", 3)


def river(s, t, d):
    night, dawn = s["time"] == "night", s["time"] == "dawn"
    u = t / d
    drift = 86 * slow(u)
    with group(640, 360, 1.02 + 0.074 * slow(u)):
        with group(-640, -360):
            landscape(t, drift, night, dawn, light=0.75)
            box(
                -50,
                420,
                1400,
                357,
                vg(
                    420,
                    738,
                    *(
                        ["36637a", "184458", "09202c"]
                        if night
                        else ["edac73", "976671", "1c4651"]
                        if not dawn
                        else ["f1d69a", "7fada8", "1a4a53"]
                    ),
                ),
            )
            r = rng(731)
            sun_x = (739 if night else 381) - drift * 0.08
            for i in range(262):
                y = r.uniform(424, 694)
                z = (y - 380) / 290
                a = 0.17 + 0.21 * sin(t * 1.8 + i) ** 2
                if i % 3:
                    x = (r.uniform(0, 1470) + z * t * 11 + 9 * sin(1.3 * t + i)) % 1470 - 110
                    col = r.choice(["162c3a", "fff1cf", "372f39", "42808a"])
                else:
                    x = sun_x + r.gauss(0, 69 * z) + 19 * cos(2 * t + i)
                    col = "f7e7c1" if night else "fff6bd"
                    a *= 1.98
                line(x, y, x + z * r.uniform(7, 72), y, col, 0.6 + 2.3 * z, a)
            ferry(t, 598 + (300 if night else 364) * u, 481 + 38 * u, 0.84 + 0.12 * u, night)
            # Bờ gần và cọc gỗ trôi lệch nhanh hơn dãy nhà ở lớp xa.
            for i in range(3):
                x = 1171 + i * 85 - 1.3 * drift
                y = 510 - i * 21
                wood(x, y, 34, 217, 197 + i, "4d3230", "112435", True)
                o(x + 16, y, 17, 5, "915c37")
                if i:
                    q((x - 72, y + 48), (x - 31, y + 71), (x + 9, y + 28), "1d1d26", 4)
            for i in range(3):
                bamboo(t, 103 + 51 * i - 1.32 * drift, 763, 1.46, -8 + i * 8, night, 109 + i, True)
            p("M-16 689 Q127 553 355 673 Q477 699 624 742 L-16 746Z", "0c242d")
            p("M965 721 Q1150 566 1299 587 L1293 745 L949 742Z", "0b1e2b")
    motes(t, 27, night)


def desk(t, d):
    u = slow(t / d)
    box(0, 0, 1280, 720, vg(0, 720, "1d2932", "382826", "1b2730"))
    for i in range(11):
        wood(-170 - u * 26, i * 76 - 48, 1580, 75, 251 + i, "613f2b", "492b27")
    box(
        0,
        0,
        1280,
        720,
        grad(140, 100, 1146, 603, rgba("041a25", 0.9), rgba("0a2d36", 0.62), rgba("e6974c", 0.18)),
    )
    glow(1143, 377, 521, "ffa445", 0.78)
    lamp(t, 1164 - 21 * u, 438, 2.87)
    with group(581 - u * 20, 367, 1.12, 19):
        box(-5, -192, 12, 312, "302c29", 1, 3)
        box(-4, -175, 3, 295, "e3c171")
        box(-9, 97, 19, 32, "df9e49", 1, 3)
        poly([(-8, 127), (8, 127), (0, 159)], "f8cf77")
        line(0, 135, 0, 156, "402d2c", 1.5)


def book(s, t, d):
    desk(t, d)
    u = slow(t / d)
    arrival = 1 - (1 - sat(t / min(1.3, d * 0.42))) ** 3
    with group(832 - 23 * u, 350 + 80 * (1 - arrival), 0.88 + 0.13 * u, -7 + 5 * arrival + 2 * u):
        box(-153, -215, 356, 465, "100e15", 0.37, 9)
        box(-170, -224, 355, 458, "4b221e", 1, 8)
        box(-151, -223, 329, 449, "e5be82", 1, 9)
        for j in range(8):
            line(168 + j, -204, 168 + j, 213, "70513a", 0.86, 0.6)
        box(-165, -231, 330, 452, grad(-155, 5, 168, -15, "0c2d31", "20514c", "0b323b"), 1, 7)
        box(-164, -227, 25, 443, hg(-164, -136, "173334", "3e7766", "0a3238"))
        line(-132, -228, -132, 217, "b69553", 1.3, 0.64)
        box(-123, -207, 265, 402, GOLD, 0.55, 3, 1.3)
        box(-116, -199, 251, 386, GOLD, 0.58, 3, 1)
        for side in [-1, 1]:
            with group(9, -115 * side, 1, 0, side):
                line(-77, 0, -16, 0, GOLD, 1.4)
                line(16, 0, 77, 0, GOLD, 1.4)
                poly([(-6, 0), (0, -6), (6, 0), (0, 6)], GOLD)
                q((-28, 0), (0, 22), (28, 0), GOLD, 1.5)
        poly([(71, 222), (108, 222), (108, 275), (89, 260), (71, 275)], "b84931")
        for j, name in enumerate(s["cover"]):
            txt(
                name,
                10,
                13 + (j - (len(s["cover"]) - 1) * 0.5) * 53,
                42,
                MILK,
                arrival,
                "chalk",
                maxw=235,
            )
        # Ánh sáng lướt qua đường dập nổi.
        with v.window(-164, -228, 328, 448):
            x = -403 + 885 * slow((t - 0.19) / min(2.28, d * 0.7))
            box(
                x - 145,
                -240,
                290,
                478,
                grad(x - 82, 0, x + 44, 54, rgba("ffe096", 0), rgba("ffe096", 0.14), rgba("ffe096", 0)),
            )
    motes(t, 39, True)


def night(t, d, prop="well"):
    # Truyện tôn giáo có thể kể bằng trời, nước và đồ vật, không cần gương mặt.
    u = slow(t / d)
    box(0, 0, 1280, 720, vg(0, 580, "050e23", "223553", "b77d67", "edad69"))
    r = rng(1787)
    for j in range(320):
        x = (r.uniform(0, 1280) - t * 0.8) % 1280
        y = r.uniform(0, 407)
        dot(x, y, r.uniform(0.28, 1.43), "f6efe4", 0.62 + 0.34 * sin(0.9 * t + 2 * j))
    glow(924 - 12 * u, 165, 195, "ffe3ad", 0.47)
    dot(924 - 12 * u, 165, 42, "fff3d4")
    for i, (col, y) in enumerate([("866071", 388), ("5c4358", 421), ("3f3348", 455), ("241e32", 529)]):
        pts = []
        for j in range(79):
            x = j * 22 - 125 - 25 * u * i
            pts.append((x, y + 26 * sin(0.01 * x + i + u * i * 0.19) - r.uniform(0, 19)))
        poly(pts + [(1392, 800), (-152, 800)], col)
    with group(-39 * u, 0):
        p(
            "M-62 542 Q301 461 602 578 Q939 445 1430 537 L1427 770 L-47 764Z",
            vg(495, 720, "624037", "131d2c"),
        )
        if prop == "sky":
            for j in range(11):
                x = 626 + 49 * j
                y = 273 + 67 * sin(1.25 * j) + 12 * cos(t * 0.31 + j)
                a = smooth((t - 0.074 * j) / 0.4) * (0.81 + 0.17 * cos(t * 1.9 + j))
                glow(x, y, 33, GOLD, 0.83 * a)
                with group(x, y, 0.81, 4 * sin(t * 0.7 + j)):
                    p("M-9 0 Q0 0 0 -13 Q0 0 9 0 Q0 0 0 13 Q0 0 -9 0Z", MILK, a)
            return
        o(872, 586, 227, 25, "251e29", 0.68)
        for row in range(4):
            for j in range(8):
                x = 741 + 32 * j + 6 * (row % 2)
                y = 458 + 31 * row + 14 * sin(j * pi / 7)
                box(x, y, 31, 30, vg(y, y + 33, "b58a60", "533537"), 1, 5)
        o(872, 455, 138, 28, "c59469")
        o(872, 456, 107, 17, "231d2a")
        if prop == "cistern":
            p(
                "M986 438 Q1063 430 1024 522 L1052 554 L992 540 Q990 493 955 463Z",
                vg(442, 557, "bc7745", "822d2d"),
            )
            p("M973 456 Q1004 465 1021 531", "f6c675", 0.83, 3)
            lamp(t, 1091, 569, 1.19)
            return
        o(872, 463, 85, 7, "485267")
        for x in [752, 986]:
            wood(x, 251, 17, 212, x, "6b4534", "281c28", True)
        wood(730, 246, 297, 23, 10, "976039", "39232c")
        o(866, 270, 30, 30, "422737")
        o(866, 270, 21, 21, "80604a", 1, 6)
        bucket = 304 + 174 * slow(t / d)
        with v.window(833, 282, 98, 178):
            line(878, 251, 878, bucket, "bb8c55", 3.2)
            q((849, bucket + 16), (878, bucket - 25), (907, bucket + 16), "241b21", 3)
            poly(
                [(847, bucket + 16), (907, bucket + 16), (899, bucket + 61), (854, bucket + 61)],
                hg(846, 911, "57352d", "af7046", "3e2424"),
            )
            o(877, bucket + 16, 30, 6, "291e26")
            for k in [23, 52]:
                line(850, bucket + k, 904, bucket + k, "e1b15e", 2)
        lamp(t, 1033, 567, 1.27)
    motes(t, 20, True)


def wind(s, t, d):
    """Kể bằng một chiếc áo. Vạt áo bị gió cuốn rồi nút cài được mở."""
    u = slow(t / d)
    cold = s["time"] == "wind"
    strength = (0.82 + 0.18 * sin(t * 2.4)) if cold else 0.62 * (1 - u)
    box(
        0,
        0,
        1280,
        720,
        vg(0, 572, *(["162e48", "597d8b", "a4b8b0"] if cold else ["285876", "edab63", "fbc17c"])),
    )
    glow(985, 163, 350, "ffce7a", 0.18 if cold else 0.88)
    dot(985, 163, 53, "fff2b7", 0.25 if cold else 0.96)
    for j in range(3):
        pts = [(i * 29, 354 + 68 * j + 36 * sin(i * 0.3 + j + u)) for i in range(-3, 49)]
        poly(
            pts + [(1392, 731), (-93, 731)],
            (["426170", "2b4a5a", "162f42"] if cold else ["b2694e", "7b5149", "304549"])[j],
        )
    p("M-47 610 Q644 481 1334 585 L1334 780 L-47 758Z", vg(491, 707, "384749", "071a27"))
    for j in range(38):
        x = (t * (180 if cold else 48) + j * 139.2) % 1590 - 242
        y = 110 + (j * 173) % 435 + 9 * cos(t * 2 + j)
        q((x - 64 * strength, y + 3), (x + 3, y - 11), (x + 57, y), "f4eacf", 1.4, 0.19 * strength)
        if j % 4 == 0:
            with group(x + 43, y - 5, 0.86, 35 * sin(t * 3 + j)):
                p("M-14 0 Q1 -10 17 0 Q2 12 -14 0Z", "e5af50", 0.8)
    with group(790, 271, 1 + 0.09 * u, 2 * sin(t * 2.2) * strength):
        # Móc áo đứng yên, vạt áo đổi độ mở theo nhịp kể.
        wood(-8, -141, 18, 489, 518, "75452e", "211d22", True)
        wood(-145, -10, 287, 16, 184)
        loose = (1 - u) * 0.85 if cold else u
        dx = 82 * strength * sin(t * 2.78 + 0.3)
        for side in [-1, 1]:
            with group(0, 0, side, 0, 1):
                pts = []
                for i in range(24):
                    r = i / 23
                    w = 114 + 50 * r + side * (dx + 103 * strength) * r**1.82
                    pts.append((w + 6 * sin(i * 0.7 - 5 * t), r * 238 + 6 * sin(i - 3 * t)))
                for i in range(23, -1, -1):
                    r = i / 23
                    w = 6 + 84 * r * loose + side * (dx + 97 * strength) * r**1.82
                    pts.append((w, r * 239 + 2 * sin(i * 0.8 - 4 * t)))
                poly(pts, grad(-6, 15, 145, 178, "f8a454", "9a4633", "4b2732"))
                poly(pts[24:], GOLD, 0.93, 4)
                p("M0 0 Q60 -82 126 0 L44 39Z", vg(-54, 39, "802f29", "d37743"))
                line(0, 1, 44, 39, GOLD, 2.6)
        o(0, 7, 14, 13, "cea75e")
        dot(-4, 5, 6, "fff1c2")
    motes(t, 24, not cold)
