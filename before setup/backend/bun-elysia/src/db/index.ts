import { drizzle } from "drizzle-orm/node-postgres";
import { Pool } from "pg";

export const pool = new Pool({
  host: "localhost",
  port: 5432,
  user: "app",
  password: "change-me",
  database: "app_db",
});
export const db = drizzle(pool);
