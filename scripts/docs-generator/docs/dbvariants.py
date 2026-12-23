"""Database variants (shared container settings + per-stack appendix)."""
from common import *

# ---------------------------------------------------------------- shared container settings
DB = {
    "postgres": dict(
        name="PostgreSQL", image="postgres:17-alpine", port=5432, data="/var/lib/postgresql/data", vol="pgdata",
        dev='''docker run -d --name dev-postgres -p 5432:5432 \\
  -e POSTGRES_USER=app -e POSTGRES_PASSWORD=change-me -e POSTGRES_DB=app_db \\
  postgres:17-alpine''',
        service='''  postgres:
    image: postgres:17-alpine
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: {pw}
      POSTGRES_DB: app_db
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "app", "-d", "app_db"]
      interval: 5s
      retries: 10''',
        svc="postgres", url_dev="postgresql://app:change-me@localhost:5432/app_db", url_dc="postgresql://app:change-me@postgres:5432/app_db",
        tool="pgAdmin หรือ DBeaver"),
    "mysql": dict(
        name="MySQL", image="mysql:8.4", port=3306, data="/var/lib/mysql", vol="mysqldata",
        dev='''docker run -d --name dev-mysql -p 3306:3306 \\
  -e MYSQL_ROOT_PASSWORD=change-me-root \\
  -e MYSQL_DATABASE=app_db -e MYSQL_USER=app -e MYSQL_PASSWORD=change-me \\
  mysql:8.4''',
        service='''  mysql:
    image: mysql:8.4
    environment:
      MYSQL_ROOT_PASSWORD: {rootpw}
      MYSQL_DATABASE: app_db
      MYSQL_USER: app
      MYSQL_PASSWORD: {pw}
    healthcheck:
      # 127.0.0.1 = เช็คผ่าน TCP ได้ผลจริงเมื่อ MySQL พร้อมรับการเชื่อมต่อแล้ว
      test: ["CMD", "mysqladmin", "ping", "-h", "127.0.0.1", "-u", "app", "-p{pw}"]
      interval: 5s
      retries: 20''',
        svc="mysql", url_dev="mysql://app:change-me@localhost:3306/app_db", url_dc="mysql://app:change-me@mysql:3306/app_db",
        tool="MySQL Workbench หรือ DBeaver"),
    "mongo": dict(
        name="MongoDB", image="mongo:8", port=27017, data="/data/db", vol="mongodata",
        dev='''docker run -d --name dev-mongo -p 27017:27017 mongo:8''',
        service='''  mongo:
    image: mongo:8                     # ให้ตรงกับ version ที่ใช้ตอน dev (7 หรือ 8)
    healthcheck:
      test: ["CMD", "mongosh", "--quiet", "--eval", "db.adminCommand('ping')"]
      interval: 5s
      retries: 10''',
        svc="mongo", url_dev="mongodb://localhost:27017/app_db", url_dc="mongodb://mongo:27017/app_db",
        tool="MongoDB Compass"),
}


def compose_test(db, port, env_lines):
    d = DB[db]
    svc = d["service"].format(pw="change-me", rootpw="change-me-root")
    svc = svc.replace("    healthcheck:", f"""    volumes:
      - {d['vol']}:{d['data']}     # เก็บข้อมูลไว้นอก container
    healthcheck:""", 1)
    return f"""services:
{svc}

  backend:
    build: .
    environment:
{env_lines}
    ports:
      - "{port}:{port}"
    depends_on:
      {d['svc']}:
        condition: service_healthy

volumes:
  {d['vol']}:"""


def compose_server(db, port, env_lines):
    d = DB[db]
    svc = d["service"].format(pw="${DB_PASSWORD}", rootpw="${DB_ROOT_PASSWORD}")
    if db == "mongo":
        svc = svc.replace("    healthcheck:", """    environment:
      MONGO_INITDB_ROOT_USERNAME: app
      MONGO_INITDB_ROOT_PASSWORD: ${DB_PASSWORD}
    healthcheck:""")
    svc = svc.replace("    healthcheck:", f"""    restart: unless-stopped
    volumes:
      - {d['vol']}:{d['data']}     # ข้อมูลอยู่ถาวรแม้ลบ container
    healthcheck:""", 1)
    return f"""services:
{svc}

  backend:
    image: <user>/<project>-backend:1.0.0
    restart: unless-stopped
    environment:
{env_lines}
    depends_on:
      {d['svc']}:
        condition: service_healthy

volumes:
  {d['vol']}:"""


SHARED_TABLE = table(["", "PostgreSQL", "MySQL", "MongoDB"], [
    ["image ทางการ", c("postgres:17-alpine"), c("mysql:8.4"), c("mongo:8")],
    ["port", "5432", "3306", "27017"],
    ["ชื่อ service ใน compose (= host)", c("postgres"), c("mysql"), c("mongo")],
    ["env ของ image", c("POSTGRES_USER") + ", " + c("POSTGRES_PASSWORD") + ", " + c("POSTGRES_DB"),
     c("MYSQL_ROOT_PASSWORD") + ", " + c("MYSQL_DATABASE") + ", " + c("MYSQL_USER") + ", " + c("MYSQL_PASSWORD"),
     c("MONGO_INITDB_ROOT_USERNAME") + ", " + c("MONGO_INITDB_ROOT_PASSWORD") + " (ไม่ตั้ง = ไม่มีรหัส ใช้ได้เฉพาะตอน dev)"],
    ["URL ใน compose", c("postgresql://app:<รหัส>@postgres:5432/app_db"), c("mysql://app:<รหัส>@mysql:3306/app_db"),
     c("mongodb://app:<รหัส>@mongo:27017/app_db?authSource=admin")],
    ["โฟลเดอร์ข้อมูล (volume)", c("/var/lib/postgresql/data"), c("/var/lib/mysql"), c("/data/db")],
    ["B5 สร้างตาราง", "ต้องทำ (synchronize / migrate / AutoMigrate)", "ต้องทำ (เหมือน PostgreSQL)", "ไม่ต้อง: collection ถูกสร้างเมื่อบันทึกครั้งแรก (แต่ index ต้องสร้างเอง)"],
    ["โปรแกรมดูข้อมูล", "pgAdmin, DBeaver", "MySQL Workbench, DBeaver", "MongoDB Compass"],
], ["20%", "26%", "27%", "27%"])

SUPABASE_NOTE = (ul([
    "ไม่ต้องมี service ฐานข้อมูลใน compose ตั้งแค่ env ของ backend เป็น connection string ของ Supabase (Project Settings → Database → Connection string)",
    "ใช้ connection string แบบ <b>Session pooler</b> (port 5432) เพราะแบบ Direct connection ใช้ IPv6 ซึ่ง Docker และ server ส่วนใหญ่ต่อไม่ได้",
    "ต่อท้ายด้วย " + c("?sslmode=require") + " (Supabase บังคับ SSL) และรหัสผ่านที่มีอักขระพิเศษต้อง URL-encode (เช่น " + c("@") + " → " + c("%40") + ")",
    "server ต้องออกอินเทอร์เน็ตได้ และแผนฟรีของ Supabase อาจหยุดโปรเจกต์ชั่วคราวเมื่อไม่มีการใช้งาน ให้เช็คก่อนวันนำเสนอ",
]))


def appendix_db(s):
    v = s.get("db_variants")
    if not v:
        return ""
    port = s["meta"][1][1]
    out = f"""
<h2 class="pb">ภาคผนวก ก: ใช้ฐานข้อมูลแบบอื่น (MySQL / MongoDB / Supabase{' / SQLite' if 'sqlite' in v else ''})</h2>
<p>ตัวอย่างหลักของเอกสารใช้ PostgreSQL ถ้าโปรเจกต์ใช้ฐานข้อมูลอื่น <b>ใช้ต่อได้เลยไม่ต้องย้าย</b> หลักการ B1–B6 เหมือนเดิมทุกข้อ ต่างกันแค่ 4 จุด: คำสั่งเปิดฐานข้อมูลตอน dev (ขั้นที่ 2), โค้ดเชื่อมต่อ (B2/B5), service ใน compose.yaml ที่ใช้ทดสอบ (ขั้นที่ 5) และ compose.yaml บน server (ขั้นที่ 7) หัวข้อนี้รวมทั้ง 4 จุดของแต่ละฐานข้อมูล</p>
<h3>ค่าตั้งค่าของ container ฐานข้อมูล</h3>
{SHARED_TABLE}
"""
    for key, body in v.items():
        if key == "mysql":
            d = DB["mysql"]
            out += f"""
<h3>ก.{list(v).index(key) + 1} MySQL</h3>
{code(d['dev'], 'bash', 'ขั้นที่ 2: เปิด MySQL ในเครื่อง (แทน dev-postgres)')}
{body['code']}
{code(compose_test('mysql', port, body['env_dc']), 'yaml', 'ขั้นที่ 5: compose.yaml สำหรับทดสอบ (แทนไฟล์จากตัวอย่าง)')}
{code(compose_server('mysql', port, body['env_server']), 'yaml', 'ขั้นที่ 7: ใช้แทน service postgres และ backend ใน ~/app/compose.yaml ของ server.pdf (service proxy และ frontend คงเดิม)')}
{code('DB_PASSWORD=<รหัสยาว ๆ>\nDB_ROOT_PASSWORD=<รหัสยาว ๆ อีกตัว>\nCORS_ORIGIN=http://<IP ของ server>:8080', 'bash', 'บรรทัดที่ใช้แทนรหัสผ่านใน ~/app/.env บน server')}
{note('MySQL เปิดครั้งแรกใช้เวลา 20–40 วินาที (สร้างฐานข้อมูลเริ่มต้น) ' + c('depends_on: condition: service_healthy') + ' ทำให้ backend รอจนพร้อม ถ้าไม่ใส่ backend จะ error ' + c('ECONNREFUSED') + ' ตอนเริ่ม', 'warn')}
"""
        elif key == "mongo":
            d = DB["mongo"]
            out += f"""
<h3>ก.{list(v).index(key) + 1} MongoDB</h3>
{code(d['dev'], 'bash', 'ขั้นที่ 2: เปิด MongoDB ในเครื่อง (แทน dev-postgres)')}
{body['code']}
{code(compose_test('mongo', port, body['env_dc']), 'yaml', 'ขั้นที่ 5: compose.yaml สำหรับทดสอบ (แทนไฟล์จากตัวอย่าง)')}
{code(compose_server('mongo', port, body['env_server']), 'yaml', 'ขั้นที่ 7: ใช้แทน service postgres และ backend ใน ~/app/compose.yaml ของ server.pdf (service proxy และ frontend คงเดิม)')}
{code('DB_PASSWORD=<รหัสยาว ๆ>\nCORS_ORIGIN=http://<IP ของ server>:8080', 'bash', 'บรรทัดที่ใช้แทนรหัสผ่านใน ~/app/.env บน server')}
{note('บน server ต้องตั้งรหัสผ่าน (' + c('MONGO_INITDB_ROOT_USERNAME') + ' / ' + c('PASSWORD') + ') และ URL ต้องมี ' + c('?authSource=admin') + ' ห้ามเปิด port 27017 ออกอินเทอร์เน็ต (ไม่ต้องใส่ ' + c('ports:') + ' ให้ service mongo) MongoDB ที่ไม่มีรหัสผ่านถูกเจาะได้ง่ายมาก', 'warn')}
"""
        elif key == "supabase":
            out += f"""
<h3>ก.{list(v).index(key) + 1} Supabase (PostgreSQL ภายนอก)</h3>
<p>Supabase คือ PostgreSQL ที่อยู่บน cloud โค้ดเหมือนตัวอย่าง PostgreSQL ทุกอย่าง ต่างกันแค่ค่าของ env</p>
{SUPABASE_NOTE}
{body['code']}
{code(body['compose'], 'yaml', 'compose.yaml สำหรับทดสอบในเครื่อง ไม่มี service ฐานข้อมูล (บน server: ลบ service postgres ใน server.pdf แล้วใช้ env_file: .env ใน service backend)')}
{code(body['env'], 'bash', '.env (ในเครื่องและบน server, ห้าม commit)')}
"""
        elif key == "sqlite":
            out += f"""
<h3>ก.{list(v).index(key) + 1} SQLite</h3>
{body['code']}
"""
    return out
