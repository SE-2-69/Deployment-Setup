"""Step 3 sub-section: create .env.example and .env / .env.local."""
from common import *


def env_stages(name):
    return table(["ตอนไหน", "ค่า env มาจากไหน", "host ของฐานข้อมูล / API"], [
        ["รันในเครื่อง (ขั้นที่ 3)", "ไฟล์ " + c(name) + " ในโฟลเดอร์โปรเจกต์ (ไม่ commit)", c("localhost")],
        ["ทดสอบใน Docker (ขั้นที่ 5)", "ส่วน " + c("environment:") + " ใน " + c("compose.yaml") + " หรือ " + c("-e") + " / " + c("--build-arg") + " (ไฟล์ .env ไม่ถูก copy เข้า image)", "ชื่อ service เช่น " + c("postgres")],
        ["บน server (ขั้นที่ 7)", "ไฟล์ " + c(".env") + " ข้าง compose.yaml บน server (ค่าจริง ไม่ commit)", "ชื่อ service / โดเมนจริง"],
    ], ["26%", "50%", "24%"])


def env_section(s):
    name = s.get("env_name")
    if not name:
        return ""
    who = {".env": "โปรแกรมหรือคำสั่งรันในขั้นตรวจด้านล่างจะอ่านไฟล์นี้",
           ".env.local": "framework (Vite / Next.js) อ่านเองตอน dev และ build"}[name]
    cmds = "\n".join([
        "# 1) หาว่าโค้ดใช้ตัวแปรอะไรบ้าง",
        s["env_grep"],
        "",
        "# 2) copy .env.example จากตัวอย่าง แล้วแก้ให้มีตัวแปรครบตามข้อ 1",
        'EX="../Deployment-Setup/after setup/' + s["folder"] + '"',
        'cp "$EX/.env.example" .',
        "",
        "# 3) สร้างไฟล์ที่ใช้จริงจาก .env.example แล้วแก้ค่าให้ตรงกับเครื่อง (เปิดด้วย VS Code)",
        "cp .env.example " + name,
        "",
        "# 4) ตรวจว่า git ไม่เก็บไฟล์นี้ (ต้องแสดงชื่อไฟล์ออกมา)",
        "git check-ignore " + name,
    ])
    return (
        h3("ENV", "สร้างไฟล์ .env.example และ " + name, "b")
        + "<p>ค่าที่ย้ายออกจากโค้ดในหัวข้อก่อนหน้าต้องมีที่เก็บ ใช้ 2 ไฟล์ที่ root ของ " + s["side_name"] + ":</p>"
        + table(["ไฟล์", "เก็บอะไร", "commit ไหม"], [
            [c(".env.example"), "รายชื่อตัวแปรทุกตัวที่โปรเจกต์ใช้ พร้อมค่าตัวอย่างสำหรับ dev (ไม่ใส่รหัสจริง) เป็นเอกสารให้คนในทีมรู้ว่าต้องตั้งอะไร", "<b>commit</b>"],
            [c(name), "ค่าที่ใช้จริงในเครื่องเรา " + who, "<b>ห้าม commit</b>"],
        ], ["18%", "64%", "18%"])
        + code(cmds, "bash")
        + file_block(s["folder"], ".env.example", ".env.example ของตัวอย่าง (แก้ชื่อและค่าให้ตรงกับโปรเจกต์ของทีม)")
        + note("ถ้า " + c("git check-ignore " + name) + " ไม่แสดงอะไร แปลว่า git จะเก็บไฟล์นี้ ให้เพิ่มบรรทัด " + c(name) + " (และ " + c(".env.*") + ", " + c("!.env.example") + ") ใน " + c(".gitignore")
               + " ถ้าเคย commit ไปแล้ว ใช้ " + c("git rm --cached " + name) + " และเปลี่ยนรหัสที่หลุด", "warn")
        + "<p>ค่า env ในแต่ละขั้นมาจากคนละที่ และค่าเดียวกันอาจต่างกันได้ (โดยเฉพาะ host):</p>"
        + env_stages(name)
        + ul(["เขียนแบบ " + c("KEY=value") + " บรรทัดละตัว ไม่ต้องมีเว้นวรรครอบ " + c("=") + " และไม่ต้องใส่ " + c("export"),
              "ค่าที่มีเว้นวรรคหรือ " + c("#") + ' ให้ครอบด้วย " " เช่น ' + c('APP_NAME="My Shop"'),
              "แก้ " + c(name) + " แล้วต้องรันโปรแกรมใหม่ (frontend แบบ Vite / Next.js ต้อง build ใหม่) ค่าจึงจะเปลี่ยน"])
    )
