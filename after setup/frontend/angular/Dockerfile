# ============================================================
# Frontend: Angular → build เป็นไฟล์ static แล้วเสิร์ฟด้วย nginx
# ============================================================
FROM node:24-alpine AS build
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
# ผลลัพธ์อยู่ที่ dist/<ชื่อโปรเจกต์ใน angular.json>/browser
RUN npm run build -- --configuration production

# ------------------------------------------------------------
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
# [แก้] เปลี่ยน "angular" เป็นชื่อโปรเจกต์ (ดู "outputPath" หรือชื่อใต้ "projects" ใน angular.json)
COPY --from=build /app/dist/angular/browser /usr/share/nginx/html
# สร้าง config.js จาก env API_BASE_URL ตอน container เริ่ม
COPY docker/40-runtime-config.sh /docker-entrypoint.d/40-runtime-config.sh
# sed ลบ \r ที่ติดมาจาก Windows (ไม่งั้นสคริปต์ไม่ทำงาน)
RUN sed -i 's/\r$//' /docker-entrypoint.d/40-runtime-config.sh && chmod +x /docker-entrypoint.d/40-runtime-config.sh
ENV API_BASE_URL=""
EXPOSE 80
