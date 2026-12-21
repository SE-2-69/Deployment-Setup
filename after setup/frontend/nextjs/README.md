# Next.js (standalone)

Next.js 13 ขึ้นไป (App / Pages Router), React, Node server

image ที่ได้: **node:24-alpine** | port ใน container: **3000** | ขนาด image ตัวอย่าง: **351 MB** | URL ของ API: **ตั้งตอน build**

> โฟลเดอร์นี้เป็น**ตัวอย่างอ้างอิง**ที่แก้ครบแล้ว งานจริงคือทำกับโปรเจกต์ของทีมตัวเอง: ดูเทียบ และ copy ไฟล์ Docker ไปใช้

**ขั้นตอนเต็มสำหรับคนที่ไม่เคยทำ: [`docs/frontend-nextjs.pdf`](../../../docs/frontend-nextjs.pdf)** (Windows ให้รันทุกคำสั่งใน Git Bash)

## ใช้กับโปรเจกต์แบบไหน

- Frontend ที่สร้างด้วย Next.js 13 ขึ้นไป ทั้ง App Router และ Pages Router
- JavaScript หรือ TypeScript และใช้ Tailwind CSS หรือ library อื่นได้
- รันเป็น Node server ด้วย output แบบ standalone

## สิ่งที่แก้ในโค้ด (ค้นหาด้วย `grep -rn "\[DEPLOY\]" .`)

| STEP | ทำอะไร |
|---|---|
| F1 | URL ของ API อ่านจาก env หรือ config.js |
| F2 | ตั้งค่า build สำหรับ production ของ framework |
| F3 | router ทำงานเมื่อกด refresh (nginx `try_files`) |

## ไฟล์ที่ copy ไปใช้ (แก้บรรทัดที่มี `[แก้]`)

- `Dockerfile`
- `.dockerignore`
- `.env.example`

## ทดสอบในเครื่อง

```bash
docker build -t myapp-frontend:test .
docker run --rm -p 8081:3000 myapp-frontend:test   # เปิด http://localhost:8081
```

## Push ขึ้น Docker Hub

```bash
docker login -u <user>
docker build --platform linux/amd64 --build-arg NEXT_PUBLIC_API_URL=https://<DOMAIN> -t <user>/<project>-frontend:1.0.0 .
docker push <user>/<project>-frontend:1.0.0
```
