# Layout review for guitar exercises

Start with the original page and the two readings reconciled for each bar. List each rest and dotted event by bar, voice and onset. Include the expected duration and the string and fret where applicable. Select a dense line with linked notes for the first sample. Check every system before delivery.

## Check the saved score and each rendered view

1. **Rests.** At each printed pause, locate the rest of the correct duration in the saved score, the upper staff and rhythmic TAB. Check alignment at the same onset, even at the end of a line. Empty space or a beam alone does not count. If a rest is hidden, enable rhythmic TAB and rest display, reopen the export and inspect both staves. Never add a duplicate rest or a sounding note to force a symbol.
2. **Spacing.** At fixed zoom, measure successive stem centers or onset anchors within each bar and voice. Include hammer-ons, pull-offs, slides, accidentals and two-digit frets. Compare gaps with the same written time between onsets. For example, group sixteenth-to-sixteenth intervals separately from eighth-length intervals. Exclude barlines and grace notes from that comparison. If a group is crowded, increase available width or split the line at a musical boundary. Compare the same anchors again and confirm the music is unchanged.
3. **Dots.** Check the staff dot and the saved duration first. In the textbook print layout, position the TAB augmentation dot just to the right of its fret, clear of the string, the next number and any slur. Verify single- and double-digit frets. Never add a text period or move a staccato mark. If the editor anchors the dot to the beam, keep the true dotted duration, disclose the editor behavior and provide the corrected print view. Retain the upper dot and move only the existing TAB dot.

Record the editor/version and zoom or print renderer and scale. For each view, record the bars and actual outcome of each check, including any missing view or limitation. An alternate renderer cannot certify the native editor. A symbol count alone cannot establish placement. For corrections compare source, previous and corrected crops at a common scale. Recheck the entire affected line after reflow.

## Check the last system in the editor

Open the saved file in page view. For this book, keep A4 portrait and check the page breaks against the requested grouping. Compare the last exercise with a full-width exercise that uses the same margins and indentation. Inspect both left edges and both final barlines. The editor can leave a short last line even with four bars per line and equal bar sizing enabled.

Capture the two complete systems together on a light page at one zoom. Confirm visually that the reference reaches the intended right margin. Use [check_system_width.py](../scripts/check_system_width.py) with Pillow to measure the four staves. This example uses the Week 9 screenshot in the project checkout.

```powershell
& $py -m pip install pillow
& $py "$skill/scripts/check_system_width.py" docs/images/week09-gp8.png --page 18 1803 --staff 230 285 --staff 370 453 --staff 798 851 --staff 918 1004
```

- Choose fresh pixel coordinates for each screenshot. Use `--page LEFT RIGHT` inside the paper with clear space on both sides of the music. Give four separate `--staff TOP BOTTOM` ranges in order, reference notation, reference TAB, final notation and final TAB. Right and bottom bounds are exclusive. Include every staff line and exclude beams outside the staff.
- The helper expects 5, 6, 5 and 6 long lines. It compares their median edges across the four staves with a 3 px tolerance. It cannot detect two equally short systems or verify the notes, spacing or print layout. If line detection fails, check the screenshot and ranges before judging the layout.
- Record the file, zoom, page grouping and measured edges. If a line falls short, adjust staff size and spacing within the chosen paper size, reopen the score and repeat the checks on both pages. Preserve the written measures, rests and timing. Check the print view independently.

## Reuse the print checks

The bundled [print_layout.cjs](../scripts/print_layout.cjs) is a CommonJS helper for the alphaTab 1.9.0 SVG renderer. It expects one system at a time with a monophonic guitar part, standard notation above rhythmic TAB, and the font sizing used in the [project example](365togp.md#week-9-layout-checks).

- Enable `score.stylesheet.tabConfig.rests = {isVisible: true, staffPlacement: 0}` and `settings.notation.rhythmMode = at.TabRhythmMode.ShowWithBars` for printing. Request note bounds and use the saved score's system breaks.
- In the render callback, collect the actual beats of that system in written order. Call `svg = prepareSystem(svg, beats)` before scaling. It verifies the two groups for each beat, checks rest values and dots, and moves only a matched TAB dot. Inspect the final raster or PDF for collisions.
- After rendering, call `checkSpacing(voice.beats, center)` separately for each bar, where `center` returns the rendered horizontal onset coordinate, including the print scale. It compares gaps grouped by written onset difference. The default spread of 0.01 applies to floating-point print coordinates. Inspect editor screenshots at a consistent zoom and record their measured ranges separately.
- The helper covers ordinary numeric frets, single augmentation dots on notes, and undotted whole through 64th rests. For other rhythms, simultaneous notes, grace notes, different fonts or renderer changes, validate the new cases against the source before adapting the helper. Keep unsupported cases open for visual review. Do not suppress an assertion to complete a batch.
