import test from 'node:test';
import assert from 'node:assert/strict';
import { contentRectGeometry, derivedFrameDurations } from '../src/features/vertical/utils/derived-layout.mjs';

test('an existing short without the collection presentation retains its duration', () => {
  assert.deepEqual(derivedFrameDurations({ source: { durationMs: 15000 } }, 30), { mainFrames: 450, postRollFrames: 0, durationInFrames: 450 });
});

test('the silent CTA starts after the full spoken clip, including a fractional second', () => {
  assert.deepEqual(derivedFrameDurations({ source: { durationMs: 42700 }, presentation: { style: 'collection', postRollSeconds: 4 } }, 30), { mainFrames: 1281, postRollFrames: 120, durationInFrames: 1401 });
});

test('a reviewed rectangle enlarges the original picture proportionally', () => {
  const geometry = contentRectGeometry([420, 0, 1440, 1080], 1920, 1080, 1080);
  assert.equal(geometry.videoWidth / geometry.videoHeight, 1920 / 1080);
  assert.equal(geometry.height, 810);
  assert.equal(geometry.left, -315);
});

test('a frame boundary serialized as decimal milliseconds does not gain a frozen frame', () => {
  assert.deepEqual(derivedFrameDurations({ source: { durationMs: 25566.666667 }, presentation: { style: 'collection', postRollSeconds: 4 } }, 30), { mainFrames: 767, postRollFrames: 120, durationInFrames: 887 });
});

test('invalid media duration and crops outside a frame fail before rendering', () => {
  assert.throws(() => derivedFrameDurations({ source: { durationMs: -1 } }, 30), /Invalid/);
  assert.throws(() => contentRectGeometry([600, 0, 1440, 1080], 1920, 1080, 1080), /inside/);
});
