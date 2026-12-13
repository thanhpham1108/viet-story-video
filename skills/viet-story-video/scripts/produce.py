"""Dựng từng cảnh vào bộ nhớ đệm, nối hình và chỉ mã hóa AAC một lần."""

import re
import subprocess
import time
from functools import lru_cache

from story import ASSETS, FPS, HERE, RATE, STEP, check, digest, filehash, read, write


def workspace(root):
    work = root / ".viet-story"
    check(
        not work.is_symlink() and work.resolve().parent == root and work.resolve().name == ".viet-story",
        "Thư mục tạm phải nằm trong dự án",
    )
    work.mkdir(exist_ok=True)
    for name in ["voices", "maps", "video", "sound", "qa"]:
        p = work / name
        check(p.resolve() == p and not p.is_symlink(), "Không dùng liên kết thư mục trong bộ nhớ đệm")
        p.mkdir(exist_ok=True)
    return work


@lru_cache(1)
def ffmpeg():
    from imageio_ffmpeg import get_ffmpeg_exe

    return get_ffmpeg_exe()


@lru_cache(1)
def identity():
    from importlib.metadata import version

    return digest(
        [
            filehash(HERE / f)
            for f in ["atlas.py", "screen.py", "ve.py", "nhan_vat.py", "lang.py", "illustrate.py"]
        ],
        [filehash(p) for p in sorted((ASSETS / "fonts").glob("*.ttf"))],
        filehash(ASSETS / "terrain.jpg"),
        version("skia-python"),
        version("imageio-ffmpeg"),
    )


def prepare(root, obj, mute, tries, width, board=False):
    import atlas
    import nhac
    import soundfile as sf
    import speech

    work = workspace(root)
    chapters, entries = [], []
    start = 0
    previous = None
    for s in obj["shots"]:
        s["tiles"] = atlas.layer_id(s, root)
    for i, s in enumerate(obj["shots"]):
        if not i or s["chapter"] != chapters[-1]["title"]:
            chapters.append(dict(title=s["chapter"], start=start))
        ed, voice = speech.timeline(root, work / "voices", obj, s, mute, tries)
        source = digest(s, ed, mute)
        akey = digest(
            source,
            i,
            len(chapters),
            obj["music"],
            obj["effects"],
            filehash(HERE / "nhac.py"),
            filehash(HERE / "speech.py"),
        )
        vkey = digest(identity(), source, previous, width, profile(width))
        previous = source
        a, v = f"sound/{akey}.flac", f"video/{vkey}.mp4"
        if not board:
            target = work / a
            if not reusable(target):
                mix = nhac.soundtrack(obj, s, ed, voice, i, len(chapters) - 1)
                tmp = target.with_suffix(".part.flac")
                sf.write(tmp, mix, RATE, subtype="PCM_24")
                check(sf.info(tmp).frames == ed["frames"] * STEP, "Sai số mẫu âm thanh")
                publish(tmp, target)
        entries.append(dict(id=s["id"], audio=a, video=v, start=start, edit=ed))
        start += ed["frames"]
        print(f"{i + 1}/{len(obj['shots'])} · {s['id']} · {ed['seconds']:.2f}s", flush=True)
    plan = dict(
        title=obj["title"],
        width=width,
        fps=FPS,
        frames=start,
        duration=start / FPS,
        muted=mute,
        script=filehash(root / "film.json"),
        chapters=chapters,
        cuts=entries,
    )
    if not board:
        name = "draft" if mute else "edit"
        write(work / "qa" / (name + ".json"), plan)
        (work / "qa" / (name + ".srt")).write_text(subtitles(plan), encoding="utf8")
    return plan


def reusable(f):
    record = f.with_suffix(".sha256")
    return f.is_file() and record.is_file() and record.read_text().strip() == filehash(f)


def publish(tmp, f):
    tmp.replace(f)
    f.with_suffix(".sha256").write_text(filehash(f), encoding="ascii")


def subtitles(plan):
    def stamp(s):
        hh, rest = divmod(round(s * 1000), 3600000)
        mm, rest = divmod(rest, 60000)
        return f"{hh:02}:{mm:02}:{rest // 1000:02},{rest % 1000:03}"

    seq = []
    for item in plan["cuts"]:
        offset = item["start"] / FPS
        for pg in item["edit"]["pages"]:
            a, b = stamp(offset + pg["a"]), stamp(offset + pg["b"])
            seq.append(f"{len(seq) + 1}\n{a} --> {b}\n{pg['text']}\n")
    return "\n".join(seq)


def profile(width):
    return ["veryfast", "18"] if width >= 1280 else ["ultrafast", "21"]


def encode(frames, work, shot, ed, name, previous, width):
    target = work / name
    if reusable(target):
        return "đã lưu"
    tmp = target.with_suffix(".part.mp4")
    preset, crf = profile(width)
    cmd = [
        ffmpeg(),
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-nostdin",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgra",
        "-s",
        f"{width}x{width * 9 // 16}",
        "-framerate",
        str(FPS),
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        preset,
        "-crf",
        crf,
        "-g",
        "60",
        "-threads",
        "3",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-video_track_timescale",
        "30000",
        "-movie_timescale",
        "30000",
        "-bf",
        "2",
        str(tmp),
    ]
    t0 = time.monotonic()
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as job:
        try:
            for j in range(ed["frames"]):
                x = frames.at(shot, ed, j, previous)
                job.stdin.write(memoryview(x).cast("B"))
            job.stdin.close()
            check(job.wait() == 0, "Mã hóa thất bại " + shot["id"])
        except BaseException:
            job.kill()
            raise
    publish(tmp, target)
    return f"{time.monotonic() - t0:.1f}s"


def metadata(plan):
    def esc(s):
        return re.sub(r"([\\=;#])", r"\\\1", s)

    out = [";FFMETADATA1", "title=" + esc(plan["title"])]
    for i, c in enumerate(plan["chapters"]):
        end = (plan["chapters"] + [dict(start=plan["frames"])])[i + 1]["start"]
        out += [
            "[CHAPTER]",
            f"TIMEBASE=1/{FPS}",
            f"START={c['start']}",
            f"END={end}",
            "title=" + esc(c["title"]),
        ]
    return "\n".join(out) + "\n"


def measure(inputs):
    r = subprocess.run(
        [
            ffmpeg(),
            "-hide_banner",
            "-nostdin",
            "-nostats",
            *inputs,
            "-map",
            "0:a:0",
            "-af",
            "ebur128=peak=true:framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        stderr=subprocess.PIPE,
        check=False,
    )
    err = r.stderr.decode("utf8", errors="replace")
    db = re.findall(r"\bI:\s+(-?[\d.]+|-inf) LUFS", err)
    peak = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", err)
    check(r.returncode == 0 and db and peak, "Không đo được mức âm\n" + err[-440:])
    return float(db[-1]), float(peak[-1])


def mux(work, plan, tmp):
    for field in ("audio", "video"):
        (work / (field + ".txt")).write_text(
            "".join(f"file '{cut[field]}'\n" for cut in plan["cuts"]), encoding="ascii"
        )
    meta = work / "chapters.txt"
    meta.write_text(metadata(plan), encoding="utf8")
    audio = ["-f", "concat", "-safe", "1", "-i", str(work / "audio.txt")]
    loudness, peak = measure(audio)
    gain = 0 if plan["muted"] or loudness < -50 else min(10.0, -15.5 - loudness)
    print(f"Âm trước khi xuất {loudness:.1f} LUFS · đỉnh {peak:.1f} dBTP · bù {gain:+.1f} dB", flush=True)
    # Nối theo số mẫu thực, không để sai số làm tròn 1/30 giây tích lũy qua các chương.
    af = (
        f"asetpts=N/SR/TB,volume={gain:.2f}dB,"
        "alimiter=limit=0.812:attack=4:release=90:level=false:latency=true,"
        "asetnsamples=n=1024:p=0,asettb=1/48000,asetpts=N"
    )
    cmd = [
        ffmpeg(),
        "-hide_banner",
        "-loglevel",
        "error",
        "-nostdin",
        "-y",
        "-f",
        "concat",
        "-safe",
        "1",
        "-i",
        str(work / "video.txt"),
        *audio,
        "-f",
        "ffmetadata",
        "-i",
        str(meta),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-map_metadata",
        "2",
        "-map_chapters",
        "2",
        "-c:v",
        "copy",
        # concat rounds clip lengths to microseconds. Snap PTS and DTS separately
        # to the 30 fps grid in the 30 kHz track, preserving B-frame reordering.
        "-bsf:v",
        "setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000",
        "-c:a",
        "aac",
        "-ar",
        str(RATE),
        "-b:a",
        "224k",
        "-af",
        af,
        "-metadata:s:a:0",
        "language=vie",
        "-movflags",
        "+faststart",
        "-video_track_timescale",
        "30000",
        "-movie_timescale",
        "30000",
        str(tmp),
    ]
    subprocess.run(cmd, check=True)


def board(root, obj, plan):
    import screen
    import skia as sk

    work = workspace(root)
    frames = screen.Frames(640, root, plan["muted"])
    cuts = plan["cuts"]
    for start in range(0, len(cuts), 12):
        batch = cuts[start : start + 12]
        columns = min(3, len(batch))
        sheet = sk.Surface(640 * columns, 360 * ((len(batch) + columns - 1) // columns))
        c = sheet.getCanvas()
        c.clear(sk.ColorBLACK)
        for i, e in enumerate(batch):
            ed = e["edit"]
            s = obj["shots"][start + i]
            f = 0.84 if s["kind"] in {"timeline", "chart"} else 0.61
            frames.at(s, ed, int(f * ed["frames"]))
            c.drawImage(frames.surface.makeImageSnapshot(), (i % columns) * 640, (i // columns) * 360)
        filename = work / "qa" / f"board-{start // 12 + 1:03}.jpg"
        filename.write_bytes(bytes(sheet.makeImageSnapshot().encodeToData(sk.kJPEG, 93)))
        print(filename)


def render(root, obj, plan, replace=False):
    import screen
    from review import verify

    work = workspace(root)
    muted, width = plan["muted"], plan["width"]
    name = "animatic" if muted else "film"
    f = root / (name + ".mp4")
    receipt = work / "qa" / (name + ".json")
    if f.exists() and not replace:
        check(
            receipt.exists() and read(receipt).get("file") == filehash(f),
            f"{f} đã tồn tại. Chọn thư mục khác hoặc dùng --replace nếu muốn ghi đè.",
        )
    frames = screen.Frames(width, root, muted)
    prev = None
    for j, cut in enumerate(plan["cuts"]):
        s = obj["shots"][j]
        elapsed = encode(frames, work, s, cut["edit"], cut["video"], prev, width)
        prev = (s, cut["edit"])
        print(f"{j + 1}/{len(plan['cuts'])} · {s['id']} · {elapsed}", flush=True)
    tmp = work / (name + ".part.mp4")
    mux(work, plan, tmp)
    verdict = verify(tmp, plan)
    check(plan["script"] == filehash(root / "film.json"), "Kịch bản vừa thay đổi. Hãy dựng lại.")
    tmp.replace(f)
    write(receipt, dict(file=filehash(f), plan=plan, review=verdict))
    print(f)
