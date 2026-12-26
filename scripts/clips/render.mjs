import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { renderComposition } from '../lib/guarded-render.mjs';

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
await renderComposition('DerivedShort9x16', output, propsPath);
console.log(`Rendered approved clip: ${output}`);
