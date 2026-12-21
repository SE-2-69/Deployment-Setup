# ============================================================
# Backend: Go (Gin / Echo / net/http + GORM หรือ pgx)
# ขั้นที่ 1 compile เป็นไฟล์เดียว → ขั้นที่ 2 ใส่ไฟล์นั้นใน image เปล่า (~20 MB)
# ============================================================
# [แก้] ให้ตรงกับบรรทัด "go 1.xx" ใน go.mod (เลข major.minor เช่น 1.26)
FROM golang:1.26-alpine AS build
WORKDIR /src

# 1) ดาวน์โหลด module ตาม go.mod / go.sum (แยก layer เพื่อใช้ cache)
COPY go.mod go.sum ./
RUN go mod download

# 2) compile
COPY . .
# CGO_ENABLED=0 = ได้ไฟล์ static ไม่ต้องพึ่ง libc → รันบน image distroless ได้
# [แก้] ./cmd/server = โฟลเดอร์ที่มี func main() (ถ้า main.go อยู่ที่ root ใช้ . แทน)
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/app ./cmd/server

# ------------------------------------------------------------
# distroless/static: มีแค่ไฟล์ที่จำเป็น (CA certificates, timezone) ไม่มี shell
FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/app /app
ENV GIN_MODE=release \
    SERVER_PORT=8080
EXPOSE 8080
ENTRYPOINT ["/app"]
