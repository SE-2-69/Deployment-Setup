// [DEPLOY] เรียก API ผ่าน helper นี้ที่เดียว ห้ามเขียน http://localhost:xxxx ในหน้าเว็บ
export function useApi<T>(path: string) {
  const config = useRuntimeConfig()
  // ฝั่ง server (SSR) ใช้ apiBaseServer ถ้ามี เช่น http://backend:3000 (ชื่อ service ใน docker network)
  const base = import.meta.server && config.apiBaseServer ? config.apiBaseServer : config.public.apiBase
  return useFetch<T>(`${base}/api${path}`, { key: path })
}
