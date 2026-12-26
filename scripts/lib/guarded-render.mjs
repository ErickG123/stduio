import { spawn, spawnSync } from 'node:child_process';
import { freemem, totalmem } from 'node:os';
import { resolve } from 'node:path';

// Limites de AGENTS.md: um render por vez e parada abaixo de 25% de RAM livre.
export const MIN_FREE_PERCENT = 25;
export const RENDER_LIMIT_ARGS = [
  '--concurrency', '1',
  '--offthreadvideo-video-threads', '1',
  '--offthreadvideo-cache-size-in-bytes', String(256 * 1024 ** 2),
  '--media-cache-size-in-bytes', String(256 * 1024 ** 2),
];

export const freePercent = (free = freemem(), total = totalmem()) => (free / total) * 100;

export function assertMemory(percent = freePercent()) {
  if (percent < MIN_FREE_PERCENT) {
    throw new Error(`RAM livre em ${percent.toFixed(1)}%, abaixo do limite de ${MIN_FREE_PERCENT}%. Feche programas antes de renderizar.`);
  }
}

// Encerra somente a árvore de processos iniciada aqui (Node, navegador e FFmpeg do Remotion).
function stopTree(child) {
  if (process.platform === 'win32') spawnSync('taskkill', ['/PID', String(child.pid), '/T', '/F'], { stdio: 'ignore' });
  else child.kill('SIGTERM');
}

export async function runGuarded(command, args, { readFreePercent = freePercent, intervalMs = 500 } = {}) {
  assertMemory(readFreePercent());
  return new Promise((done, fail) => {
    let lowest = readFreePercent();
    let stopped = null;
    const child = spawn(command, args, { stdio: 'inherit' });
    const stop = (reason) => { if (!stopped) { stopped = reason; stopTree(child); } };
    const onSignal = () => stop('Render cancelado.');
    const timer = setInterval(() => {
      const percent = readFreePercent();
      lowest = Math.min(lowest, percent);
      if (percent < MIN_FREE_PERCENT) stop(`Render interrompido: RAM livre caiu para ${percent.toFixed(1)}%. Não repita com a mesma configuração.`);
    }, intervalMs);
    process.once('SIGINT', onSignal);
    const finish = () => { clearInterval(timer); process.removeListener('SIGINT', onSignal); };
    child.once('error', (error) => { finish(); fail(error); });
    child.once('exit', (code) => {
      finish();
      if (stopped) fail(new Error(stopped));
      else if (code !== 0) fail(new Error(`O render terminou com código ${code}.`));
      else done({ lowestFreePercent: lowest });
    });
  });
}

export async function renderComposition(composition, output, propsPath) {
  const cli = resolve('node_modules/@remotion/cli/remotion-cli.js');
  const { lowestFreePercent } = await runGuarded(process.execPath, [cli, 'render', 'src/index.ts', composition, output,
    '--props', propsPath, '--codec', 'h264', '--audio-codec', 'aac', ...RENDER_LIMIT_ARGS, '--overwrite']);
  console.log(`Menor RAM livre durante o render: ${lowestFreePercent.toFixed(1)}%`);
}
