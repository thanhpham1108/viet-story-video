"""Checks that require neither downloaded models nor network access."""

import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "viet-story-video"
sys.path.insert(0, str(SKILL / "scripts"))

import film  # noqa: E402
import produce  # noqa: E402
import story  # noqa: E402
from review import review_captions  # noqa: E402

MEDIA = all(find_spec(name) for name in ("av", "skia", "imageio_ffmpeg", "scipy", "soundfile", "soxr"))


class StoryTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="thu-phim-")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve() / "Đường sông có dấu"
        self.root.mkdir()
        quiet = redirect_stdout(io.StringIO())
        quiet.__enter__()
        self.addCleanup(quiet.__exit__, None, None, None)

    def save(self, shots, **kwargs):
        obj = dict(title="Bến đò & chiếc lá", topic="fiction", shots=shots)
        obj.update(kwargs)
        story.write(self.root / "film.json", obj)
        return story.load(self.root)

    def test_bundled_scripts_and_documented_example(self):
        for name in film.EXAMPLES:
            dest = self.root / name
            film.cli(["init", str(dest), "--example", name])
            obj, warnings = story.load(dest)
            self.assertFalse(warnings)
            self.assertTrue(obj["shots"][-1]["kind"] == "credits")
            if name in {"quran", "bible"}:
                self.assertFalse(obj["music"] or obj["effects"])
            with self.assertRaises(ValueError):
                film.cli(["init", str(dest)])
        md = (SKILL / "references" / "script.md").read_text("utf8")
        body = md.split("```json")[1].split("```")[0]
        story.write(self.root / "film.json", json.loads(body))
        self.assertEqual(len(story.load(self.root)[0]["shots"]), 2)

    def test_number_lexicon_and_punctuation(self):
        self.assertEqual(story.number(21), "hai mươi mốt")
        self.assertEqual(story.number(2005), "hai nghìn không trăm lẻ năm")
        self.assertEqual(story.number(1999), "một nghìn chín trăm chín mươi chín")
        data = story.parts("Từ 80% / đến Paris.", {"80%": "tám mươi phần trăm", "Paris": "Pa ri"})
        self.assertEqual(data[0][1], ["80%", "tám mươi phần trăm"])
        self.assertEqual(data[1][1], ["Paris.", "Pa ri."])
        with self.assertRaises(ValueError):
            story.parts("Từ 80%", {})
        with self.assertRaises(ValueError):
            story.parts("Câu một /  / câu ba", {})

    def test_bad_data_stays_data(self):
        one = dict(id="thu", kind="river", duration=1)
        for shots in [
            [one, one],
            [{**one, "id": "../out"}],
            [{**one, "lines": ["thừa."]}],
            [{**one, "transition": "bogus"}],
            [{**one, "ref": "typo"}],
            [{**one, "refs": ["unknown"]}],
            [{**one, "kind": "map", "place": "Huế", "point": [16, 108]}],
            [
                {
                    **one,
                    "kind": "chart",
                    "title": "Tỉ lệ",
                    "rows": [["A", 125], ["B", 80]],
                    "max": 100,
                    "unit": "%",
                }
            ],
        ]:
            with self.subTest(shots=shots), self.assertRaises(ValueError):
                self.save(shots)
        with self.assertRaises(ValueError):
            story.unique([("id", "một"), ("id", "hai")])
        (self.root.parent / "test.jpg").write_bytes(b"secret")
        for src in [
            "../test.jpg",
            r"..\test.jpg",
            "https://example.org/test.jpg",
            r"C:\test.jpg",
            r"\\host\file",
        ]:
            with self.assertRaises(ValueError):
                story.local(self.root, src)
        _, warnings = self.save([one], title="Chuy?n m?t l?p h?c")
        self.assertTrue(any("UTF-8" in w for w in warnings))

    def test_prune_preserves_current_or_unowned_files(self):
        work = produce.workspace(self.root)
        video = work / "video"
        for c in ("a", "b"):
            f = video / (c * 24 + ".mp4")
            f.write_bytes(b"owned")
            f.with_suffix(".sha256").write_text(story.filehash(f))
        unrelated = video / "source.mp4"
        unrelated.write_bytes(b"my original")
        story.write(
            work / "qa" / "edit.json", {"cuts": [{"audio": "", "video": "video/" + "a" * 24 + ".mp4"}]}
        )
        film.prune(self.root, False)
        self.assertTrue(f.exists())
        film.prune(self.root, True)
        self.assertFalse(f.exists())
        self.assertTrue((video / ("a" * 24 + ".mp4")).exists())
        self.assertEqual(unrelated.read_bytes(), b"my original")

    def test_caption_timing_and_chapters(self):
        ed = dict(
            seconds=2, lines=[], pages=[dict(a=0.4, b=1.3, text="Xem", words=[["Xem", [0.5, 1.24]]])]
        )
        plan = dict(
            title="Tựa #1",
            frames=109,
            chapters=[dict(start=0, title="I=II")],
            cuts=[dict(id="a", start=32, edit=ed)],
        )
        self.assertEqual(review_captions(plan)[0], 1)
        self.assertIn("00:00:01,467", produce.subtitles(plan))
        self.assertIn(r"title=I\=II", produce.metadata(plan))
        ed["pages"].append(ed["pages"][0])
        with self.assertRaises(ValueError):
            review_captions(plan)

    @unittest.skipUnless(MEDIA, "install scripts/requirements.txt for render tests")
    def test_animatic_decode_reuse_and_archival_sources(self):
        import numpy as np
        import screen
        import speech

        self.addCleanup(screen.close_players)

        rows = [["A", 80], ["B", 60]]
        shots = [
            dict(id="hoi", kind="question", title="Lớp nào?", lines=["Bạn đoán xem?"], hold=0.5),
            dict(
                id="dap",
                kind="chart",
                chapter="Tỉ lệ",
                title="Hai lớp",
                unit="%",
                max=100,
                rows=rows,
                duration=1.3,
                transition="dip",
            ),
        ]
        obj, _ = self.save(shots, music=False, effects=False)
        args = ["animatic", str(self.root)]
        film.cli(args)
        film.cli(["verify", str(self.root), "--draft"])
        work = self.root / ".viet-story"
        record = story.read(work / "qa" / "animatic.json")
        self.assertEqual(record["review"]["captions"], 1)
        target = work / record["plan"]["cuts"][0]["video"]
        original = target.stat().st_mtime_ns
        film.cli(args)
        self.assertEqual(target.stat().st_mtime_ns, original)
        self.assertFalse((self.root / "film.mp4").exists())
        self.assertTrue((work / "qa" / "draft.srt").is_file())
        shutil.copyfile(SKILL / "assets" / "terrain.jpg", self.root / "source.jpg")
        media = [
            dict(
                id=kind, kind=kind, file=file, caption="Tư liệu minh họa", rights="local test", duration=1
            )
            for kind, file in [("photo", "source.jpg"), ("clip", "animatic.mp4")]
        ]
        obj, _ = self.save(media)
        canvas = screen.Frames(640, self.root, True)
        for s in obj["shots"]:
            ed, _ = speech.timeline(self.root, work / "voices", obj, s, mute=True)
            frame = canvas.at(s, ed, 8)
            self.assertGreater(np.std(frame[:, :, :3]), 8)
        with self.assertRaises(ValueError):
            film.cli(["verify", str(self.root), "--draft"])
        screen.close_players()
        (self.root / "animatic.mp4").write_bytes(b"outside changes")
        with self.assertRaises(ValueError):
            film.cli(args)

    @unittest.skipUnless(MEDIA, "install scripts/requirements.txt for render tests")
    def test_nonintegral_second_many_shots_remain_at_30_fps(self):
        """A 31-frame segment loses a third of a microsecond in concat.
        Fifty-two segments are enough to move the final DTS by one 30 kHz tick.
        """
        import subprocess

        import numpy as np
        import soundfile as sf
        from review import verify

        work = produce.workspace(self.root)
        n, total = 31, 55
        vf, af = "video/test.mp4", "sound/test.flac"
        subprocess.run(
            [
                produce.ffmpeg(),
                "-v",
                "error",
                "-nostdin",
                "-f",
                "lavfi",
                "-i",
                "testsrc2=size=160x90:rate=30",
                "-frames:v",
                str(n),
                "-c:v",
                "libx264",
                "-bf",
                "2",
                "-pix_fmt",
                "yuv420p",
                "-video_track_timescale",
                "30000",
                "-movie_timescale",
                "30000",
                str(work / vf),
            ],
            check=True,
        )
        x = np.sin(np.arange(n * story.STEP) * (2 * np.pi * 300 / story.RATE)) * 0.13
        sf.write(work / af, np.column_stack([x, x]), story.RATE)
        cuts = [
            dict(
                id=f"c{i}",
                audio=af,
                video=vf,
                start=i * n,
                edit=dict(lines=[], pages=[], frames=n, seconds=n / story.FPS),
            )
            for i in range(total)
        ]
        p = dict(
            title="Thử nối",
            width=160,
            fps=30,
            frames=n * total,
            duration=n * total / 30,
            muted=True,
            chapters=[dict(title="Đầu", start=0), dict(title="Cuối", start=31 * 49)],
            cuts=cuts,
        )
        dest = work / "trailer.mp4"
        produce.mux(work, p, dest)
        result = verify(dest, p)
        self.assertEqual(result["frames"], n * total)
        self.assertLessEqual(abs(result["samples"] - n * total * story.STEP), 1024)


if __name__ == "__main__":
    unittest.main()
