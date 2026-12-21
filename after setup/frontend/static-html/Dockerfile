# ============================================================
# Frontend: HTML + CSS + JavaScript ล้วน (ไม่มีขั้น build)
# copy ไฟล์ทั้งหมดใน public/ ไปให้ nginx เสิร์ฟ
# รูปแบบ: ขั้นเดียว (single-stage) เพราะ ไฟล์ HTML / CSS / JS ใช้ได้เลย ไม่มีขั้น build
# ============================================================
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
# [แก้] ถ้าไฟล์หน้าเว็บอยู่โฟลเดอร์อื่น (เช่น frontend/ หรือ web/) ให้เปลี่ยน public/
COPY public/ /usr/share/nginx/html/
# สร้าง config.js จาก env API_BASE_URL ตอน container เริ่ม
COPY docker/40-runtime-config.sh /docker-entrypoint.d/40-runtime-config.sh
# sed ลบ \r ที่ติดมาจาก Windows (ไม่งั้นสคริปต์ไม่ทำงาน)
RUN sed -i 's/\r$//' /docker-entrypoint.d/40-runtime-config.sh && chmod +x /docker-entrypoint.d/40-runtime-config.sh
ENV API_BASE_URL=""
EXPOSE 80
