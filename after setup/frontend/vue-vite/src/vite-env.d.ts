/// <reference types="vite/client" />

// [DEPLOY] ประกาศชนิดของตัวแปร env ที่ใช้ (TypeScript จะได้ไม่ error)
interface ImportMetaEnv {
  readonly VITE_API_BASE_URL?: string
}
interface ImportMeta {
  readonly env: ImportMetaEnv
}
