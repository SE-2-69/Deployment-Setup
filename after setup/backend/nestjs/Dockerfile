# ============================================================
# Backend: NestJS (Node.js 24 + TypeScript)
# ขั้นที่ 1 build TypeScript → ขั้นที่ 2 รันเฉพาะ dist + dependency ที่ใช้จริง
# ============================================================
FROM node:24-alpine AS build
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build
# ตัด devDependencies (typescript, @nestjs/cli ...) ออก ให้ image เล็กลง
RUN npm prune --omit=dev

# ------------------------------------------------------------
FROM node:24-alpine
WORKDIR /app
ENV NODE_ENV=production \
    PORT=3000
COPY --from=build /app/package.json ./
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
# ไม่รันเป็น root
USER node
EXPOSE 3000
# [แก้] ถ้า build ออกมาที่ dist/src/main.js ให้แก้ path ให้ตรง (ดูได้จาก ls dist หลัง npm run build)
CMD ["node", "dist/main.js"]
