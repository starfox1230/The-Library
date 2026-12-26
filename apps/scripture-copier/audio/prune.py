"""Preview or apply the weekly calendar-month cutoff to generated CFM audio."""
import argparse
from datetime import date, timedelta
import re

from check import check
from render import CACHE, READER, ROOT, YEAR, catalog, read, save


def cutoff(today):
    previous = today.replace(day=1) - timedelta(days=1)
    return previous.replace(day=min(today.day, previous.day))


def prune(today, *, apply=False, root=ROOT, local=None, cache=None):
    """Keep the cutoff date and all future dates. Never delete by a manifest path."""
    boundary = cutoff(today)
    year = root / str(YEAR)
    read.cache_clear()
    check(root)
    files = []
    changes = {}
    removed = set()
    for path in sorted(year.glob("week-??.tracks.json")):
        tracks = read(path)
        retained = {}
        for day in tracks:
            if date.fromisoformat(day) >= boundary:
                retained[day] = tracks[day]
                continue
            removed.add(day)
            for suffix in ("KJV", "NRSVUE", "family"):
                track = root / "tracks" / f"{day}-{suffix}.mp3"
                files.append(track)
                if local:
                    # Only remove a matching generated copy, never a personal edit or transcript.
                    copy = local / f"Week {path.name[5:7]}" / track.name
                    if (copy.is_file() and copy.resolve() == copy.absolute()
                            and copy.read_bytes() == track.read_bytes()):
                        files.append(copy)
        if len(retained) != len(tracks):
            changes[path] = retained

    if cache and cache.is_dir() and cache.resolve() == cache.absolute():
        files.extend(p for p in cache.glob("*.flac")
                     if re.fullmatch(r"[0-9a-f]{64}\.flac", p.name)
                     and p.is_file() and date.fromtimestamp(p.stat().st_mtime) < boundary)

    print(f"Keeping readings from {boundary} onward. Expired dates: {', '.join(sorted(removed)) or 'none'}.")
    print(f"{'Removing' if apply else 'Would remove'} {len(files)} generated audio files.")
    if apply:
        if (root / "tracks").resolve() != (root / "tracks").absolute() or year.resolve() != year.absolute():
            raise ValueError("Expected local audio directories")
        for file in files:
            file.unlink()
        for path, retained in changes.items():
            if retained:
                save(path, retained)
            else:
                path.unlink()
        if removed:
            catalog(year, expired=max(removed))
            check(root)
    return removed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Delete expired audio and refresh the catalog")
    args = parser.parse_args()
    prune(date.today(), apply=args.apply, local=READER / "Audio" / f"Come Follow Me {YEAR}", cache=CACHE)
