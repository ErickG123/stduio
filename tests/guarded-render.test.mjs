import test from 'node:test';
import assert from 'node:assert/strict';
import { RENDER_LIMIT_ARGS, assertMemory, runGuarded } from '../scripts/lib/guarded-render.mjs';

test('renders are limited to one browser tab and one video thread', () => {
  const value = (name) => RENDER_LIMIT_ARGS[RENDER_LIMIT_ARGS.indexOf(name) + 1];
  assert.equal(value('--concurrency'), '1');
  assert.equal(value('--offthreadvideo-video-threads'), '1');
});

test('a render does not start below 25% free RAM', async () => {
  assert.throws(() => assertMemory(24.9), /RAM livre/);
  assert.doesNotThrow(() => assertMemory(25));
  await assert.rejects(runGuarded(process.execPath, ['-e', ''], { readFreePercent: () => 10 }), /RAM livre/);
});

test('a running render is stopped when free RAM falls below the limit', async () => {
  let reads = 0;
  const started = Date.now();
  await assert.rejects(
    runGuarded(process.execPath, ['-e', 'setTimeout(() => {}, 20000)'], { readFreePercent: () => (reads++ < 3 ? 50 : 10), intervalMs: 50 }),
    /interrompido/,
  );
  assert.ok(Date.now() - started < 10000);
});

test('success reports the lowest free RAM and failures are not hidden', async () => {
  assert.deepEqual(await runGuarded(process.execPath, ['-e', ''], { readFreePercent: () => 40 }), { lowestFreePercent: 40 });
  await assert.rejects(runGuarded(process.execPath, ['-e', 'process.exit(3)'], { readFreePercent: () => 40 }), /código 3/);
});
