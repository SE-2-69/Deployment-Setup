# ============================================================
# Frontend: Next.js 15 (output: "standalone") → Node server ที่ port 3000
# รูปแบบ: multi-stage build (2 ขั้น) ดูหัวข้อ [STAGE 1/2] และ [STAGE 2/2] ด้านล่าง
# ============================================================

# ============================================================
# [STAGE 1/2] ขั้นที่ 1: BUILD   (ตั้งชื่อขั้นนี้ว่า "build" ด้วย AS build)
# มีของครบสำหรับ build: Node + node_modules ทั้งหมด + source code
# งานของขั้นนี้: build แบบ standalone (ได้ server.js + dependency ที่ใช้จริง)
# ทุกอย่างในขั้นนี้จะถูกทิ้ง ไม่อยู่ใน image สุดท้าย
# ============================================================
FROM node:24-alpine AS build
WORKDIR /app

# 1.1) ติดตั้ง dependencies ตาม lock file
COPY package.json package-lock.json ./
RUN npm ci

# 1.2) build
COPY . .
# NEXT_PUBLIC_* ถูกฝังลงในโค้ดฝั่ง browser ตอน build → ต้องส่งเข้ามาเป็น build-arg
ARG NEXT_PUBLIC_API_URL=""
ARG NEXT_PUBLIC_BASE_PATH=""
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL \
    NEXT_PUBLIC_BASE_PATH=$NEXT_PUBLIC_BASE_PATH \
    NEXT_TELEMETRY_DISABLED=1
RUN npm run build

# ============================================================
# [STAGE 2/2] ขั้นที่ 2: RUN   (image สุดท้าย ที่จะ push และรันบน server)
# เริ่มจาก image ใหม่ที่สะอาด ของจากขั้นที่ 1 ไม่ติดมาเอง
# ต้องหยิบมาเองทีละอย่างด้วย COPY --from=build
# ใน image นี้มีแค่: Node + ผลลัพธ์ standalone + ไฟล์ static
# (ไม่มี source code, ไม่มี node_modules ทั้งก้อน)
# ============================================================
# image สำหรับรัน: ใช้แค่ผลลัพธ์จาก standalone
FROM node:24-alpine
WORKDIR /app
ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    HOSTNAME=0.0.0.0 \
    PORT=3000
# standalone ไม่ได้ copy ไฟล์ static และ public มาให้ ต้อง copy เอง (ลืมแล้ว CSS/JS จะ 404)
# COPY --from=build = หยิบไฟล์ที่ได้จากขั้นที่ 1 มาใส่ขั้นที่ 2
COPY --from=build /app/.next/standalone ./
COPY --from=build /app/.next/static ./.next/static
COPY --from=build /app/public ./public
USER node
EXPOSE 3000
CMD ["node", "server.js"]
