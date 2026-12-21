#!/bin/sh
# [DEPLOY] สร้าง config.js จาก env ทุกครั้งที่ container เริ่ม
# nginx image จะรันสคริปต์ใน /docker-entrypoint.d/ ให้อัตโนมัติก่อนเปิด nginx
set -e
cat > /usr/share/nginx/html/config.js <<CONF
window.__APP_CONFIG__ = { apiBaseUrl: '${API_BASE_URL:-}' };
CONF
echo "config.js: apiBaseUrl='${API_BASE_URL:-}'"
