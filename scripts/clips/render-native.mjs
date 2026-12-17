import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';

const args = process.argv.slice(2);
const value = (name) => { const index = args.indexOf(`--${name}`); return index < 0 ? null : args[index + 1]; };
const project = value('project');
if (!project) { console.error('Usage: npm run vertical:render -- --project <id>'); process.exit(2); }
const manifestPath = resolve('projects', project, 'clips', 'native-vertical-manifest.json');
if (!existsSync(manifestPath)) throw new Error(`Native vertical manifest not found: ${manifestPath}`);
const manifest = JSON.parse(readFileSync(manifestPath, 'utf8'));
if (manifest.approval !== 'approved') throw new Error('Native vertical manifest is not approved. Review and set approval to approved before rendering.');
const renderDir = join(resolve('projects', project), 'renders');
mkdirSync(renderDir, { recursive: true });
const propsPath = resolve('out', project, 'render-props', 'native-vertical.json');
mkdirSync(join(propsPath, '..'), { recursive: true });
writeFileSync(propsPath, `${JSON.stringify({ manifest, showSafeArea: false })}\n`, 'utf8');
const output = join(renderDir, 'native-vertical.mp4');
const result = spawnSync(process.execPath, [resolve('node_modules/@remotion/cli/remotion-cli.js'), 'render', 'src/index.ts', 'NativeVertical9x16', output, '--props', propsPath, '--codec', 'h264', '--audio-codec', 'aac', '--overwrite'], { stdio: 'inherit' });
if (result.error) throw result.error;
if (result.status !== 0) process.exit(result.status ?? 1);
console.log(`Rendered native vertical: ${output}`);
