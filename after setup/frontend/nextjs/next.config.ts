import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // [DEPLOY] STEP F2: สร้างโฟลเดอร์ .next/standalone ที่มี server + dependency ที่ต้องใช้จริง
  // ทำให้ image เล็กลงมาก (ไม่ต้อง copy node_modules ทั้งหมด)
  output: "standalone",

  // [DEPLOY] ถ้าเว็บอยู่ใต้ path ย่อย (เช่น /my-project) ให้ส่ง NEXT_PUBLIC_BASE_PATH ตอน build
  basePath: process.env.NEXT_PUBLIC_BASE_PATH ?? "",
};

export default nextConfig;
