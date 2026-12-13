"""Định dạng dự án. Lint và init chỉ cần thư viện chuẩn Python."""

import hashlib
import json
import re
import unicodedata
from pathlib import Path, PureWindowsPath

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
FPS, RATE = 30, 48000
STEP = RATE // FPS
KINDS = {
    "village",
    "study",
    "river",
    "wind",
    "night",
    "book",
    "map",
    "globe",
    "photo",
    "clip",
    "chart",
    "timeline",
    "question",
    "credits",
}
SOUNDS = {
    "step",
    "move",
    "paper",
    "sonar",
    "waves",
    "breeze",
    "horn",
    "pencil",
    "rain",
    "tap",
    "bird",
    "gear",
    "bell",
}
TOPICS = {"history", "book", "quran", "bible", "society", "fiction"}
VOX = "Thiện Minh"
NUM = "không một hai ba bốn năm sáu bảy tám chín".split()


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def scalar(x, lo, hi):
    return type(x) in (int, float) and lo <= x <= hi


def string(x, lim=120):
    return (
        isinstance(x, str)
        and 0 < len(x.strip()) <= lim
        and not any(unicodedata.category(c) in {"Cc", "Cf", "Cs"} for c in x)
    )


def keys(obj, names, where):
    check(isinstance(obj, dict), where + " phải là object")
    bad = set(obj) - set(names.split())
    check(not bad, f"{where} có khóa lạ {sorted(bad)}")


def unique(pairs):
    obj = {}
    for k, v in pairs:
        check(k not in obj, "Trùng khóa " + k)
        obj[k] = v
    return obj


def read(path):
    data = path.read_text(encoding="utf-8-sig")
    return json.loads(unicodedata.normalize("NFC", data), object_pairs_hook=unique)


def write(path, data):
    temp = path.with_suffix(path.suffix + ".part")
    temp.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    temp.replace(path)


def digest(*obj):
    return hashlib.sha256(
        json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()[:24]


def filehash(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def local(root, name):
    # A shared screenplay is data. Do not resolve URLs, UNC shares, drives or symlinks outside it.
    check(
        string(name, 350)
        and not PureWindowsPath(name).anchor
        and ":" not in name
        and ".." not in PureWindowsPath(name).parts,
        f"Đường dẫn không hợp lệ {name!r}",
    )
    f = (root / name).resolve()
    check(f.is_relative_to(root.resolve()) and f.is_file(), "Thiếu tệp trong dự án " + name)
    return f


def number(n, full=False):
    if n >= 1000:
        a, b = divmod(n, 1000)
        return number(a) + " nghìn" + (" " + number(b, b < 100) if b else "")
    if n >= 100 or full:
        a, b = divmod(n, 100)
        return NUM[a] + " trăm" + ((" lẻ " if b < 10 else " ") + number(b) if b else "")
    if n < 10:
        return NUM[n]
    a, b = divmod(n, 10)
    return ("mười" if a == 1 else NUM[a] + " mươi") + (
        " " + ("lăm" if b == 5 else "mốt" if b == 1 and a > 1 else NUM[b]) if b else ""
    )


def parts(text, table):
    """Mỗi từ trên phim giữ dải âm tiết riêng, kể cả khi tên hay số đọc dài hơn."""
    pages = []
    for part in text.split(" / "):
        row = []
        for token in part.split():
            if token in {"–", "—", "-", "…", "•"} and row:
                row[-1][0] += " " + token
                continue
            core = token.strip('“”‘’"«»(),.:;!?…')
            if not core:
                raise ValueError("Cần ghép dấu câu với từ trong " + part)
            if core in table:
                spoken = table[core]
            elif re.fullmatch("[0-9]{1,6}", core):
                spoken = number(int(core))
            else:
                check(
                    not any(c.isnumeric() or c in "%/@&=+" for c in core),
                    f"Thêm cách đọc {core!r} vào pronounce",
                )
                spoken = core.replace("-", " ").replace("–", " ")
            check(all(any(c.isalpha() for c in w) for w in spoken.split()), "Thiếu cách phát âm " + token)
            postfix = re.sub(r"[^.,:;!?…]", "", token[token.index(core) + len(core) :])
            row.append([token, " ".join(spoken.split()) + postfix])
        check(row, "Phụ đề trống cạnh dấu /")
        pages.append(row)
    return pages


def line_data(value, table, root, where):
    q = {"text": value} if isinstance(value, str) else value
    keys(q, "text pause audio take", where)
    text = q.get("text")
    check(string(text, 520), where + " thiếu lời hoặc quá dài")
    layout = parts(text, table)
    say = " ".join(spoken for pg in layout for _, spoken in pg)
    n = len(say.split())
    check(n <= 86, where + " cần chia nhịp đọc dưới 87 âm tiết")
    check(
        all(len(" ".join(x[0] for x in pg)) <= 64 for pg in layout),
        where + " cần chia phụ đề bằng dấu ' / '",
    )
    pause = q.get("pause", 0.91 if say.endswith("?") else 0.62)
    check(scalar(pause, 0.22, 12), where + " pause ngoài 0.22–12 giây")
    check(
        type(q.get("take", 0)) is int and 0 <= q.get("take", 0) <= 99,
        where + " take phải là số nguyên từ 0 đến 99",
    )
    data = dict(text=text, say=say, layout=layout, n=n, pause=pause, take=q.get("take"))
    if "audio" in q:
        f = local(root, q["audio"])
        check(f.suffix.lower() in {".flac", ".wav"}, where + " cần WAV hoặc FLAC")
        data.update(audio=q["audio"], audio_hash=filehash(f))
    return data


def strings(seq, lo, hi, lim):
    return isinstance(seq, list) and lo <= len(seq) <= hi and all(string(x, lim) for x in seq)


def load(root):
    obj = read(root / "film.json")
    keys(obj, "title topic sources voice speed pronounce music effects shots", "film.json")
    check(string(obj.get("title")), "Thiếu title")
    check(obj.get("topic") in TOPICS, "topic phải thuộc " + ", ".join(sorted(TOPICS)))
    check(string(obj.setdefault("voice", VOX), 64), "Thiếu voice")
    check(scalar(obj.setdefault("speed", 0.94), 0.8, 1.2), "speed ngoài 0.8–1.2")
    for opt in ("music", "effects"):
        check(type(obj.setdefault(opt, True)) is bool, opt + " phải là true hoặc false")
    table = obj.setdefault("pronounce", {})
    check(
        isinstance(table, dict)
        and all(
            string(k, 60)
            and len(k.split()) == 1
            and string(v, 160)
            and all(c.isalpha() or c.isspace() for c in v)
            for k, v in table.items()
        ),
        "pronounce cần từ gốc và cách đọc bằng chữ",
    )
    sources = obj.setdefault("sources", {})
    check(
        isinstance(sources, dict) and all(string(k) and string(v, 1800) for k, v in sources.items()),
        "sources cần các mã nguồn và mô tả",
    )
    shots = obj.get("shots")
    check(isinstance(shots, list) and shots, "Cần ít nhất một cảnh trong shots")
    seen = set()
    warnings = []
    visible = {key: value for key, value in obj.items() if key != "sources"}
    if re.search(r"\ufffd|\?\?|(?<=[^\W\d_])\?(?=[^\W\d_])", json.dumps(visible, ensure_ascii=False)):
        warnings.append("Dấu tiếng Việt có thể đã thành dấu hỏi, hãy kiểm tra UTF-8 trong film.json")
    chapter = obj["title"]
    for i, s in enumerate(shots):
        at = "Cảnh " + str(i + 1)
        keys(
            s,
            "id kind chapter tag title lines hold duration refs fx point place zoom detail "
            "sign time cover rows max unit file caption rights items character prop start transition",
            at,
        )
        sid = s.get("id")
        check(
            string(sid, 48) and re.fullmatch("[a-z][a-z0-9_-]*", sid) and sid not in seen,
            f"{at} cần id riêng, dùng chữ thường ASCII, số, - hoặc _",
        )
        seen.add(sid)
        k = s.get("kind")
        check(string(k) and k in KINDS, sid + " cần kind hợp lệ")
        check(
            s.get("transition", "dissolve") in ("cut", "dip", "dissolve"),
            sid + " transition cần cut, dip hoặc dissolve",
        )
        chapter = s.setdefault("chapter", chapter)
        check(string(chapter), sid + " thiếu tên chương")
        if "tag" in s:
            check(string(s["tag"], 45), sid + " tag quá dài")
        if "title" in s:
            check(
                string(s["title"]) and strings(s["title"].split(" / "), 1, 3, 39),
                sid + " title cần 1–3 dòng, tối đa 39 ký tự/dòng",
            )
        if k in {"question", "book", "chart", "timeline", "credits"}:
            check("title" in s, sid + " cần title")
        refs = s.setdefault("refs", [])
        check(strings(refs, 0, 50, 120) and all(r in sources for r in refs), sid + " refs chưa có nguồn")
        if k != "credits" and not refs and obj["topic"] != "fiction":
            warnings.append(sid + " chưa gắn nguồn, kiểm tra nếu có phát biểu kiểm chứng được")
        if k in {"map", "globe"}:
            pt = s.get("point")
            check(
                isinstance(pt, list)
                and len(pt) == 2
                and scalar(pt[0], -180, 180)
                and scalar(pt[1], -85, 85)
                and string(s.get("place"), 38),
                sid + " cần point [kinh độ, vĩ độ] và place",
            )
            if k == "map":
                z = s.setdefault("zoom", [72, 29])
                check(
                    isinstance(z, list) and len(z) == 2 and all(scalar(n, 0.15, 160) for n in z),
                    sid + " zoom cần hai giá trị góc nhìn theo độ",
                )
                if "detail" in s:
                    check(type(s["detail"]) is int and 2 <= s["detail"] <= 8, sid + " detail cần mức 2–8")
                elif min(z) < 22:
                    warnings.append(sid + " bản đồ có thể mờ, dùng detail và lệnh maps")
        if k in {"photo", "clip"}:
            src = local(root, s.get("file"))
            if k == "clip":
                check(src.suffix.lower() in {".mp4", ".mov", ".webm"}, sid + " cần MP4, MOV hoặc WebM")
                check(scalar(s.setdefault("start", 0), 0, 86400), sid + " start phải tính bằng giây")
            s["hash"] = filehash(src)
            check(
                string(s.get("caption"), 64) and string(s.get("rights"), 500),
                sid + " cần caption và rights",
            )
        if k == "village":
            check(strings(s.get("sign"), 1, 2, 17), sid + " sign cần một hoặc hai dòng ngắn")
        if k in {"river", "village"}:
            check(
                s.setdefault("time", "dusk") in ("dawn", "dusk", "night"),
                sid + " time cần dawn, dusk hoặc night",
            )
        if k in {"study", "village"}:
            check(
                s.get("character", 0) in range(4) and type(s.get("character", 0)) is int,
                sid + " character cần 0–3",
            )
        if k == "night":
            check(
                s.setdefault("prop", "well") in ("sky", "well", "cistern"),
                sid + " prop cần sky, well hoặc cistern",
            )
        if k == "wind":
            check(s.setdefault("time", "wind") in ("wind", "sun"), sid + " time cần wind hoặc sun")
        if k == "book":
            check(strings(s.get("cover"), 1, 3, 22), sid + " cover cần 1–3 dòng")
        if k in {"chart", "timeline"}:
            rows = s.get("rows")
            check(
                isinstance(rows, list)
                and 2 <= len(rows) <= 5
                and all(isinstance(p, list) and len(p) == 2 and string(p[0], 24) for p in rows),
                sid + " rows cần 2–5 cặp",
            )
            if k == "chart":
                check(
                    scalar(s.get("max"), 0.001, 1e12)
                    and string(s.get("unit"), 24)
                    and all(scalar(y, 0, s["max"]) for _, y in rows),
                    sid + " cần max, unit và số từ 0 đến max",
                )
            else:
                check(all(string(y, 36) for _, y in rows), sid + " timeline cần chú thích")
        if k == "credits":
            check(strings(s.get("items"), 1, 7, 90), sid + " items cần 1–7 dòng nguồn")
        fx = s.get("fx", [])
        check(
            isinstance(fx, list)
            and all(
                isinstance(x, list)
                and len(x) == 2
                and scalar(x[0], 0, 120)
                and string(x[1])
                and x[1] in SOUNDS
                for x in fx
            ),
            sid + " fx cần các cặp [giây, tên âm]",
        )
        lines = s.setdefault("lines", [])
        check(isinstance(lines, list), sid + " lines phải là mảng")
        check(bool(lines) != ("duration" in s), sid + " chọn lines có lời hoặc duration không lời")
        check(scalar(s.get("duration", 3), 1, 120), sid + " duration ngoài 1–120 giây")
        check(scalar(s.setdefault("hold", 0), 0, 20), sid + " hold ngoài 0–20 giây")
        s["lines"] = [line_data(x, table, root, f"{sid} câu {j + 1}") for j, x in enumerate(lines)]
        s["estimate"] = (
            s.get("duration", 0.56 + sum(x["n"] / 4.05 + x["pause"] for x in s["lines"])) + s["hold"]
        )
        check(s["estimate"] <= 140, sid + " quá dài, chia cảnh để dễ dựng lại")
    if obj["topic"] in ("quran", "bible") and obj["music"]:
        warnings.append("Đối chiếu lựa chọn âm nhạc với đối tượng người xem")
    return obj, warnings
