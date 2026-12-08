import test from 'node:test';
import assert from 'node:assert/strict';
import { request, upload, ApiError } from '../src/services/api.js';

test('JSON requests preserve the backend contract and local proxy path', async t => {
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    assert.equal(url, '/api/analyses'); assert.equal(options.method, 'POST');
    assert.deepEqual(JSON.parse(options.body), { comparison_id: 'test' });
    assert.equal(options.headers['Content-Type'], 'application/json');
    return Response.json({ id: 'job', status: 'queued' }, { status: 202 });
  });
  assert.equal((await request('/analyses', { method: 'POST', body: { comparison_id: 'test' } })).status, 'queued');
});

test('backend validation errors remain visible', async t => {
  t.mock.method(globalThis, 'fetch', async () => Response.json({ error: { message: 'Select versions in increasing order' } }, { status: 422 }));
  await assert.rejects(request('/documents/id/compare'), e => e instanceof ApiError && e.status === 422 && e.message.includes('increasing order'));
});

test('unavailable backend becomes actionable error', async t => {
  t.mock.method(globalThis, 'fetch', async () => { throw new TypeError('Failed to fetch'); });
  await assert.rejects(request('/health'), /port 8000/);
});

test('204 deletion has no JSON body', async t => {
  t.mock.method(globalThis, 'fetch', async () => new Response(null, { status: 204 }));
  assert.equal(await request('/documents/id', { method: 'DELETE' }), null);
});

test('uploads use multipart and do not set an invalid content-type boundary', async t => {
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    assert.equal(url, '/api/documents/id/versions'); assert.ok(options.body instanceof FormData);
    assert.equal(options.headers, undefined); assert.equal(options.body.get('title'), null);
    assert.equal(await options.body.get('file').text(), 'Synthetic policy');
    return Response.json({ id: 'version', status: 'extracted' }, { status: 201 });
  });
  assert.equal((await upload(new File(['Synthetic policy'], 'policy.txt'), 'Ignored for version', 'id')).id, 'version');
});

test('caller cancellation is not relabeled a backend failure', async t => {
  const controller = new AbortController(); controller.abort();
  t.mock.method(globalThis, 'fetch', async (_url, options) => { assert.ok(options.signal.aborted); throw new DOMException('Canceled', 'AbortError'); });
  await assert.rejects(request('/search', { signal: controller.signal }), e => e.name === 'AbortError');
});

test('timeout warns that the server may still be working', async t => {
  t.mock.method(globalThis, 'fetch', (_url, options) => new Promise((_resolve, reject) => options.signal.addEventListener('abort', () => reject(new DOMException('Canceled', 'AbortError')))));
  await assert.rejects(request('/index', { timeout: 5 }), /server may still be working/);
});

test('report downloads preserve response bytes', async t => {
  t.mock.method(globalThis, 'fetch', async () => new Response('Exact report text', { headers: { 'Content-Type': 'text/plain' } }));
  const blob = await request('/reports/id/export?format=txt', { blob: true });
  assert.equal(await blob.text(), 'Exact report text');
});
