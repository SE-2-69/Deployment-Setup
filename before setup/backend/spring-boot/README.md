# Spring Boot + JPA (ก่อนแก้)

โปรเจกต์ตั้งต้นที่ **ยังไม่ได้เตรียมสำหรับ Docker** สร้างด้วยคำสั่ง official ของ framework แล้วเพิ่มโค้ดตัวอย่าง ใช้ฝึกแก้ตามเอกสาร [`docs/backend-spring-boot.pdf`](../../../docs/backend-spring-boot.pdf) ตั้งแต่ขั้นที่ 2

เมื่อแก้เสร็จ เทียบกับเวอร์ชันที่แก้แล้ว:

```bash
# รันจาก root ของ Deployment-Setup
diff -ru --exclude=node_modules "before setup/backend/spring-boot" "after setup/backend/spring-boot"
```

ฐานข้อมูลสำหรับรันในเครื่อง (ค่าที่เขียนไว้ในโค้ด: user `app`, password `change-me`, database `app_db`):

```bash
docker run -d --name dev-postgres -p 5432:5432 \
  -e POSTGRES_USER=app -e POSTGRES_PASSWORD=change-me -e POSTGRES_DB=app_db \
  postgres:17-alpine
```
