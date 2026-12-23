// Exercise the skill with real alphaTab SVG and bounds from the published GP.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {prepareSystem, checkSpacing} = require('../skills/guitar-tab-to-gp/scripts/print_layout.cjs');
const at = require(require.resolve('@coderline/alphatab', {paths: [path.resolve(__dirname, '../work/gp-tools')]}));
const gp = fs.readFileSync(path.resolve(__dirname, '../examples/week09/week_09 final.gp'));

function render(width, showRests) {
    const settings = new at.Settings();
    Object.assign(settings.core, {engine: 'svg', useWorkers: false, enableLazyLoading: false, includeNoteBounds: true});
    Object.assign(settings.display, {
        systemsLayoutMode: at.SystemsLayoutMode.UseModelLayout, barCountPerPartial: 4, lastSystemFillThreshold: 0
    });
    settings.notation.rhythmMode = at.TabRhythmMode.ShowWithBars;
    const score = at.importer.ScoreLoader.loadScoreFromBytes(gp, settings);
    score.stylesheet.tabConfig.rests = {isVisible: showRests, staffPlacement: 0};
    const bars = score.tracks[0].staves[0].bars.map(bar => bar.voices[0].beats);
    const renderer = new at.rendering.ScoreRenderer(settings);
    renderer.width = width;
    const systems = [];
    renderer.error.on(error => { throw error; });
    renderer.partialRenderFinished.on(event => {
        if (event.firstMasterBarIndex < 0) return;
        const beats = bars.slice(event.firstMasterBarIndex, event.lastMasterBarIndex + 1).flat();
        systems.push({svg: event.renderResult, beats});
    });
    renderer.renderScore(score, [0]);
    const centers = new Map(bars.flat().map(b => [b, renderer.boundsLookup.findBeat(b).onNotesX]));
    renderer.destroy();
    return {systems, bars, center: b => centers.get(b)};
}

const wide = render(3200, true);
const crowded = render(2100, false);

test('preserve upper notation and align all six printed TAB dots with their frets', () => {
    assert.equal(wide.systems.length, 7);
    let moved = 0;
    for (const {svg, beats} of wide.systems) {
        const result = prepareSystem(svg, beats);
        const groups = s => s.split(/(?=<g class="b\d+">)/).slice(1);
        const before = groups(svg), after = groups(result);
        assert.deepEqual(after.slice(0, beats.length), before.slice(0, beats.length));
        for (const [i, beat] of beats.entries()) {
            const j = i + beats.length;
            if (!beat.dots) {
                assert.equal(after[j], before[j]);
                continue;
            }
            const dot = after[j].match(/translate\(([\d.]+) ([\d.]+)\).*?&#57831;.*?<text x="([\d.]+)" y="([\d.]+)"/);
            assert(dot);
            const gap = Number(dot[1]) - Number(dot[3]) - 10 * String(beat.notes[0].fret).length;
            assert(gap > 0 && gap < 6);
            assert.equal(Number(dot[4]) - Number(dot[2]), 6.5);
            moved++;
        }
    }
    assert.equal(moved, 6);
});

test('detect a hidden TAB rest and a missing upper rest at the correct onset', () => {
    const hidden = crowded.systems[5];
    assert.throws(() => prepareSystem(hidden.svg, hidden.beats), /Rest mismatch on TAB at bar 22, onset 15/);
    const {svg, beats} = wide.systems[5];
    assert.throws(() => prepareSystem(svg.replace('&#58598;', ''), beats), /Rest mismatch on Staff at bar 22/);
});

test('reject an upper rest drawn outside the beat group', () => {
    const {svg, beats} = wide.systems[5];
    const id = beats.find(b => b.isRest).id;
    const orphan = svg.replace('<g class="b' + id + '">', '$&</g><g>');
    assert.throws(() => prepareSystem(orphan, beats), /Rest mismatch on Staff at bar 22/);
});

test('reject a misplaced dot even when the system total is unchanged', () => {
    const {svg, beats} = wide.systems[6];
    const misplaced = svg.replace('&#57831;', '').replace('&#57831;', '&#57831;&#57831;');
    assert.throws(() => prepareSystem(misplaced, beats), /Dot mismatch on Staff at bar 26/);
});

test('check every bar and flag compressed linked notes in a narrow rendering', () => {
    assert.equal(wide.bars.length, 28);
    for (const beats of wide.bars) checkSpacing(beats, wide.center);
    assert.throws(() => checkSpacing(crowded.bars[20], crowded.center), /Uneven spacing at bar 21/);
});

test('compare only equal onset intervals within mixed rhythms', () => {
    const beats = [0, 240, 720, 960, 1440].map((displayStart, index) => ({
        displayStart, index, voice: {bar: {index: 0}}
    }));
    checkSpacing(beats, b => [5, 15, 32, 42, 59][b.index]);
    assert.throws(() => checkSpacing(beats, b => [5, 15, 32, 42, 58][b.index]), /Uneven spacing.*480 ticks/);
});
