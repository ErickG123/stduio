import { createMediaProject } from '../lib/create-media-project.mjs';
createMediaProject(process.argv.slice(2), 'derived').catch((error) => { console.error(error.stack ?? error); process.exitCode = 1; });
