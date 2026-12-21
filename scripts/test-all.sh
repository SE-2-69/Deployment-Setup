#!/usr/bin/env bash
# ------------------------------------------------------------
# ทดสอบว่า Dockerfile ของทุกตัวอย่าง build และรันได้จริง
# รันบนเครื่องที่มี Docker (เช่น server หรือ Mac ที่ติดตั้ง Docker Desktop):
#   ./scripts/test-all.sh            ทดสอบทั้งหมด
#   ./scripts/test-all.sh golang     ทดสอบเฉพาะโฟลเดอร์ที่ชื่อมีคำนี้
# ทดสอบโปรเจกต์ในโฟลเดอร์ "after setup/" (เวอร์ชันที่แก้แล้ว)
# ------------------------------------------------------------
set -uo pipefail
cd "$(dirname "$0")/.."
FILTER=${1:-}
BASE="after setup"
PASS=(); FAIL=()

wait_for() { # url
  for _ in $(seq 1 60); do curl -fsS "$1" >/dev/null 2>&1 && return 0; sleep 2; done
  return 1
}

# ---------- frontend: build image → run → GET / ----------
for dir in "$BASE"/frontend/*/; do
  name=$(basename "$dir"); [[ -n "$FILTER" && "$name" != *"$FILTER"* ]] && continue
  port=80; [[ "$name" == nuxt || "$name" == nextjs ]] && port=3000
  echo "=== frontend/$name"
  if docker build -t "deploy-setup/$name:test" "$dir" >"/tmp/build-$name.log" 2>&1 || { tail -30 "/tmp/build-$name.log"; false; } &&
     docker run -d --rm --name "t-$name" -p 18080:$port -e API_BASE_URL=http://example.com "deploy-setup/$name:test" >/dev/null &&
     wait_for http://localhost:18080/; then PASS+=("frontend/$name"); else FAIL+=("frontend/$name"); fi
  docker rm -f "t-$name" >/dev/null 2>&1
done

# ---------- backend: docker compose up → GET health ----------
for dir in "$BASE"/backend/*/; do
  name=$(basename "$dir"); [[ -n "$FILTER" && "$name" != *"$FILTER"* ]] && continue
  case "$name" in
    golang|spring-boot) port=8080 ;; bun-elysia) port=4000 ;; *) port=3000 ;;
  esac
  path=/api/health/db; [[ "$name" == spring-boot ]] && path=/api/actuator/health
  # ตัวอย่าง Go ยังไม่มี go.sum → สร้างก่อน (โปรเจกต์จริงมีอยู่แล้ว)
  if [[ "$name" == golang && ! -f "$dir/go.sum" ]]; then
    docker run --rm -v "$PWD/${dir%/}":/src -w /src golang:1.26-alpine go mod tidy
  fi
  echo "=== backend/$name"
  if (cd "$dir" && docker compose -p "t-$name" up -d --build >/dev/null) && wait_for "http://localhost:$port$path"; then
    if curl -fsS -X POST -H 'Content-Type: application/json' -d '{"name":"test"}' "http://localhost:$port/api/items" >/dev/null; then
      # ทดสอบ volume: ลบ container (เก็บ volume) แล้วสร้างใหม่ ข้อมูล "test" ต้องยังอยู่
      (cd "$dir" && docker compose -p "t-$name" down >/dev/null 2>&1 && docker compose -p "t-$name" up -d >/dev/null 2>&1)
      if wait_for "http://localhost:$port$path" && curl -fsS "http://localhost:$port/api/items" | grep -q '"test"'; then
        PASS+=("backend/$name")
      else
        FAIL+=("backend/$name (ข้อมูลหายหลังสร้าง container ใหม่)")
      fi
    else
      FAIL+=("backend/$name (POST /api/items)")
    fi
  else
    FAIL+=("backend/$name"); (cd "$dir" && docker compose -p "t-$name" logs --tail 30)
  fi
  (cd "$dir" && docker compose -p "t-$name" down -v >/dev/null 2>&1)
done

echo; echo "ผ่าน: ${PASS[*]:-(ไม่มี)}"; echo "ไม่ผ่าน: ${FAIL[*]:-(ไม่มี)}"
[ ${#FAIL[@]} -eq 0 ]
