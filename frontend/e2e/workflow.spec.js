import { test, expect } from '@playwright/test';
import fs from 'node:fs/promises';

test('real synthetic upload, versions, retrieval, comparison, Ollama report, export and confirmed deletion', async ({ page }, testInfo) => {
  const errors = []; page.on('pageerror', error => errors.push(error.message));
  const oldText = 'Employees must request planned leave at least 15 days in advance.';
  const newText = oldText.replace('15', '30');
  const upload = async (title, text) => {
    await page.goto('/documents');
    await page.getByLabel(/Document title/).fill(title);
    await page.getByLabel('Choose file').setInputFiles({ name: 'synthetic.txt', mimeType: 'text/plain', buffer: Buffer.from(text) });
    await page.getByRole('button', { name: 'Upload document', exact: true }).click();
    await expect(page).toHaveURL(/\/documents\/[\w-]+\?version=/);
    return { documentId: new URL(page.url()).pathname.split('/').at(-1), versionId: new URL(page.url()).searchParams.get('version') };
  };
  const policy = await upload('Demo leave policy', oldText);
  await page.getByLabel('Choose file').setInputFiles({ name: 'synthetic-v2.txt', mimeType: 'text/plain', buffer: Buffer.from(newText) });
  await page.getByRole('button', { name: 'Upload version', exact: true }).click();
  await expect(page).not.toHaveURL(new RegExp(policy.versionId));
  const newVersion = new URL(page.url()).searchParams.get('version');
  const handbook = await upload('Demo employee handbook', `Employee handbook\n\n${oldText}`);
  await page.getByRole('button', { name: 'Index this version' }).click();
  await expect(page.getByText(/Index ready:/)).toBeVisible({ timeout: 120000 });
  await page.goto('/search');
  await page.getByLabel('What are you looking for?').fill('planned leave notice');
  await page.getByRole('button', { name: 'Search', exact: true }).click();
  await expect(page.locator('.source-quote').filter({ hasText: oldText })).toBeVisible({ timeout: 120000 });
  await page.goto(`/comparisons?document=${policy.documentId}`);
  await page.getByLabel('Previous version', { exact: true }).selectOption(policy.versionId);
  await page.getByLabel('Updated version', { exact: true }).selectOption(newVersion);
  await page.getByRole('button', { name: 'Compare versions', exact: true }).click();
  await expect(page).toHaveURL(/\/comparisons\/[\w-]+$/);
  await expect(page.locator('.diff-side.old mark')).toHaveText('15');
  await expect(page.locator('.diff-side.new mark')).toHaveText('30');
  await page.screenshot({ path: testInfo.outputPath('comparison-desktop.png'), fullPage: true });
  await expect(page.getByRole('button', { name: 'Run impact analysis' })).toBeEnabled();
  await page.getByRole('button', { name: 'Run impact analysis' }).click();
  const reportLink = page.getByRole('link', { name: 'Review impact report' });
  const failure = page.getByRole('alert');
  await expect(reportLink.or(failure).first()).toBeVisible({ timeout: 240000 });
  if (await failure.count()) throw new Error(`Analysis failed: ${await failure.first().innerText()}`);
  await expect(reportLink).toBeVisible();
  await page.getByRole('link', { name: 'Review impact report' }).click();
  await expect(page.getByText('Source quotation verified', { exact: true })).toBeVisible();
  await expect(page.locator('.source-quote').filter({ hasText: oldText })).toBeVisible();
  await expect(page.getByText('AI ADVISORY · HUMAN REVIEW REQUIRED', { exact: true })).toBeVisible();
  for (const format of ['JSON', 'TXT']) {
    const [download] = await Promise.all([page.waitForEvent('download'), page.getByRole('button', { name: `Download ${format}`, exact: true }).click()]);
    const destination = testInfo.outputPath(`impact.${format.toLowerCase()}`); await download.saveAs(destination);
    const content = await fs.readFile(destination, 'utf8'); expect(content).toContain('30 days');
    if (format === 'JSON') expect(JSON.parse(content).findings.some(f => f.classification === 'DIRECT_IMPACT' && f.affected_document_id === handbook.documentId && f.citation_verified)).toBeTruthy();
  }
  await page.screenshot({ path: testInfo.outputPath('report-desktop.png'), fullPage: true });
  await upload('Delete confirmation test', 'Disposable synthetic note for deletion confirmation.');
  await page.goto('/documents');
  const row = page.getByRole('row').filter({ hasText: 'Delete confirmation test' });
  await row.getByRole('button', { name: /Delete/ }).click();
  await page.getByRole('button', { name: 'Cancel', exact: true }).click();
  await expect(row).toBeVisible();
  await row.getByRole('button', { name: /Delete/ }).click();
  await page.getByRole('dialog').getByRole('button', { name: 'Delete document', exact: true }).click();
  await expect(row).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('mobile navigation and real-data dashboard remain usable without page overflow', async ({ page, request }, testInfo) => {
  // Exercise a populated table even when this test runs without the LLM workflow.
  const seed = await request.post('/api/documents/upload', { multipart: {
    title: 'Mobile layout sample',
    file: { name: 'mobile-layout.txt', mimeType: 'text/plain', buffer: Buffer.from('Synthetic document for mobile layout verification.') },
  } });
  expect(seed.ok()).toBeTruthy();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'A clear view of what changed.' })).toBeVisible();
  await page.getByRole('button', { name: 'Open navigation' }).click();
  await page.getByRole('link', { name: 'Document library', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Document library', exact: true })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Open navigation' })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Mobile layout sample', exact: true })).toBeVisible();
  await page.screenshot({ path: testInfo.outputPath('library-mobile.png'), fullPage: true });
  const layout = await page.evaluate(() => ({
    viewport: window.innerWidth,
    width: document.documentElement.scrollWidth,
    elements: [...document.querySelectorAll('body *')].map(el => {
      const rect = el.getBoundingClientRect(); const style = getComputedStyle(el);
      return { tag: el.tagName, className: el.className, left: rect.left, right: rect.right,
        position: style.position, overflow: style.overflow, clientWidth: el.clientWidth, scrollWidth: el.scrollWidth };
    }).filter(el => el.right > window.innerWidth || el.left < 0),
  }));
  await testInfo.attach('mobile-layout', { body: JSON.stringify(layout, null, 2), contentType: 'application/json' });
  expect(layout.width, `Page overflow: ${JSON.stringify(layout)}`).toBeLessThanOrEqual(layout.viewport);
});
