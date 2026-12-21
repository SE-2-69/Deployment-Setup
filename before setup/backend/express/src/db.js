import pg from "pg";

export const pool = new pg.Pool({
  host: "localhost",
  port: 5432,
  user: "app",
  password: "change-me",
  database: "app_db",
});
