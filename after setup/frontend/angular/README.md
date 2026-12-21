# Angular

Angular 17 ขึ้นไป (standalone หรือ NgModule) → image nginx

image ที่ได้: **nginx:1.27-alpine** | port ใน container: **80** | ขนาด image ตัวอย่าง: **76 MB** | URL ของ API: **ตั้งตอนรัน**

> โฟลเดอร์นี้เป็น**ตัวอย่างอ้างอิง**ที่แก้ครบแล้ว งานจริงคือทำกับโปรเจกต์ของทีมตัวเอง: ดูเทียบ และ copy ไฟล์ Docker ไปใช้

**ขั้นตอนเต็มสำหรับคนที่ไม่เคยทำ: [`docs/frontend-angular.pdf`](../../../docs/frontend-angular.pdf)** (Windows ให้รันทุกคำสั่งใน Git Bash)

## ใช้กับโปรเจกต์แบบไหน

- Frontend ที่สร้างด้วย Angular 17 ขึ้นไป (builder `@angular/build:application`)
- ใช้ standalone components หรือ NgModule ก็ได้
- ต้องการเปลี่ยน URL ของ API ตอนรัน container โดยไม่ต้อง build ใหม่

## สิ่งที่แก้ในโค้ด (ค้นหาด้วย `grep -rn "\[DEPLOY\]" .`)

| STEP | ทำอะไร |
|---|---|
| F1 | URL ของ API อ่านจาก env หรือ config.js |
| F2 | ตั้งค่า build สำหรับ production ของ framework |
| F3 | router ทำงานเมื่อกด refresh (nginx `try_files`) |

## ไฟล์ที่ copy ไปใช้ (แก้บรรทัดที่มี `[แก้]`)

- `Dockerfile`
- `nginx.conf`
- `docker/40-runtime-config.sh`
- `.dockerignore`

## ทดสอบในเครื่อง

```bash
docker build -t myapp-frontend:test .
docker run --rm -p 8081:80 myapp-frontend:test   # เปิด http://localhost:8081
```

## Push ขึ้น Docker Hub

```bash
docker login -u <user>
docker build --platform linux/amd64 -t <user>/<project>-frontend:1.0.0 .
docker push <user>/<project>-frontend:1.0.0
```
