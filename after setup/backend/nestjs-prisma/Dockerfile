# ============================================================
# Backend: NestJS + Prisma 7 (Node.js 24)
# ใช้ node:24-slim (Debian) เพราะ Prisma CLI ต้องใช้ OpenSSL
# รูปแบบ: multi-stage build (2 ขั้น) ดูหัวข้อ [STAGE 1/2] และ [STAGE 2/2] ด้านล่าง
# ============================================================

# ============================================================
# [STAGE 1/2] ขั้นที่ 1: BUILD   (ตั้งชื่อขั้นนี้ว่า "build" ด้วย AS build)
# มีของครบสำหรับ build: Node + TypeScript compiler + Prisma CLI + source code
# งานของขั้นนี้: generate Prisma Client แล้ว compile เป็น dist/
# ทุกอย่างในขั้นนี้จะถูกทิ้ง ไม่อยู่ใน image สุดท้าย
# ============================================================
FROM node:24-slim AS build
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends openssl && rm -rf /var/lib/apt/lists/*

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
# [สำคัญ] ต้อง generate Prisma Client ก่อน build ไม่งั้น import จาก generated/prisma ไม่เจอ
RUN npx prisma generate
RUN npm run build
RUN npm prune --omit=dev

# ============================================================
# [STAGE 2/2] ขั้นที่ 2: RUN   (image สุดท้าย ที่จะ push และรันบน server)
# เริ่มจาก image ใหม่ที่สะอาด ของจากขั้นที่ 1 ไม่ติดมาเอง
# ต้องหยิบมาเองทีละอย่างด้วย COPY --from=build
# ใน image นี้มีแค่: Node + dist/ + dependency ที่ใช้ตอนรัน + ไฟล์ prisma สำหรับ migrate
# (ไม่มี source .ts, ไม่มี devDependencies)
# ============================================================
FROM node:24-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends openssl && rm -rf /var/lib/apt/lists/*
ENV NODE_ENV=production \
    PORT=3000
# COPY --from=build = หยิบไฟล์ที่ได้จากขั้นที่ 1 มาใส่ขั้นที่ 2
COPY --from=build /app/package.json ./
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
# ใช้ตอน migrate: schema + migrations + prisma7.config.ts
COPY --from=build /app/prisma ./prisma
COPY --from=build /app/prisma7.config.ts ./
USER node
EXPOSE 3000
# [DEPLOY] STEP B5: สร้าง/อัปเดตตารางตาม migrations ก่อนเปิด server ทุกครั้ง
CMD ["sh", "-c", "npx prisma migrate deploy && node dist/main.js"]
