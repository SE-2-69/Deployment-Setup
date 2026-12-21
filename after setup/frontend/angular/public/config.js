// [DEPLOY] ค่าที่ใช้ตอนรันในเครื่อง (ng serve)
// ใน Docker ไฟล์นี้ถูกสร้างใหม่ตอน container เริ่ม จาก env API_BASE_URL (ดู docker/40-runtime-config.sh)
window.__APP_CONFIG__ = { apiBaseUrl: 'http://localhost:8080' };
