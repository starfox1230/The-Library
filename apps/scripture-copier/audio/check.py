"""Check the audio catalog against live reading assignments and local MP3s."""
import datetime as dt
import hashlib
import sys
from render import ROOT, YEAR, intro_text, material, read


def check(root=ROOT):
    year = root / str(YEAR)
    catalog = dict(read(year / "catalog.json"))
    expired = catalog.pop("expiredThrough", "")
    if expired:
        assert dt.date.fromisoformat(expired).isoformat() == expired
    files = set()
    for week, name in catalog.items():
        path = year / f"week-{int(week):02}.tracks.json"
        digest = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        assert name == path.name + "?v=" + digest[:12], name
        tracks = read(path)
        scripts = read(year / f"week-{int(week):02}.json")
        days = list(material(int(week)))
        assert list(scripts) == [d[0] for d in days]
        days = [day for day in days if day[0] > expired]
        assert days and list(tracks) == [d[0] for d in days]
        for date, reference, announcement, versions in days:
            source, day = scripts[date], tracks[date]
            assert day["reference"] == source["reference"] == reference, date
            assert day["intro"] == intro_text(int(week), date, source["intro"], announcement), date
            assert day["family"] == source["family"], date
            assert 0 < day["readingStart"] < min(day[k]["seconds"] for k in versions)
            for kind in (*versions, "Family"):
                item = day[kind]
                suffix = "family" if kind == "Family" else kind
                track = root / "tracks" / f"{date}-{suffix}.mp3"
                assert item["file"] == "../tracks/" + track.name
                assert hashlib.sha256(track.read_bytes()).hexdigest()[:12] == item["revision"], track
                assert item["seconds"] > 2
                if "--decode" in sys.argv:
                    import soundfile as sf
                    import numpy as np
                    samples, rate = sf.read(track)
                    assert abs(len(samples) / rate - item["seconds"]) < .1
                    assert np.isfinite(samples).all() and np.max(np.abs(samples)) > .01
                files.add(track)
    assert (files or expired) and files == set((root / "tracks").glob("*.mp3"))
    assert len(catalog) == len(list(year.glob("week-??.tracks.json")))
    print(f"Verified {len(catalog)} weeks and {len(files)} MP3s.")


if __name__ == "__main__":
    check()
