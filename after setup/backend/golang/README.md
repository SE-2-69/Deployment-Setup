# Go (Gin / Echo / net/http)

Go 1.22 ขึ้นไป, Gin, Echo, net/http, GORM หรือ pgx, PostgreSQL

image ที่ได้: **distroless/static** | port ใน container: **8080** | ขนาด image ตัวอย่าง: **39 MB** | คำสั่งเริ่ม: **/app (ไฟล์เดียว)**

> โฟลเดอร์นี้เป็น**ตัวอย่างอ้างอิง**ที่แก้ครบแล้ว งานจริงคือทำกับโปรเจกต์ของทีมตัวเอง: ดูเทียบ และ copy ไฟล์ Docker ไปใช้

**ขั้นตอนเต็มสำหรับคนที่ไม่เคยทำ: [`docs/backend-golang.pdf`](../../../docs/backend-golang.pdf)** (Windows ให้รันทุกคำสั่งใน Git Bash)

ตัวอย่างใช้ PostgreSQL ถ้าโปรเจกต์ใช้ MySQL, MongoDB, Supabase, SQLite ใช้ต่อได้ ดูภาคผนวก ก ในเอกสาร PDF

## ใช้กับโปรเจกต์แบบไหน

- Backend ที่เขียนด้วย Go ทุก framework เช่น Gin, Echo, Fiber, Chi, net/http
- ใช้ GORM, pgx หรือ database/sql กับ PostgreSQL
- ใช้ MySQL, MongoDB, Supabase หรือ SQLite ก็ได้ ดูภาคผนวก ก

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
curl http://localhost:8080/api/health/db
docker compose down -v
```

## Push ขึ้น Docker Hub

```bash
docker login -u <user>
docker build --platform linux/amd64 -t <user>/<project>-backend:1.0.0 .
docker push <user>/<project>-backend:1.0.0
```
