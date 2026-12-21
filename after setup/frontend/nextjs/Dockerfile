# ============================================================
# Frontend: Next.js 15 (output: "standalone") → Node server ที่ port 3000
# ============================================================
FROM node:24-alpine AS build
WORKDIR /app

# 1) ติดตั้ง dependencies ตาม lock file
COPY package.json package-lock.json ./
RUN npm ci

# 2) build
COPY . .
# NEXT_PUBLIC_* ถูกฝังลงในโค้ดฝั่ง browser ตอน build → ต้องส่งเข้ามาเป็น build-arg
ARG NEXT_PUBLIC_API_URL=""
ARG NEXT_PUBLIC_BASE_PATH=""
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL \
    NEXT_PUBLIC_BASE_PATH=$NEXT_PUBLIC_BASE_PATH \
    NEXT_TELEMETRY_DISABLED=1
RUN npm run build

# ------------------------------------------------------------
# image สำหรับรัน: ใช้แค่ผลลัพธ์จาก standalone
FROM node:24-alpine
WORKDIR /app
ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    HOSTNAME=0.0.0.0 \
    PORT=3000
# standalone ไม่ได้ copy ไฟล์ static และ public มาให้ ต้อง copy เอง (ลืมแล้ว CSS/JS จะ 404)
COPY --from=build /app/.next/standalone ./
COPY --from=build /app/.next/static ./.next/static
COPY --from=build /app/public ./public
USER node
EXPOSE 3000
CMD ["node", "server.js"]
