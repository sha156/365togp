# 365togp conversion commands

Run from the checkout root. The project examples use Python 3.11 and Node.js. Resolve the bundled scripts relative to the actual skill directory when using a personal installation.

## Week 9 reference

The 2011 scan named `365日！电吉他手的养成计划_13173732    A4.114   宫胁俊郎2011.pdf` has SHA-256 `ccbd14f142a11609464757a2b5c7897d4ecdea916429bc15386c048eced62297`. Printed pages 22 and 23 are PDF indices 28 and 29 in this edition. The earlier playbook used a different edition. Do not use its page map for this scan.

```powershell
$py = (Resolve-Path .\.venv\Scripts\python.exe).Path
$skill = (Resolve-Path .\skills\guitar-tab-to-gp).Path
$pdf = (Get-Item -LiteralPath '365日！电吉他手的养成计划_13173732    A4.114   宫胁俊郎2011.pdf').FullName
$hash = 'ccbd14f142a11609464757a2b5c7897d4ecdea916429bc15386c048eced62297'
& $py "$skill/scripts/audit_pages.py" $pdf 28 29 --sha256 $hash --dpi 224 --out output/week_09_original.pdf
& $py src/render.py $pdf 28 29 --dpi 470 -o work/week09/pages
& $py src/segment.py work/week09/pages/p028.png work/week09/pages/p029.png -o work/week09/systems
```

Check for four systems on the first page and three on the second, each with a larger companion crop. Read Sunday as prose. Match CD cues to attacks independently. Week 9's seven cues precede the first notes by several seconds.

## Reviewed data and export

Install the project dependencies with `& $py -m pip install -r requirements.txt` in the virtual environment. The tested GP5 writer uses PyGuitarPro 0.11. Install the two pinned Node dependencies under the ignored working directory when missing.

```powershell
npm.cmd install --prefix work/gp-tools --ignore-scripts --no-audit --no-fund @coderline/alphatab@1.9.0 fflate@0.8.2
$wk = 'examples/week09'
$out = 'work/skill-check'
& $py "$wk/build.py" --out $out
& $py src/verify.py "$out/week09_fingered.gp5"
node "$skill/scripts/to_gp.cjs" "$out/week09_fingered.gp5" "$out/week_09 final.gp" 4 --exercise "$wk/zh-CN.json"
& $py -m pytest -q tests/test_week09_astra.py
Get-FileHash -LiteralPath "$out/week_09 final.gp", "$wk/week_09 final.gp"
```

The tests check distributed scores and fresh GP5 builds. Compare the fresh native file to the published file separately. Expect 28 bars, 391 notes, two rests, 349 picks (30 inferred), 351 fingerings, 14 hammer-ons, 18 pull-offs and 10 legato slides. Monday bar 3 note 3 is clear in print but acoustically ambiguous.

- `examples/week09/printed_tab.csv` uses one-based global bars and sixteenth-note slots. Duration is measured in sixteenths. Blank string and fret indicate a rest. D/U are pick directions, H/P/S are hammer-on, pull-off and legato slide. A dash means unmarked. The finger column uses 1–4. The builder is specific to seven four-bar, single-voice exercises in 4/4.
- For a new chapter, create reviewed phrase JSON files in playback order in a dedicated input directory. Keep manifests elsewhere because `src/build_gp5.py` reads every JSON there. Validate with `src/phrase_schema.py` and `src/tabcheck.py`. Build via `& $py src/build_gp5.py $phrases -o $gp5 --title $asciiTitle`. The base writer assumes a six-string guitar, one voice and shift slides. See `examples/week09/build.py` for mid-bar chord text, legato slides and fingerings. Enumerate new measures from 1 until reimport. Adapt the writer and tests before using pickups, independent voices, altered tuning, bends or other unsupported notation.
- `to_gp.cjs input.gp5 output.gp` exports a real archive and checks the reimport. An optional third argument is bars per line or a quoted comma-separated list of system lengths summing to the bar count. Use `--exercise` after the layout only for a single guitar staff with fixed tempos at section starts. It turns imported tempo ramps into immediate changes and applies the Week 9 page style, including rhythmic TAB. Review display settings for different music.
- To localize in exercise mode, pass a UTF-8 JSON file as the final argument. Use `examples/week09/zh-CN.json` as a template. Supply `title`, `track`, and one `sections` entry per GP5 marker with one-based `bar`, `day` and `title`. A marker mismatch stops the conversion. The native score stores the localized text separately from the GP5 intermediate. A renamed GP5 file is invalid as a native export.

## Week 9 layout checks

Apply the [layout review](layout-audit.md) to every chapter. Keep A4 portrait (210 × 297 mm, `PageSetup/pageOrientation=0`). Week 9 uses 12 mm top and bottom margins, `Global/spaceSizeMM=1.08`, `Global/rhythmPower=1`, `Global/stretchFactor=1.65`, `System/SpacingBetweenSystems=17` and `System/sameSizeForAllBars=true`. Under `TablatureNotation`, enable both `forceRhythmicBand` and `displayBeamsOnRestInTablature`. Recheck each new chapter in the editor before adopting its spacing.

| Week 9 regression | What to inspect |
| --- | --- |
| Bars 22 and 24, slot 15 | One eighth rest per bar at the same position on the standard staff and TAB. |
| Bars 13–24 | Follow the 42 hammer-ons, pull-offs and slides. Guitar Pro 8 can adjust gaps near accidentals and two-digit frets. Check for crowding and verify even intervals separately in print. |
| Bars 1–28 | Four exercises on page 1 through Wednesday and three on page 2 through Saturday. Each exercise occupies one four-bar system. |
| Bars 25–28 | [Compare Saturday with Friday](layout-audit.md#check-the-last-system-in-the-editor) on both staves. In the fingered score all four staves matched at 100% and 115% zoom in Guitar Pro 8. Use relative alignment on a new screen. |
| Bars 17–20, 26 and 28, slot 14 | Six dotted eighths on frets 10, 10, 8, 9, 8 and 10. The tested Guitar Pro 8 settings put TAB dots by the beam. The A4 portrait print view puts them beside their frets. Preserve all six staff dots. |

To check the fresh Week 9 export from the preceding commands on Windows, use Microsoft YaHei, Arial and Times New Roman. Install the print dependencies alongside the export dependencies. The Node tests exercise the distributed fixture. Pass `--score` to check the new candidate in the actual print template.

```powershell
& $py -m pip install pillow reportlab
npm.cmd install --prefix work/gp-tools --ignore-scripts --no-audit --no-fund @coderline/alphatab@1.9.0 fflate@0.8.2 @resvg/resvg-js@2.6.2
node --test tests/print_layout.test.cjs
& $py examples/week09/practice.py "$out/practice.pdf" --score "$out/week_09 final.gp"
```

`examples/week09/print_systems.cjs` uses the bundled print helper to check both staves by onset and compare spacing in all 28 bars. Omitting `--score` renders the distributed Week 9 file. The headings, annotations and reviewed fingering table are specific to Week 9. Inspect both rendered pages. For a different chapter, derive the bar and symbol list from its own source. Adapt the page template and test unfamiliar techniques before scaling up.
