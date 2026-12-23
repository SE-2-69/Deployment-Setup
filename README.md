# Deployment Setup: เตรียมโปรเจกต์ให้พร้อมสร้าง Docker Image และ Push ขึ้น Registry

เอกสารและตัวอย่างสำหรับสอนนักศึกษาแต่ละกลุ่มให้ **แก้โปรเจกต์ของตัวเองจนสร้าง Docker image ได้ แล้ว push ขึ้น Docker registry**
แล้วนำไปรันบน server ของทีมด้วย docker compose + reverse proxy (`docs/server.pdf`) (ยังไม่รวม Jenkins)

```
โค้ดของกลุ่ม ──(แก้ตาม checklist)──► Dockerfile ──docker build──► image ──docker push──► Docker Hub / GHCR
```

## โครงสร้างโฟลเดอร์

โฟลเดอร์ `after setup/` เก็บโปรเจกต์ตัวอย่างที่ **แก้ครบทุกจุดแล้ว** ส่วน `before setup/` เก็บโปรเจกต์เดียวกันในสภาพ **ก่อนแก้** ไว้ให้ฝึก
ทุกจุดที่ต้องแก้มีคอมเมนต์ `[DEPLOY]` กำกับ ค้นหาได้ด้วย `grep -rn "\[DEPLOY\]" <โฟลเดอร์>`

```
Deployment-Setup/
├── after setup/       เวอร์ชันที่แก้แล้ว (build เป็น image ได้)
│   ├── frontend/
│   │   ├── vue-vite/      Vue 3 + Vite + TypeScript                → nginx
│   │   ├── nuxt/          Nuxt 4 (SSR)                             → Node
│   │   ├── nextjs/        Next.js 15 (standalone)                  → Node
│   │   ├── angular/       Angular 21                               → nginx
│   │   └── static-html/   HTML + CSS + JS ไม่มี framework          → nginx
│   └── backend/
│       ├── nestjs/        NestJS 12 + TypeORM                      → Node
│       ├── nestjs-prisma/ NestJS 12 + Prisma 7                     → Node
│       ├── express/       Express 5 + PostgreSQL (pg)              → Node
│       ├── golang/        Go + Gin + GORM                          → distroless
│       ├── bun-elysia/    Bun + Elysia + Drizzle                   → Bun
│       └── spring-boot/   Spring Boot 4 + Maven + JPA + PostgreSQL → JRE
├── before setup/      โปรเจกต์ชุดเดียวกันในสภาพก่อนแก้ (โครงสร้างเหมือนกัน)
├── docs/              เอกสาร PDF ของแต่ละ stack
└── scripts/
    ├── build-push.sh          build + push ในคำสั่งเดียว
    ├── test-all.sh            ทดสอบทุกตัวอย่างใน after setup/ (รันบนเครื่องที่มี Docker)
    ├── scaffold-official.sh   สร้างโปรเจกต์ตั้งต้นด้วยคำสั่ง official ลง _official/
    └── scaffold-prisma7.sh    สร้างโปรเจกต์ NestJS + Prisma 7 ลง _official/
```

### ตัวอย่างสร้างจากคำสั่ง official

ทุกตัวอย่างเริ่มจากโปรเจกต์ที่สร้างด้วยคำสั่งทางการของแต่ละ framework แล้วจึงเพิ่มโค้ดตัวอย่าง (health check, items API) ไฟล์ที่ CLI สร้างให้ เช่น test, lint config เก็บไว้ครบ

| Stack | คำสั่งที่ใช้สร้าง |
|---|---|
| vue-vite | `npm create vite@latest -- --template vue-ts` แล้ว `npm install vue-router` |
| nuxt | `npm create nuxt@latest -- --template minimal` |
| nextjs | `npx create-next-app@15 --ts --app --src-dir` |
| angular | `npx @angular/cli@21 new --style=css --ssr=false --routing` |
| nestjs | `npx @nestjs/cli new` แล้ว `npm install @nestjs/typeorm typeorm pg` |
| nestjs-prisma | `npx @nestjs/cli new` แล้วติดตั้ง `prisma@7`, `npx prisma init`, `npx prisma migrate dev --name init` |
| bun-elysia | `bun create elysia` แล้ว `bun add @elysiajs/cors drizzle-orm pg` |
| spring-boot | [Spring Initializr](https://start.spring.io) (Maven, Java 17, Spring Web, Spring Data JPA, PostgreSQL Driver, Actuator) |
| express, golang | ไม่มีคำสั่งสร้างโปรเจกต์ทางการ ใช้ `npm init` / `go mod init` |
| static-html | ไม่มี framework |

สิ่งที่ตัดออก: โฟลเดอร์ skill ของ AI agent (`.agents`, `.claude`, `.windsurf`, `AGENTS.md`) ที่ NestJS CLI และ Prisma ใส่มาให้ ไม่เกี่ยวกับการ build

ในแต่ละโฟลเดอร์มี `README.md` บอก **ไฟล์ที่ต้องแก้** ตัวแปร env และคำสั่ง build/push ของ stack นั้น

---

## แต่ละกลุ่มใช้โฟลเดอร์ไหน

| # | โปรเจกต์ | Frontend | Backend | Database | เรื่องที่ต้องดูเพิ่ม |
|---|---|---|---|---|---|
| 1 | ระบบซื้อขายภายในมหาลัย | `vue-vite` | `nestjs` | PostgreSQL 17 | Ollama ใช้ image `ollama/ollama` แยก, sharp, Tesseract.js, ws, Nodemailer (ดู `nestjs/README.md`) |
| 2 | สำรวจและสะสมแต้มกิจกรรม | `static-html` | `golang` (Gin) | PostgreSQL 16 | Google Maps key / Supabase anon key ใส่ใน `config.js` |
| 3 | ประสานงานพิธีมงคลสมรส | `nuxt` | `nestjs-prisma` | PostgreSQL 18 | NestJS 12 + Prisma 7 |
| 4 | บูรณาการผลผลิตเกษตรส่วนเกิน | `vue-vite` | `golang` (Gin) | Supabase + SQLite fallback | ใช้ต่อได้: ภาคผนวก ก ของ `backend-golang.pdf` (Supabase, SQLite) | ใช้ `DATABASE_URL` ของ Supabase, ไฟล์ SQLite ต้องอยู่ใน volume |
| 5 | matching สายอาชีพ | `vue-vite` | `express` | **MySQL 8.4** | ใช้ต่อได้: ภาคผนวก ก ของ `backend-express.pdf`, `JWT_SECRET` |
| 6 | ร้านซักผ้าเดลิเวอรี่ | `nextjs` | `golang` | PostgreSQL 16 | golang-jwt ใช้ `JWT_SECRET` จาก env |
| 7 | แลกเปลี่ยนความรู้ระหว่างนักศึกษา | `vue-vite` | `golang` (Gin) | PostgreSQL 16 | golang-migrate, swag (ดู `golang/README.md`), Mailpit ใช้เฉพาะ dev |
| 8 | ประมูลผลผลิตทางการเกษตร | `nuxt` | `bun-elysia` | PostgreSQL 16 | PDFKit ต้องมีไฟล์ฟอนต์ไทยในโปรเจกต์ |
| 9 | ติดตามสุขภาวะทางใจ | `vue-vite` | `express` | PostgreSQL 16 | – |
| 10 | ความปลอดภัยและช่วยเหลือฉุกเฉิน | `vue-vite` | `golang` (**Echo**) | PostgreSQL 17 | ดูตาราง Echo ใน `golang/README.md` |
| 11 | ค้นหาเส้นทางและอาคาร | `static-html` | `golang` (**net/http + pgx**) | PostgreSQL 15 | Tailwind CDN, Leaflet ไม่ต้อง build |
| 12 | ร้านอาบน้ำตัดขนสัตว์เลี้ยง | `angular` | `spring-boot` | **MongoDB 7** | ใช้ต่อได้: ภาคผนวก ก ของ `backend-spring-boot.pdf` (Boot 3 ใช้ `spring.data.mongodb.uri`) |
| 13 | จัดการสุนัขและแมวจร | `vue-vite` | `golang` (Gin) | PostgreSQL 16 | Go 1.27, **Python 3.12** ใช้ทำอะไร ถ้าเป็น service แยกต้องมี image ของตัวเอง (`python:3.12-slim`) |
| 14 | สิทธิในพันธุ์พืช | `vue-vite` | `spring-boot` | **MongoDB 8** | ใช้ต่อได้: ภาคผนวก ก ของ `backend-spring-boot.pdf`, ระบุ "Spring Boot version 17" น่าจะหมายถึง Java 17 ให้เช็ค `pom.xml` |
| 15 | ติดตามการฝึกงาน/สหกิจ | `angular` (22) | `spring-boot` (**JPA**) | PostgreSQL 16 / Supabase (ภาคผนวก ก) | Java 21, Spring Boot 4, Security + JWT, Gemini key |
| 16 | เตือนกินยา | `vue-vite` | `golang` (Gin) | PostgreSQL 16 | – |
| 17 | FitTogether | `nuxt` | `golang` (**pgx**) | PostgreSQL 17 | – |
| 18 | ประสานความช่วยเหลืออุทกภัย | `static-html` | `golang` (Gin) | PostgreSQL "19" | Go 1.27, เช็คว่ามี tag `postgres:19` จริง |
| 19 | จัดตารางออกกำลังกาย | `vue-vite` | `nestjs-prisma` | PostgreSQL 17 | **Node.js 26** เปลี่ยน image เป็น `node:26-slim` |
| 20 | กลุ่มเกษตรกรรายย่อย | (ยังไม่ระบุ) | `nestjs` (**Mongoose**) | **MongoDB 8** | ใช้ต่อได้: ภาคผนวก ก ของ `backend-nestjs.pdf` |

**ฐานข้อมูล, pgAdmin, Mailpit, Ollama, Nginx** ไม่ต้องสร้าง image เอง ใช้ image ทางการจาก Docker Hub ตอน deploy
นักศึกษาสร้างและ push เฉพาะ image ของ **frontend** และ **backend** ของตัวเอง (กลุ่มละ 2 image)

---

## วิธีใช้ (สำหรับนักศึกษา)

1. **ทำกับโปรเจกต์ของทีมตัวเอง** โฟลเดอร์ `after setup/` และ `before setup/` เป็นแค่ตัวอย่างอ้างอิง (ดูเทียบ copy ไฟล์ Docker หรือลองฝึก)
   ฐานข้อมูลใช้ของเดิมได้ (PostgreSQL, MySQL, MongoDB, Supabase, SQLite) ค่าตั้งค่าของแต่ละแบบอยู่ในภาคผนวก ก ของเอกสาร backend และ `docs/database.pdf`
2. เปิดเอกสารของ stack ตัวเองใน `docs/` แล้วทำตามทีละขั้น (ขั้นที่ 0 ถึง 6) ทุกขั้นมีหัวข้อ **ตรวจ** บอกผลที่ควรได้
   - frontend: `docs/frontend-<โฟลเดอร์>.pdf`
   - backend: `docs/backend-<โฟลเดอร์>.pdf`
3. **Windows ใช้ Git Bash** รันทุกคำสั่ง (มากับ Git for Windows) คำสั่งในเอกสารเขียนแบบ bash
4. copy ไฟล์ Docker จาก `after setup/<frontend|backend>/<stack>/` แล้วแก้บรรทัดที่มี `[แก้]`
5. ผลลัพธ์ที่ต้องได้: image 2 ตัวบน Docker Hub `<user>/<project>-frontend:1.0.0` และ `<user>/<project>-backend:1.0.0` (เป็น `linux/amd64`)
6. **ขั้นที่ 7 (บน server)** ทำตาม `docs/server.pdf` เล่มเดียวใช้ร่วมกันทุก stack: เชื่อมต่อ server ด้วย VS Code, ติดตั้ง Docker, ตรวจ image, สร้าง `compose.yaml` + `nginx.conf` + `.env` แล้วเปิดเว็บที่ port 8080

| เอกสาร | ใช้เมื่อ |
|---|---|
| `docs/server.pdf` | ขั้นที่ 7: เตรียม server, ดึง image จาก Docker Hub แล้วรัน frontend + backend + ฐานข้อมูล (reverse proxy ที่ port 8080), อัปเดต, ย้อนกลับ, สำรองข้อมูล |
| `docs/database.pdf` | ค่าตั้งค่าฐานข้อมูลแต่ละแบบใน Docker, backup และการย้ายมา PostgreSQL (ไม่บังคับ) |
| `docs/frontend-vue-vite.pdf`, `-nuxt`, `-nextjs`, `-angular`, `-static-html` | เตรียม frontend |
| `docs/backend-nestjs.pdf`, `-nestjs-prisma`, `-express`, `-golang`, `-bun-elysia`, `-spring-boot` | เตรียม backend |

## สถานะการทดสอบตัวอย่าง

ทดสอบด้วย `./scripts/test-all.sh` บน Mac (Apple Silicon) + Docker Desktop: build image จริง รัน frontend เปิดหน้าเว็บ และรัน backend พร้อม PostgreSQL ผ่าน `docker compose` แล้วเรียก health check + `POST /api/items`

ทดสอบซ้ำทั้งหมด: `./scripts/test-all.sh` หรือเฉพาะตัว: `./scripts/test-all.sh spring-boot`
