import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { mkdir, mkdtemp, readFile, realpath, writeFile } from 'node:fs/promises';
import { dirname, isAbsolute, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chatGptVideoBrief, chatGptVideoSchema } from '../services/chatgpt-video.service.js';

async function main() {
  const [file, option, ...extra] = process.argv.slice(2);
  if (file === '--example' && !option) {
    console.log(JSON.stringify(chatGptVideoBrief.draftExample, null, 2));
    return;
  }
  if (!file || (option && option !== '--validate') || extra.length) {
    throw new Error('Uso: npm run video:chatgpt -- <guion.json> [--validate]');
  }
  const root = fileURLToPath(new URL('../../../', import.meta.url));
  const path = resolve(process.env.INIT_CWD || process.cwd(), file);
  const draft = chatGptVideoSchema.parse(JSON.parse((await readFile(path, 'utf8')).replace(/^\uFEFF/, '')));
  const assets = await realpath(dirname(path));
  for (const asset of new Set([draft.cover.image, ...draft.scenes.map(scene => scene.image)])) {
    if (!asset) continue;
    const resolved = await realpath(join(assets, asset));
    const location = relative(assets, resolved);
    if (isAbsolute(location) || location === '..' || location.startsWith('../') || location.startsWith('..\\')) {
      throw new Error('La imagen debe estar junto al guion: ' + asset);
    }
  }
  if (option === '--validate') {
    console.log('Guion válido: ' + draft.title);
    return;
  }
  const parent = join(root, 'output', 'chatgpt-video');
  await mkdir(parent, { recursive: true });
  const output = await mkdtemp(join(parent, draft.slug + '-'));
  const manifest = join(output, 'guion.json');
  await writeFile(manifest, JSON.stringify(draft, null, 2), 'utf8');
  const localPython = join(root, '.venv', process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python');
  const python = process.env.MVG_PYTHON || (existsSync(localPython) ? localPython : process.platform === 'win32' ? 'python' : 'python3');
  const job = spawnSync(python, [
    join(root, 'backend', 'python', 'render_chatgpt_video.py'), manifest, assets, output,
  ], { cwd: root, stdio: 'inherit', windowsHide: true });
  if (job.error) throw job.error;
  if (job.status !== 0) throw new Error('Render incompleto. Archivos de trabajo: ' + output);
  console.log('Paquete listo: ' + output);
}

main().catch((error: unknown) => {
  console.error(error instanceof Error ? error.message : String(error));
  process.exitCode = 1;
});
