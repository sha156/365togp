// For alphaTab 1.9.0 SVG, one monophonic guitar system, standard staff above TAB.
// These checks apply to the print renderer. Inspect the native editor separately.
const assert = require('node:assert/strict');

const restGlyphs = new Map([
    [1, 58595], [2, 58596], [4, 58597], [8, 58598],
    [16, 58599], [32, 58600], [64, 58601]
]);
const location = b => 'bar ' + (b.voice.bar.index + 1) + ', onset ' + (b.index + 1);

// Preserve markup between beats but never credit a glyph outside its beat group.
function beatGroups(svg) {
    const groups = [];
    let depth = 0, start;
    for (const {0: tag, index} of svg.matchAll(/<\/?g\b[^>]*>/g)) {
        if (!depth) {
            if (!/^<g class="b\d+">$/.test(tag)) continue;
            start = index;
        }
        if (tag === '</g>') {
            if (--depth === 0) groups.push({start, text: svg.slice(start, index + tag.length)});
        } else if (!tag.endsWith('/>')) {
            depth++;
        }
    }
    assert.equal(depth, 0, 'Unclosed SVG beat group');
    return groups;
}

function prepareSystem(svg, beats) {
    // The pinned renderer emits the beat groups once per staff in score order.
    // A global glyph count could hide a duplicate at one onset and a missing sign at another.
    const groups = beatGroups(svg);
    assert(beats.length && groups.length === 2 * beats.length, 'Expected two staves in one system');
    let output = '', cursor = 0;
    for (const [i, beat] of beats.entries()) {
        const where = location(beat);
        assert(!beat.isEmpty && !beat.graceType && beat.notes.length === (beat.isRest ? 0 : 1),
            'Expected a rest or a single regular note at ' + where);
        assert(beat.dots === 0 || (beat.dots === 1 && !beat.isRest), 'Unsupported dot at ' + where);
        const rest = restGlyphs.get(beat.duration);
        if (beat.isRest) assert(rest, 'Unsupported rest at ' + where);
        const tab = i + beats.length;
        for (const j of [i, tab]) {
            const label = (j === i ? 'Staff' : 'TAB') + ' at ' + where;
            const {text} = groups[j];
            assert(text.startsWith('<g class="b' + beat.id + '">'), 'Unexpected beat order on ' + label);
            const rests = text.match(/&#(?:5859[5-9]|5860[01]);/g) || [];
            assert.deepEqual(rests, beat.isRest ? ['&#' + rest + ';'] : [], 'Rest mismatch on ' + label);
            assert.equal((text.match(/&#57831;/g) || []).length, beat.dots, 'Dot mismatch on ' + label);
        }
        if (!beat.dots) continue;
        // Only the TAB dot directly preceding this beat's numeric fret may move.
        const dot = /<g transform="translate\(([\d.]+) ([\d.]+)\)"[^>]+><text style="stroke:none">&#57831;<\/text><\/g><text x="([\d.]+)" y="([\d.]+)" [^>]+dominant-baseline: middle'>(\d+)<\/text>/;
        const {start, text} = groups[tab];
        const match = text.match(dot);
        assert(match && Number(match[5]) === beat.notes[0].fret, 'Unmatched TAB fret at ' + where);
        const [, x, y, fretX, fretY, digits] = match;
        // Arial at 18 px advances about 10 px per digit in the print template.
        const dotX = Number(x) + 0.5;
        const clearance = dotX - Number(fretX) - 10 * digits.length;
        assert(clearance > 0 && clearance < 6 && Number(y) > Number(fretY), 'Unexpected TAB dot at ' + where);
        output += svg.slice(cursor, start + match.index);
        output += match[0].replace('translate(' + x + ' ' + y + ')',
            'translate(' + dotX + ' ' + (Number(fretY) - 6.5) + ')');
        cursor = start + match.index + match[0].length;
    }
    return output + svg.slice(cursor);
}

// Compare the distances for equal written onset intervals within one voice and bar.
// The last duration has no following attack in this bar. Never measure to the barline.
function checkSpacing(beats, center, tolerance = 0.01) {
    const ranges = new Map();
    const xs = beats.map(center);
    for (let i = 1; i < beats.length; i++) {
        const beat = beats[i];
        const ticks = beat.displayStart - beats[i - 1].displayStart;
        const gap = xs[i] - xs[i - 1];
        assert(ticks > 0 && Number.isFinite(gap) && gap > 0, 'Invalid spacing at ' + location(beat));
        const range = ranges.get(ticks) || {min: gap, max: gap};
        range.min = Math.min(range.min, gap);
        range.max = Math.max(range.max, gap);
        ranges.set(ticks, range);
        assert(range.max - range.min <= tolerance,
            'Uneven spacing at ' + location(beat) + ' for ' + ticks + ' ticks (' + range.min + ' to ' + range.max + ')');
    }
}

module.exports = {prepareSystem, checkSpacing};
