// [DEPLOY] STEP F1: URL ของ API อ่านจาก window.__APP_CONFIG__ (config.js)
// ห้ามเขียน const API = "http://localhost:8080" ตายตัวในไฟล์ JS
export const API_URL = window.__APP_CONFIG__?.apiBaseUrl ?? "";

export async function api(path) {
  const res = await fetch(`${API_URL}/api${path}`);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}
