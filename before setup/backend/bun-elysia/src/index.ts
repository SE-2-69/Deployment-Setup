import { cors } from "@elysiajs/cors";
import { asc, sql } from "drizzle-orm";
import { Elysia, t } from "elysia";
import { db } from "./db";
import { items } from "./db/schema";

const app = new Elysia()
  .use(cors())
  .get("/health", () => ({ status: "ok" }))
  .get("/health/db", async () => {
    await db.execute(sql`SELECT 1`);
    return { status: "ok", database: "connected" };
  })
  .get("/items", () => db.select().from(items).orderBy(asc(items.id)))
  .post("/items", async ({ body }) => (await db.insert(items).values({ name: body.name }).returning())[0], {
    body: t.Object({ name: t.String() }),
  })
  .listen(3000);

console.log(`API listening on http://localhost:${app.server?.port}`);
