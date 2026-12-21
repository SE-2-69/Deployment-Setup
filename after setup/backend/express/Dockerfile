# ============================================================
# Backend: Express (Node.js 24, JavaScript ไม่มีขั้น build)
# ถ้าโปรเจกต์เป็น TypeScript ดูตัวอย่าง multi-stage ใน backend/nestjs/Dockerfile
# ============================================================
FROM node:24-alpine
WORKDIR /app
ENV NODE_ENV=production \
    PORT=3000

# 1) ติดตั้งเฉพาะ dependencies ที่ใช้ตอนรัน (ไม่เอา devDependencies เช่น nodemon, vitest)
COPY package.json package-lock.json ./
RUN npm ci --omit=dev

# 2) คัดลอกโค้ด
COPY . .

USER node
EXPOSE 3000
# [แก้] ให้ตรงกับ "start" ใน package.json หรือไฟล์เริ่มต้นของโปรเจกต์ (เช่น server.js, app.js)
CMD ["node", "src/index.js"]
