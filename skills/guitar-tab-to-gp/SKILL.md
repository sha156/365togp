---
name: guitar-tab-to-gp
description: Transcribe scanned guitar TAB, exercises or whole method books into editable Guitar Pro scores. Use for PDF-to-GP conversion, native .gp exports, Chinese headings, source comparisons and optional recording checks in 365togp.
---

# Guitar TAB to Guitar Pro

Work from the requested edition and pages. Preserve the requested score language, output name and instrument. A visually reviewed transcription is the input to the writer. The scripts extract pages and export music. They do not infer all the notes from the scan.

## Establish scope and checkpoints

- Use only the PDF and recordings allowed for this job. Identify the exact PDF by SHA-256. Read the printed page numbers, exercise headings, tuning, meter and tempo from the page. Match each exercise to zero-based PDF indices. A different scan may have a different offset.
- For a book, first index its contents and inspect the boundaries between chapters. Record prose, continuations, repeated passages and missing pages explicitly. Reconcile the requested range with that index. Avoid assuming every week has seven exercises, two pages or four bars per line.
- Keep a local manifest per week or chapter with the PDF hash, printed pages, indices, exercise names, crop paths, optional track and time range, tuning, expected bars, source uncertainties, checks and output hashes. Use separate directories for raw images, independent readings, reviewed data and exports. Rebuild only affected downstream files when inputs, parameters or code change. Never treat old exports as reference readings.
- For a large batch, deliver a representative sample that includes a dense line and any new technique. Incorporate the user's feedback before repeating the layout. Continue by chapter with resumable states such as mapped, transcribed, checked and needs review. Count complete, unresolved and unprocessed chapters separately.

## Show the source

Run the bundled `scripts/audit_pages.py` with PyMuPDF. Pass a new output path and the explicit page indices in reading order. It copies those pages, compares rendered pixels with the source and saves PNGs and a JSON manifest alongside the PDF. Show the unmarked pages locally at a legible size and offer zoom or the extracted PDF. Use high resolution for reading individual notes. Keep full scans and audio local unless the user specifically requests sharing them.

## Read and verify the music

1. Inspect the whole page, then each system with its headings, both staves, chord symbols, string lines, barlines, picks and fingering row. Check automatic segmentation against the page and recrop missing or clipped marks. Read a second time from the original before consulting older transcriptions. Record disagreements by exercise, bar and onset.
2. Read string 1 at the top of standard guitar TAB. Record each onset with string, fret, duration, dot or tuplet, voice, ties, rests, chord changes and techniques. Keep simultaneous notes in one beat for that voice. Check two-digit frets against adjacent stems, especially 4 versus 14. Use staff pitch and tuning to cross-check string placement. Keep the printed fingering separate from fret numbers.
3. Account for the exact duration of each voice using rational arithmetic. Match the meter or documented pickup. Read beams, dots and rest signs before filling gaps. Align different readings by onset so a missing note does not shift all later comparisons. Recheck repeated phrases against their own endings.
4. Distinguish a picked shift from a legato slide. Put the hammer-on, pull-off or outgoing slide on its source note and verify the destination. Preserve the printed pick directions. Record each extension of a *simile* as inferred and leave unmarked fingerings blank. If the schema lacks a feature, extend it and add a focused readback test before exporting that passage.
5. If an allowed recording is available, align the first attack of each exercise after its count-in. Listen to real clips with adjacent beats through the available audio input. For a disputed bar, compare the same excerpt against candidates in randomized order with matching gain and speed. Record choices before revealing the key. Check timing and harmonics in the original channels and, if useful, a backing-reduced mix. A sustained backing harmonic can masquerade as a melody note. Pitch alone cannot determine which string was used. Report measured agreement, direct listening and print evidence separately. Leave an uncertain recording flagged even if print is clear.

## Export and audit

- Use the existing project writer when its schema is sufficient. In 365togp, read [the project commands](references/365togp.md) for the verified scan, example builder, dependencies and export arguments. For other projects, use a reviewed GP5 intermediate and the bundled `scripts/to_gp.cjs` from that reference.
- Keep the GP5 intermediate's headings portable ASCII. Put localized headings in the native GPIF via the optional UTF-8 labels file. Check that the correct day, title and tempo appear at each exercise start. Give each exercise a line when it fits. Split dense passages at musical boundaries. Inspect the standard staff, rhythmic TAB, pick marks, fingerings, spacing and page breaks.
- Compare both staves at each rest. A rest may exist in the saved data and still be hidden on TAB. Inspect consecutive sixteenths next to accidentals, slides and two-digit frets. Measure stem spacing within a bar before and after widening the system. Never retime the notes to improve spacing.
- Check augmentation dots at full size. If the editor puts the TAB dot beside the beam, supply a separate print view with the dot beside its fret and disclose the difference. Move only the existing TAB glyph in the print renderer. Keep the staff dot and the encoded duration intact. See the Week 9 print example in the project reference.
- Build into a scratch directory. Verify the native ZIP contains `Content/score.gpif`. Parse the saved score and compare every event with the independent reading, including effects, tuning, tempo changes and section breaks. Read GPIF references in order because a writer can reuse beat and note IDs. Add explicit checks for any technique outside the helper's comparison. Render the final file. If available, open it in the target editor to check the requested language and layout. State which views were actually checked.
- For corrections, show matched crops of the source, earlier score and new score at the same scale. Render both score versions with the same settings. Leave the source unmarked. Include exact bar numbers and the reason for each change. Keep the rejected version separate.
- Deliver one clearly named final file per requested unit, an audit record and any unresolved positions. In 365togp use `week_NN final.gp` unless asked otherwise. Compare each saved copy's hash with the checked export. Publish only the requested artifacts after checking the staged paths.
