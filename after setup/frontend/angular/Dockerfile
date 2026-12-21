# ============================================================
# Frontend: Angular → build เป็นไฟล์ static แล้วเสิร์ฟด้วย nginx
# รูปแบบ: multi-stage build (2 ขั้น) ดูหัวข้อ [STAGE 1/2] และ [STAGE 2/2] ด้านล่าง
# ============================================================

# ============================================================
# [STAGE 1/2] ขั้นที่ 1: BUILD   (ตั้งชื่อขั้นนี้ว่า "build" ด้วย AS build)
# มีของครบสำหรับ build: Node + Angular CLI + node_modules + source code
# งานของขั้นนี้: build เป็นไฟล์ HTML / CSS / JS
# ทุกอย่างในขั้นนี้จะถูกทิ้ง ไม่อยู่ใน image สุดท้าย
# ============================================================
FROM node:24-alpine AS build
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
# ผลลัพธ์อยู่ที่ dist/<ชื่อโปรเจกต์ใน angular.json>/browser
RUN npm run build -- --configuration production

# ============================================================
# [STAGE 2/2] ขั้นที่ 2: RUN   (image สุดท้าย ที่จะ push และรันบน server)
# เริ่มจาก image ใหม่ที่สะอาด ของจากขั้นที่ 1 ไม่ติดมาเอง
# ต้องหยิบมาเองทีละอย่างด้วย COPY --from=build
# ใน image นี้มีแค่: nginx + ไฟล์หน้าเว็บที่ build แล้ว
# (ไม่มี Node, ไม่มี node_modules, ไม่มี source code)
# ============================================================
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
# [แก้] เปลี่ยน "angular" เป็นชื่อโปรเจกต์ (ดู "outputPath" หรือชื่อใต้ "projects" ใน angular.json)
# COPY --from=build = หยิบไฟล์ที่ได้จากขั้นที่ 1 มาใส่ขั้นที่ 2
COPY --from=build /app/dist/angular/browser /usr/share/nginx/html
# สร้าง config.js จาก env API_BASE_URL ตอน container เริ่ม
COPY docker/40-runtime-config.sh /docker-entrypoint.d/40-runtime-config.sh
# sed ลบ \r ที่ติดมาจาก Windows (ไม่งั้นสคริปต์ไม่ทำงาน)
RUN sed -i 's/\r$//' /docker-entrypoint.d/40-runtime-config.sh && chmod +x /docker-entrypoint.d/40-runtime-config.sh
ENV API_BASE_URL=""
EXPOSE 80
