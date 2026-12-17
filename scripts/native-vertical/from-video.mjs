import { createMediaProject } from '../lib/create-media-project.mjs';
createMediaProject(process.argv.slice(2), 'native').catch((error) => { console.error(error.stack ?? error); process.exitCode = 1; });
