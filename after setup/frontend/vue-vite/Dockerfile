# ============================================================
# Frontend: Vue 3 + Vite (+ TypeScript)
# ขั้นที่ 1 build เป็นไฟล์ static ด้วย Node → ขั้นที่ 2 เสิร์ฟด้วย nginx
# image สุดท้ายไม่มี Node และ node_modules จึงเล็ก (~50 MB)
# รูปแบบ: multi-stage build (2 ขั้น) ดูหัวข้อ [STAGE 1/2] และ [STAGE 2/2] ด้านล่าง
# ============================================================

# ============================================================
# [STAGE 1/2] ขั้นที่ 1: BUILD   (ตั้งชื่อขั้นนี้ว่า "build" ด้วย AS build)
# มีของครบสำหรับ build: Node + Vite + node_modules + source code
# งานของขั้นนี้: build เป็นไฟล์ HTML / CSS / JS ในโฟลเดอร์ dist/
# ทุกอย่างในขั้นนี้จะถูกทิ้ง ไม่อยู่ใน image สุดท้าย
# ============================================================
FROM node:24-alpine AS build
WORKDIR /app

# 1.1) ติดตั้ง dependencies ตาม lock file (copy เฉพาะ package*.json ก่อน เพื่อใช้ cache)
COPY package.json package-lock.json ./
RUN npm ci

# 1.2) คัดลอกโค้ดแล้ว build
COPY . .
# ตัวแปรที่ขึ้นต้นด้วย VITE_ ถูก "ฝัง" ลงในไฟล์ JS ตอน build
# เปลี่ยนค่า = ต้อง build image ใหม่
ARG VITE_API_BASE_URL=""
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
# path ย่อยที่เว็บอยู่ (ถ้าเว็บอยู่ที่ root ของโดเมน ใช้ / ได้เลย)
ARG BASE_PATH=/
RUN npm run build -- --base=$BASE_PATH

# ============================================================
# [STAGE 2/2] ขั้นที่ 2: RUN   (image สุดท้าย ที่จะ push และรันบน server)
# เริ่มจาก image ใหม่ที่สะอาด ของจากขั้นที่ 1 ไม่ติดมาเอง
# ต้องหยิบมาเองทีละอย่างด้วย COPY --from=build
# ใน image นี้มีแค่: nginx + ไฟล์หน้าเว็บที่ build แล้ว
# (ไม่มี Node, ไม่มี node_modules, ไม่มี source code)
# ============================================================
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
# COPY --from=build = หยิบไฟล์ที่ได้จากขั้นที่ 1 มาใส่ขั้นที่ 2
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
# nginx image มี CMD เริ่ม nginx ให้อยู่แล้ว
