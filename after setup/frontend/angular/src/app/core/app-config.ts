// [DEPLOY] STEP F1: URL ของ API อ่านจาก window.__APP_CONFIG__ (ไฟล์ public/config.js)
// ไม่ใช้ environment.ts เพราะค่าใน environment.ts ถูกฝังตอน build
// แบบนี้ image เดียวใช้ได้ทุกที่ แค่เปลี่ยน env API_BASE_URL ตอน docker run
declare global {
  interface Window {
    __APP_CONFIG__?: { apiBaseUrl?: string };
  }
}

export const API_URL: string = window.__APP_CONFIG__?.apiBaseUrl ?? '';
