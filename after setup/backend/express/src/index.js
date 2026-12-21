import cors from "cors";
import express from "express";
import { migrate } from "./db.js";
import { router } from "./routes.js";

const app = express();
app.use(express.json());

// [DEPLOY] STEP B3: CORS อ่านจาก env (ไม่ตั้ง = อนุญาตทุก origin ตอน dev)
app.use(cors({ origin: process.env.CORS_ORIGIN ?? true }));

// [DEPLOY] STEP B4: ทุก route ขึ้นต้นด้วย /api
app.use("/api", router);

app.use((err, _req, res, _next) => {
  console.error(err);
  res.status(500).json({ error: err.message });
});

await migrate();

// [DEPLOY] STEP B1: listen ที่ 0.0.0.0 และอ่าน port จาก env
const port = Number(process.env.PORT ?? 3000);
app.listen(port, "0.0.0.0", () => console.log(`API listening on :${port}`));
