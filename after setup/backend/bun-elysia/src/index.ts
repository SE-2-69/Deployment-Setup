import { cors } from "@elysiajs/cors";
import { asc, sql } from "drizzle-orm";
import { Elysia, t } from "elysia";
import { db, runMigrations } from "./db";
import { items } from "./db/schema";

await runMigrations();

// [DEPLOY] STEP B4: ทุก route อยู่ใต้ /api (ใช้ prefix)
const app = new Elysia({ prefix: "/api" })
  // [DEPLOY] STEP B3: CORS อ่านจาก env
  .use(cors({ origin: process.env.CORS_ORIGIN ?? true }))
  .get("/health", () => ({ status: "ok" }))
  .get("/health/db", async () => {
    await db.execute(sql`SELECT 1`);
    return { status: "ok", database: "connected" };
  })
  .get("/items", () => db.select().from(items).orderBy(asc(items.id)))
  .post("/items", async ({ body }) => (await db.insert(items).values({ name: body.name }).returning())[0], {
    body: t.Object({ name: t.String() }),
  });

// [DEPLOY] STEP B1: listen ที่ 0.0.0.0 และอ่าน port จาก env
app.listen({ port: Number(process.env.PORT ?? 4000), hostname: "0.0.0.0" });
console.log(`API listening on :${app.server?.port}`);
