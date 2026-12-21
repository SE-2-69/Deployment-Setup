# ============================================================
# Backend: Go (Gin / Echo / net/http + GORM หรือ pgx)
# ขั้นที่ 1 compile เป็นไฟล์เดียว → ขั้นที่ 2 ใส่ไฟล์นั้นใน image เปล่า (~20 MB)
# รูปแบบ: multi-stage build (2 ขั้น) ดูหัวข้อ [STAGE 1/2] และ [STAGE 2/2] ด้านล่าง
# ============================================================

# ============================================================
# [STAGE 1/2] ขั้นที่ 1: BUILD   (ตั้งชื่อขั้นนี้ว่า "build" ด้วย AS build)
# มีของครบสำหรับ build: Go compiler + source code + module ทั้งหมด
# งานของขั้นนี้: compile โค้ดเป็นไฟล์โปรแกรมไฟล์เดียว
# ทุกอย่างในขั้นนี้จะถูกทิ้ง ไม่อยู่ใน image สุดท้าย
# ============================================================
# [แก้] ให้ตรงกับบรรทัด "go 1.xx" ใน go.mod (เลข major.minor เช่น 1.26)
FROM golang:1.26-alpine AS build
WORKDIR /src

# 1.1) ดาวน์โหลด module ตาม go.mod / go.sum (แยก layer เพื่อใช้ cache)
COPY go.mod go.sum ./
RUN go mod download

# 1.2) compile
COPY . .
# CGO_ENABLED=0 = ได้ไฟล์ static ไม่ต้องพึ่ง libc → รันบน image distroless ได้
# [แก้] ./cmd/server = โฟลเดอร์ที่มี func main() (ถ้า main.go อยู่ที่ root ใช้ . แทน)
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/app ./cmd/server

# ============================================================
# [STAGE 2/2] ขั้นที่ 2: RUN   (image สุดท้าย ที่จะ push และรันบน server)
# เริ่มจาก image ใหม่ที่สะอาด ของจากขั้นที่ 1 ไม่ติดมาเอง
# ต้องหยิบมาเองทีละอย่างด้วย COPY --from=build
# ใน image นี้มีแค่: image เปล่า (distroless) + ไฟล์โปรแกรมที่ compile แล้ว 1 ไฟล์
# (ไม่มี Go compiler, ไม่มี source code)
# ============================================================
# distroless/static: มีแค่ไฟล์ที่จำเป็น (CA certificates, timezone) ไม่มี shell
FROM gcr.io/distroless/static-debian12:nonroot
# COPY --from=build = หยิบไฟล์ที่ได้จากขั้นที่ 1 มาใส่ขั้นที่ 2
COPY --from=build /out/app /app
ENV GIN_MODE=release \
    SERVER_PORT=8080
EXPOSE 8080
ENTRYPOINT ["/app"]
