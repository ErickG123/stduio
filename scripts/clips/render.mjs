import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';

const args = process.argv.slice(2);
const value = (name) => { const index = args.indexOf(`--${name}`); return index < 0 ? null : args[index + 1]; };
const project = value('project');
const clip = value('clip');
if (!project || !clip) { console.error('Usage: npm run shorts:render -- --project <id> --clip <clip-id>'); process.exit(2); }
const clipDir = resolve('projects', project, 'clips', clip);
const manifestPath = join(clipDir, 'clip-manifest.json');
if (!existsSync(manifestPath)) throw new Error(`Clip manifest not found: ${manifestPath}`);
const manifest = JSON.parse(readFileSync(manifestPath, 'utf8'));
if (manifest.approval !== 'approved') throw new Error(`Clip ${clip} is not approved. Review its manifest, then run shorts:approve.`);
const renderDir = join(resolve('projects', project), 'renders');
mkdirSync(renderDir, { recursive: true });
const propsPath = resolve('out', project, 'render-props', `${clip}.json`);
mkdirSync(join(propsPath, '..'), { recursive: true });
writeFileSync(propsPath, `${JSON.stringify({ manifest, showSafeArea: false })}\n`, 'utf8');
const output = join(renderDir, `${clip}-shorts.mp4`);
const cli = resolve('node_modules/@remotion/cli/remotion-cli.js');
const result = spawnSync(process.execPath, [cli, 'render', 'src/index.ts', 'DerivedShort9x16', output, '--props', propsPath, '--codec', 'h264', '--audio-codec', 'aac', '--overwrite'], { stdio: 'inherit' });
if (result.error) throw result.error;
if (result.status !== 0) process.exit(result.status ?? 1);
console.log(`Rendered approved clip: ${output}`);
