// Render the reviewed Week 9 GP into the seven systems used by practice.py.
// The SVG adjustments below target alphaTab 1.9.0, a single voice and no chords
// played simultaneously. Check the output again when upgrading the renderer.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '../..');
const resolve = name => require.resolve(name, {paths: [path.join(root, 'work/gp-tools'), root]});
const at = require(resolve('@coderline/alphatab'));
const {Resvg} = require(resolve('@resvg/resvg-js'));
const out = process.argv[2];
if (!out) throw new Error('Pass the scratch directory for the seven systems');
const fonts = [
    path.join(path.dirname(resolve('@coderline/alphatab')), 'font/Bravura.otf'),
    ...['arial.ttf', 'arialbd.ttf', 'ariali.ttf', 'times.ttf', 'timesi.ttf', 'timesbd.ttf']
        .map(file => path.join(process.env.WINDIR, 'Fonts', file))
];
for (const file of fonts) fs.accessSync(file);

const settings = new at.Settings();
Object.assign(settings.core, {
    engine: 'svg', enableLazyLoading: false, useWorkers: false, includeNoteBounds: true
});
Object.assign(settings.display, {
    systemsLayoutMode: at.SystemsLayoutMode.UseModelLayout, barCountPerPartial: 4,
    padding: [6, 6, 6, 6], lastSystemFillThreshold: 0, firstSystemPaddingTop: 4,
    lastSystemPaddingBottom: 4, firstStaffPaddingLeft: 0, firstNotationStaffPaddingTop: 4,
    lastNotationStaffPaddingBottom: 4, notationStaffPaddingTop: 10,
    notationStaffPaddingBottom: 10, systemPaddingTop: 7, systemPaddingBottom: 8
});
const bytes = fs.readFileSync(path.join(__dirname, 'week_09 final.gp'));
const score = at.importer.ScoreLoader.loadScoreFromBytes(bytes, settings);
const bars = score.tracks[0].staves[0].bars;
assert.equal(bars.length, 28);
score.stylesheet.tabConfig.rests = {isVisible: true, staffPlacement: 0};
const fingers = new Map();
for (const bar of bars) {
    for (const beat of bar.voices[0].beats) {
        if (beat.isRest) continue;
        assert.equal(beat.notes.length, 1);
        const note = beat.notes[0];
        fingers.set(beat, note.leftHandFinger);
        // Print the chord above the staff and the fingering below TAB in the PDF.
        beat.text = null;
        note.leftHandFinger = at.model.Fingers.Unknown;
    }
}
for (let i = 0; i <= 10; i++) settings.notation.elements.set(i, false);
for (const key of ['BarNumber', 'EffectTempo', 'EffectMarker', 'EffectDynamics', 'EffectFingering']) {
    settings.notation.elements.set(at.NotationElement[key], false);
}
settings.notation.rhythmMode = at.TabRhythmMode.ShowWithBars;

// Leave enough room for two-digit frets and consecutive accidentals before
// fitting the complete system to the print column.
const renderer = new at.rendering.ScoreRenderer(settings);
renderer.width = 2440;
const scaleX = 1970 / renderer.width;
const systems = [];
const beatsAt = i => bars.slice(i, i + 4).flatMap(b => b.voices[0].beats);
renderer.error.on(error => { throw error; });
renderer.partialRenderFinished.on(event => {
    const index = event.firstMasterBarIndex;
    if (index < 0) return;
    assert.equal(index, 4 * systems.length);
    assert.equal(event.lastMasterBarIndex, index + 3);
    systems.push(index);
    const beats = beatsAt(index);
    let svg = event.renderResult.replaceAll('class="at"', 'class="at" font-family="Bravura" font-size="36"')
        .replaceAll('font:14px Arial, sans-serif;', 'font-family:Arial; font-size:18px;')
        .replaceAll('font:italic 12px Georgia, serif;', 'font-family:Times New Roman; font-size:17px; font-style:italic;');

    // Move only the TAB augmentation dot immediately followed by its fret.
    // Keep the upper staff dot and all GPIF durations unchanged.
    let moved = 0;
    const dot = /<g transform="translate\(([\d.]+) ([\d.]+)\)"[^>]+><text style="stroke:none">&#57831;<\/text><\/g><text x="[\d.]+" y="([\d.]+)" [^>]+dominant-baseline: middle'>\d+<\/text>/g;
    svg = svg.replace(dot, (match, x, y, fretY) => {
        moved++;
        return match.replace('translate(' + x + ' ' + y + ')',
            'translate(' + (Number(x) + 0.5) + ' ' + (Number(fretY) - 6.5) + ')');
    });
    assert.equal(moved, beats.filter(b => b.dots === 1).length);
    assert.equal((svg.match(/&#57831;/g) || []).length, moved * 2);
    assert.equal((svg.match(/&#58598;/g) || []).length, beats.filter(b => b.isRest).length * 2);
    svg = svg.replace('width="2440px"', 'width="1970px"')
        .replace(/(<svg[^>]+>)/, '$1<g transform="scale(' + scaleX + ' 1)">').replace('</svg>', '</g></svg>');
    const image = new Resvg(svg, {
        font: {fontFiles: fonts, loadSystemFonts: false, defaultFontFamily: 'Arial'},
        background: 'white', fitTo: {mode: 'zoom', value: 2}
    });
    fs.writeFileSync(path.join(out, 'print_' + index + '.png'), image.render().asPng());
});
renderer.renderScore(score, [0]);
assert.equal(systems.length, 7);
const center = beat => renderer.boundsLookup.findBeat(beat).onNotesX * scaleX;
for (const bar of bars.slice(20, 28)) {
    const xs = bar.voices[0].beats.map(center);
    const gaps = xs.slice(1).map((x, i) => x - xs[i]);
    assert(Math.max(...gaps) - Math.min(...gaps) < 0.01, 'Uneven sixteenth-note spacing');
}
for (const index of systems) {
    const positions = beatsAt(index).map(b => [center(b), fingers.get(b) ?? -1]);
    fs.writeFileSync(path.join(out, 'xy_' + index + '.json'), JSON.stringify(positions));
}
renderer.destroy();
