import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const projectsRoot = join(process.cwd(), 'projects');
const projectDirs = readdirSync(projectsRoot, { withFileTypes: true })
  .filter((entry) => entry.isDirectory() && existsSync(join(projectsRoot, entry.name, 'manifest.json')))
  .map((entry) => entry.name);
const issues = [];

for (const dir of projectDirs) {
  const base = join(projectsRoot, dir);
  const required = ['briefing.md', 'manifest.json', 'script.md', 'status.json', 'sources.md', 'decisions.md', 'checks.md', 'youtube-metadata.md'];
  for (const file of required) if (!existsSync(join(base, file))) issues.push(`${dir}: arquivo obrigatório ausente: ${file}`);
  if (!existsSync(join(base, 'manifest.json'))) continue;

  const manifest = JSON.parse(readFileSync(join(base, 'manifest.json'), 'utf8'));
  if (!manifest.id || !Array.isArray(manifest.scenes) || manifest.scenes.length === 0) issues.push(`${dir}: manifesto precisa de id e cenas.`);
  const sceneIds = new Set();
  for (const scene of manifest.scenes ?? []) {
    if (!scene.id || sceneIds.has(scene.id)) issues.push(`${dir}: id de cena ausente ou duplicado: ${scene.id ?? '(sem id)'}`);
    sceneIds.add(scene.id);
    if (!Number.isInteger(scene.durationFrames) || scene.durationFrames <= 0) issues.push(`${dir}/${scene.id}: durationFrames precisa ser inteiro positivo.`);
    if (scene.kind && !['footage', 'bumper', 'brand-intro'].includes(scene.kind)) issues.push(`${dir}/${scene.id}: tipo de cena desconhecido: ${scene.kind}.`);
    if (scene.video && typeof scene.video !== 'string') issues.push(`${dir}/${scene.id}: video deve ser caminho relativo ou null.`);
    if (scene.sourceInSeconds !== null && scene.sourceOutSeconds !== null && scene.sourceOutSeconds <= scene.sourceInSeconds) issues.push(`${dir}/${scene.id}: intervalo de mídia inválido.`);
  }
  for (const output of manifest.outputs ?? []) {
    if (!output.id || !Number.isInteger(output.width) || !Number.isInteger(output.height)) issues.push(`${dir}: formato de saída inválido.`);
  }
}

if (issues.length) {
  console.error(issues.join('\n'));
  process.exit(1);
}
console.log(`Manifestos válidos: ${projectDirs.join(', ')}`);
