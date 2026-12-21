# Nuxt (SSR)

Nuxt 3 / 4, Vue 3, SSR (รันเป็น Node server)

image ที่ได้: **node:24-alpine** | port ใน container: **3000** | ขนาด image ตัวอย่าง: **241 MB** | URL ของ API: **ตั้งตอนรัน**

> โฟลเดอร์นี้เป็น**ตัวอย่างอ้างอิง**ที่แก้ครบแล้ว งานจริงคือทำกับโปรเจกต์ของทีมตัวเอง: ดูเทียบ และ copy ไฟล์ Docker ไปใช้

**ขั้นตอนเต็มสำหรับคนที่ไม่เคยทำ: [`docs/frontend-nuxt.pdf`](../../../docs/frontend-nuxt.pdf)** (Windows ให้รันทุกคำสั่งใน Git Bash)

## ใช้กับโปรเจกต์แบบไหน

- Frontend ที่สร้างด้วย Nuxt 3 หรือ Nuxt 4 แบบ SSR (รันเป็น Node server)
- ใช้ร่วมกับ Nuxt UI, @nuxtjs/tailwindcss, Pinia ได้
- ถ้าใช้ `nuxt generate` (static ล้วน) ใช้ Dockerfile แบบ Vue + Vite ได้ แค่เปลี่ยน `dist` เป็น `.output/public`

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
docker build --platform linux/amd64 -t <user>/<project>-frontend:1.0.0 .
docker push <user>/<project>-frontend:1.0.0
```
