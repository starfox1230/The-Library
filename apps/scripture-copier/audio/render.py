"""Produce Come Follow Me tracks using Sterling's local Read to Me installation."""
import argparse
import datetime as dt
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
APP = ROOT.parent
sys.path.insert(0, str(APP / "quizzes"))
from validate import assignments
READER = Path.home() / "Documents" / "Read to Me"
sys.path.insert(0, str(READER))
YEAR = 2027
VERSIONS = ("KJV", "NRSVUE")
CACHE = Path(tempfile.gettempdir()) / "cfm-kokoro-clips"


@lru_cache(None)
def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, obj):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def spoken_book(book):
    return re.sub(r"^[123] ", lambda m: ["First ", "Second ", "Third "][int(m[0][0])-1], book)


def weekly_reading(wk):
    if wk.get("note"):
        return "the assigned readings for " + wk["note"].split(" · ")[0]
    parts = []
    for source in wk["readings"]:
        name = spoken_book(source["display"])
        first, last = source["chapStart"], source["chapEnd"]
        span = f"chapter {first}" if first == last else f"chapters {first} through {last}"
        parts.append(f"{name} {span}")
    if len(parts) <= 2:
        return " and ".join(parts)
    return ", ".join(parts[:-1]) + ", and " + parts[-1]


def intro_text(week, date, recap, announcement):
    wk = read(APP / f"cfm-schedule-{YEAR}.json")[week-1]
    day = dt.date.fromisoformat(date)
    if date == wk["start"]:
        if recap != "":
            raise ValueError(f"Leave the first day's recap empty for {date}")
    elif not recap.strip():
        raise ValueError(f"Missing recap for {date}")
    suffix = "th" if 11 <= day.day <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(day.day % 10, "th")
    opening = f"Today is {day:%A}, {day:%B} {day.day}{suffix}, {day.year}. This week covers {weekly_reading(wk)}."
    return "\n\n".join(part for part in (opening, recap.strip(), announcement) if part)


def reference(refs):
    ranges = []
    for book, chapter, verse in refs:
        if ranges and ranges[-1][:2] == [book, chapter] and ranges[-1][3] + 1 == verse:
            ranges[-1][3] = verse
        else:
            ranges.append([book, chapter, verse, verse])
    labels, spoken = [], []
    for book, chapter, start, end in ranges:
        labels.append(f"{book} {chapter}:{start}" + (f"–{end}" if start != end else ""))
        name = spoken_book(book)
        unit = "section" if book == "Doctrine and Covenants" else "chapter"
        span = f"verses {start} through {end}" if start != end else f"verse {start}"
        spoken.append(f"{name}, {unit} {chapter}, {span}")
    return "; ".join(labels), "Today we will read " + "; then ".join(spoken) + "."


@lru_cache(None)
def daily_assignments():
    return assignments()


def material(week):
    wk = read(APP / f"cfm-schedule-{YEAR}.json")[week-1]
    sources = {s["display"]: s for s in wk["readings"]}
    days = daily_assignments()
    for i in range(7):
        date = str(dt.date.fromisoformat(wk["start"]) + dt.timedelta(days=i))
        refs = days[date]
        if not refs:
            raise ValueError(f"Missing assignment for {date}")
        label, announcement = reference(refs)
        versions = {}
        for version in VERSIONS:
            verses = []
            for book, chapter, verse in refs:
                source = sources[book]
                volume = source["volume"]
                path = APP / "data"
                if version == "NRSVUE" and volume in ("oldtestament", "newtestament"):
                    path /= "nrsvue"
                data = read(path / volume / (source["book"] + ".json"))
                text = data["chapters"][chapter-1]["verses"][verse-1]["text"].strip()
                # NRSVue uses a few empty KJV slots and editorial cross-numbering labels.
                text = re.sub(r"\[(?:Verse omitted in NRSVue\.|NRSVue [\d:]+|\d+)\]", "", text).strip()
                if text:
                    verses.append(text)
            if not verses:
                raise ValueError(f"No scripture for {date} {version}")
            versions[version] = " ".join(verses)
        yield date, label, announcement, versions


def speech_input(text, dictionary):
    import narrate
    tokenizer = narrate.engine().tokenizer
    lang = "en-gb" if narrate.preferences()[0].startswith("b") else "en-us"
    result = []
    for chunk, pause in narrate.parts(narrate.pronounce(text)):
        phones = tokenizer.phonemize(chunk, lang)
        for term in set(re.findall(r"[^\W\d_]+", chunk)) & dictionary.keys():
            override = dictionary[term]
            if not override or tokenizer.known(override) != override:
                raise ValueError(f"Unsupported Kokoro pronunciation for {term}")
            natural = tokenizer.phonemize(term, lang)
            if natural:
                phones = re.sub(r"(?<!\w)" + re.escape(natural) + r"(?!\w)", lambda _: override, phones)
        result.append((phones, pause))
    return result


def clip(text, dictionary):
    import narrate
    import soundfile as sf
    import numpy as np
    voice, speed = narrate.preferences()
    chunks = speech_input(text, dictionary)
    key = hashlib.sha256(json.dumps([voice, speed, chunks]).encode()).hexdigest()
    CACHE.mkdir(exist_ok=True)
    cached = CACHE / (key + ".flac")
    if not cached.exists():
        with tempfile.TemporaryDirectory(dir=CACHE) as folder:
            tmp = Path(folder) / "clip.flac"
            with sf.SoundFile(tmp, "w", narrate.RATE, 1) as out:
                for phones, pause in chunks:
                    samples, sr = narrate.engine().create(phones, voice=voice, speed=speed, is_phonemes=True)
                    peak = np.max(np.abs(samples))
                    if sr != narrate.RATE or not np.isfinite(peak) or peak < .001:
                        raise ValueError("Invalid Kokoro output")
                    out.write(samples / max(1, peak / .95))
                    out.write(np.zeros(int(sr * pause), dtype=np.float32))
            tmp.replace(cached)
    return cached


def encode(files, target):
    import soundfile as sf
    import narrate
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        wav = Path(folder) / "track.wav"
        mp3 = Path(folder) / "track.mp3"
        with sf.SoundFile(wav, "w", narrate.RATE, 1) as out:
            for path in files:
                for block in sf.blocks(path, blocksize=65536):
                    out.write(block)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(wav), "-b:a", "56k", str(mp3)], check=True)
        seconds = sf.info(mp3).duration
        if seconds < 2 or abs(seconds - sf.info(wav).duration) > .2:
            raise ValueError(f"Truncated recording {target}")
        mp3.replace(target)
    return {"file": "../tracks/" + target.name, "seconds": round(seconds, 3),
            "revision": hashlib.sha256(target.read_bytes()).hexdigest()[:12]}


def expired_through(year):
    path = year / "catalog.json"
    return read(path).get("expiredThrough", "") if path.exists() else ""


def catalog(year=ROOT / str(YEAR), expired=None):
    if expired is None:
        expired = expired_through(year)
    entries = {"expiredThrough": expired} if expired else {}
    for path in sorted(year.glob("week-??.tracks.json")):
        week = int(path.name[5:7])
        version = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12]
        entries[week] = f"{path.name}?v={version}"
    save(year / "catalog.json", entries)
    read.cache_clear()


def build(week, mode, *, phonemes=False):
    base = ROOT / str(YEAR) / f"week-{week:02}.json"
    days = list(material(week))
    if mode == "context":
        print((APP / f"manual/{YEAR}/week-{week:02}.txt").read_text(encoding="utf-8"))
        for date, label, _, versions in days:
            print(f"\n{date} | {label}\n{versions['KJV']}")
        candidates = set()
        for _, _, _, versions in days:
            for text in versions.values():
                candidates.update(re.findall(r"\b[A-Z][a-zæ]{2,}\b", text))
        saved = read(ROOT / "pronunciations.json")
        new = sorted(candidates - saved.keys())
        print("Review possible new names in both translations")
        if phonemes:
            import narrate
            tokenizer = narrate.engine().tokenizer
            lang = "en-gb" if narrate.preferences()[0].startswith("b") else "en-us"
            print("Local Kokoro defaults (includes ordinary words)")
            for term in new:
                print(term, tokenizer.phonemize(term, lang))
            print("Already covered by saved pronunciations")
            print(", ".join(sorted(candidates & saved.keys())))
        else:
            print(", ".join(new))
        return
    import narrate
    import soundfile as sf
    scripts = read(base) if mode == "render" else None
    dictionary = read(ROOT / "pronunciations.json")
    if scripts is not None and list(scripts) != [d[0] for d in days]:
        raise ValueError("Script dates must match the seven assignments in order")
    print("Kokoro", narrate.preferences(), flush=True)
    manifest = {}
    expired = expired_through(base.parent)
    for date, label, announcement, versions in days:
        if date <= expired:
            continue
        print(date, label, flush=True)
        recordings = {v: clip(t, dictionary) for v, t in versions.items()}
        if mode == "prepare":
            continue
        item = scripts[date]
        if item["reference"] != label or not item["family"].strip():
            raise ValueError(f"Review assignment and scripts for {date} ({label})")
        text = intro_text(week, date, item["intro"], announcement)
        intro = clip(text, dictionary)
        entry = {"reference": label, "intro": text,
                 "family": item["family"], "readingStart": round(sf.info(intro).duration, 3)}
        for version, audio in recordings.items():
            entry[version] = encode([intro, audio], ROOT / "tracks" / f"{date}-{version}.mp3")
        entry["Family"] = encode([clip(item["family"], dictionary)], ROOT / "tracks" / f"{date}-family.mp3")
        manifest[date] = entry
    if manifest:
        save(base.with_suffix(".tracks.json"), manifest)
        catalog()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("week", type=int, choices=range(1, 53), metavar="WEEK")
    parser.add_argument("--mode", choices=("context", "prepare", "render"), default="render")
    parser.add_argument("--phonemes", action="store_true", help="Show local Kokoro defaults in the writing context")
    args = parser.parse_args()
    if args.phonemes and args.mode != "context":
        parser.error("--phonemes requires --mode context")
    build(args.week, args.mode, phonemes=args.phonemes)
