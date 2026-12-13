"""Compositor 1280 × 720 theo tọa độ thiết kế, vẽ trực tiếp ở độ phân giải đích."""

import math
from functools import lru_cache

import atlas
import illustrate as art
import numpy as np
import skia as sk
import ve as v
from story import FPS, check, local

GOLD, SNOW, SEA, BLACK = "ffcd72", "fff8dd", "69cfbb", "06161f"
BLEND = 0.52
LABELS = {
    "village": "TÁI HIỆN    /    NHÂN VẬT HƯ CẤU",
    "study": "TÁI HIỆN    /    NHÂN VẬT HƯ CẤU",
    "globe": "ĐỊA CẦU    /    ĐỊNH VỊ",
    "map": "BẢN ĐỒ    /    ĐỊNH VỊ",
    "photo": "TƯ LIỆU",
    "clip": "PHIM TƯ LIỆU",
    "wind": "MINH HỌA",
    "river": "MINH HỌA",
    "night": "MINH HỌA",
    "timeline": "DÒNG THỜI GIAN",
    "book": "MINH HỌA",
}


def canvas(w):
    pixels = np.empty((w * 9 // 16, w, 4), dtype="uint8")
    info = sk.ImageInfo.Make(w, w * 9 // 16, sk.kBGRA_8888_ColorType, sk.kOpaque_AlphaType)
    surface = sk.Surface.MakeRasterDirect(info, pixels, pixels.strides[0])
    v.C = surface.getCanvas()
    v.C.scale(w / 1280, w / 1280)
    v.C.clear(sk.ColorBLACK)
    return surface, pixels


def vignette(left=True):
    if left:
        v.box(0, 0, 767, 720, v.hg(0, 767, v.rgba(BLACK, 0.96), v.rgba(BLACK, 0.56), v.rgba(BLACK, 0)))
    v.box(
        0, 0, 1280, 720, v.rad(704, 327, 819, v.rgba(BLACK, 0), v.rgba(BLACK, 0.018), v.rgba(BLACK, 0.44))
    )


def header(s, muted, level=1, label_level=1):
    v.box(0, 0, 1280, 127, v.vg(0, 127, v.rgba("021720", 0.79), v.rgba("021621", 0)))
    if s["kind"] != "credits":
        v.box(47, 40, 30, 3.5, GOLD, level, 1.6)
        v.txt(s["chapter"].upper(), 91, 49, 17.5, SNOW, 0.96 * level, True, "l", maxw=752)
    label = "NHÁP    /    CHƯA CÓ GIỌNG" if muted else LABELS.get(s["kind"], "")
    if label:
        v.txt(label, 1230, 49, 15, GOLD if muted else SNOW, 0.93 * label_level, True, "r", maxw=350)


def headline(s, t, y=320, lim=481, fs=57, delay=0.22):
    label = s.get("tag", "")
    rows = s.get("title", "").split(" / ")
    if not label and rows == [""]:
        return
    shift = (len(rows) - 1) * fs * 0.56
    b = v.smooth((t - delay + 0.16) / 0.44)
    x = 63 - 11 * (1 - b)
    y += 22 if label else 0
    if label:
        v.line(x, y - shift - fs - 39, x + 62 * b, y - shift - fs - 39, GOLD, 2.1, b)
        v.txt(label.upper(), x, y - shift - fs - 8, 20, GOLD, b, True, "l", maxw=lim)
    for i, word in enumerate(rows):
        a = v.smooth((t - delay - i * 0.115) / 0.54)
        v.txt(word, x, y - shift + fs * 1.145 * i + 13 * (1 - a), fs, SNOW, a, "chalk", "l", maxw=lim)


def deep(t):
    v.box(0, 0, 1280, 720, v.grad(0, 540, 1182, 47, "061621", "10353d", "1c4248"))
    v.glow(1098 + 15 * math.sin(0.5 * t), 207, 561, "cfb16a", 0.23)
    for j in range(6):
        x = 1143 - j * 29 + 0.9 * t
        v.o(x, 242, 271 + j * 31, 271 + j * 31, "eab660", 0.08, 0.83)
    v.motes(t, 31)


def question(s, t, d):
    deep(t)
    headline(s, t, 325, 688, 65)
    progress = v.sat((t - d + s["hold"]) / max(0.1, s["hold"]))
    with v.group(961, 329, 1 + 0.054 * v.slow(t / d)):
        v.glow(0, 0, 259, GOLD, 0.19)
        for radius, stroke in [(155, 1.55), (146, 0.9), (117, 1.4)]:
            v.o(0, 0, radius, radius, GOLD, 0.64, stroke)
        for j in range(60):
            with v.group(0, 0, 1, j * 6):
                v.line(
                    0,
                    -142,
                    0,
                    -122 if j % 5 == 0 else -136,
                    GOLD,
                    2.4 if j % 5 == 0 else 1.4,
                    0.88 if j / 60 >= progress else 0.19,
                )
        a = 360 * progress
        with v.group(0, 0, 1, a):
            v.dot(0, -155, 7, GOLD)
            v.glow(0, -155, 45, GOLD, 0.75)
        if progress == 0:
            v.txt("?", 0, 46 + 4 * math.sin(t * 1.8), 145, SNOW, 0.98, "chalk")
        else:
            v.txt(str(max(1, math.ceil(s["hold"] * (1 - progress)))), 0, 33, 91, GOLD)


def card(s, t, ed):
    deep(t)
    k = s["kind"]
    if k == "credits":
        with v.group(0, 9 * (1 - v.smooth(t / 0.72))):
            v.txt(s["title"].replace(" / ", " "), 640, 158, 54, SNOW, 1, "chalk", maxw=1080)
            v.line(498, 190, 782, 190, GOLD, 2)
            for j, x in enumerate(s["items"]):
                a = v.smooth((t - 0.12 - 0.07 * j) / 0.39)
                y = 401 + (j - (len(s["items"]) - 1) / 2) * 51
                v.txt(x, 640, y + 7 * (1 - a), 27, "fff2d3", a, False, maxw=1108)
        return
    rows = s["rows"]
    dx = 75
    if "tag" in s:
        v.txt(s["tag"], dx, 115, 19, GOLD, 1, True, "l", maxw=882)
    v.txt(s["title"].replace(" / ", " "), dx, 181, 48, SNOW, 1, "chalk", "l", maxw=1120)
    times = [line["a"] for line in ed["lines"]]

    def yrow(i):
        return 378 + (i - (len(rows) - 1) * 0.5) * min(108, 315 / (len(rows) - 1))

    if k == "timeline":
        v.line(409, yrow(0), 409, yrow(len(rows) - 1), GOLD, 2, 0.45)
    for j, (key, value) in enumerate(rows):
        a = times[j] - 0.13 if len(times) == len(rows) else 0.28 + 0.44 * j
        u = v.smooth((t - a) / 0.78)
        y = yrow(j)
        col = SEA if j % 2 == 0 else GOLD
        if k == "chart":
            unit = "" if s["unit"] == "%" else " "
            label = f"{value:g}{unit}{s['unit']}".replace(".", ",")
            v.txt(key, dx, y + 11, 30, SNOW, 0.96, True, "l", maxw=235)
            v.box(338, y - 12, 625, 25, "031823", 0.82, 12)
            span = 625 * value / s["max"] * u
            if span > 0:
                v.box(
                    338,
                    y - 12,
                    span,
                    25,
                    v.hg(338, 965, "318d83" if j % 2 == 0 else "ae6e31", col),
                    1,
                    12,
                )
                v.line(338 + span, y - 16, 338 + span, y + 16, col, 3, u)
            v.txt(label, 1001, y + 11, 34, col, v.smooth((u - 0.45) / 0.55), True, "l", maxw=199)
        else:
            v.txt(key, 371, y + 11, 29, col, u, True, "r", maxw=296)
            v.glow(409, y, 39, col, 0.74 * u)
            v.dot(409, y, 7, col, u)
            v.txt(value, 459 + 19 * (1 - u), y + 11, 34, SNOW, u, False, "l", maxw=738)
    if k == "chart":
        v.line(338, 573, 963, 573, SNOW, 0.95, 0.55)
        for j, m in [(338, 0), (963, s["max"])]:
            v.line(j, 570, j, 578, SNOW, 1, 0.82)
            v.txt(f"{m:g}".replace(".", ","), j, 599, 18, SNOW, 0.9, False)


@lru_cache(2)
def photo_source(path):
    from PIL import Image

    with Image.open(path) as im:
        check(im.width * im.height <= 45_000_000, "Ảnh quá lớn, chuẩn bị bản in nhỏ hơn")
        check(im.format in ("JPEG", "PNG", "WEBP"), "Dùng JPEG, PNG hoặc WebP")
        im.verify()
    img = atlas.texture(path)
    check(img is not None, "Không giải mã được ảnh")
    return img


def photo(s, t, d, root):
    deep(t)
    # Giữ đúng tỉ lệ tư liệu. Chỉ chuyển động khung và nền.
    path = local(root, s["file"])
    if s["kind"] == "clip":
        im = player(path, s["hash"]).at(s["start"] + min(t, d - 1 / FPS))
    else:
        im = photo_source(path)
    framed = "title" in s
    scale = min((601 if framed else 1010) / im.width(), 426 / im.height())
    w, h = im.width() * scale, im.height() * scale
    u = v.slow(t / d)
    with v.group(866 if framed else 640, 314, 0.95 + 0.078 * u, -1.8 + 2 * u):
        v.box(-w / 2 - 5, -h / 2 - 2, w + 30, h + 68, BLACK, 0.55, 3)
        v.box(-w / 2 - 13, -h / 2 - 13, w + 26, h + 60, "f1e1ba", 1, 3)
        v.C.drawImageRect(im, sk.Rect.MakeXYWH(-w / 2, -h / 2, w, h), atlas.LINEAR)
        v.txt(s["caption"], 0, h / 2 + 31, 22, "10242d", 1, True, maxw=w + 2)
    if framed:
        headline(s, t, 319, 454, 49)


def scene(s, t, ed, root):
    kind, d = s["kind"], ed["seconds"]
    if kind in {"credits", "chart", "timeline"}:
        card(s, t, ed)
    elif kind == "question":
        question(s, t, d)
    elif kind in ("photo", "clip"):
        photo(s, t, d, root)
    else:
        if kind == "map":
            atlas.plane(s, t, d, root)
        elif kind == "globe":
            atlas.globe(s, t, d)
        elif kind == "night":
            art.night(t, d, s["prop"])
        else:
            {
                "village": art.village,
                "river": art.river,
                "wind": art.wind,
                "study": art.study,
                "book": art.book,
            }[kind](s, t, d)
        left = ("title" in s or "tag" in s) and kind != "village"
        vignette(left)
        if left:
            lim = 445 if kind in ("globe", "map", "study") else 503
            headline(s, t, 321, lim, 58 if kind != "river" else 65)
    v.box(
        0,
        515,
        1280,
        205,
        v.vg(515, 720, v.rgba("05171e", 0), v.rgba("03151f", 0.65), v.rgba("030f18", 0.95)),
    )


class Frames:
    """Phần chuyển cảnh trộn hai lớp hình, sau đó mới vẽ một lượt phụ đề."""

    def __init__(self, width, root, muted):
        self.width = width
        self.root = root
        self.muted = muted
        self.surface, self.pixels = canvas(width)
        self.main = v.C
        self.off, self.buff = canvas(width)
        self.back = v.C

    def at(self, s, ed, frame, prev=None):
        t = frame / FPS
        v.C = self.main
        scene(s, t, ed, self.root)
        transition = s.get("transition", "dissolve")
        if prev is not None and t < BLEND and transition != "cut":
            old, olded = prev
            v.C = self.back
            # Di chuyển tiếp lớp cũ bằng thời gian ngoài điểm cắt, không dừng khung hình.
            scene(old, olded["seconds"] + t, olded, self.root)
            v.C = self.main
            v.C.save()
            v.C.resetMatrix()
            v.C.drawImage(
                self.off.makeImageSnapshot(), 0, 0, atlas.LINEAR, sk.Paint(Alphaf=1 - v.slow(t / BLEND))
            )
            v.C.restore()
            u = t / BLEND
            level = v.smooth(abs(u - 0.5) * 2)
            if transition == "dip":
                v.box(0, 0, 1280, 720, BLACK, 1 - level)
            same = old["chapter"] == s["chapter"] and "credits" not in (old["kind"], s["kind"])
            header(
                old if u < 0.5 else s,
                self.muted,
                1 if same else level,
                1 if self.muted or old["kind"] == s["kind"] else level,
            )
        else:
            header(s, self.muted)
        if not (prev and t < BLEND * 0.4 and transition != "cut"):
            for pg in ed["pages"]:
                if pg["a"] <= t < pg["b"]:
                    v.caption(t, pg)
                    break
        return self.pixels


class Player:
    """Đọc luân phiên, giữ tối đa hai khung gốc. Bỏ luồng âm thanh có sẵn."""

    def __init__(self, path):
        import av

        # Ép demuxer dành cho tệp cục bộ. Không nhận playlist, URL hay thiết bị.
        fmt = "matroska" if path.suffix.lower() == ".webm" else "mov"
        self.f = av.open(str(path), format=fmt, options={"protocol_whitelist": "file"})
        check(self.f.streams.video, "Đoạn tư liệu không có hình")
        self.v = self.f.streams.video[0]
        check(
            0 < self.v.codec_context.width * self.v.codec_context.height <= 3840 * 2160,
            "Chuẩn bị clip tối đa 4K",
        )
        self.zero = self.v.start_time or 0
        self.last = None
        self.next_frame = None
        self.pts = -1.0
        self.path = path.name
        self.end = (
            self.v.duration * float(self.v.time_base)
            if self.v.duration is not None
            else (self.f.duration or 0) / 1e6
        )

    def at(self, sec):
        check(
            not self.end or sec < self.end + 0.00001,
            f"{self.path} thiếu hình ở {sec:.3f}s, chọn khoảng tư liệu dài hơn",
        )
        if self.last is None or sec < self.pts - 0.001 or sec > self.pts + 1.0:
            self.f.seek(self.zero + int(sec / self.v.time_base), stream=self.v, backward=True)
            self.it = self.f.decode(self.v)
            self.next_frame = next(self.it, None)
            self.last = None
        while self.next_frame is not None:
            stamp = float((self.next_frame.pts - self.zero) * self.v.time_base)
            if stamp > sec + 0.0001 and self.last is not None:
                break
            self.last, self.pts = self.next_frame, stamp
            self.next_frame = next(self.it, None)
        check(self.last is not None and sec - self.pts < 1.0, "Không giải mã được đoạn " + self.path)
        a = self.last.to_ndarray(format="bgra")
        return sk.Image.fromarray(
            a, colorType=sk.kBGRA_8888_ColorType, alphaType=sk.kOpaque_AlphaType, copy=True
        )


_players = {}


def player(path, checksum):
    # The active and outgoing shots may each need a different reader.
    key = path, checksum
    if key not in _players:
        if len(_players) == 2:
            _players.pop(next(iter(_players))).f.close()
        _players[key] = Player(path)
    item = _players.pop(key)
    _players[key] = item
    return item


def close_players():
    for item in _players.values():
        item.f.close()
    _players.clear()
