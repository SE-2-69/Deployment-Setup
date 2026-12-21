import { drizzle } from "drizzle-orm/node-postgres";
import { migrate } from "drizzle-orm/node-postgres/migrator";
import { Pool } from "pg";

// [DEPLOY] STEP B2: เชื่อมฐานข้อมูลจาก env DATABASE_URL ห้ามเขียน host/password ตายตัว
export const pool = new Pool({ connectionString: process.env.DATABASE_URL });
export const db = drizzle(pool);

// [DEPLOY] STEP B5: รัน migration (ไฟล์ SQL ในโฟลเดอร์ drizzle/ ที่ได้จาก `bun run db:generate`)
// ก่อนเปิด server ทุกครั้ง ฐานข้อมูลว่างบน server จะได้มีตาราง
export async function runMigrations() {
  await migrate(db, { migrationsFolder: "./drizzle" });
}
