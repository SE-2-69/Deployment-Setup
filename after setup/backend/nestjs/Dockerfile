# ============================================================
# Backend: NestJS (Node.js 24 + TypeScript)
# ขั้นที่ 1 build TypeScript → ขั้นที่ 2 รันเฉพาะ dist + dependency ที่ใช้จริง
# รูปแบบ: multi-stage build (2 ขั้น) ดูหัวข้อ [STAGE 1/2] และ [STAGE 2/2] ด้านล่าง
# ============================================================

# ============================================================
# [STAGE 1/2] ขั้นที่ 1: BUILD   (ตั้งชื่อขั้นนี้ว่า "build" ด้วย AS build)
# มีของครบสำหรับ build: Node + TypeScript compiler + devDependencies + source code
# งานของขั้นนี้: compile TypeScript เป็น JavaScript ในโฟลเดอร์ dist/
# ทุกอย่างในขั้นนี้จะถูกทิ้ง ไม่อยู่ใน image สุดท้าย
# ============================================================
FROM node:24-alpine AS build
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build
# ตัด devDependencies (typescript, @nestjs/cli ...) ออก ให้ image เล็กลง
RUN npm prune --omit=dev

# ============================================================
# [STAGE 2/2] ขั้นที่ 2: RUN   (image สุดท้าย ที่จะ push และรันบน server)
# เริ่มจาก image ใหม่ที่สะอาด ของจากขั้นที่ 1 ไม่ติดมาเอง
# ต้องหยิบมาเองทีละอย่างด้วย COPY --from=build
# ใน image นี้มีแค่: Node + dist/ + dependency ที่ใช้ตอนรัน
# (ไม่มี source .ts, ไม่มี devDependencies)
# ============================================================
FROM node:24-alpine
WORKDIR /app
ENV NODE_ENV=production \
    PORT=3000
# COPY --from=build = หยิบไฟล์ที่ได้จากขั้นที่ 1 มาใส่ขั้นที่ 2
COPY --from=build /app/package.json ./
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
# ไม่รันเป็น root
USER node
EXPOSE 3000
# [แก้] ถ้า build ออกมาที่ dist/src/main.js ให้แก้ path ให้ตรง (ดูได้จาก ls dist หลัง npm run build)
CMD ["node", "dist/main.js"]
