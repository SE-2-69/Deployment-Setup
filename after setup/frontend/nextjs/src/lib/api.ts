// [DEPLOY] STEP F1: URL ของ API ต้องอ่านจาก env ห้ามเขียน http://localhost:xxxx ตายตัว
// NEXT_PUBLIC_* ถูกฝังลงในโค้ดฝั่ง browser "ตอน build" → เปลี่ยนค่า = build image ใหม่
export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "";

export async function api<T>(path: string): Promise<T> {
  const res = await fetch(`${API_URL}/api${path}`);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json() as Promise<T>;
}
