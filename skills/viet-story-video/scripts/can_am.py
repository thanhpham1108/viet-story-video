"""Căn mốc phát âm tiếng Việt trên chính câu đã duyệt bằng Viterbi CTC."""

import json
import unicodedata
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path

import numpy as np
import soxr

repo = "XDcobra/wav2vec2-large-xlsr-53-vietnamese-ONNX"


def clean(w):
    return "".join(c for c in unicodedata.normalize("NFC", w.lower()) if c.isalpha())


@lru_cache(maxsize=1)
def model():
    import onnxruntime as ort
    from huggingface_hub import hf_hub_download

    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    options.enable_cpu_mem_arena = False
    options.log_severity_level = 3
    cf = Path(hf_hub_download(repo, "vocab.json"))
    vocab = json.loads(cf.read_text(encoding="utf8"))
    m = ort.InferenceSession(
        hf_hub_download(repo, "onnx/model_int8.onnx"),
        sess_options=options,
        providers=["CPUExecutionProvider"],
    )
    return m, vocab


def run(samples, text):
    m, vocab = model()
    sig = soxr.resample(samples, 48000, 16000, quality="HQ")
    sig = np.pad(sig, (1600, 2240))
    norm = (sig - sig.mean()) / np.sqrt(sig.var() + 1e-7)
    pred = m.run(None, {"input_values": norm[None, :]})[0][0]
    pred -= pred.max(axis=1, keepdims=True)
    probs = pred - np.log(np.exp(pred).sum(axis=1, keepdims=True))
    blank = vocab["[PAD]"]
    table = {v: k for k, v in vocab.items()}
    hyp = probs.argmax(axis=1)
    raw = (
        "".join(table[ix] for f, ix in enumerate(hyp) if ix != blank and (f == 0 or ix != hyp[f - 1]))
        .replace("|", " ")
        .strip()
    )
    words = [clean(x) for x in text.split()]
    target = "|".join(words)
    labels = np.full(2 * len(target) + 1, blank, np.int32)
    labels[1::2] = [vocab.get(x, vocab["[UNK]"]) for x in target]
    skip = (labels[2:] != labels[:-2]) & (labels[2:] != blank)
    length = len(labels)
    track = np.zeros((len(probs), length), dtype=np.int8)
    d = np.full(length, -1e6, dtype="f")
    d[0] = 0
    # A floor on unlikely graphemes keeps a single homophone from shifting adjacent cues.
    em = np.maximum(probs[:, labels], -13)
    for k, row in enumerate(em):
        ways = np.full((3, length), -1e6, dtype="f")
        ways[0] = d
        ways[1, 1:] = d[:-1]
        ways[2, 2:] = np.where(skip, d[:-2], -1e6)
        track[k] = ways.argmax(axis=0)
        d = ways.max(axis=0) + row
    at = length - (1 if d[-1] > d[-2] else 2)
    if d[at] <= -1e5:
        raise ValueError("Âm thanh ngắn hơn văn bản")
    spans = [[] for x in target]
    for k in range(len(probs) - 1, -1, -1):
        if at % 2:
            spans[at // 2].append(k)
        at -= int(track[k, at])
    pointer = 0
    marks = []
    for w in words:
        frames = [v for sp in spans[pointer : pointer + len(w)] for v in sp]
        if not frames:
            raise ValueError(f"Không tìm thấy âm cho {w} trong {raw}")
        marks.append([round(min(frames) * 0.02 - 0.10, 3), round(max(frames) * 0.02 - 0.08, 3)])
        pointer += len(w) + 1
    similarity = SequenceMatcher(None, target.replace("|", " "), raw, autojunk=False).ratio()
    return dict(
        words=marks, heard=raw, ratio=round(similarity, 3), duration=round(len(samples) / 48000, 6)
    )
