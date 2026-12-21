-- สร้างตารางเองด้วยมือก่อนรัน (เช่นผ่าน pgAdmin หรือ psql)
CREATE TABLE IF NOT EXISTS items (
  id   SERIAL PRIMARY KEY,
  name TEXT NOT NULL
);
