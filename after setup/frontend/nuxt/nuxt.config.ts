// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: true },

  // [DEPLOY] STEP F1: URL ของ API อ่านจาก runtimeConfig
  // ค่าในไฟล์นี้เป็นค่าเริ่มต้น และถูก "ทับตอนรัน container" ด้วย env:
  //   NUXT_PUBLIC_API_BASE   → runtimeConfig.public.apiBase  (browser + server ใช้)
  //   NUXT_API_BASE_SERVER   → runtimeConfig.apiBaseServer   (เฉพาะฝั่ง server/SSR)
  // ข้อดีของ Nuxt: เปลี่ยน URL ได้โดยไม่ต้อง build image ใหม่
  runtimeConfig: {
    apiBaseServer: '',
    public: {
      apiBase: 'http://localhost:3000',
    },
  },

  // [DEPLOY] ถ้าเว็บอยู่ใต้ path ย่อย ให้ตั้ง NUXT_APP_BASE_URL=/<PROJECT>/ ตอน build
  // app: { baseURL: '/' },
})
