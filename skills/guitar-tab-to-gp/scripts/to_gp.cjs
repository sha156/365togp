// Convert GP5 into a real Guitar Pro 7 archive and check it before writing.
// Install @coderline/alphatab@1.9.0 and fflate@0.8.2 in the project or under work/gp-tools.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

const [source, dest, perLine, mode, labelsFile] = process.argv.slice(2);
if (process.argv.length > 7 || (mode && mode !== '--exercise') || !source || !/\.gp5$/i.test(source) || !dest || !/\.gp$/i.test(dest)) {
    throw new Error('Usage: node to_gp.cjs input.gp5 output.gp [bars-per-line [--exercise [labels.json]]]');
}
const dependency = name => require(require.resolve(name, {
    paths: [path.resolve('work/gp-tools'), process.cwd(), __dirname]
}));
const at = dependency('@coderline/alphatab');
const settings = new at.Settings();
const read = bytes => at.importer.ScoreLoader.loadScoreFromBytes(bytes, settings);
const score = read(fs.readFileSync(source));
const headings = score.masterBars.filter(b => b.section).map(b => b.section.text);
if (headings.some(text => /[^ -~]/.test(text))) {
    throw new Error('Non-ASCII GP5 marker. Check the source code page and use portable headings before conversion.');
}
if (perLine) {
    const sizes = perLine.split(',').map(Number);
    assert(sizes.every(n => Number.isSafeInteger(n) && n > 0), 'Invalid bars per line');
    const [count] = sizes;
    const total = score.masterBars.length;
    const layout = sizes.length > 1 ? sizes : Array.from(
        {length: Math.ceil(total / count)}, (_, i) => Math.min(count, total - i * count)
    );
    assert.equal(layout.reduce((sum, n) => sum + n, 0), total, 'Layout must cover every bar');
    for (const part of [score, ...score.tracks]) {
        part.defaultSystemsLayout = count;
        part.systemsLayout = layout.slice();
    }
}
// Some GP5 files repeat the song's tempo on the first beat.
for (const bar of score.masterBars) {
    const items = bar.tempoAutomations;
    for (let i = items.length - 1; i > 0; i--) {
        if (items[i].ratioPosition === items[i - 1].ratioPosition &&
            items[i].value === items[i - 1].value &&
            items[i].isLinear === items[i - 1].isLinear) items.splice(i, 1);
    }
}

// For fixed-tempo exercises only. GP5's zero-duration changes can import as ramps.
if (mode === '--exercise') {
    assert.equal(score.tracks.length, 1);
    assert.equal(score.tracks[0].staves.length, 1);
    const staff = score.tracks[0].staves[0];
    assert(staff.isStringed && !staff.isPercussion);
    staff.showStandardNotation = staff.showTablature = true;
    if (labelsFile) {
        // Use the GPIF Unicode fields for the requested language. Avoid routing
        // localized text through the ambiguous GP5 code page.
        const labels = JSON.parse(fs.readFileSync(labelsFile, 'utf8'));
        const markers = score.masterBars.filter(bar => bar.section);
        assert.equal(labels.sections.length, markers.length);
        const clean = value => {
            assert(typeof value === 'string' && value.trim() && !/[\x00-\x1f\ufffd]/.test(value));
            return value.trim();
        };
        score.title = clean(labels.title);
        score.tracks[0].name = score.tracks[0].shortName = clean(labels.track);
        for (const [i, bar] of markers.entries()) {
            const section = labels.sections[i];
            assert.equal(section.bar, bar.index + 1, 'Label attached to wrong measure');
            bar.section.text = clean(section.day) + '　' + clean(section.title);
        }
    }
    score.stylesheet.globalDisplayTuning = staff.capo !== 0 || staff.tuning.join() !== '64,59,55,50,45,40';
    const dynamics = new Set();
    for (const bar of staff.bars) for (const voice of bar.voices) {
        for (const beat of voice.beats) if (!beat.isRest) dynamics.add(beat.dynamics);
    }
    score.stylesheet.hideDynamics = dynamics.size === 1;
    score.stylesheet.singleTrackTrackNamePolicy = at.model.TrackNamePolicy.Hidden;
    for (const bar of score.masterBars) {
        if (!bar.tempoAutomations.length) continue;
        assert(bar.section && bar.tempoAutomations.length === 1 && bar.tempoAutomations[0].ratioPosition === 0,
            'Exercise mode requires tempo events at section starts');
        const tempo = bar.tempoAutomations[0];
        tempo.isLinear = false;
        if (tempo.text === 'Moderate') tempo.text = '';
    }
}

function event(beat) {
    return [
        beat.displayStart, beat.duration, beat.dots, beat.isRest, beat.pickStroke, beat.text || '',
        beat.tupletNumerator, beat.tupletDenominator, beat.notes.map(n => [
            n.string, n.fret, n.realValue, n.leftHandFinger, n.rightHandFinger,
            n.isHammerPullOrigin, n.isHammerPullDestination, n.slideOutType, n.slideInType, n.isTieDestination,
            n.isDead, n.isPalmMute, n.isLetRing, n.isStaccato, n.bendType, n.vibrato,
            (n.bendPoints || []).map(p => [p.offset, p.value])
        ])
    ];
}
function check(actual) {
    if (perLine) {
        assert.deepEqual(actual.systemsLayout, score.systemsLayout);
        for (const [i, track] of actual.tracks.entries()) {
            assert.deepEqual(track.systemsLayout, score.tracks[i].systemsLayout);
        }
    }
    if (mode === '--exercise') {
        const staff = actual.tracks[0].staves[0];
        assert(staff.showStandardNotation && staff.showTablature);
        assert.equal(actual.stylesheet.globalDisplayTuning, score.stylesheet.globalDisplayTuning);
        assert.equal(actual.stylesheet.hideDynamics, score.stylesheet.hideDynamics);
        assert.equal(actual.stylesheet.singleTrackTrackNamePolicy, at.model.TrackNamePolicy.Hidden);
    }
    assert.equal(actual.title, score.title);
    assert.equal(actual.masterBars.length, score.masterBars.length);
    assert.equal(actual.tracks.length, score.tracks.length);
    for (const [i, orig] of score.masterBars.entries()) {
        const musical = b => [
            b.timeSignatureNumerator, b.timeSignatureDenominator,
            b.section?.text || '', b.isRepeatStart, b.repeatCount, b.alternateEndings,
            b.tempoAutomations.map(a => [a.ratioPosition, a.value, a.isLinear])
        ];
        const current = actual.masterBars[i];
        assert.deepEqual(musical(current), musical(orig), 'Measure ' + (i + 1));
        // The final double bar becomes the end-of-score barline in GP7.
        if (i + 1 < score.masterBars.length) assert.equal(current.isDoubleBar, orig.isDoubleBar);
    }
    for (const [ti, track] of score.tracks.entries()) {
        const copy = actual.tracks[ti];
        assert.equal(copy.name, track.name);
        assert.equal(copy.staves.length, track.staves.length);
        assert.equal(copy.playbackInfo.program, track.playbackInfo.program);
        for (const [si, staff] of track.staves.entries()) {
            const destStaff = copy.staves[si];
            assert.deepEqual(destStaff.tuning, staff.tuning);
            assert.equal(destStaff.capo, staff.capo);
            assert.equal(destStaff.bars.length, staff.bars.length);
            const voices = b => b.voices.filter(v => !v.isEmpty).map(v => v.beats.map(event));
            for (const [bi, bar] of staff.bars.entries()) {
                assert.deepEqual(voices(destStaff.bars[bi]), voices(bar),
                    'Events differ at track ' + (ti + 1) + ', bar ' + (bi + 1));
            }
        }
    }
}
// Additional page settings seen in a GP8 save of the test score. Only extend
// the GP7 stylesheet just written by the pinned exporter, never a user's file.
function exerciseLayout(raw) {
    const {unzipSync, zipSync} = dependency('fflate');
    const entries = unzipSync(raw);
    const style = Buffer.from(entries['Content/BinaryStylesheet']);
    const additions = [];
    function add(name, type, value) {
        const key = Buffer.from(name);
        assert(!style.includes(Buffer.concat([Buffer.from([key.length]), key])), 'Exporter now supplies ' + name);
        const field = Buffer.alloc(type === 0 ? 1 : 4);
        if (type === 0) field[0] = Number(value);
        if (type === 1) field.writeInt32BE(value);
        if (type === 2) field.writeFloatBE(value);
        additions.push(Buffer.concat([Buffer.from([key.length]), key, Buffer.from([type]), field]));
    }
    // A4 portrait. GP8 may leave the last system short even with a fixed
    // bar count. Check the right edge in the editor for each new chapter.
    add('PageSetup/pagePortraitWidth', 2, 210);
    add('PageSetup/pagePortraitHeight', 2, 297);
    add('PageSetup/pageOrientation', 1, 0);
    add('PageSetup/pageTopMargin', 2, 12);
    add('PageSetup/pageBottomMargin', 2, 12);
    add('Global/spaceSizeMM', 2, 1.08);
    add('Global/rhythmPower', 2, 1);
    add('Global/stretchFactor', 2, 1.65);
    add('System/SpacingBetweenSystems', 2, 17);
    add('System/sameSizeForAllBars', 0, true);
    add('TablatureNotation/forceRhythmicBand', 0, true);
    add('TablatureNotation/displayBeamsOnRestInTablature', 0, true);
    add('StandardNotation/leftFingeringPositionSN', 1, 0);
    add('Staff/drawTimeSignatureC', 0, true);
    add('Global/Font/Section/size', 2, 13);
    add('Global/Font/FreeText/size', 2, 9);
    add('Global/Font/Title/size', 2, 22);
    add('Global/Font/Title/bold', 0, true);
    style.writeInt32BE(style.readInt32BE() + additions.length);
    entries['Content/BinaryStylesheet'] = Buffer.concat([style, ...additions]);
    return zipSync(entries, {level: 6, mtime: new Date(2000, 0, 1)});
}

const raw = new at.exporter.Gp7Exporter().export(score, settings);
const bytes = mode === '--exercise' ? exerciseLayout(raw) : raw;
assert.equal(Buffer.from(bytes).readUInt32LE(), 0x04034b50);
check(read(bytes));
fs.mkdirSync(path.dirname(dest), {recursive: true});
fs.writeFileSync(dest, bytes);
check(read(fs.readFileSync(dest)));
console.log(dest, score.masterBars.length, 'bars checked,', headings.length, 'markers');
