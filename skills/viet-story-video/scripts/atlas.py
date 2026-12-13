"""Địa cầu trực giao, bản đồ Web Mercator và vòng định vị theo kinh vĩ độ thật."""

import math
from functools import lru_cache
from urllib.request import Request, urlopen

import numpy as np
import skia as sk
import ve as v
from story import ASSETS, check, digest, filehash

LINEAR = sk.SamplingOptions(sk.FilterMode.kLinear)
MIP = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)
REPEAT = sk.TileMode.kRepeat
CLAMP = sk.TileMode.kClamp
GOLD, MILK = "ffc96b", "fff8dc"
GIBS = (
    "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/"
    "BlueMarble_ShadedRelief_Bathymetry/default/2004-08-01/"
    "GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg"
)


def merc(lon, lat):
    return ((lon + 180) / 360, 0.5 - math.asinh(math.tan(math.radians(lat))) / math.tau)


def tile_paths(s, root):
    """Một vòng ảnh cục bộ giới hạn quanh điểm đích. X quấn qua kinh tuyến 180."""
    z = s["detail"]
    n = 2**z
    x, y = merc(*s["point"])
    x0, y0 = math.floor(n * x), math.floor(n * y)
    for i in range(x0 - 3, x0 + 4):
        for j in range(max(0, y0 - 2), min(n, y0 + 3)):
            name = f"bm-{z}-{i % n}-{j}.jpg"
            f = root / ".viet-story" / "maps" / name
            yield f, GIBS.format(z=z, x=i % n, y=j), i, j, n


def download(root, shots):
    from PIL import Image

    seen = set()
    for s in shots:
        if s["kind"] != "map" or "detail" not in s:
            continue
        for f, url, *_ in tile_paths(s, root):
            if f in seen:
                continue
            seen.add(f)
            if f.exists():
                with Image.open(f) as im:
                    im.verify()
                continue
            f.parent.mkdir(exist_ok=True, parents=True)
            tmp = f.with_suffix(".part")
            req = Request(url, headers={"User-Agent": "viet-story-video/1.0 (educational map)"})
            with urlopen(req, timeout=35) as req_file:
                data = req_file.read(1048577)
            check(len(data) <= 1048576, "Ô bản đồ quá lớn")
            tmp.write_bytes(data)
            with Image.open(tmp) as im:
                check(im.format == "JPEG" and im.size == (256, 256), "Không đúng ô JPEG 256 px")
                im.verify()
            tmp.replace(f)
            print(f.name, flush=True)
    print(len(seen), "ô bản đồ sẵn sàng")


def layer_id(s, root):
    if s["kind"] != "map" or "detail" not in s:
        return ""
    files = [f for f, *_ in tile_paths(s, root)]
    check(all(f.is_file() for f in files), f"Cảnh {s['id']} cần chạy maps để tải lớp detail")
    return digest([filehash(f) for f in files])


@lru_cache(48)
def texture(f):
    # Read bytes with pathlib for Unicode project paths on Windows.
    return sk.Image.MakeFromEncoded(sk.Data.MakeWithCopy(f.read_bytes()))


@lru_cache(1)
def terrain():
    # Decode once instead of making a 134 MB bitmap for every frame.
    return texture(ASSETS / "terrain.jpg").makeRasterImage().withDefaultMipmaps()


def mesh(pts, uv, nx, ny):
    indices = []
    for j in range(ny):
        for i in range(nx):
            k = j * (nx + 1) + i
            indices.extend((k, k + 1, k + nx + 1, k + nx + 1, k + 1, k + nx + 2))
    return sk.Vertices.MakeCopy(sk.Vertices.kTriangles_VertexMode, pts, uv, None, indices)


@lru_cache(1)
def sphere_lookup():
    # Orthographic inverse projection. Only longitude changes as the camera rotates.
    tex = terrain().resize(2560, 1280, MIP).toarray(colorType=sk.kBGRA_8888_ColorType)
    packed = np.ascontiguousarray(tex).view(np.uint32).reshape(1280, 2560)
    atlas = np.tile(packed, (1, 2)).ravel()
    size = 840
    coords = (np.arange(size, dtype=np.float32) + 0.5) * 2 / size - 1
    y = -coords[:, None]
    x = coords[None, :]
    outside = x * x + y * y > 1.0
    lat = np.arcsin(y)
    lon = np.arcsin(np.clip(x / np.sqrt(1 - y * y), -1.0, 1.0))
    rows = np.floor((0.5 - lat / math.pi) * 1280).clip(0, 1279).astype(np.int32)
    cols = np.floor((0.5 + lon / math.tau) * 2560).astype(np.int32)
    return atlas, rows * 5120 + cols, outside


def sphere_at(lon):
    pixels, indices, outside = sphere_lookup()
    delta = lon % 360 * 2560 / 360
    # Smooth subpixel turns with two adjacent meridians.
    for step, alpha in [(0, 1.0), (1, delta % 1)]:
        if alpha < 0.001:
            continue
        frame = pixels[indices + int(delta) + step]
        frame[outside] = 0
        image = sk.Image.fromarray(
            frame.view(np.uint8).reshape(840, 840, 4),
            colorType=sk.kBGRA_8888_ColorType,
            alphaType=sk.kPremul_AlphaType,
            copy=True,
        )
        v.C.drawImageRect(image, sk.Rect.MakeXYWH(-280, -280, 560, 560), LINEAR, sk.Paint(Alphaf=alpha))


def atmosphere():
    v.dot(
        0,
        0,
        280,
        v.rad(-95, -122, 398, v.rgba("ffeeb1", 0.06), v.rgba("366cab", 0.16), v.rgba("021322", 0.94)),
    )
    v.dot(
        0, 0, 280, v.rad(0, 0, 280, v.rgba("499ace", 0), v.rgba("62bbff", 0.03), v.rgba("8ed9ff", 0.35))
    )


def radar(t, x, y, name):
    strength = v.smooth((t - 0.35) / 0.6)
    with v.group(x, y):
        v.glow(0, 0, 49, "ff573d", 0.67 * strength)
        for j in range(3):
            a = (t * 0.48 + j / 3) % 1
            v.o(0, 0, 8 + 55 * a, 8 + 55 * a, GOLD, (1 - a) * 0.89 * strength, 1.45)
        v.o(0, 0, 39, 39, "ffe797", 0.67 * strength, 1)
        for j in range(4):
            with v.group(0, 0, 1, j * 90 + 17 * t):
                v.line(40, 0, 47, 0, MILK, 1.5, 0.72 * strength)
        v.dot(0, 0, 7.3, MILK, strength)
        v.dot(0, 0, 5.15, "ff583b", strength)
        left = x > 950
        align = "r" if left else "l"
        label_x = -59 if left else 59
        label_y = max(137, min(551, y + 9)) - y
        v.txt(name, label_x, label_y, 32, "07141c", 0.88 * strength, True, align, 5, 270)
        v.txt(name, label_x, label_y, 32, MILK, strength, True, align, maxw=270)


def globe(s, t, duration):
    v.box(0, 0, 1280, 720, v.vg(0, 720, "020f1c", "0e3244", "061622"))
    r = v.rng(345)
    for i in range(220):
        v.dot(
            (r.random() * 1280 - 1.7 * t) % 1280,
            r.random() * 720,
            r.uniform(0.3, 1.5),
            "c6edf5",
            0.49 + 0.3 * math.sin(t * 1.4 + i),
        )
    lon, lat = s["point"]
    u = v.slow(t / duration)
    center = lon - 46 + 57 * u
    radius = 0.88 + 0.105 * u
    with v.group(803, 340, radius):
        v.glow(0, 0, 405, "7ccfff", 0.9)
        v.o(0, 0, 282, 282, "a3deff", 0.73, 2)
        sphere_at(center)
        v.plate("atmosphere", atmosphere, -281, -281, 562, 562, 1.35)
    a, b = math.radians(lon - center), math.radians(lat)
    radar(t, 803 + 280 * radius * math.cos(b) * math.sin(a), 340 - 280 * radius * math.sin(b), s["place"])


@lru_cache(1)
def plane_mesh():
    # Unit square in Web Mercator. The input is equirectangular.
    tex = terrain()
    pts, uv = [], []
    for j in range(513):
        lat = math.atan(math.sinh(math.pi * (1 - 2 * j / 512)))
        for x in [0.0, 1.0]:
            pts.append(sk.Point(x, j / 512))
            uv.append(sk.Point(x * tex.width(), (0.5 - lat / math.pi) * tex.height()))
    return mesh(pts, uv, 1, 512)


@lru_cache(2)
def projected(lon, lat, span):
    # Project once at terrain resolution, then move the camera over the same raster.
    x, y = merc(lon, lat)
    units = span / 360
    west = x - 0.66 * units
    north = max(0, min(y - 0.34 * units, 1 - 0.68 * units))
    px = min(8192, max(2100, round(territory_width(span) / units)))
    w, h = math.ceil(px * units * 1.12), math.ceil(px * units * 0.68)
    surf = sk.Surface(w, h)
    c = surf.getCanvas()
    c.clear(sk.ColorBLACK)
    paint = sk.Paint(Shader=terrain().makeShader(REPEAT, CLAMP, MIP))
    for shift in (-1, 0, 1):
        dx = (shift - west) * px
        if -px < dx < w:
            c.save()
            c.translate(dx, -north * px)
            c.scale(px, px)
            c.drawVertices(plane_mesh(), paint)
            c.restore()
    return surf.makeImageSnapshot(), west, north, px


def territory_width(span):
    return round(2048 + min(1000, span * 6))


def plane(s, t, duration, root):
    lon, lat = s["point"]
    u = v.slow(t / duration)
    f0, f1 = s["zoom"]
    w = f0 * (f1 / f0) ** u
    scale = 1280 * 360 / w
    px, py = 730 + 87 * u, 314 + 32 * u
    x, y = merc(lon, lat)
    top = min(0, max(720 - scale, py - y * scale))
    py = top + y * scale
    origin = px - x * scale
    image, west, north, res = projected(lon, lat, max(f0, f1))
    # Fractional source rectangles preserve sub-pixel motion.
    src = sk.Rect.MakeXYWH(
        (-origin / scale - west) * res,
        (-top / scale - north) * res,
        1280 * res / scale,
        720 * res / scale,
    )
    v.C.drawImageRect(image, src, sk.Rect.MakeWH(1280, 720), LINEAR)
    if "detail" in s:
        # Fade on only when the patch fully covers the viewport. Do not mix different projections.
        tiles = list(tile_paths(s, root))
        cell = scale / tiles[0][-1]
        margin = min(
            -origin - min(it[2] for it in tiles) * cell,
            origin + (max(it[2] for it in tiles) + 1) * cell - 1280,
            -top - min(it[3] for it in tiles) * cell,
            top + (max(it[3] for it in tiles) + 1) * cell - 720,
        )
        opacity = v.smooth((margin + 1) / min(cell * 0.46, 150))
        if opacity > 0.001:
            p = sk.Paint(Alphaf=opacity)
            for f, _, i, j, n in tiles:
                dx, dy = origin + i * cell, top + j * cell
                if -cell < dx < 1280 and -cell < dy < 720:
                    v.C.drawImageRect(
                        texture(f), sk.Rect.MakeXYWH(dx, dy, cell + 0.1, cell + 0.1), LINEAR, p
                    )
    v.box(0, 0, 1280, 720, "0b3540", 0.22)
    v.box(
        0,
        0,
        1280,
        720,
        v.rad(789, 313, 824, v.rgba("031f23", 0.06), v.rgba("022128", 0.28), v.rgba("03131e", 0.86)),
    )
    for x0 in range(47, 1256, 31):
        v.line(x0, 80, x0, 85 if (x0 - 47) % 155 else 91, MILK, 0.94, 0.45)
    for y0 in range(110, 555, 23):
        v.line(1233, y0, 1233 + (10 if (y0 - 110) % 115 == 0 else 4), y0, MILK, 0.94, 0.48)
    with v.group(1185, 138):
        v.txt("B", 0, -21, 14, MILK)
        v.poly([(-7, 14), (0, -11), (0, 10)], GOLD)
        v.poly([(7, 14), (0, -11), (0, 10)], MILK, 0.86)
        v.o(0, 3, 16, 16, MILK, 0.67, 1)
    radar(t, px, py, s["place"])
