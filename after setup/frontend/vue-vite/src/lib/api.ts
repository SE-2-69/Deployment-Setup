// [DEPLOY] STEP F1: URL ของ API ต้องอ่านจาก env ห้ามเขียน http://localhost:xxxx ตายตัว
// - ตอน dev: ใส่ VITE_API_BASE_URL ใน .env.local (เช่น http://localhost:3000)
// - ตอน build image: ส่งผ่าน --build-arg VITE_API_BASE_URL=https://<DOMAIN>
// - ถ้าเป็นค่าว่าง = เรียก API ที่โดเมนเดียวกับหน้าเว็บ (/api/...) ซึ่งใช้ได้เมื่อมี reverse proxy
export const API_URL: string = import.meta.env.VITE_API_BASE_URL ?? ''

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}/api${path}`, init)
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`)
  return res.json() as Promise<T>
}
