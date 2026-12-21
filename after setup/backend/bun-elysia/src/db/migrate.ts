// รัน migration อย่างเดียว: bun run db:migrate
import { pool, runMigrations } from "./index";

await runMigrations();
await pool.end();
console.log("migrations applied");
