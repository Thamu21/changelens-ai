// Run with `npm run setup` from frontend. Never changes managed npm settings.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const frontend = path.join(root, 'frontend');
const [major, minor] = process.versions.node.split('.').map(Number);
if (major !== 22 || minor < 12) throw new Error('Use the existing compatible Node 22.12+ (below 23). Do not upgrade system software automatically.');
const npm = process.env.npm_execpath;
if (!npm || !fs.existsSync(npm)) throw new Error('Run this helper via npm run setup from frontend.');
const manifestFile = path.join(frontend, 'package.json');
const manifest = JSON.parse(fs.readFileSync(manifestFile, 'utf8'));
const digest = filename => createHash('sha256').update(fs.readFileSync(filename)).digest('hex');
const protectedFiles = [manifestFile, ...['requirements.lock', 'requirements-ingestion.lock', 'requirements-retrieval.lock'].map(n => path.join(root, 'backend', n))];
const before = protectedFiles.map(digest);
const env = { ...process.env, PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD: '1' };
function run(args) {
  const result = spawnSync(process.execPath, [npm, ...args], { cwd: frontend, env, stdio: 'inherit' });
  if (result.error || result.status !== 0) throw new Error(`npm ${args[0]} failed. Stop and share its output; do not override offline/proxy/permission controls.`);
}
const preflight = spawnSync(path.join(root, '.venv', 'Scripts', 'python.exe'), [path.join(root, 'scripts', 'check_resources.py')], { cwd: root, stdio: 'inherit' });
if (preflight.status !== 0) throw new Error('Resource preflight failed. Close unnecessary applications normally and retry.');
const lockFile = path.join(frontend, 'package-lock.json');
const cache = path.join(root, '.cache', 'npm');
if (!fs.existsSync(lockFile)) {
  console.log('Resolving the first real npm lock. No browser download or Python changes.');
  run(['install', '--package-lock-only', '--ignore-scripts', '--no-audit', '--no-fund', '--cache', cache]);
}
const lock = JSON.parse(fs.readFileSync(lockFile, 'utf8'));
if (lock.lockfileVersion !== 3 || !lock.packages?.['']) throw new Error('Expected an npm v3 lockfile.');
for (const group of ['dependencies', 'devDependencies']) {
  if (JSON.stringify(Object.entries(lock.packages[''][group] || {}).sort()) !== JSON.stringify(Object.entries(manifest[group]).sort())) throw new Error('Lockfile does not match direct pins; review before resolving again.');
}
const inventory = [];
for (const [location, entry] of Object.entries(lock.packages)) {
  if (!location) continue;
  if (!entry.version || !entry.integrity || !entry.resolved?.startsWith('https://registry.npmjs.org/')) throw new Error(`Unreviewed package source or missing integrity: ${location}`);
  inventory.push({ location, version: entry.version, license: entry.license || 'Review installed license files', integrity: entry.integrity });
}
run(['ci', '--ignore-scripts', '--no-audit', '--no-fund', '--cache', cache]);
for (const [name, version] of Object.entries({ ...manifest.dependencies, ...manifest.devDependencies })) {
  const installed = JSON.parse(fs.readFileSync(path.join(frontend, 'node_modules', name, 'package.json'), 'utf8'));
  if (installed.version !== version) throw new Error(`Installed pin mismatch: ${name}`);
}
protectedFiles.forEach((file, i) => { if (digest(file) !== before[i]) throw new Error(`Protected input changed: ${path.basename(file)}`); });
fs.writeFileSync(path.join(root, 'docs', 'FRONTEND_DEPENDENCY_INVENTORY.json'), JSON.stringify(inventory, null, 2));
run(['test']); run(['run', 'build']);
console.log('Frontend lock, installation, unit tests and production build verified. Next: npm run test:e2e (requires local Ollama and free ports 8000/5173).');
