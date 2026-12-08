import { defineConfig } from '@playwright/test';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { randomUUID } from 'node:crypto';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
// Workers reload this config; inherit one ID so reports and screenshots stay together.
const runId = process.env.CHANGELENS_E2E_RUN_ID ||= randomUUID();
if (!/^[0-9a-f-]{36}$/.test(runId)) throw new Error('Invalid E2E run identifier');
const run = path.join(root, '.cache', 'frontend-e2e', runId);
export default defineConfig({
  testDir: './e2e', fullyParallel: false, workers: 1, retries: 0, timeout: 300000,
  expect: { timeout: 15000 }, outputDir: path.join(run, 'artifacts'),
  reporter: [['list'], ['json', { outputFile: path.join(run, 'results.json') }]],
  use: { baseURL: 'http://127.0.0.1:5173', channel: 'msedge', viewport: { width: 1440, height: 1000 }, screenshot: 'only-on-failure', trace: 'retain-on-failure' },
  webServer: [
    { command: 'node ../scripts/start_e2e_backend.mjs', url: 'http://127.0.0.1:8000/health', reuseExistingServer: false, timeout: 30000, env: { CHANGELENS_E2E_DIR: path.join(run, 'data') } },
    { command: 'npm run dev', url: 'http://127.0.0.1:5173', reuseExistingServer: false, timeout: 30000 },
  ],
});
