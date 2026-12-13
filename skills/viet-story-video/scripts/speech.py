"""Tách giọng, căn tiếng, chọn take rồi mới tính số khung hình của cảnh."""

import math
import subprocess
import unicodedata
from difflib import SequenceMatcher
from functools import lru_cache

import numpy as np
import soundfile as sf
import soxr
from imageio_ffmpeg import get_ffmpeg_exe
from scipy import signal
from story import FPS, HERE, RATE, STEP, check, digest, filehash, local, read, write


@lru_cache(1)
def speaker():
    from vieneu import Vieneu

    return Vieneu(mode="v3turbo", threads=3)


def plain(text):
    form = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(c for c in form if c.isalpha())


def stretch(x, ratio):
    if abs(ratio - 1) < 0.007:
        return x
    fmt = ["-ar", str(RATE), "-ac", "1", "-f", "f32le"]
    cmd = [
        get_ffmpeg_exe(),
        "-nostdin",
        "-v",
        "error",
        *fmt,
        "-i",
        "pipe:0",
        "-af",
        f"atempo={1 / ratio:.7f}",
        *fmt,
        "pipe:1",
    ]
    return np.frombuffer(subprocess.check_output(cmd, input=x.astype("<f").tobytes()), dtype="<f").copy()


@lru_cache(1)
def voice_code():
    from importlib.metadata import version

    return digest(
        filehash(HERE / "speech.py"),
        filehash(HERE / "can_am.py"),
        version("vieneu"),
        version("onnxruntime"),
    )


def take(root, cache, obj, q, idx):
    import can_am

    user = "audio" in q
    handle = digest(voice_code(), q["say"], q.get("audio_hash"), obj["voice"], obj["speed"], idx)
    path = cache / (handle + ".json")
    sound = cache / (handle + ".flac")
    if path.is_file() and sound.is_file():
        meta = read(path)
        if filehash(sound) == meta["hash"]:
            return meta, sound
    if user:
        path_in = local(root, q["audio"])
        check(0.22 <= sf.info(path_in).duration <= 40, "Mỗi bản đọc cần dài 0.22–40 giây")
        x, sr = sf.read(path_in, dtype="float32", always_2d=True)
        x = soxr.resample(x.mean(axis=1), sr, RATE)
        prompt = q["say"]
    else:
        # Bỏ cả hai câu đệm bằng mốc CTC, giữ đủ phụ âm ở hai đầu phần lời thật.
        prompt = "Mình cùng nghe nhé. " + q["say"] + " Mình cùng xem nhé."
        engine = speaker()
        check(engine.sample_rate == RATE, "Cần VieNeu v3 Turbo ở 48 kHz")
        # VieNeu 3.8.7 CPU samples with numpy.random.choice. Its infer(**kwargs)
        # discards "seed" and "speed". Restore the caller's legacy RNG after each take.
        state = np.random.get_state()
        try:
            np.random.seed(int(digest(prompt)[:7], 16) + idx * 733)
            x = engine.infer(prompt, voice=obj["voice"], temperature=[0.8, 0.76, 0.83, 0.79][idx % 4])
        finally:
            np.random.set_state(state)
        x = np.asarray(x, dtype="f").reshape(-1)
    check(
        len(x) > 1000 and np.isfinite(x).all() and abs(x).max() > 0.0005, "Không có tín hiệu đọc hợp lệ"
    )
    result = can_am.run(x, prompt)
    words = np.array(result["words"], dtype=float)
    heard = result["heard"]
    if user:
        a, b = 0, len(x)
    else:
        gap1, gap2 = words[4, 0] - words[3, 1], words[-4, 0] - words[-5, 1]
        check(min(gap1, gap2) >= 0.085, "Hai câu đệm quá gần lời kể, cần thu lại")
        a = round((words[4, 0] - min(0.17, gap1 * 0.46)) * RATE)
        b = round((words[-5, 1] + min(0.24, gap2 * 0.56)) * RATE)
        words = words[4:-4]
        heard = " ".join(heard.split()[4:-4])
    check(len(words) == q["n"], "Không đủ mốc phát âm")
    x = x[a:b].copy()
    words = np.clip(words - a / RATE, 0, len(x) / RATE)
    check((words[:, 1] > words[:, 0]).all(), "Mốc căn âm không hợp lệ")
    plain_score = SequenceMatcher(None, plain(q["say"]), plain(heard), autojunk=False).ratio()
    score = 0.67 * plain_score + 0.33 * result["ratio"]
    if not user:
        # Chỉ nắn nhẹ những câu bị dồn chữ, không ép toàn phim theo đồng hồ.
        length = words[-1, 1] - words[0, 0] + 0.08
        natural = np.clip(q["n"] / (length * 4.1), 1.0, 1.18)
        scale = np.clip(natural * 0.94 / obj["speed"], 0.82, 1.32)
        n = len(x)
        x = stretch(x, scale)
        words *= len(x) / n
    x = signal.sosfilt(signal.butter(2, 66, "highpass", fs=RATE, output="sos"), x).astype("f")
    rms = np.sqrt(np.mean(x[: len(x) // 960 * 960].reshape(-1, 960) ** 2, axis=1))
    x *= min(0.16 / max(0.001, np.percentile(rms, 78)), 0.84 / abs(x).max())
    fade = min(round(0.014 * RATE), len(x) // 4)
    x[:fade] *= np.linspace(0, 1, fade)
    x[-fade:] *= np.linspace(1, 0, fade)
    tmp = sound.with_suffix(".part.flac")
    sf.write(tmp, x, RATE, subtype="PCM_24")
    tmp.replace(sound)
    meta = dict(
        words=np.round(words, 5).tolist(),
        heard=heard,
        score=round(score, 3),
        hash=filehash(sound),
        take=idx,
        key=handle,
    )
    write(path, meta)
    return meta, sound


def best(root, cache, obj, q, tries):
    cache.mkdir(parents=True, exist_ok=True)
    attempts = [q["take"]] if q["take"] is not None else range(1 if "audio" in q else tries)
    valid = []
    last = None
    for i in attempts:
        try:
            meta, f = take(root, cache, obj, q, i)
        except ValueError as exc:
            last = exc
            print(f"  take {i} · {exc}", flush=True)
            continue
        valid.append((meta, f))
        if meta["score"] >= 0.935:
            break
    if not valid:
        raise ValueError(f"Chưa thu được câu {q['text']!r}. {last}") from last
    return max(valid, key=lambda p: p[0]["score"])


def timeline(root, cache, obj, shot, mute=False, tries=3):
    """Mốc phụ đề đi theo âm tiết. MP4 chứa đúng 1.600 mẫu mỗi khung ở 30 fps."""
    chunks, pages, lines = [], [], []
    cursor = 0
    for j, q in enumerate(shot["lines"]):
        if mute:
            # Only for a labelled animatic.
            span = 0.24
            w = np.array([[i * span, i * span + 0.21] for i in range(q["n"])])
            voice = np.zeros(round((w[-1, 1] + 0.12) * RATE), "f")
            meta = dict(heard="", score=None, take=None, key="animatic")
        else:
            info, source = best(root, cache, obj, q, tries)
            meta = {k: v for k, v in info.items() if k not in ("words", "hash")}
            w = np.array(info["words"])
            voice, sr = sf.read(source, dtype="float32")
            check(sr == RATE and voice.ndim == 1, "Sai bản đọc, chạy lại phần giọng")
            print(
                f"  {shot['id']}.{j + 1} · take {meta['take']} · {meta['score']:.3f} · {meta['heard']}",
                flush=True,
            )
        pad = max(0, round(cursor + ((0.56 if j == 0 else 0) - w[0, 0]) * RATE) - sum(map(len, chunks)))
        chunks.extend((np.zeros(pad, "f"), voice))
        w += (sum(map(len, chunks)) - len(voice)) / RATE
        cursor = round((w[-1, 1] + q["pause"]) * RATE)
        lines.append(dict(a=w[0, 0], b=w[-1, 1], text=q["text"], **meta))
        ix = 0
        for pg in q["layout"]:
            tokens = []
            for shown, said in pg:
                end = ix + len(said.split())
                tokens.append([shown, [w[ix, 0], w[end - 1, 1]]])
                ix = end
            a = max(0.0, tokens[0][1][0] - 0.113)
            if pages and pages[-1]["b"] > a:
                a = max(a, 0.5 * (pages[-1]["words"][-1][1][1] + tokens[0][1][0]))
                pages[-1]["b"] = a
            pages.append(
                dict(a=a, b=tokens[-1][1][1] + 0.20, words=tokens, text=" ".join(v[0] for v in tokens))
            )
    n = max(cursor, sum(map(len, chunks)), round(shot.get("duration", 0) * RATE))
    frames = math.ceil((n + shot["hold"] * RATE) / STEP)
    chunks.append(np.zeros(frames * STEP - sum(map(len, chunks)), "f"))
    return dict(lines=lines, pages=pages, frames=frames, seconds=frames / FPS), np.concatenate(chunks)
