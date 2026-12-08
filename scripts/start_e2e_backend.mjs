import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawn } from 'node:child_process';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const target = process.env.CHANGELENS_E2E_DIR;
const allowed = path.join(root, '.cache', 'frontend-e2e') + path.sep;
if (!target || !path.resolve(target).startsWith(allowed)) throw new Error('E2E data must stay inside the isolated project test workspace.');
const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => !k.startsWith('CHANGELENS_')));
env.CHANGELENS_E2E_DIR = target;
const architecture = process.env.CHANGELENS_E2E_ARCHITECTURE;
if (architecture !== undefined) {
  if (!['baseline', 'portfolio_candidate'].includes(architecture)) throw new Error('E2E architecture must be baseline or portfolio_candidate.');
  env.CHANGELENS_E2E_ARCHITECTURE = architecture;
}
const serving = process.env.CHANGELENS_E2E_SERVING;
if (serving !== undefined) {
  if (serving !== 'production') throw new Error('E2E serving mode must be production.');
  env.CHANGELENS_E2E_SERVING = serving;
}
const child = spawn(path.join(root, '.venv', 'Scripts', 'python.exe'), [path.join(root, 'scripts', 'e2e_backend.py')], { cwd: root, env, stdio: 'inherit' });
for (const event of ['SIGINT', 'SIGTERM']) process.on(event, () => child.kill());
child.on('error', error => { console.error(error.message); process.exitCode = 1; });
child.on('exit', code => process.exit(code ?? 1));
