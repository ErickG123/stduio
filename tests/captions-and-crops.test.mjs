import test from 'node:test';
import assert from 'node:assert/strict';
import { createTikTokStyleCaptions } from '@remotion/captions';
import { applyExactGlossary, exportCaptionFiles, parseCaptionFile, sliceCaptionsForClip, validateCaptions } from '../src/features/captions/utils/caption-utils.mjs';
import { chooseSafeCropMode, focusAtFrame } from '../src/features/vertical/utils/crop.mjs';
import { rankCandidates } from '../src/features/clip-extraction/utils/rank-candidates.mjs';

test('SRT and VTT import/export preserve Portuguese Unicode and cue times', () => {
  const source = '1\n00:00:00,500 --> 00:00:01,800\nYuru Camp e coleção japonesa.\n';
  const captions = parseCaptionFile(source, 'srt');
  assert.equal(captions[0].text, 'Yuru Camp e coleção japonesa.');
  assert.equal(captions[0].startMs, 500);
  const files = exportCaptionFiles(captions);
  assert.match(files.srt, /coleção/);
  assert.match(files.vtt, /WEBVTT/);
  assert.equal(parseCaptionFile(files.vtt, 'vtt')[0].endMs, 1800);
});

test('clip caption times are shifted and cues outside the clip are removed', () => {
  const input = [
    { text: 'inicio', startMs: 0, endMs: 500, timestampMs: null, confidence: 1 },
    { text: 'fala do corte', startMs: 1200, endMs: 2100, timestampMs: 1200, confidence: 0.9 },
    { text: 'depois', startMs: 2300, endMs: 2800, timestampMs: 2300, confidence: 1 },
  ];
  const sliced = sliceCaptionsForClip(input, 1000, 2200);
  assert.deepEqual(sliced.map((cue) => [cue.startMs, cue.endMs]), [[200, 1100]]);
});

test('caption validation catches negative, unordered, overlong and out-of-duration cues', () => {
  const errors = validateCaptions([
    { text: 'primeiro', startMs: 100, endMs: 800 },
    { text: 'x'.repeat(45), startMs: 50, endMs: 1400 },
  ], 1000, { maxCharsPerLine: 42 });
  assert.ok(errors.some((error) => error.includes('chronological')));
  assert.ok(errors.some((error) => error.includes('beyond')));
  assert.ok(errors.some((error) => error.includes('characters')));
});

test('word page grouping consumes supplied word cues and preserves their timing', () => {
  const result = createTikTokStyleCaptions({ captions: [
    { text: ' Yuru', startMs: 0, endMs: 350, timestampMs: 0, confidence: 0.95 },
    { text: ' Camp', startMs: 350, endMs: 800, timestampMs: 350, confidence: 0.96 },
  ], combineTokensWithinMilliseconds: 1200 });
  assert.equal(result.pages[0].tokens.length, 2);
  assert.equal(result.pages[0].tokens[1].fromMs, 350);
});

test('glossary only applies explicit aliases, not fuzzy matches', () => {
  const glossary = [{ canonical: 'Bocchi the Rock!', aliases: ['bochi the rock'] }];
  assert.equal(applyExactGlossary('bochi the rock é a obra', glossary), 'Bocchi the Rock! é a obra');
  assert.equal(applyExactGlossary('bocchi-rock é outra sequência', glossary), 'bocchi-rock é outra sequência');
});

test('derived crop without reviewed focus falls back to blurred background', () => {
  const decision = chooseSafeCropMode({ requested: 'crop-dynamic', hasReviewedFocus: false, subjectBox: null, captionBox: { x: 0.1, y: 0.72, width: 0.8, height: 0.12 }, sourceIsPortrait: false });
  assert.equal(decision.mode, 'blurred-background');
});

test('caption overlap protects the book and falls back; focus keyframes interpolate', () => {
  const decision = chooseSafeCropMode({ requested: 'crop-fixed', hasReviewedFocus: true, subjectBox: { x: 0.25, y: 0.62, width: 0.5, height: 0.2 }, captionBox: { x: 0.1, y: 0.7, width: 0.8, height: 0.12 }, sourceIsPortrait: false });
  assert.equal(decision.mode, 'blurred-background');
  assert.deepEqual(focusAtFrame([{ frame: 0, x: 20, y: 40, source: 'manual', confidence: 1 }, { frame: 100, x: 80, y: 60, source: 'manual', confidence: 1 }], 50), { x: 50, y: 50 });
});

test('candidate ranking favors context-rich collection and physical-detail speech', () => {
  const result = rankCandidates([
    { text: 'Agora os volumes dezessete, dezoito e dezenove de Yuru Camp.', startMs: 1000, endMs: 8200, confidence: 0.9 },
    { text: 'A capa e a lombada ficam muito diferentes nesta edição japonesa.', startMs: 8300, endMs: 15400, confidence: 0.92 },
    { text: 'Com eles, a coleção completa vai do volume um ao dezenove.', startMs: 15500, endMs: 24100, confidence: 0.93 },
  ], { minSeconds: 12, maxSeconds: 35 });
  assert.ok(result.length > 0);
  assert.ok(result[0].signals.includes('collection'));
  assert.ok(result[0].transcriptConfidence > 0.9);
  assert.equal(result[0].editoriallyApproved, undefined);
});
