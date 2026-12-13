"""Giải mã toàn bộ đầu ra. Báo riêng những đoạn cần nghe hoặc xem bằng mắt."""

import math

from story import FPS, RATE, STEP, check


def review_captions(plan):
    warnings = []
    count = 0
    for cut in plan["cuts"]:
        ed = cut["edit"]
        end = 0.0
        for page in ed["pages"]:
            a, b = page["a"], page["b"]
            check(end <= a < b <= ed["seconds"] + 0.0001, "Mốc phụ đề sai " + cut["id"])
            check(page["text"] == " ".join(x[0] for x in page["words"]), "Sai chữ phụ đề")
            for word, (p, q) in page["words"]:
                check(a <= p < q <= b, "Mốc từ sai " + word)
            count += 1
            end = b
            if len(page["text"]) / (b - a) > 25 or b - a < 0.58:
                warnings.append(cut["id"] + " · đọc phụ đề nhanh · " + page["text"])
        for i, line in enumerate(ed["lines"]):
            if line["score"] is not None and line["score"] < 0.91:
                warnings.append(f"{cut['id']}.{i + 1} · nghe lại · {line['text']}")
    return count, warnings


def verify(path, plan):
    import av
    import numpy as np
    from produce import measure

    count, warnings = review_captions(plan)
    width = plan["width"]
    frames, samples = 0, 0
    darkest, stable = 0, 0
    old = None
    with av.open(str(path)) as f:
        check(len(f.streams.video) == 1 and len(f.streams.audio) == 1, "Thiếu track hình hoặc tiếng")
        video, audio = f.streams.video[0], f.streams.audio[0]
        if hasattr(f, "chapters"):
            chapters = f.chapters() if callable(f.chapters) else f.chapters
            check(len(chapters) == len(plan["chapters"]), "Sai số mốc chương")
            for actual, expected in zip(chapters, plan["chapters"]):
                check(
                    actual["metadata"].get("title") == expected["title"]
                    and abs(float(actual["start"] * actual["time_base"]) * FPS - expected["start"])
                    < 0.04,
                    "Sai tên hoặc thời điểm chương " + expected["title"],
                )
        vc, ac = video.codec_context, audio.codec_context
        check(
            vc.width == width and vc.height == width * 9 // 16 and video.average_rate == FPS,
            f"Sai kích thước hoặc tốc độ {vc.width} × {vc.height} · {video.average_rate}",
        )
        check(ac.sample_rate == RATE and ac.channels == 2, "Cần stereo 48 kHz")
        check(
            vc.name == "h264" and vc.pix_fmt == "yuv420p" and ac.name == "aac",
            "Cần H.264, yuv420p và AAC",
        )
        for pkt in f.demux(video, audio):
            for frame in pkt.decode():
                if isinstance(frame, av.VideoFrame):
                    check(
                        abs(float(frame.pts * frame.time_base) * FPS - frames) < 0.002,
                        f"Sai thời gian hình tại khung {frames}",
                    )
                    if frames % 6 == 0:
                        y = frame.planes[0]
                        lum = np.frombuffer(y, dtype=np.uint8).reshape(-1, y.line_size)[
                            : y.height : 12, :width:12
                        ]
                        darkest = darkest + 1 if lum.max() < 32 else 0
                        stable = stable + 1 if old is not None and np.array_equal(old, lum) else 0
                        if stable == 21:
                            warnings.append(f"Kiểm tra cảnh ít chuyển động gần {frames / FPS:.1f}s")
                        check(darkest < 4, f"Khung đen gần {frames / FPS:.2f}s")
                        old = lum.copy()
                    frames += 1
                else:
                    check(
                        abs(round(frame.pts * frame.time_base * RATE) - samples) <= 1,
                        f"Âm không liên tục tại mẫu {samples}",
                    )
                    samples += frame.samples
    check(frames == plan["frames"], f"Sai số khung {frames} / {plan['frames']}")
    check(abs(samples - frames * STEP) <= 1024, f"Lệch âm {samples - frames * STEP} mẫu")
    lu, pk = measure(["-i", str(path)])
    voiced = not plan["muted"] and any(c["edit"]["lines"] for c in plan["cuts"])
    if voiced:
        check(lu > -45 and math.isfinite(pk), "Bản xuất thiếu giọng")
        if not (-18 <= lu <= -13) or pk > -1.0:
            warnings.append(f"Cần kiểm tra mức âm {lu} LUFS · {pk} dBTP")
    print(
        f"Đã giải mã {frames} hình · {samples} mẫu/kênh · {count} phụ đề · {lu:.1f} LUFS · {pk:.1f} dBTP"
    )
    for w in warnings:
        print("Xem lại ·", w)
    return dict(
        frames=frames,
        samples=samples,
        captions=count,
        warnings=warnings,
        lufs=lu if math.isfinite(lu) else None,
        true_peak=pk if math.isfinite(pk) else None,
    )
