"""Build the two Week 9 scores from the reviewed table using the project GP5 writer."""
import argparse
import csv
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import guitarpro as gp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))

from build_gp5 import GP5_ENCODING, build_week

# GP5 readers disagree on the text encoding. ASCII keeps the markers portable.
EXERCISES = [
    ("Daily", "String skipping"),
    ("Monday", "Skip string 2"),
    ("Tuesday", "Skip string 3"),
    ("Wednesday", "Slides and pull-offs"),
    ("Thursday", "Wide string skips"),
    ("Friday", "Legato string skips"),
    ("Saturday", "Ninth arpeggios"),
]


def make_beat(row):
    length, dotted = {1: (16, False), 2: (8, False), 3: (8, True)}[int(row["sixteenths"])]
    beat = {"duration": length, "dotted": dotted}
    if not row["string"]:
        beat["rest"] = True
        return beat

    note = {"string": int(row["string"]), "fret": int(row["fret"])}
    if row["pick"] != "-":
        beat["pick"] = {"D": "down", "U": "up"}[row["pick"]]
    if row["effect"] != "-":
        note["techniques"] = [{"H": "hammer_on", "P": "pull_off", "S": "slide"}[row["effect"]]]
    beat["notes"] = [note]
    return beat


def rebuild(output):
    with (HERE / "printed_tab.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for i, (day, title) in enumerate(EXERCISES):
            measures = [{"beats": []} for _ in range(4)]
            phrase = {"title": title, "label": day, "tempo": 100 if i else 120,
                      "time_signature": [4, 4], "measures": measures}
            for row in rows:
                if row["exercise"] != day:
                    continue
                index = int(row["bar"]) - 4 * i - 1
                if not 0 <= index < 4:
                    raise ValueError(f"Unexpected bar for {day}: {row['bar']}")
                measures[index]["beats"].append(make_beat(row))
            (folder / f"{i:02}.json").write_text(json.dumps(phrase), encoding="utf-8")
        song = build_week(str(folder), str(folder / "base.gp5"), "Week 09 - String skipping")

    for i, (day, title) in enumerate(EXERCISES):
        tempo = 120 if i == 0 else 100
        song.measureHeaders[4 * i].marker.title = f"{day} - {title} ({tempo} bpm)"

    # This exercise has slurred slides and chord changes within measures.
    # New measures keep the library default number until the GP5 is read back.
    beats = [(bar, b) for bar, m in enumerate(song.tracks[0].measures, 1)
             for b in m.voices[0].beats]
    slot = 1
    for row, (bar, beat) in zip(rows, beats, strict=True):
        if int(row["slot"]) != slot or int(row["bar"]) != bar:
            raise ValueError(f"Unexpected onset in {row}")
        slot = (slot - 1 + int(row["sixteenths"])) % 16 + 1
        if row["chord"]:
            beat.text = row["chord"]
        if row["effect"] == "S":
            beat.notes[0].effect.slides = [gp.SlideType.legatoSlideTo]

    output.mkdir(parents=True, exist_ok=True)
    gp.write(song, str(output / "week09_astra.gp5"), encoding=GP5_ENCODING)
    for row, (_, beat) in zip(rows, beats, strict=True):
        if row["finger"] != "-":
            beat.notes[0].effect.leftHandFinger = gp.Fingering(int(row["finger"]))
    gp.write(song, str(output / "week09_fingered.gp5"), encoding=GP5_ENCODING)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "output" / "rebuilt")
    rebuild(parser.parse_args().out)
