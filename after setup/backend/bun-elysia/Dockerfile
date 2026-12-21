# ============================================================
# Backend: Bun + Elysia + Drizzle (TypeScript รันตรงด้วย Bun ไม่ต้อง build)
# รูปแบบ: ขั้นเดียว (single-stage) เพราะ Bun รัน TypeScript ได้ตรงๆ ไม่มีขั้น build
# ============================================================
FROM oven/bun:1-alpine
WORKDIR /app
ENV NODE_ENV=production \
    PORT=4000

# 1) ติดตั้งเฉพาะ dependencies ที่ใช้ตอนรัน ตาม bun.lock
COPY package.json bun.lock ./
RUN bun install --frozen-lockfile --production

# 2) คัดลอกโค้ด + โฟลเดอร์ drizzle/ (ไฟล์ migration ที่ commit ไว้)
COPY . .

USER bun
EXPOSE 4000
# index.ts รัน migration ก่อนเปิด server (ดู src/db/index.ts)
# [แก้] ให้ตรงกับไฟล์เริ่มต้นของโปรเจกต์
CMD ["bun", "src/index.ts"]
