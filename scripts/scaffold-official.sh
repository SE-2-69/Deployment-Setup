#!/usr/bin/env bash
# ------------------------------------------------------------
# สร้างโปรเจกต์ตั้งต้นด้วยคำสั่ง official ของแต่ละ framework
# ผลลัพธ์อยู่ในโฟลเดอร์ _official/ (ยังไม่แตะ frontend/ backend/ before/)
#
# ต้องมี: Node.js 20.19+ (แนะนำ 24), Java 17+, Docker Desktop (เปิดอยู่), Bun, curl, unzip
# ติดตั้ง Bun (ถ้ายังไม่มี): curl -fsSL https://bun.sh/install | bash   แล้วเปิด Terminal ใหม่
#
# ใช้:  ./scripts/scaffold-official.sh 2>&1 | tee scaffold.log
# ------------------------------------------------------------
set -uo pipefail
cd "$(dirname "$0")/.."
OUT=_official
mkdir -p "$OUT"
OK=(); FAIL=()
step() { echo; echo "================ $1 ================"; }
run() { local name=$1; shift; if "$@"; then OK+=("$name"); else FAIL+=("$name"); fi; }

# ---------- ตรวจเครื่องมือ ----------
for cmd in node npm npx java docker bun curl unzip; do
  command -v "$cmd" >/dev/null || { echo "ไม่พบคำสั่ง $cmd ให้ติดตั้งก่อน"; exit 1; }
done
docker info >/dev/null 2>&1 || { echo "Docker Desktop ยังไม่เปิด"; exit 1; }
echo "node $(node -v), npm $(npm -v), bun $(bun --version)"; java -version 2>&1 | head -1

cd "$OUT"

# ---------- Frontend ----------
step "Vue + Vite"
run vue-vite npm create vite@latest vue-vite -- --template vue-ts --no-interactive
run vue-vite-install sh -c 'cd vue-vite && npm install && npm install vue-router'

step "Nuxt"
run nuxt npm create nuxt@latest nuxt -- --template minimal --packageManager npm --gitInit=false --no-modules --force

step "Next.js 15"
run nextjs npx -y create-next-app@15 nextjs --ts --app --src-dir --no-tailwind --no-eslint \
  --use-npm --import-alias "@/*" --no-turbopack --yes

step "Angular 21"
run angular npx -y @angular/cli@21 new angular --defaults --skip-git --style=css --ssr=false --routing

# ---------- Backend ----------
step "NestJS"
run nestjs npx -y @nestjs/cli@latest new nestjs --package-manager npm --skip-git --strict
run nestjs-typeorm sh -c 'cd nestjs && npm install @nestjs/typeorm typeorm pg'

step "NestJS + Prisma"
run nestjs-prisma npx -y @nestjs/cli@latest new nestjs-prisma --package-manager npm --skip-git --strict
run prisma-install sh -c 'cd nestjs-prisma && npm install @prisma/client @prisma/adapter-pg pg && npm install -D prisma'
run prisma-init sh -c 'cd nestjs-prisma && npx prisma init --datasource-provider postgresql --output ../src/generated/prisma'
# เพิ่ม model ตัวอย่าง แล้วสร้าง migration ด้วย prisma migrate dev (ต้องมีฐานข้อมูล ใช้ Docker ชั่วคราว)
cat >> nestjs-prisma/prisma/schema.prisma <<'PRISMA'

model Item {
  id   Int    @id @default(autoincrement())
  name String

  @@map("items")
}
PRISMA
docker rm -f scaffold-pg >/dev/null 2>&1
docker run -d --name scaffold-pg -p 55432:5432 -e POSTGRES_USER=app -e POSTGRES_PASSWORD=change-me -e POSTGRES_DB=app_db postgres:17-alpine >/dev/null
for _ in $(seq 1 30); do docker exec scaffold-pg pg_isready -U app -d app_db >/dev/null 2>&1 && break; sleep 2; done
run prisma-migrate sh -c 'cd nestjs-prisma && DATABASE_URL=postgresql://app:change-me@localhost:55432/app_db npx prisma migrate dev --name init'
docker rm -f scaffold-pg >/dev/null 2>&1

step "Bun + Elysia"
run bun-elysia bun create elysia bun-elysia
run bun-deps sh -c 'cd bun-elysia && bun add @elysiajs/cors drizzle-orm pg && bun add -d drizzle-kit @types/pg'

step "Spring Boot (Spring Initializr)"
run spring-boot sh -c 'curl -fsSL https://start.spring.io/starter.zip \
  -d type=maven-project -d language=java -d javaVersion=17 \
  -d groupId=com.example -d artifactId=backend -d name=backend -d packageName=com.example.backend \
  -d dependencies=web,data-mongodb,actuator -o spring-boot.zip && unzip -q -o spring-boot.zip -d spring-boot && rm spring-boot.zip'

# Express และ Go ไม่มีคำสั่งสร้างโปรเจกต์ทางการ ใช้ npm init / go mod init
step "Express"
run express sh -c 'mkdir -p express && cd express && npm init -y >/dev/null && npm pkg set type=module && npm install express@5 cors pg'
step "Go"
run golang sh -c 'command -v go >/dev/null && mkdir -p golang && cd golang && go mod init example.com/backend || echo "ไม่มี Go ในเครื่อง ข้าม (ใช้ go.mod เดิมได้)"'

echo
echo "สำเร็จ: ${OK[*]:-(ไม่มี)}"
echo "ไม่สำเร็จ: ${FAIL[*]:-(ไม่มี)}"
