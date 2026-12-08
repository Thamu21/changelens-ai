export class ApiError extends Error {
  constructor(message, status) { super(message); this.name = 'ApiError'; this.status = status; }
}

export async function request(path, { signal, method = 'GET', body, timeout = 30000, blob = false } = {}) {
  const controller = new AbortController();
  const abort = () => controller.abort(signal?.reason);
  if (signal?.aborted) abort();
  signal?.addEventListener('abort', abort, { once: true });
  const timer = setTimeout(() => controller.abort(), timeout);
  const form = typeof FormData !== 'undefined' && body instanceof FormData;
  try {
    const response = await fetch(`/api${path}`, {
      method, signal: controller.signal,
      headers: body && !form ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? (form ? body : JSON.stringify(body)) : undefined,
    });
    if (!response.ok) {
      const payload = await response.json().catch(() => null);
      throw new ApiError(payload?.error?.message || `Request failed (${response.status}).`, response.status);
    }
    if (response.status === 204) return null;
    return blob ? await response.blob() : await response.json();
  } catch (error) {
    if (error.name === 'AbortError' && !signal?.aborted) throw new ApiError('The request timed out. The server may still be working; refresh its status before retrying.', 0);
    if (error instanceof TypeError) throw new ApiError('Cannot reach the backend. Check that FastAPI is running on port 8000.', 0);
    throw error;
  } finally { clearTimeout(timer); signal?.removeEventListener('abort', abort); }
}

export async function upload(file, title, documentId) {
  const form = new FormData(); form.append('file', file);
  if (title && !documentId) form.append('title', title);
  return request(documentId ? `/documents/${documentId}/versions` : '/documents/upload', { method: 'POST', body: form, timeout: 120000 });
}

export async function downloadReport(id, format) {
  const blob = await request(`/reports/${id}/export?format=${format}`, { blob: true });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a'); link.href = url; link.download = `impact-${id}.${format}`;
  document.body.append(link); link.click(); link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
