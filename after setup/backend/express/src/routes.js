import { Router } from "express";
import { pool } from "./db.js";

export const router = Router();

router.get("/health", (_req, res) => res.json({ status: "ok" }));

router.get("/health/db", async (_req, res, next) => {
  try {
    await pool.query("SELECT 1");
    res.json({ status: "ok", database: "connected" });
  } catch (err) {
    next(err);
  }
});

router.get("/items", async (_req, res, next) => {
  try {
    const { rows } = await pool.query("SELECT id, name FROM items ORDER BY id");
    res.json(rows);
  } catch (err) {
    next(err);
  }
});

router.post("/items", async (req, res, next) => {
  try {
    const { rows } = await pool.query("INSERT INTO items(name) VALUES ($1) RETURNING id, name", [req.body.name]);
    res.status(201).json(rows[0]);
  } catch (err) {
    next(err);
  }
});
