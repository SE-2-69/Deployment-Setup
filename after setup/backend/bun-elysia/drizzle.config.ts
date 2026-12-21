import { defineConfig } from "drizzle-kit";

export default defineConfig({
  schema: "./src/db/schema.ts",
  out: "./drizzle",
  dialect: "postgresql",
  // [DEPLOY] อ่านจาก env เสมอ
  dbCredentials: { url: process.env.DATABASE_URL ?? "" },
});
