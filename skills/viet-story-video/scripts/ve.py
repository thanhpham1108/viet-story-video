"""Bộ nét vẽ cho đoạn phim hoạt họa. Tọa độ gốc 1280 × 720, tính theo giây."""

import random
import re
from collections import OrderedDict
from contextlib import contextmanager
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import skia as sk

DIR = Path(__file__).resolve().parent
FONTS = DIR.parent / "assets" / "fonts"
rng = random.Random
tau = pi * 2
C = None


def sat(u):
    return max(0.0, min(1.0, u))


def smooth(u):
    u = sat(u)
    return u * u * (3 - 2 * u)


def slow(u):
    u = sat(u)
    return u * u * u * (10 + u * (6 * u - 15))


def out(u):
    return 1 - (1 - sat(u)) ** 3


def lerp(a, b, u):
    return a + (b - a) * u


def fade(t, a, b, h=0.4):
    return smooth((t - a) / h) * smooth((b - t) / h)


def space(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def key(t, points):
    for (a, x), (b, y) in zip(points, points[1:]):
        if t <= b:
            return lerp(x, y, smooth((t - a) / (b - a)))
    return points[-1][1]


@contextmanager
def group(x=0, y=0, z=1, r=0, zy=None):
    C.save()
    C.translate(x, y)
    if r:
        C.rotate(r)
    C.scale(z, z if zy is None else zy)
    try:
        yield
    finally:
        C.restore()


@contextmanager
def window(x, y, w, h):
    C.save()
    C.clipRect(sk.Rect.MakeXYWH(x, y, w, h), True)
    try:
        yield
    finally:
        C.restore()


@lru_cache(800)
def val(col):
    if isinstance(col, int):
        return col
    return 0xFF000000 | int(col.lstrip("#"), 16)


def rgba(col, a=1):
    code = val(col)
    return (code & 0xFFFFFF) | (round((code >> 24) * sat(a)) << 24)


def tint(a, b, u):
    a = val(a)
    b = val(b)
    return 0xFF000000 + sum(round(lerp((a >> i) & 255, (b >> i) & 255, u)) << i for i in (0, 8, 16))


@lru_cache(1024)
def solid(code, w):
    p = sk.Paint(AntiAlias=True, Color=code)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


def brush(col, a=1, w=0):
    if isinstance(col, tuple):
        col = as_shader(col)
    if isinstance(col, sk.Shader):
        p = sk.Paint(AntiAlias=True, Shader=col)
        p.setAlphaf(sat(a))
        if w:
            p.setStyle(sk.Paint.kStroke_Style)
            p.setStrokeWidth(w)
        return p
    return solid(rgba(col, a), w)


def grad(x, y, x2, y2, *cols, pos=None):
    return ("linear", (x, y, x2, y2), tuple(map(val, cols)), tuple(pos) if pos else None)


def vg(y, y2, *cols):
    return grad(0, y, 0, y2, *cols)


def hg(x, x2, *cols):
    return grad(x, 0, x2, 0, *cols)


def rad(x, y, r, *cols):
    return ("radial", (x, y, max(0.01, r)), tuple(map(val, cols)), None)


@lru_cache(192)
def as_shader(desc):
    kind, coord, colors, pos = desc
    if kind == "radial":
        return sk.GradientShader.MakeRadial(coord[:2], coord[2], list(colors))
    return sk.GradientShader.MakeLinear([coord[:2], coord[2:]], list(colors), pos)


# Some CPU builds rasterize even a single full-frame gradient very slowly.
# Cache the field in local coordinates, then composite animated opacity and camera.
@lru_cache(44)
def field(width, height, desc):
    scale = min(1.0, 870 / max(width, height))
    w0, h0 = max(1, round(width * scale)), max(1, round(height * scale))
    s = sk.Surface(w0, h0)
    c = s.getCanvas()
    c.scale(w0 / width, h0 / height)
    c.drawRect(sk.Rect.MakeWH(width, height), brush(desc))
    return s.makeImageSnapshot()


sampling = sk.SamplingOptions(sk.FilterMode.kLinear)


def tile(x, y, w, h, desc, a):
    if isinstance(desc, tuple):
        kind, coord, colors, pos = desc
        if kind == "linear":
            x1, y1, x2, y2 = coord
            local = (
                x1 - x if x1 != x2 else 0,
                y1 - y if y1 != y2 else 0,
                x2 - x if x1 != x2 else 0,
                y2 - y if y1 != y2 else 0,
            )
        else:
            local = (coord[0] - x, coord[1] - y, coord[2])
        desc = kind, tuple(round(n, 3) for n in local), colors, pos
    im = field(round(w, 3), round(h, 3), desc)
    C.drawImageRect(im, sk.Rect.MakeXYWH(x, y, w, h), sampling, sk.Paint(Alphaf=sat(a)))


def box(x, y, w, h, col, a=1, rr=0, stroke=0):
    if a < 0.004 or h <= 0 or w <= 0:
        return
    if not rr and not stroke and w * h >= 20000 and (isinstance(col, tuple) or a < 1):
        return tile(x, y, w, h, col, a)
    rc = sk.Rect.MakeXYWH(x, y, w, h)
    p = brush(col, a, stroke)
    if rr:
        C.drawRoundRect(rc, rr, rr, p)
    else:
        C.drawRect(rc, p)


def o(x, y, rx, ry, col, a=1, w=0):
    if min(rx, ry) <= 0 or a < 0.004:
        return
    C.drawOval(sk.Rect.MakeXYWH(x - rx, y - ry, 2 * rx, 2 * ry), brush(col, a, w))


def dot(x, y, r, col, a=1):
    if r > 0 and a >= 0.004:
        C.drawCircle(x, y, r, brush(col, a))


def glow(x, y, r, col="ffd481", a=1):
    if a < 0.004 or r <= 0:
        return
    size = 144 if r > 45 else 38
    desc = rad(size, size, size, col, rgba(col, 0.31), rgba(col, 0.072), rgba(col, 0))
    im = field(2 * size, 2 * size, desc)
    C.drawImageRect(im, sk.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), sampling, sk.Paint(Alphaf=sat(a)))


def line(x, y, x2, y2, col, w=1, a=1):
    if a >= 0.004 and w > 0:
        C.drawLine(x, y, x2, y2, brush(col, a, w))


def draw(path, col, a=1, w=0):
    if a >= 0.004:
        C.drawPath(path, brush(col, a, w))


def poly(points, col, a=1, w=0):
    if len(points) < 2 or a < 0.004:
        return
    path = sk.Path()
    path.moveTo(*points[0])
    for pt in points[1:]:
        path.lineTo(*pt)
    if not w:
        path.close()
    draw(path, col, a, w)


@lru_cache(2000)
def parse(data):
    tokens = re.findall(r"[MLCQZ]|[-+]?(?:\d*\.)?\d+(?:[eE][-+]?\d+)?", data)
    p = sk.Path()
    i = 0
    while i < len(tokens):
        cmd = tokens[i]
        i += 1
        if cmd == "Z":
            p.close()
            continue
        n = {"M": 2, "L": 2, "C": 6, "Q": 4}[cmd]
        args = [float(x) for x in tokens[i : i + n]]
        if cmd == "M":
            p.moveTo(*args)
        elif cmd == "L":
            p.lineTo(*args)
        elif cmd == "Q":
            p.quadTo(*args)
        else:
            p.cubicTo(*args)
        i += n
    return p


def p(data, col, a=1, w=0):
    draw(parse(data), col, a, w)


def q(a, b, d, col, w=1, opacity=1):
    z = sk.Path()
    z.moveTo(*a)
    z.quadTo(*b, *d)
    draw(z, col, opacity, w)


def curve(a, b, d, e, col, w=1, opacity=1):
    z = sk.Path()
    z.moveTo(*a)
    z.cubicTo(*b, *d, *e)
    draw(z, col, opacity, w)


@lru_cache(8)
def fontfile(b):
    name = (
        "Lora-Italic.ttf"
        if b == "chalk"
        else "BeVietnamPro-" + ("ExtraBold" if b else "SemiBold") + ".ttf"
    )
    face = sk.Typeface.MakeFromFile(str(FONTS / name))
    if face is None:
        raise ValueError("Không đọc được phông " + name)
    return face


@lru_cache(370)
def ft(size, b=True):
    f = sk.Font(fontfile(b), size)
    f.setSubpixel(True)
    f.setHinting(sk.FontHinting.kNone)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    return f


def width(s, size, b=True):
    return ft(size, b).measureText(s)


def txt(s, x, y, size, col="fff1ca", a=1, b=True, align="c", stroke=0, maxw=None):
    if a < 0.004 or not s:
        return
    f = ft(size, b)
    w = f.measureText(s)
    if maxw and w > maxw:
        f = ft(round(size * maxw / w, 2), b)
        w = f.measureText(s)
    x = x - (w / 2 if align == "c" else 0 if align == "l" else w)
    C.drawString(s, x, y, f, brush(col, a, stroke))


def motes(t, count=45, light=False):
    R = rng(9780)
    for j in range(count):
        x = (R.uniform(0, 1280) + t * R.uniform(2, 11) + 12 * sin(t * 0.77 + j)) % 1280
        y = (R.uniform(0, 720) - t * R.uniform(2, 7) + 9 * cos(t * 0.8 + j * 13)) % 720
        r = R.uniform(0.35, 1.8)
        flick = sat(0.30 + 0.57 * sin(t * (1.8 if light else 0.8) + j * 5.82))
        if light and j % 3 == 1 and y > 245:
            glow(x, y, 12, "ffd65b", flick * 0.72)
        dot(x, y, r, "ffe18a" if light else "ffdeb4", flick * 0.69)


def caption(t, pg):
    arr = pg["words"]
    s = pg["text"]
    size = min(35, round(1100 * 35 / max(1, width(s, 35)), 2))
    line_width = width(s, size)
    x = 640 - line_width / 2
    y = 665
    txt(s, x, y, size, "08151c", 0.82, True, "l", 6)
    txt(s, x, y, size, "fffaf2", 1, True, "l")
    n = 0
    left = ""
    for word, (aa, bb) in arr:
        a = aa - 0.055
        b = bb + 0.05
        if t < a:
            break
        upto = (left + " " + word).strip()
        if t < b:
            n = lerp(width(left, size), width(upto, size), sat((t - a) / (b - a)))
        else:
            n = width(upto, size)
        left = upto
    if n > 0.1:
        with window(x - 4, 595, n + 5, 110):
            txt(s, x, y, size, "ffda6a", 1, True, "l")


# Cache a bounded number of reusable transparent drawings, shared between adjacent shots.

_plates = OrderedDict()
_memory = 0


def plate(key, fn, x, y, w, h, z=1.25, alpha=1, tx=0, ty=0):
    global C, _memory
    tag = (key, w, h, z)
    if tag in _plates:
        im = _plates.pop(tag)
        _plates[tag] = im
    else:
        surf = sk.Surface(max(1, round(w * z)), max(1, round(h * z)))
        main = C
        try:
            C = surf.getCanvas()
            C.clear(sk.ColorTRANSPARENT)
            C.scale(z, z)
            C.translate(-x, -y)
            fn()
            im = surf.makeImageSnapshot()
        finally:
            C = main
        _plates[tag] = im
        _memory += im.width() * im.height() * 4
        while _memory > 64 * 1024 * 1024 and len(_plates) > 1:
            _, dropped = _plates.popitem(last=False)
            _memory -= dropped.width() * dropped.height() * 4
    rc = sk.Rect.MakeXYWH(x + tx, y + ty, w, h)
    C.drawImageRect(im, rc, sampling, sk.Paint(Alphaf=sat(alpha)))
