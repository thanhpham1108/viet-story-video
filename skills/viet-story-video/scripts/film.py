"""Điểm vào duy nhất cho Codex và người dựng trực tiếp."""

import argparse
import importlib.metadata as packages
import os
import re
import sys
from pathlib import Path

from story import ASSETS, HERE, check, filehash, load, read

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(key, "1")
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8", errors="replace")


EXAMPLES = ("demo", "book", "history", "quran", "bible")


def doctor(voice):
    import subprocess

    names = ["av", "numpy", "scipy", "skia-python", "imageio-ffmpeg", "soxr", "soundfile", "Pillow"]
    if voice:
        names += ["vieneu", "onnxruntime", "huggingface-hub"]
    print("Python", sys.version.split()[0])
    errors = []
    for name in names:
        try:
            print(name, packages.version(name))
        except packages.PackageNotFoundError:
            errors.append(name)
    check(not errors, "Chưa cài " + ", ".join(errors))
    import atlas
    import screen
    import ve
    from produce import ffmpeg

    check(screen.BLEND > 0 and atlas.LINEAR is not None, "Thiếu bộ dựng hình")
    for font in [True, False, "chalk"]:
        face = ve.fontfile(font)
        check(all(face.unicharToGlyph(ord(c)) for c in "ĐƯợắỷỗỳế"), "Font thiếu chữ Việt")
    check((ASSETS / "terrain.jpg").stat().st_size > 0, "Thiếu nền địa hình")
    test = subprocess.check_output([ffmpeg(), "-hide_banner", "-encoders"], text=True, errors="replace")
    check("libx264" in test and " aac " in test, "FFmpeg thiếu libx264 hoặc AAC")
    if voice:
        from vieneu import Vieneu

        check(callable(Vieneu), "Không tìm thấy VieNeu")
        import onnxruntime

        check("CPUExecutionProvider" in onnxruntime.get_available_providers(), "Thiếu ONNX CPU")
        print("VieNeu và ONNX sẵn sàng. Lần thu đầu cần tải trọng số nếu chưa có.")
    print("Đạt · bộ phông tiếng Việt, Skia, địa hình, H.264 và AAC")


def init(root, example):
    root.mkdir(exist_ok=True, parents=True)
    target = root / "film.json"
    check(not target.exists() and not target.is_symlink(), "Đã có film.json, không ghi đè")
    with target.open("xb") as f:
        f.write((ASSETS / (example + ".json")).read_bytes())
    print(target)


def prune(root, apply):
    """Chỉ xét các tệp bộ đệm đã tạo có mã băm trùng, luôn giữ tệp nguồn."""
    from produce import workspace

    work = workspace(root)
    keep = set()
    for letter in ["film", "animatic", "edit", "draft"]:
        p = work / "qa" / (letter + ".json")
        if not p.is_file():
            continue
        rec = read(p)
        for line in rec.get("plan", rec)["cuts"]:
            keep.update((line["audio"], line["video"]))
    candidates = []
    for sub, suffix in (("sound", ".flac"), ("video", ".mp4")):
        for f in (work / sub).iterdir():
            if (
                f.suffix != suffix
                or not re.fullmatch("[0-9a-f]{24}", f.stem)
                or f.relative_to(work).as_posix() in keep
            ):
                continue
            side = f.with_suffix(".sha256")
            if (
                not f.is_symlink()
                and not side.is_symlink()
                and f.is_file()
                and side.is_file()
                and side.read_text().strip() == filehash(f)
            ):
                candidates.extend((f, side))
    mb = sum(f.stat().st_size for f in candidates) / 1048576
    if apply:
        for f in candidates:
            f.unlink()
    print(f"{'Đã dọn' if apply else 'Có thể dọn'} {len(candidates) // 2} đoạn cũ · {mb:.1f} MiB")
    print("Giữ bản đọc, bản đồ, dữ liệu gốc, các đoạn đang dùng và MP4 thành phẩm.")


def cli(argv=None):
    p = argparse.ArgumentParser(
        description="Dựng phim kể chuyện tiếng Việt từ một thư mục chứa film.json."
    )
    sub = p.add_subparsers(required=True, dest="command")
    doctor_cli = sub.add_parser("doctor", help="kiểm tra thư viện, font và FFmpeg")
    doctor_cli.add_argument("--voice", action="store_true")
    for name, desc in [
        ("init", "chép kịch bản mẫu vào thư mục mới"),
        ("lint", "kiểm tra kịch bản và ước lượng nhịp kể"),
        ("maps", "tải riêng các ô bản đồ đã chọn detail"),
        ("board", "dựng bảng hình trong .viet-story/qa"),
        ("animatic", "MP4 nháp không lời, có nhãn nhận diện"),
        ("narrate", "thu lời và lưu mốc CTC, chưa mã hóa hình"),
        ("render", "xuất film.mp4 có giọng, kiểm tra trước khi thay bản cũ"),
        ("verify", "đối chiếu MP4 và biên bản dựng"),
        ("prune", "xem phần bộ đệm cũ có thể dọn"),
    ]:
        parser = sub.add_parser(name, help=desc)
        parser.add_argument("project", type=Path, help="thư mục phim, không phải đường dẫn JSON")
        if name == "init":
            parser.add_argument("--example", choices=EXAMPLES, default="demo")
        if name in ("render", "animatic", "narrate"):
            parser.add_argument(
                "--width",
                type=int,
                choices=[640, 960, 1280, 1920],
                default=640 if name == "animatic" else 1920,
            )
        if name in ("render", "animatic"):
            parser.add_argument(
                "--replace", action="store_true", help="cho phép thay tệp đích đã bị sửa ngoài"
            )
        if name in ("narrate", "render"):
            parser.add_argument("--tries", type=int, choices=range(1, 9), default=3)
        if name == "board":
            parser.add_argument("--voiced", action="store_true", help="căn theo giọng thật")
        if name == "verify":
            parser.add_argument("--draft", action="store_true")
        if name == "prune":
            parser.add_argument("--apply", action="store_true")
    a = p.parse_args(argv)
    if a.command == "doctor":
        return doctor(a.voice)
    root = a.project.expanduser().resolve()
    check(not root.is_relative_to(HERE.parent), "Hãy tạo phim ở ngoài thư mục skill")
    if a.command == "init":
        return init(root, a.example)
    if a.command == "verify":
        from review import verify

        name = "animatic" if a.draft else "film"
        rec = read(root / ".viet-story" / "qa" / (name + ".json"))
        path = root / (name + ".mp4")
        check(rec["file"] == filehash(path), "MP4 khác bản đã dựng")
        check(rec["plan"]["script"] == filehash(root / "film.json"), "Kịch bản đã đổi sau khi dựng")
        return verify(path, rec["plan"])
    if a.command == "prune":
        return prune(root, a.apply)
    obj, warnings = load(root)
    for msg in warnings:
        print("Lưu ý ·", msg)
    seconds = sum(s["estimate"] for s in obj["shots"])
    print(f"{obj['title']} · {len(obj['shots'])} cảnh · dự tính {seconds / 60:.2f} phút")
    if a.command == "lint":
        for s in obj["shots"]:
            print(f"  {s['id']:<22} {s['kind']:<11} {s['estimate']:5.1f}s · {len(s['lines'])} nhịp")
        return
    import produce

    if a.command == "maps":
        import atlas

        produce.workspace(root)
        return atlas.download(root, obj["shots"])
    board = a.command == "board"
    mute = a.command == "animatic" or (board and not a.voiced)
    if not mute:
        check(
            any(s["lines"] for s in obj["shots"]),
            "Bản có lời cần ít nhất một câu. Dùng animatic cho nháp.",
        )
    plan = produce.prepare(root, obj, mute, getattr(a, "tries", 3), getattr(a, "width", 640), board)
    print(f"Thời lượng {plan['duration']:.2f}s · {plan['frames']} khung", flush=True)
    if a.command == "narrate":
        from review import review_captions

        _, notes = review_captions(plan)
        for note in notes:
            print("Xem lại ·", note)
        return
    import screen

    try:
        if board:
            return produce.board(root, obj, plan)
        produce.render(root, obj, plan, a.replace)
    finally:
        screen.close_players()


if __name__ == "__main__":
    try:
        cli()
    except (OSError, ValueError, ImportError) as exc:
        print("Không thể tiếp tục ·", exc, file=sys.stderr)
        if isinstance(exc, ImportError):
            print(
                f'Cài phụ thuộc bằng python -m pip install -r "{HERE / "requirements-voice.txt"}"',
                file=sys.stderr,
            )
        sys.exit(2)
