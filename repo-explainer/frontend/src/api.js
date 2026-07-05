/**
 * Every call to the backend lives here, so components never
 * hardcode a URL or worry about fetch/response boilerplate.
 */
const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

async function handle(response) {
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed (${response.status})`);
  }
  return response.json();
}

export async function startAnalysis(repoUrl) {
  const res = await fetch(`${API_BASE}/api/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ repo_url: repoUrl }),
  });
  return handle(res); // { job_id }
}

export async function getJobStatus(jobId) {
  const res = await fetch(`${API_BASE}/api/jobs/${jobId}`);
  return handle(res); // { status, progress, steps, error }
}

export async function getJobResult(jobId) {
  const res = await fetch(`${API_BASE}/api/jobs/${jobId}/result`);
  return handle(res); // { documentation_md, file_count, ... }
}

export async function askQuestion(jobId, question) {
  const res = await fetch(`${API_BASE}/api/jobs/${jobId}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  return handle(res); // { answer }
}
