#!/usr/bin/env bash
# ------------------------------------------------------------
# build image แล้ว push ขึ้น registry ในคำสั่งเดียว
#
# ใช้:   ./scripts/build-push.sh <โฟลเดอร์ที่มี Dockerfile> <ชื่อ image> [tag] [--build-arg KEY=VALUE ...]
# ตัวอย่าง:
#   ./scripts/build-push.sh ./backend  docker.io/myuser/shop-backend 1.0.0
#   ./scripts/build-push.sh ./frontend ghcr.io/myuser/shop-frontend 1.0.0 \
#       --build-arg VITE_API_BASE_URL=https://shop.example.com
#
# - ได้ 2 tag: <tag> และ latest
# - build เป็น linux/amd64 (server ส่วนใหญ่) แม้จะ build บน Mac M1/M2/M3
#   ต้องการทั้ง Intel และ ARM: PLATFORMS=linux/amd64,linux/arm64 ./scripts/build-push.sh ...
# - ต้อง docker login ก่อน
# ------------------------------------------------------------
set -euo pipefail

if [ $# -lt 2 ]; then
  sed -n '3,12p' "$0"
  exit 1
fi

CONTEXT=$1
IMAGE=$2
TAG=${3:-$(git -C "$CONTEXT" rev-parse --short HEAD 2>/dev/null || date +%Y%m%d%H%M)}
shift $(( $# >= 3 ? 3 : 2 ))
PLATFORMS=${PLATFORMS:-linux/amd64}

echo "==> build $IMAGE:$TAG ($PLATFORMS) จาก $CONTEXT"
docker buildx build \
  --platform "$PLATFORMS" \
  -t "$IMAGE:$TAG" \
  -t "$IMAGE:latest" \
  "$@" \
  --push \
  "$CONTEXT"

echo "==> push เสร็จ: $IMAGE:$TAG และ $IMAGE:latest"
