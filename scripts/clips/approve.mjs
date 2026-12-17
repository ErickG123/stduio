import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';

const args = process.argv.slice(2);
const value = (name) => { const index = args.indexOf(`--${name}`); return index < 0 ? null : args[index + 1]; };
const project = value('project');
const clip = value('clip');
const reviewer = value('reviewer') || 'local-editorial-approval';
if (!project || !clip || !/^[a-z0-9][a-z0-9_-]{1,63}$/i.test(project) || !/^[a-z0-9][a-z0-9_-]{1,63}$/i.test(clip)) {
  console.error('Usage: npm run shorts:approve -- --project <id> --clip <clip-id> [--reviewer <name>]'); process.exit(2);
}
const path = resolve('projects', project, 'clips', clip, 'clip-manifest.json');
if (!existsSync(path)) throw new Error(`Clip manifest not found: ${path}`);
const manifest = JSON.parse(readFileSync(path, 'utf8'));
manifest.approval = 'approved';
manifest.editorial.status = 'approved';
manifest.editorial.reviewedBy = reviewer;
manifest.editorial.reviewedAt = new Date().toISOString();
writeFileSync(path, `${JSON.stringify(manifest, null, 2)}\n`, 'utf8');
console.log(`Approved ${project}/${clip}. Review crop and captions before rendering.`);
