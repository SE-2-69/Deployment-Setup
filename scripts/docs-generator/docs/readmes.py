"""Write short README.md for each after-setup / before-setup sample from the stack data."""
import re, sys, html as H
sys.path.insert(0, "/home/claude/gen")
from frontend import FRONTENDS
from backend import BACKENDS

DS = "/home/claude/DS"

def md(s):
    s = re.sub(r"<code>(.*?)</code>", lambda m: "`" + H.unescape(m.group(1)) + "`", s)
    s = re.sub(r"</?b>", "**", s)
    s = re.sub(r"<[^>]+>", "", s)
    return H.unescape(s)

PORT = {"vue-vite": "8081:80", "angular": "8081:80", "static-html": "8081:80", "nuxt": "8081:3000", "nextjs": "8081:3000"}

for s in FRONTENDS + BACKENDS:
    doc = f"docs/{s['kind']}-{s['id']}.pdf"
    fits = "\n".join("- " + md(f) for f in s["fits"])
    files = "\n".join(f"- `{f}`" for f, _ in s["files"])
    if s["kind"] == "backend":
        steps = "| STEP | ทำอะไร |\n|---|---|\n| B1 | listen ที่ `0.0.0.0` และอ่าน port จาก env |\n| B2 | ค่าเชื่อมต่อฐานข้อมูลอ่านจาก env |\n| B3 | CORS อ่าน origin จาก env |\n| B4 | route ของ API ขึ้นต้นด้วย `/api` |\n| B5 | สร้างตารางเองตอนเริ่ม |\n| B6 | commit lock file และไม่ commit `.env` |\n| H | มี `/api/health` ไว้ตรวจ |"
        test = "docker compose up --build        # backend + PostgreSQL\n# อีกหน้าต่าง\ncurl http://localhost:" + s["meta"][1][1] + ("/api/actuator/health" if s["id"] == "spring-boot" else "/api/health/db") + "\ndocker compose down -v"
        barg = ""
    else:
        steps = "| STEP | ทำอะไร |\n|---|---|\n| F1 | URL ของ API อ่านจาก env หรือ config.js |\n| F2 | ตั้งค่า build สำหรับ production ของ framework |\n| F3 | router ทำงานเมื่อกด refresh (nginx `try_files`) |"
        test = f"docker build -t myapp-frontend:test .\ndocker run --rm -p {PORT[s['id']]} myapp-frontend:test   # เปิด http://localhost:8081"
        barg = s.get("push_build_arg", "").replace("\\\n  ", "").strip()
        barg = (barg + " ") if barg else ""
    dbline = ("\n\nตัวอย่างใช้ PostgreSQL ถ้าโปรเจกต์ใช้ " + ", ".join({"mysql": "MySQL", "mongo": "MongoDB", "supabase": "Supabase", "sqlite": "SQLite"}[k] for k in s["db_variants"]) + " ใช้ต่อได้ ดูภาคผนวก ก ในเอกสาร PDF") if s.get("db_variants") else ""
    meta = " | ".join(f"{k}: **{v}**" for k, v in s["meta"])
    after = f"""# {s['title']}

{md(s['subtitle'])}

{meta}

> โฟลเดอร์นี้เป็น**ตัวอย่างอ้างอิง**ที่แก้ครบแล้ว งานจริงคือทำกับโปรเจกต์ของทีมตัวเอง: ดูเทียบ และ copy ไฟล์ Docker ไปใช้

**ขั้นตอนเต็มสำหรับคนที่ไม่เคยทำ: [`{doc}`](../../../{doc})** (Windows ให้รันทุกคำสั่งใน Git Bash){dbline}

## ใช้กับโปรเจกต์แบบไหน

{fits}

## สิ่งที่แก้ในโค้ด (ค้นหาด้วย `grep -rn "\\[DEPLOY\\]" .`)

{steps}

## ไฟล์ที่ copy ไปใช้ (แก้บรรทัดที่มี `[แก้]`)

{files}

## ทดสอบในเครื่อง

```bash
{test}
```

## Push ขึ้น Docker Hub

```bash
docker login -u <user>
docker build --platform linux/amd64 {barg}-t <user>/<project>-{s['kind']}:1.0.0 .
docker push <user>/<project>-{s['kind']}:1.0.0
```
"""
    open(f"{DS}/after setup/{s['folder']}/README.md", "w").write(after)
    before = f"""# {s['title']} (ก่อนแก้)

โปรเจกต์ตั้งต้นที่ **ยังไม่ได้เตรียมสำหรับ Docker** สร้างด้วยคำสั่ง official ของ framework แล้วเพิ่มโค้ดตัวอย่าง ใช้ฝึกแก้ตามเอกสาร [`{doc}`](../../../{doc}) ตั้งแต่ขั้นที่ 2

เมื่อแก้เสร็จ เทียบกับเวอร์ชันที่แก้แล้ว:

```bash
# รันจาก root ของ Deployment-Setup
diff -ru --exclude=node_modules "before setup/{s['folder']}" "after setup/{s['folder']}"
```
""" + ("""
ฐานข้อมูลสำหรับรันในเครื่อง (ค่าที่เขียนไว้ในโค้ด: user `app`, password `change-me`, database `app_db`):

```bash
docker run -d --name dev-postgres -p 5432:5432 \\
  -e POSTGRES_USER=app -e POSTGRES_PASSWORD=change-me -e POSTGRES_DB=app_db \\
  postgres:17-alpine
```
""" if s["kind"] == "backend" else "") + ("""
Prisma อ่าน URL ของฐานข้อมูลจากไฟล์ `.env`: `echo 'DATABASE_URL="postgresql://app:change-me@localhost:5432/app_db"' > .env`
""" if s["id"] == "nestjs-prisma" else "")
    open(f"{DS}/before setup/{s['folder']}/README.md", "w").write(before)
    print("readme", s["folder"])
