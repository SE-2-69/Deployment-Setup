# ============================================================
# Frontend: Nuxt 4 (SSR) → รันเป็น Node server ที่ port 3000
# รูปแบบ: multi-stage build (2 ขั้น) ดูหัวข้อ [STAGE 1/2] และ [STAGE 2/2] ด้านล่าง
# ============================================================

# ============================================================
# [STAGE 1/2] ขั้นที่ 1: BUILD   (ตั้งชื่อขั้นนี้ว่า "build" ด้วย AS build)
# มีของครบสำหรับ build: Node + node_modules ทั้งหมด + source code
# งานของขั้นนี้: build เป็นโฟลเดอร์ .output (server + ไฟล์ static)
# ทุกอย่างในขั้นนี้จะถูกทิ้ง ไม่อยู่ใน image สุดท้าย
# ============================================================
FROM node:24-alpine AS build
WORKDIR /app

# 1.1) ติดตั้ง dependencies
#      --ignore-scripts: ข้าม postinstall (nuxt prepare) เพราะยังไม่มีโค้ดใน image
COPY package.json package-lock.json ./
RUN npm ci --ignore-scripts

# 1.2) build → ได้โฟลเดอร์ .output (รวม server + ไฟล์ static + dependency ที่ต้องใช้แล้ว)
COPY . .
# ถ้าเว็บอยู่ใต้ path ย่อย ส่ง --build-arg NUXT_APP_BASE_URL=/<PROJECT>/
ARG NUXT_APP_BASE_URL=/
ENV NUXT_APP_BASE_URL=$NUXT_APP_BASE_URL
RUN npm run build

# ============================================================
# [STAGE 2/2] ขั้นที่ 2: RUN   (image สุดท้าย ที่จะ push และรันบน server)
# เริ่มจาก image ใหม่ที่สะอาด ของจากขั้นที่ 1 ไม่ติดมาเอง
# ต้องหยิบมาเองทีละอย่างด้วย COPY --from=build
# ใน image นี้มีแค่: Node + โฟลเดอร์ .output
# (ไม่มี source code, ไม่มี node_modules)
# ============================================================
# image สำหรับรัน: ใช้แค่ .output ไม่ต้องมี node_modules
FROM node:24-alpine
WORKDIR /app
ENV NODE_ENV=production \
    HOST=0.0.0.0 \
    PORT=3000
# COPY --from=build = หยิบไฟล์ที่ได้จากขั้นที่ 1 มาใส่ขั้นที่ 2
COPY --from=build /app/.output ./.output
EXPOSE 3000
# URL ของ API ตั้งตอนรันได้: docker run -e NUXT_PUBLIC_API_BASE=https://<DOMAIN> ...
CMD ["node", ".output/server/index.mjs"]
