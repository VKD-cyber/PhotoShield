// In production (GitHub Pages), set VITE_API_URL to your deployed backend.
// In development, Vite proxy forwards /api to localhost:8000 automatically.
const API_BASE = import.meta.env.VITE_API_URL || '';

export async function protectImage(file, epsilon, mode) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('epsilon', epsilon.toString());
  formData.append('mode', mode);

  const response = await fetch(`${API_BASE}/api/protect`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const err = await response.json().catch(() => ({ detail: 'Protection failed' }));
    throw new Error(err.detail || 'Protection failed');
  }

  return response.json();
}

export async function checkHealth() {
  const response = await fetch(`${API_BASE}/api/health`);
  if (!response.ok) {
    throw new Error('Health check failed');
  }
  return response.json();
}
