# Vue 3 + Vite

Vue 3, Vite, JavaScript / TypeScript, Vue Router, Pinia → image nginx

image ที่ได้: **nginx:1.27-alpine** | port ใน container: **80** | ขนาด image ตัวอย่าง: **76 MB** | URL ของ API: **ตั้งตอน build**

> โฟลเดอร์นี้เป็น**ตัวอย่างอ้างอิง**ที่แก้ครบแล้ว งานจริงคือทำกับโปรเจกต์ของทีมตัวเอง: ดูเทียบ และ copy ไฟล์ Docker ไปใช้

**ขั้นตอนเต็มสำหรับคนที่ไม่เคยทำ: [`docs/frontend-vue-vite.pdf`](../../../docs/frontend-vue-vite.pdf)** (Windows ให้รันทุกคำสั่งใน Git Bash)

## ใช้กับโปรเจกต์แบบไหน

- Frontend ที่สร้างด้วย Vue 3 + Vite ทั้ง JavaScript และ TypeScript
- ใช้ร่วมกับ Vue Router, Pinia, Tailwind CSS, PrimeVue, Chart.js, Axios ได้โดยไม่ต้องตั้งค่าเพิ่ม
- React + Vite ใช้ Dockerfile และ nginx.conf ชุดเดียวกันได้ ต่างกันแค่ไฟล์ที่ตั้ง URL

## สิ่งที่แก้ในโค้ด (ค้นหาด้วย `grep -rn "\[DEPLOY\]" .`)

| STEP | ทำอะไร |
|---|---|
| F1 | URL ของ API อ่านจาก env หรือ config.js |
| F2 | ตั้งค่า build สำหรับ production ของ framework |
| F3 | router ทำงานเมื่อกด refresh (nginx `try_files`) |

## ไฟล์ที่ copy ไปใช้ (แก้บรรทัดที่มี `[แก้]`)

- `Dockerfile`
- `nginx.conf`
- `.dockerignore`
- `.env.example`

## ทดสอบในเครื่อง

```bash
docker build -t myapp-frontend:test .
docker run --rm -p 8081:80 myapp-frontend:test   # เปิด http://localhost:8081
```

## Push ขึ้น Docker Hub

```bash
docker login -u <user>
docker build --platform linux/amd64 --build-arg VITE_API_BASE_URL=https://<DOMAIN> -t <user>/<project>-frontend:1.0.0 .
docker push <user>/<project>-frontend:1.0.0
```
