"""Exercise the calendar cutoff with disposable fixtures, including a partial week."""
import hashlib
import os
from datetime import date
from pathlib import Path
import tempfile
import unittest

from prune import cutoff, prune
from render import YEAR, catalog, intro_text, material, read, save


class RetentionTests(unittest.TestCase):
    def test_calendar(self):
        self.assertEqual(cutoff(date(2027, 1, 1)), date(2026, 12, 1))
        self.assertEqual(cutoff(date(2027, 3, 31)), date(2027, 2, 28))
        self.assertEqual(cutoff(date(2028, 3, 31)), date(2028, 2, 29))
        self.assertEqual(cutoff(date(2027, 5, 31)), date(2027, 4, 30))

    def test_cleanup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            year = root / str(YEAR)
            tracks = root / "tracks"
            tracks.mkdir()
            scripts, manifest = {}, {}
            for day, ref, announcement, versions in material(1):
                recap = "" if not scripts else "Earlier this week."
                scripts[day] = dict(reference=ref, intro=recap, family="Family")
                row = manifest[day] = dict(reference=ref, intro=intro_text(1, day, recap, announcement),
                                           family="Family", readingStart=3)
                for key in (*versions, "Family"):
                    name = f"{day}-{key if key != 'Family' else 'family'}.mp3"
                    data = name.encode()
                    (tracks / name).write_bytes(data)
                    row[key] = dict(file="../tracks/" + name, seconds=10,
                                    revision=hashlib.sha256(data).hexdigest()[:12])
            save(year / "week-01.json", scripts)
            save(year / "week-01.tracks.json", manifest)
            catalog(year)
            local = root / "local" / "Week 01"
            local.mkdir(parents=True)
            copy = local / "2026-12-28-KJV.mp3"
            copy.write_bytes((tracks / copy.name).read_bytes())
            edited = local / "2026-12-28-family.mp3"
            edited.write_bytes(b"edited")
            cache = root / "cache"
            cache.mkdir()
            old = cache / ("a" * 64 + ".flac")
            other = cache / "other.flac"
            for path in (old, other):
                path.touch()
                os.utime(path, (1600000000, 1600000000))
            args = dict(root=root, local=local.parent, cache=cache)
            run = date(2027, 1, 30)
            expected = {"2026-12-28", "2026-12-29"}
            self.assertEqual(prune(run, **args), expected)
            self.assertEqual(len(list(tracks.iterdir())), 21)
            self.assertTrue(copy.exists() and old.exists())
            self.assertEqual(prune(run, apply=True, **args), expected)
            self.assertEqual(len(list(tracks.iterdir())), 15)
            self.assertTrue((tracks / "2026-12-30-KJV.mp3").exists())
            self.assertTrue((tracks / "2027-01-03-family.mp3").exists())
            self.assertFalse(copy.exists() or old.exists())
            self.assertTrue(edited.exists() and other.exists())
            self.assertEqual(prune(run, apply=True, **args), set())
            catalog(year)
            self.assertEqual(read(year / "catalog.json")["expiredThrough"], "2026-12-29")
            prune(date(2027, 2, 4), apply=True, **args)
            self.assertEqual(list(tracks.iterdir()), [])
            self.assertFalse((year / "week-01.tracks.json").exists())
            self.assertEqual(read(year / "catalog.json"), {"expiredThrough": "2027-01-03"})
            self.assertEqual(read(year / "week-01.json"), scripts)


if __name__ == "__main__":
    unittest.main()
