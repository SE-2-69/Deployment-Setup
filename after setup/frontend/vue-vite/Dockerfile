# ============================================================
# Frontend: Vue 3 + Vite (+ TypeScript)
# ขั้นที่ 1 build เป็นไฟล์ static ด้วย Node → ขั้นที่ 2 เสิร์ฟด้วย nginx
# image สุดท้ายไม่มี Node และ node_modules จึงเล็ก (~50 MB)
# ============================================================
FROM node:24-alpine AS build
WORKDIR /app

# 1) ติดตั้ง dependencies ตาม lock file (copy เฉพาะ package*.json ก่อน เพื่อใช้ cache)
COPY package.json package-lock.json ./
RUN npm ci

# 2) คัดลอกโค้ดแล้ว build
COPY . .
# ตัวแปรที่ขึ้นต้นด้วย VITE_ ถูก "ฝัง" ลงในไฟล์ JS ตอน build
# เปลี่ยนค่า = ต้อง build image ใหม่
ARG VITE_API_BASE_URL=""
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
# path ย่อยที่เว็บอยู่ (ถ้าเว็บอยู่ที่ root ของโดเมน ใช้ / ได้เลย)
ARG BASE_PATH=/
RUN npm run build -- --base=$BASE_PATH

# ------------------------------------------------------------
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
# nginx image มี CMD เริ่ม nginx ให้อยู่แล้ว
