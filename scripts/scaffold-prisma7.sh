#!/usr/bin/env bash
# ------------------------------------------------------------
# สร้าง _official/nestjs-prisma ใหม่ด้วย Prisma 7 (เวอร์ชันเสถียร)
# เหตุผล: ตอนนี้ npm ติดตั้ง prisma 8 (ยังเป็น release candidate) เป็นค่าเริ่มต้น
#        ซึ่งเปลี่ยนคำสั่ง init / migrate ทั้งหมด จึงระบุ @7 ให้ชัด
# ใช้:  ./scripts/scaffold-prisma7.sh 2>&1 | tee scaffold-prisma.log
# ------------------------------------------------------------
set -euo pipefail
cd "$(dirname "$0")/../_official"
docker info >/dev/null 2>&1 || { echo "Docker Desktop ยังไม่เปิด"; exit 1; }
rm -rf nestjs-prisma
npx -y @nestjs/cli@latest new nestjs-prisma --package-manager npm --skip-git --strict
cd nestjs-prisma
npm install @prisma/client@7 @prisma/adapter-pg@7 pg
npm install -D prisma@7
npx prisma init --datasource-provider postgresql --output ../src/generated/prisma
# prisma.config.ts ที่ได้ import "dotenv/config" จึงต้องติดตั้ง dotenv (ตามคู่มือ Prisma)
npm install dotenv
cat >> prisma/schema.prisma <<'PRISMA'

model Item {
  id   Int    @id @default(autoincrement())
  name String

  @@map("items")
}
PRISMA
docker rm -f scaffold-pg >/dev/null 2>&1 || true
docker run -d --name scaffold-pg -p 55432:5432 -e POSTGRES_USER=app -e POSTGRES_PASSWORD=change-me -e POSTGRES_DB=app_db postgres:17-alpine >/dev/null
for _ in $(seq 1 30); do docker exec scaffold-pg pg_isready -U app -d app_db >/dev/null 2>&1 && break; sleep 2; done
sleep 2
DATABASE_URL=postgresql://app:change-me@localhost:55432/app_db npx prisma migrate dev --name init
docker rm -f scaffold-pg >/dev/null
npx prisma -v
echo "เสร็จ: _official/nestjs-prisma"
