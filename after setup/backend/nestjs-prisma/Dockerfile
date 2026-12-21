# ============================================================
# Backend: NestJS + Prisma 7 (Node.js 24)
# ใช้ node:24-slim (Debian) เพราะ Prisma CLI ต้องใช้ OpenSSL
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

# ------------------------------------------------------------
FROM node:24-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends openssl && rm -rf /var/lib/apt/lists/*
ENV NODE_ENV=production \
    PORT=3000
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
