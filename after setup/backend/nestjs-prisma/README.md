# NestJS + Prisma

NestJS 10–12, Node.js 20 ขึ้นไป, Prisma 5–7, PostgreSQL

image ที่ได้: **node:24-slim** | port ใน container: **3000** | ขนาด image ตัวอย่าง: **863 MB** | คำสั่งเริ่ม: **migrate deploy → node**

> โฟลเดอร์นี้เป็น**ตัวอย่างอ้างอิง**ที่แก้ครบแล้ว งานจริงคือทำกับโปรเจกต์ของทีมตัวเอง: ดูเทียบ และ copy ไฟล์ Docker ไปใช้

**ขั้นตอนเต็มสำหรับคนที่ไม่เคยทำ: [`docs/backend-nestjs-prisma.pdf`](../../../docs/backend-nestjs-prisma.pdf)** (Windows ให้รันทุกคำสั่งใน Git Bash)

ตัวอย่างใช้ PostgreSQL ถ้าโปรเจกต์ใช้ MySQL, MongoDB, Supabase ใช้ต่อได้ ดูภาคผนวก ก ในเอกสาร PDF

## ใช้กับโปรเจกต์แบบไหน

- Backend NestJS (หรือ Express) ที่ใช้ Prisma ORM กับ PostgreSQL (MySQL, MongoDB, Supabase ดูภาคผนวก ก)
- เนื้อหาเขียนตาม Prisma 7 และมีหมายเหตุสำหรับ Prisma 5–6 ซึ่งยังพบได้บ่อย
- ใช้ `prisma migrate` (มีโฟลเดอร์ prisma/migrations) หรือเคยใช้แค่ `db push` ก็ได้ (มีวิธีเปลี่ยนในขั้นที่ 3)

## สิ่งที่แก้ในโค้ด (ค้นหาด้วย `grep -rn "\[DEPLOY\]" .`)

| STEP | ทำอะไร |
|---|---|
| B1 | listen ที่ `0.0.0.0` และอ่าน port จาก env |
| B2 | ค่าเชื่อมต่อฐานข้อมูลอ่านจาก env |
| B3 | CORS อ่าน origin จาก env |
| B4 | route ของ API ขึ้นต้นด้วย `/api` |
| B5 | สร้างตารางเองตอนเริ่ม |
| B6 | commit lock file และไม่ commit `.env` |
| H | มี `/api/health` ไว้ตรวจ |

## ไฟล์ที่ copy ไปใช้ (แก้บรรทัดที่มี `[แก้]`)

- `Dockerfile`
- `.dockerignore`
- `.env.example`
- `compose.yaml`

## ทดสอบในเครื่อง

```bash
docker compose up --build        # backend + PostgreSQL
# อีกหน้าต่าง
curl http://localhost:3000/api/health/db
docker compose down -v
```

## Push ขึ้น Docker Hub

```bash
docker login -u <user>
docker build --platform linux/amd64 -t <user>/<project>-backend:1.0.0 .
docker push <user>/<project>-backend:1.0.0
```
