"""Check the distributed scores against the Week 9 reading without a local PDF."""
import csv
import json
import struct
import subprocess
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import guitarpro as gp
import pytest

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "week09"


@pytest.mark.parametrize("edition", ["astra", "fingered"])
def test_week09_score(edition):
    with (EXAMPLE / "printed_tab.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    song = gp.parse(str(EXAMPLE / f"week09_{edition}.gp5"), encoding="cp936")
    markers = [h.marker.title for h in song.measureHeaders if h.marker]
    assert len(markers) == 7
    assert all(text.isascii() and text.isprintable() for text in markers)
    for encoding in ("cp1252", "utf-8"):
        other = gp.parse(str(EXAMPLE / f"week09_{edition}.gp5"), encoding=encoding)
        assert [h.marker.title for h in other.measureHeaders if h.marker] == markers
    assert len(song.tracks) == 1 and song.tempo == 120
    track = song.tracks[0]
    assert track.offset == 0 and len(track.measures) == 28
    assert [s.value for s in track.strings] == [64, 59, 55, 50, 45, 40]
    counts = Counter()
    for bar, measure in enumerate(track.measures, 1):
        meter = measure.header.timeSignature
        assert (measure.number, meter.numerator, meter.denominator.value) == (bar, 4, 4)
        assert bool(measure.header.marker) == (bar % 4 == 1)
        assert not any(v.beats for v in measure.voices[1:])
        beats = measure.voices[0].beats
        expected = [row for row in rows if int(row["bar"]) == bar]
        if measure.header.marker:
            assert measure.header.marker.title.startswith(expected[0]["exercise"] + " - ")
        assert sum(b.duration.time for b in beats) == 3840
        for i, (beat, row) in enumerate(zip(beats, expected, strict=True)):
            assert beat.start - measure.start == (int(row["slot"]) - 1) * 240
            assert beat.duration.time == int(row["sixteenths"]) * 240
            assert beat.duration.isDotted == (row["sixteenths"] == "3")
            assert beat.duration.tuplet.enters == beat.duration.tuplet.times == 1
            assert (beat.text or "") == row["chord"]
            change = beat.effect.mixTableChange
            tempo = change.tempo.value if change and change.tempo else None
            if i == 0 and bar % 4 == 1:
                assert tempo == (120 if bar == 1 else 100)
            else:
                assert tempo is None
            assert beat.effect.pickStroke.name == {"D": "down", "U": "up", "-": "none"}[row["pick"]]
            counts["picks"] += row["pick"] != "-"
            if not row["string"]:
                assert not beat.notes and beat.status == gp.BeatStatus.rest
                counts["rests"] += 1
                continue
            assert beat.status == gp.BeatStatus.normal
            note, = beat.notes
            assert note.type == gp.NoteType.normal
            assert (note.string, note.value) == (int(row["string"]), int(row["fret"]))
            counts["notes"] += 1
            finger = row["finger"] if edition == "fingered" else "-"
            assert note.effect.leftHandFinger.value == (-1 if finger == "-" else int(finger))
            counts["fingers"] += finger != "-"
            effect = row["effect"]
            assert note.effect.hammer == (effect in ("H", "P"))
            assert note.effect.slides == ([gp.SlideType.legatoSlideTo] if effect == "S" else [])
            if effect != "-":
                target, = beats[i + 1].notes
                assert target.string == note.string and target.value != note.value
                assert beats[i + 1].effect.pickStroke == gp.BeatStrokeDirection.none
                if effect != "S":
                    assert (effect == "H") == (target.value > note.value)
                counts[effect] += 1
    assert len(rows) == 393
    assert counts == Counter(notes=391, rests=2, picks=349, H=14, P=18, S=10,
                             fingers=351 if edition == "fingered" else 0)


def test_rebuild_week09(tmp_path):
    subprocess.run([sys.executable, str(EXAMPLE / "build.py"), "--out", str(tmp_path)], check=True)
    for name in ("week09_astra.gp5", "week09_fingered.gp5"):
        original = gp.parse(str(EXAMPLE / name), encoding="cp936")
        rebuilt = gp.parse(str(tmp_path / name), encoding="cp936")
        assert rebuilt == original


@pytest.mark.parametrize("filename, fingered", [("week_09 final.gp", True), ("week09_astra.gp", False)])
def test_native_score(filename, fingered):
    """Walk actual GPIF references in playback order, independent of alphaTab."""
    with ZipFile(EXAMPLE / filename) as archive:
        assert archive.testzip() is None
        assert archive.read("VERSION") == b"7.0"
        style = archive.read("Content/BinaryStylesheet")
        for name in ("forceRhythmicBand", "displayBeamsOnRestInTablature"):
            assert b"TablatureNotation/" + name.encode() + b"\x00\x01" in style
        # These are the settings checked in GP8. Bar counts alone cannot
        # guarantee that the editor fills the last line.
        assert b"PageSetup/pageOrientation\x01" + struct.pack(">i", 0) in style
        assert b"System/sameSizeForAllBars\x00\x01" in style
        for field, value in {
            "PageSetup/pagePortraitWidth": 210, "PageSetup/pagePortraitHeight": 297,
            "PageSetup/pageTopMargin": 12, "PageSetup/pageBottomMargin": 12,
            "Global/rhythmPower": 1, "Global/spaceSizeMM": 1.08,
            "Global/stretchFactor": 1.65, "System/SpacingBetweenSystems": 17,
        }.items():
            assert field.encode() + b"\x02" + struct.pack(">f", value) in style, field
        score = ET.fromstring(archive.read("Content/score.gpif"))

    labels = json.loads((EXAMPLE / "zh-CN.json").read_text(encoding="utf-8"))
    assert score.findtext("Score/Title") == labels["title"]
    track, = score.findall("Tracks/Track")
    assert track.findtext("Name") == labels["track"]
    assert track.findtext(".//Property[@name='Tuning']/Pitches") == "40 45 50 55 59 64"
    assert track.findtext("SystemsLayout") == score.findtext("Score/ScoreSystemsLayout") == "4 4 4 4 4 4 4"
    measures = score.findall("MasterBars/MasterBar")
    assert len(measures) == 28
    assert [(i, b.findtext("Section/Text")) for i, b in enumerate(measures, 1)
            if b.find("Section") is not None] == [
        (s["bar"], s["day"] + "　" + s["title"]) for s in labels["sections"]
    ]
    changes = score.findall("MasterTrack/Automations/Automation[Type='Tempo']")
    assert [(int(a.findtext("Bar")), a.findtext("Value"), a.findtext("Linear")) for a in changes] == [
        (bar, "100 2" if bar else "120 2", "false") for bar in range(0, 28, 4)
    ]

    def index(path):
        return {e.attrib["id"]: e for e in score.findall(path)}

    bars, voices, beats, notes, rhythms = map(index, (
        "Bars/Bar", "Voices/Voice", "Beats/Beat", "Notes/Note", "Rhythms/Rhythm"))
    with (EXAMPLE / "printed_tab.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for number, measure in enumerate(measures, 1):
        assert measure.findtext("Time") == "4/4"
        bar = bars[measure.findtext("Bars")]
        voice, = [voices[v] for v in bar.findtext("Voices").split() if v != "-1"]
        expected = [r for r in rows if int(r["bar"]) == number]
        slot = 1
        for ref, row in zip(voice.findtext("Beats").split(), expected, strict=True):
            beat = beats[ref]
            rhythm = rhythms[beat.find("Rhythm").attrib["ref"]]
            duration = {"16th": 1, "Eighth": 2}[rhythm.findtext("NoteValue")]
            if rhythm.find("AugmentationDot") is not None:
                assert rhythm.find("AugmentationDot").get("count") == "1" and duration == 2
                duration = 3
            assert rhythm.find("PrimaryTuplet") is None
            assert (slot, duration) == (int(row["slot"]), int(row["sixteenths"]))
            slot += duration
            assert beat.findtext("FreeText", "") == row["chord"]
            pick = beat.findtext("Properties/Property[@name='PickStroke']/Direction")
            assert pick == {"D": "Down", "U": "Up", "-": None}[row["pick"]]
            if not row["string"]:
                assert not beat.findtext("Notes")
                continue
            note = notes[beat.findtext("Notes")]
            props = note.find("Properties")
            assert int(props.findtext("Property[@name='String']/String")) == 6 - int(row["string"])
            assert props.findtext("Property[@name='Fret']/Fret") == row["fret"]
            assert (props.find("Property[@name='HopoOrigin']/Enable") is not None) == (row["effect"] in ("H", "P"))
            assert props.findtext("Property[@name='Slide']/Flags") == ("2" if row["effect"] == "S" else None)
            finger = row["finger"] if fingered else "-"
            assert note.findtext("LeftFingering") == {"-": None, "1": "I", "2": "M", "3": "A", "4": "C"}[finger]
        assert slot == 17
