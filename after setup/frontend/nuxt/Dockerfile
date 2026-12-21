# ============================================================
# Frontend: Nuxt 4 (SSR) → รันเป็น Node server ที่ port 3000
# ============================================================
FROM node:24-alpine AS build
WORKDIR /app

# 1) ติดตั้ง dependencies
#    --ignore-scripts: ข้าม postinstall (nuxt prepare) เพราะยังไม่มีโค้ดใน image
COPY package.json package-lock.json ./
RUN npm ci --ignore-scripts

# 2) build → ได้โฟลเดอร์ .output (รวม server + ไฟล์ static + dependency ที่ต้องใช้แล้ว)
COPY . .
# ถ้าเว็บอยู่ใต้ path ย่อย ส่ง --build-arg NUXT_APP_BASE_URL=/<PROJECT>/
ARG NUXT_APP_BASE_URL=/
ENV NUXT_APP_BASE_URL=$NUXT_APP_BASE_URL
RUN npm run build

# ------------------------------------------------------------
# image สำหรับรัน: ใช้แค่ .output ไม่ต้องมี node_modules
FROM node:24-alpine
WORKDIR /app
ENV NODE_ENV=production \
    HOST=0.0.0.0 \
    PORT=3000
COPY --from=build /app/.output ./.output
EXPOSE 3000
# URL ของ API ตั้งตอนรันได้: docker run -e NUXT_PUBLIC_API_BASE=https://<DOMAIN> ...
CMD ["node", ".output/server/index.mjs"]
