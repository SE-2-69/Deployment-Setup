import pg from "pg";

// [DEPLOY] STEP B2: เชื่อมฐานข้อมูลจาก env DATABASE_URL ห้ามเขียน host/user/password ตายตัว
//   ในเครื่อง:  postgresql://postgres:postgres@localhost:5432/app_db
//   ใน Docker: postgresql://app:<password>@postgres:5432/app_db
// (ถ้าใช้ MySQL + mysql2 ดู README หัวข้อ "ใช้ MySQL")
export const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });

// [DEPLOY] STEP B5: สร้างตารางเองตอนเริ่ม (ฐานข้อมูลบน server เริ่มจากว่าง)
export async function migrate() {
  await pool.query(`
    CREATE TABLE IF NOT EXISTS items (
      id   SERIAL PRIMARY KEY,
      name TEXT NOT NULL
    )
  `);
}
