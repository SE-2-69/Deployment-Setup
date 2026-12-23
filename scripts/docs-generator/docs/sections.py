"""Sections shared by every stack guide. Each takes the stack dict `s`."""
from common import *
from envsec import env_section

TOC = ["ขั้นที่ 0: เตรียมเครื่องและเปิดโปรเจกต์", "ขั้นที่ 1: ภาพรวมและคำศัพท์", "ขั้นที่ 2: ตรวจโปรเจกต์ก่อนเริ่ม",
       "ขั้นที่ 3: แก้โค้ดที่มีอยู่", "ขั้นที่ 4: เพิ่มไฟล์สำหรับ Docker", "ขั้นที่ 5: build และทดสอบใน Docker",
       "ขั้นที่ 6: นำ image ขึ้น Docker Hub", "ขั้นที่ 7: ดึง image ลง server แล้วรัน", "ภาคผนวก: ฐานข้อมูลแบบอื่น (backend), ปัญหาที่พบบ่อย และ checklist"]


def cover(s):
    kind = "Frontend" if s["kind"] == "frontend" else "Backend"
    meta = "".join(f"<div><b>{k}</b><span>{v}</span></div>" for k, v in s["meta"])
    return f"""
<div class="kicker">Deployment Setup: คู่มือเตรียม {kind} สำหรับ Docker</div>
<h1>{s['title']}</h1>
<div class="sub">{s['subtitle']}</div>
<div class="meta">{meta}</div>
<p class="small">ขนาด image วัดจากโปรเจกต์ตัวอย่างบน Docker Desktop (Mac) โปรเจกต์จริงใหญ่ขึ้นตามจำนวน dependency และไฟล์ที่ใส่ใน image</p>
<h3>ใช้กับโปรเจกต์แบบไหน</h3>
{ul(s['fits'])}
<h3>เนื้อหา</h3>
<ul class="toc">{''.join(f'<li>{t}</li>' for t in TOC)}</ul>
{note('ทำกับ<b>โปรเจกต์ของทีมตัวเอง</b> เอกสารนี้เขียนสำหรับคนที่ไม่เคยใช้ Docker มาก่อน ทำตามทีละขั้นจากบนลงล่าง ทุกขั้นมีหัวข้อ <b>ตรวจ</b> บอกผลที่ควรได้ ถ้ายังไม่ได้ผลตามนั้นอย่าเพิ่งไปขั้นถัดไป', 'ok', 'อ่านก่อนเริ่ม')}
{note(f"โฟลเดอร์ตัวอย่างเป็นแค่<b>ตัวอย่างอ้างอิง</b> ไม่ใช่งานที่ต้องส่ง: {c('Deployment-Setup/after setup/' + s['folder'])} คือโปรเจกต์ตัวอย่างที่แก้ครบแล้ว (ทุกจุดที่แก้มีคอมเมนต์ {c('[DEPLOY]')}) ใช้ดูเทียบและ copy ไฟล์ Docker ไปใส่โปรเจกต์ของทีม "
      f"ส่วน {c('Deployment-Setup/before setup/' + s['folder'])} คือตัวอย่างเดียวกันก่อนแก้ ใช้ลองฝึกได้ถ้าต้องการ (ไม่บังคับ) ทั้งสองชุดสร้างจากคำสั่ง official ของ framework")}
{note('ตัวอย่างในเอกสารใช้ PostgreSQL ถ้าโปรเจกต์ใช้ MySQL, MongoDB, Supabase' + (' หรือ SQLite' if 'sqlite' in s.get('db_variants', {}) else '') + ' <b>ใช้ต่อได้เลย ไม่ต้องย้าย</b> ทำตามเอกสารนี้ตามปกติ แล้วดูค่าที่ต่างกันใน <b>ภาคผนวก ก</b> (คำสั่งเปิดฐานข้อมูล, โค้ดเชื่อมต่อ, compose.yaml ทดสอบ และบน server) ค่าตั้งค่าของแต่ละฐานข้อมูลสรุปอยู่ใน ' + c('docs/database.pdf'), 'warn', 'ใช้ฐานข้อมูลอะไรอยู่') if s['kind'] == 'backend' else ''}
"""


def step0(s):
    tools = [
        ["Docker Desktop",
         "ดาวน์โหลดที่ docker.com/products/docker-desktop ตอนติดตั้งเลือก <b>Use WSL 2</b> ถ้าขึ้นว่ายังไม่มี WSL ให้เปิด PowerShell แบบ <b>Run as administrator</b> พิมพ์ " + c("wsl --install") + " แล้วรีสตาร์ทเครื่อง",
         "ดาวน์โหลดให้ตรงชิป: <b>Apple Silicon</b> (M1–M4) หรือ <b>Intel</b> (ดูที่ Apple menu → About This Mac)",
         c("docker version")],
        ["Git",
         "ติดตั้ง <b>Git for Windows</b> จาก git-scm.com จะได้โปรแกรม <b>Git Bash</b> มาด้วย (ใช้รันคำสั่งในเอกสารนี้)",
         "พิมพ์ " + c("git --version") + " ใน Terminal ถ้ายังไม่มี เครื่องจะเสนอให้ติดตั้งเอง",
         c("git --version")],
    ] + s["tools"] + [
        ["บัญชี Docker Hub", "สมัครฟรีที่ hub.docker.com (จำ <b>username</b> ไว้ ใช้เป็นส่วนหน้าของชื่อ image)", "เหมือน Windows", "เข้าเว็บได้"],
    ]
    root_file = s["root_file"]
    return f"""
<h2 class="pb">ขั้นที่ 0: เตรียมเครื่องและเปิดโปรเจกต์</h2>
<h3>0.1 สิ่งที่ต้องติดตั้ง</h3>
{table(['โปรแกรม', 'Windows', 'Mac', 'ตรวจด้วย'], tools, ['15%', '38%', '30%', '17%'])}
{note('เปิดโปรแกรม Docker Desktop ค้างไว้ทุกครั้งที่ใช้คำสั่ง ' + c('docker') + ' (ดูไอคอนรูปวาฬที่ taskbar / แถบเมนูด้านบน) ' + c('docker version') + ' ต้องแสดงทั้งส่วน <b>Client</b> และ <b>Server</b> ถ้าเห็นแค่ Client หรือขึ้น ' + c('Cannot connect to the Docker daemon') + ' แปลว่ายังไม่ได้เปิด Docker Desktop', 'warn')}
{note('ต้องมีพื้นที่ดิสก์ว่างอย่างน้อย <b>15 GB</b> การ build image ใช้พื้นที่มาก ถ้าดิสก์เต็ม Docker จะค้างหรือ build ไม่ผ่าน (วิธีล้างพื้นที่อยู่ในภาคผนวก)')}

<h3>0.2 ผู้ใช้ Windows: ใช้ Git Bash รันคำสั่ง</h3>
<p>คำสั่งทั้งหมดในเอกสารนี้เขียนแบบ bash ซึ่งใช้ได้ทันทีบน Mac (Terminal) ส่วน Windows ให้ใช้ <b>Git Bash</b> แทน PowerShell หรือ Command Prompt เพราะการตั้งค่า env, การขึ้นบรรทัดใหม่ด้วย {c(chr(92))} และคำสั่ง {c('curl')} ใน PowerShell เขียนต่างกัน</p>
{ul(['เปิด Git Bash: กดปุ่ม Start พิมพ์ <b>Git Bash</b> หรือคลิกขวาในโฟลเดอร์ → <b>Open Git Bash here</b> (Windows 11 ต้องกด Show more options ก่อน)',
     'ใน VS Code: เมนู Terminal → New Terminal แล้วกดลูกศรข้างเครื่องหมาย + เลือก <b>Git Bash</b>',
     'คำสั่งยาวที่ขึ้นบรรทัดใหม่ด้วย ' + c(chr(92)) + ' ให้ copy ทั้งก้อนไปวางได้เลย'])}

<h3>0.3 เปิด Terminal ที่โฟลเดอร์ของ {s['side_name']}</h3>
<p>ทุกคำสั่งในเอกสารนี้ต้องรันที่ <b>โฟลเดอร์ราก (root) ของ {s['side_name']}</b> คือโฟลเดอร์ที่มีไฟล์ {c(root_file)} อยู่</p>
{code(s['cd_example'], 'bash')}
{ul(['ถ้า repo มีทั้ง frontend และ backend ในที่เดียว (เช่นโฟลเดอร์ ' + c('frontend/') + ' กับ ' + c('backend/') + ') ให้ ' + c('cd') + ' เข้าโฟลเดอร์ย่อยนั้นก่อน แต่ละฝั่งมี Dockerfile ของตัวเอง',
     'path ที่มีเว้นวรรค ต้องใส่เครื่องหมายคำพูดครอบ เช่น ' + c('cd "My Project/backend"'),
     'ถ้ามีหลายโฟลเดอร์ซ้อนกัน ให้เลือกโฟลเดอร์ที่ ' + c('ls') + ' แล้วเห็น ' + c(root_file) + ' โดยตรง'])}

<h3>0.4 เตรียม git และไฟล์ตัวอย่าง</h3>
{code('''# ให้แน่ใจว่างานเดิม commit แล้ว แล้วแยก branch สำหรับงานนี้ (แก้ผิดย้อนกลับได้)
git status
git add -A && git commit -m "before docker setup"     # ถ้ามีไฟล์ที่ยังไม่ได้ commit
git checkout -b deploy-setup''', 'bash')}
<p>ดาวน์โหลด repo <b>Deployment-Setup</b> จากลิงก์ที่อาจารย์ให้ (git clone หรือ Download ZIP) แล้ววางไว้ข้าง ๆ โปรเจกต์ เช่น</p>
{code('''Documents/
├── Deployment-Setup/        ← ตัวอย่างและเอกสาร
└── my-project/              ← โปรเจกต์ของเรา
    └── ''' + s['side_dir'] + '''/''', 'text')}
{note('ตรวจ: ' + c('docker version') + ' เห็น Server, ' + c('ls') + ' เห็น ' + c(root_file) + ', ' + c('git branch') + ' แสดง ' + c('* deploy-setup'), 'ok')}
"""


GLOSSARY = table(["คำ", "ความหมาย"], [
    ["Dockerfile", "ไฟล์สูตรที่บอกว่าจะสร้าง image อย่างไร: ใช้ base image อะไร copy ไฟล์ไหน รันคำสั่งอะไร"],
    ["image", "ผลจากการ build Dockerfile เป็นแพ็กเกจที่มีโปรแกรมพร้อม runtime และ dependency ครบ เอาไปรันเครื่องไหนก็ได้ผลเหมือนกัน"],
    ["container", "image ที่ถูกรันขึ้นมา 1 ตัว มี filesystem, network และ <b>localhost ของตัวเอง</b> แยกจากเครื่องเรา"],
    ["registry", "ที่เก็บ image ออนไลน์ เช่น Docker Hub ใช้ส่ง image จากเครื่องเราไป server"],
    ["tag", "ชื่อ version ของ image เช่น " + c("1.0.0") + " ใน " + c("myuser/shop-backend:1.0.0")],
    ["environment variable (env)", "ค่าที่ส่งให้โปรแกรมจากภายนอก เช่น " + c("PORT") + ", " + c("DATABASE_URL") + " ทำให้ image เดียวใช้ได้ทั้งเครื่องเราและ server"],
    ["build-time env", "ค่าที่ใช้ตอน " + c("docker build") + " (ส่งด้วย " + c("--build-arg") + ") ถูกฝังใน image เปลี่ยนแล้วต้อง build ใหม่"],
    ["run-time env", "ค่าที่ใช้ตอน " + c("docker run") + " (ส่งด้วย " + c("-e") + " หรือ " + c("environment:") + ") เปลี่ยนได้โดยไม่ต้อง build ใหม่"],
    ["port mapping", c("-p 8081:80") + " = port 8081 ของเครื่องเรา ส่งต่อเข้า port 80 ใน container (ซ้าย = เครื่องเรา, ขวา = container)"],
    ["docker compose", "เครื่องมือรันหลาย container พร้อมกันจากไฟล์ " + c("compose.yaml") + " เช่น backend + ฐานข้อมูล"],
], ["24%", "76%"])

BACK_STEPS = table(["STEP", "ทำอะไร", "ทำไม"], [
    ["B1", "listen ที่ " + c("0.0.0.0") + " และอ่าน port จาก env", "ถ้า listen ที่ localhost จะเรียกจากนอก container ไม่ได้"],
    ["B2", "ค่าเชื่อมต่อฐานข้อมูลอ่านจาก env", "ใน Docker ฐานข้อมูลอยู่ที่ชื่อ service (เช่น " + c("postgres") + ") ไม่ใช่ localhost"],
    ["B3", "CORS อ่าน origin จาก env", "โดเมนจริงต่างจาก localhost ตอน dev"],
    ["B4", "route ของ API ขึ้นต้นด้วย " + c("/api"), "reverse proxy บน server ใช้ " + c("/api/*") + " แยก traffic ไป backend"],
    ["B5", "สร้างตารางเองตอนเริ่ม", "ฐานข้อมูลบน server เริ่มจากว่าง"],
    ["B6", "commit lock file และไม่ commit " + c(".env"), "build ใน Docker ต้องได้ version เดียวกับในเครื่อง และรหัสผ่านต้องไม่หลุด"],
    ["H", "มี route " + c("/api/health") + " ไว้ตรวจ (แนะนำ)", "ใช้ทดสอบว่า container ทำงานและต่อฐานข้อมูลได้"],
], ["9%", "45%", "46%"])

FRONT_STEPS = table(["STEP", "ทำอะไร", "ทำไม"], [
    ["F1", "URL ของ API อ่านจาก env หรือไฟล์ config", "แต่ละที่ (เครื่องเรา, server) ใช้ URL ต่างกัน โดยไม่ต้องแก้โค้ด"],
    ["F2", "ตั้งค่า build สำหรับ production ของ framework", "บาง framework ต้องเปิดโหมดพิเศษ (เช่น Next.js standalone)"],
    ["F3", "ให้ router ทำงานเมื่อกด refresh", "เว็บแบบ SPA มีไฟล์จริงแค่ index.html ถ้า server ไม่ส่ง index.html ให้ทุก path จะขึ้น 404"],
], ["9%", "45%", "46%"])


def step1(s):
    return f"""
<h2>ขั้นที่ 1: ภาพรวมและคำศัพท์</h2>
{s['overview']}
<h3>ภาพรวมสิ่งที่ต้องแก้ในโค้ด {s['side_name']}</h3>
{BACK_STEPS if s['kind'] == 'backend' else FRONT_STEPS}
<h3>คำศัพท์ที่ใช้ในเอกสารนี้</h3>
{GLOSSARY}
"""


DB_RUN = '''# เปิด PostgreSQL ไว้ทดสอบในเครื่อง (ครั้งแรกจะดาวน์โหลด image สักครู่)
docker run -d --name dev-postgres -p 5432:5432 \\
  -e POSTGRES_USER=app -e POSTGRES_PASSWORD=change-me -e POSTGRES_DB=app_db \\
  postgres:17-alpine

docker ps                      # ต้องเห็น dev-postgres สถานะ Up
# ปิดชั่วคราว: docker stop dev-postgres   เปิดอีกครั้ง: docker start dev-postgres
# ลบทิ้ง (ข้อมูลหาย): docker rm -f dev-postgres'''


def step2(s):
    db = ""
    if s["kind"] == "backend":
        db = f"""
<h3>2.2 เปิดฐานข้อมูลในเครื่องด้วย Docker</h3>
<p>backend ต้องต่อฐานข้อมูลได้ก่อนจึงจะทดสอบได้ ใช้ Docker เปิด PostgreSQL ได้โดยไม่ต้องติดตั้งเอง</p>
{code(DB_RUN, 'bash')}
{ul(['ฐานข้อมูลนี้มี user ' + c('app') + ' รหัส ' + c('change-me') + ' ชื่อฐานข้อมูล ' + c('app_db') + ' ที่ ' + c('localhost:5432') + ' (URL: ' + c('postgresql://app:change-me@localhost:5432/app_db') + ') ใช้ค่านี้ตลอดเอกสาร หรือเปลี่ยนเป็นค่าของโปรเจกต์เองก็ได้',
     'ถ้าขึ้น ' + c('port is already allocated') + ' แปลว่าเครื่องมี PostgreSQL ติดตั้งอยู่แล้ว (พบบ่อยบน Windows) ให้เปลี่ยนเป็น ' + c('-p 5433:5432') + ' แล้วใช้ ' + c('localhost:5433') + ' แทนในทุกที่',
     'ใช้ MySQL / MongoDB: ใช้คำสั่งเปิดฐานข้อมูลในภาคผนวก ก แทน ส่วน Supabase ไม่ต้องเปิดอะไร ใช้ connection string ของ Supabase ได้เลย',
     'ดูข้อมูลในฐานข้อมูลด้วยโปรแกรม pgAdmin หรือ DBeaver (host ' + c('localhost') + ' port ' + c('5432') + ') หรือคำสั่ง ' + c('docker exec -it dev-postgres psql -U app -d app_db') + ' (Git Bash ใส่ ' + c('winpty') + ' นำหน้า)'])}
"""
    return f"""
<h2 class="pb">ขั้นที่ 2: ตรวจโปรเจกต์ก่อนเริ่ม</h2>
<p>ก่อนแก้อะไร ให้ตรวจว่าโปรเจกต์ build และรันในเครื่องได้ ตอน {c('docker build')} Docker จะรันคำสั่งชุดเดียวกันนี้ในเครื่องที่สะอาด ถ้าในเครื่องยังไม่ผ่าน ใน Docker ก็ไม่ผ่าน และ error ใน Docker อ่านยากกว่า</p>
<h3>2.1 คำสั่งตรวจ</h3>
{table(['คำสั่ง', 'ผลที่ควรได้', 'ถ้าไม่ผ่าน'], s['prechecks'], ['30%', '36%', '34%'])}
{s.get('precheck_note', '')}
{db}
{note('ผ่านครบทุกข้อแล้ว ให้ commit (' + c('git add -A && git commit -m "build passes"') + ') ก่อนไปขั้นถัดไป', 'ok', 'ตรวจ')}
"""


def step3(s):
    lt = s["localtest"]
    return f"""
<h2 class="pb">ขั้นที่ 3: แก้โค้ดที่มีอยู่</h2>
<p>{s.get('changes_intro', 'แก้ทีละข้อตามลำดับ แต่ละข้อมีตัวอย่าง <b>เดิม</b> (แบบที่โปรเจกต์ส่วนใหญ่เขียน) และ <b>แก้เป็น</b> ชื่อไฟล์ในโปรเจกต์จริงอาจไม่ตรงกับตัวอย่าง ให้หาไฟล์ที่ทำหน้าที่เดียวกัน')}</p>
{code(s['grep'], 'bash', 'ค้นหาจุดที่ยังเขียนค่าตายตัว (รันที่ root ของ ' + s['side_name'] + ')')}
{s['changes']}
{env_section(s)}
{h3('ตรวจ', 'ทดสอบหลังแก้โค้ด (ยังไม่ใช้ Docker)', 'g')}
<p>{lt['intro']}</p>
{code(lt['cmds'], 'bash')}
<p><b>ผลที่ควรได้</b></p>
{ul(lt['expect'])}
{lt.get('note', '')}
"""


DOCKERFILE_EXPLAIN = table(["คำสั่งใน Dockerfile", "ทำอะไร"], [
    [c("FROM image AS build"), "เริ่มขั้นที่ 1 (BUILD) จาก base image ที่มีเครื่องมือครบ (เช่น node, golang) และตั้งชื่อขั้นนี้ว่า build ในตัวอย่างดูหัวข้อ " + c("[STAGE 1/2]")],
    [c("WORKDIR /app"), "ทุกคำสั่งหลังจากนี้ทำงานในโฟลเดอร์ /app ภายใน image"],
    [c("COPY package.json ./"), "copy ไฟล์จากเครื่องเราเข้า image (copy ไฟล์ dependency ก่อนโค้ด เพื่อให้ Docker ใช้ cache ได้ แก้โค้ดแล้ว build ใหม่จะไม่ติดตั้ง package ซ้ำ)"],
    [c("RUN คำสั่ง"), "รันคำสั่งตอน build เช่น ติดตั้ง package, compile"],
    [c("ARG ชื่อ"), "รับค่าจาก " + c("--build-arg") + " ใช้ได้เฉพาะตอน build"],
    [c("ENV ชื่อ=ค่า"), "ตั้ง env ที่มีผลทั้งตอน build และตอน container รัน (ทับได้ด้วย " + c("-e") + ")"],
    [c("FROM image") + " ตัวที่ 2", "เริ่มขั้นที่ 2 (RUN) จาก image ใหม่ที่สะอาด ของจากขั้นที่ 1 ไม่ติดมา นี่คือ image สุดท้ายที่ push และรันบน server ในตัวอย่างดูหัวข้อ " + c("[STAGE 2/2]")],
    [c("COPY --from=build"), "หยิบเฉพาะผลลัพธ์จากขั้นที่ 1 มาใส่ขั้นที่ 2 image สุดท้ายจึงเล็กและไม่มี source code (แบบนี้เรียกว่า multi-stage build)"],
    [c("EXPOSE 3000"), "บอกว่าโปรแกรมฟัง port ไหน (เป็นแค่เอกสาร ยังต้องใช้ " + c("-p") + " ตอนรัน)"],
    [c("USER node"), "รันโปรแกรมด้วย user ธรรมดา ไม่ใช่ root ปลอดภัยกว่า"],
    [c("CMD [...]"), "คำสั่งที่รันเมื่อ container เริ่ม"],
], ["30%", "70%"])


def step4(s):
    files = s["files"]
    names = " ".join(f'"$EX/{f}"' for f, _ in files if "/" not in f)
    sub = [f for f, _ in files if "/" in f]
    cp = f'''# EX = โฟลเดอร์ตัวอย่าง (แก้ path ให้ตรงกับที่วาง Deployment-Setup)
EX="../Deployment-Setup/after setup/{s['folder']}"
ls "$EX"                                   # ต้องเห็น Dockerfile
cp {names} .'''
    for f in sub:
        d = f.rsplit("/", 1)[0]
        cp += f'\nmkdir -p {d} && cp "$EX/{f}" {d}/'
    blocks = "".join((note(n) if n else "") + file_block(s["folder"], f) for f, n in files)
    return f"""
<h2 class="pb">ขั้นที่ 4: เพิ่มไฟล์สำหรับ Docker</h2>
<p>ไฟล์ในขั้นนี้ copy จากโฟลเดอร์ตัวอย่างไปวางที่ root ของ {s['side_name']} (ข้าง {c(s['root_file'])}) แล้ว<b>แก้เฉพาะบรรทัดที่มีคำว่า {c('[แก้]')}</b> ให้ตรงกับโปรเจกต์</p>
{code(cp, 'bash', 'copy ไฟล์จากตัวอย่าง (รันที่ root ของ ' + s['side_name'] + ')')}
{s.get('edit_points', '')}
<h3>อ่าน Dockerfile ให้เข้าใจ</h3>
{DOCKERFILE_EXPLAIN}
{blocks}
{s.get('files_note', '')}
{VOLUME_SECTION if s['kind'] == 'backend' else ''}
{note('ตรวจ: ' + c('ls -a') + ' เห็น ' + ', '.join(c(f) for f, _ in files) + ' และไม่มีไฟล์ ' + c('.env') + ' อยู่ในรายการ commit (' + c('git status') + ')', 'ok')}
"""


VOLUME_SECTION = (
    '<h3>Volume: ที่เก็บข้อมูลนอก container</h3>'
    '<p>container ถูกลบและสร้างใหม่ได้ตลอด เช่น ทุกครั้งที่อัปเดต image บน server ไฟล์ที่เขียนไว้ข้างใน container จะหายไปพร้อมกับ container '
    'ข้อมูลที่ต้องเก็บถาวร เช่น ข้อมูลในฐานข้อมูล หรือไฟล์ที่ผู้ใช้ upload จึงต้องเก็บไว้ <b>นอก container</b> ด้วย volume '
    'container ใหม่ที่สร้างขึ้นจะมาต่อกับ volume เดิม ข้อมูลจึงยังอยู่</p>'
    + table(['', 'ไม่มี volume', 'มี volume'], [
        ['ข้อมูลอยู่ที่', 'ข้างใน container', 'พื้นที่แยกต่างหากบนเครื่อง (Docker จัดการให้)'],
        ['ลบ container / อัปเดต image', '<b>ข้อมูลหาย</b>', 'ข้อมูลยังอยู่ container ใหม่ใช้ volume เดิม'],
    ], ['30%', '30%', '40%'])
    + code('''services:
  postgres:
    volumes:
      - pgdata:/var/lib/postgresql/data   # <ชื่อ volume>:<โฟลเดอร์ที่เก็บข้อมูลใน container>

volumes:
  pgdata:                                 # ประกาศว่ามี volume ชื่อนี้ (ท้ายไฟล์ ไม่เยื้อง)''', 'yaml', 'volume ใน compose.yaml (มีอยู่แล้วในไฟล์ตัวอย่าง)')
    + '<p><b>volume มี 2 แบบ</b></p>'
    + table(['แบบ', 'เขียนแบบนี้', 'ใช้เมื่อ'], [
        ['named volume', c('pgdata:/var/lib/postgresql/data') + '<br>ฝั่งซ้ายเป็นชื่อ และต้องประกาศใน ' + c('volumes:') + ' ท้ายไฟล์',
         'ข้อมูลของฐานข้อมูล ให้ Docker จัดการที่เก็บเอง ไม่ต้องสนใจว่าอยู่โฟลเดอร์ไหน <b>(แนะนำสำหรับฐานข้อมูล)</b>'],
        ['bind mount', c('./uploads:/app/uploads') + '<br>ฝั่งซ้ายขึ้นต้นด้วย ' + c('./') + ' หรือ ' + c('/') + ' คือโฟลเดอร์บนเครื่องจริง',
         'อยากเห็นหรือ backup ไฟล์ในโฟลเดอร์บนเครื่องได้โดยตรง เช่น ไฟล์ที่ผู้ใช้ upload'],
    ], ['18%', '42%', '40%'])
    + note('ฝั่งขวาของ ' + c(':') + ' ต้องเป็นโฟลเดอร์ที่ฐานข้อมูลเก็บข้อมูลจริง ซึ่งต่างกันในแต่ละฐานข้อมูล (PostgreSQL ' + c('/var/lib/postgresql/data') +
           ', MySQL ' + c('/var/lib/mysql') + ', MongoDB ' + c('/data/db') + ') ถ้าใส่ผิด volume จะว่างเปล่า และข้อมูลยังหายเหมือนเดิม', 'warn')
    + note(c('docker compose down') + ' ลบแค่ container ข้อมูลใน volume ยังอยู่ ส่วน ' + c('docker compose down -v') + ' ลบ volume ด้วย ข้อมูลหายถาวร '
           'ใช้ ' + c('-v') + ' ได้เฉพาะตอนทดสอบในเครื่อง <b>ห้ามใช้บน server</b>', 'warn')
)


RUN_FLAGS = table(["ส่วนของคำสั่ง", "ความหมาย"], [
    [c("docker build -t ชื่อ:tag ."), "build image จาก Dockerfile ในโฟลเดอร์ปัจจุบัน (" + c(".") + ") แล้วตั้งชื่อ"],
    [c("--build-arg KEY=ค่า"), "ส่งค่าให้ ARG ใน Dockerfile (ใช้ตอน build)"],
    [c("docker run --rm"), "รัน container และลบทิ้งเมื่อหยุด (เหมาะกับการทดสอบ)"],
    [c("-p 8081:80"), "เปิด port 8081 ที่เครื่องเรา ส่งต่อเข้า port 80 ใน container"],
    [c("-e KEY=ค่า"), "ส่ง env ตอนรัน"],
    [c("docker compose up --build"), "build แล้วรันทุก service ใน compose.yaml (กด Ctrl+C เพื่อหยุด)"],
    [c("docker compose down"), "หยุดและลบ container แต่<b>เก็บ volume ไว้</b> (ข้อมูลยังอยู่ ใช้ทดสอบว่าข้อมูลไม่หาย)"],
    [c("docker compose down -v"), "หยุดและลบ container <b>รวม volume</b> (ข้อมูลหายถาวร ใช้ล้างตอนทดสอบเสร็จ ห้ามใช้บน server)"],
    [c("docker volume ls"), "ดูรายการ volume ที่มีในเครื่อง"],
], ["34%", "66%"])


def step5(s):
    return f"""
<h2 class="pb">ขั้นที่ 5: build และทดสอบใน Docker</h2>
<p>ทดสอบ image ในเครื่องก่อนนำขึ้น registry ถ้าผ่านในเครื่อง ก็จะทำงานบน server ได้เหมือนกัน</p>
<h3>ความหมายของคำสั่งที่ใช้</h3>
{RUN_FLAGS}
{s['docker_test']}
<h3>ตรวจขนาด image</h3>
{code('docker images', 'bash')}
<p>ขนาดควรใกล้กับค่าในหน้าแรก (ใหญ่กว่าได้ตาม dependency ของโปรเจกต์) ถ้าใหญ่เป็น GB ให้ตรวจว่ามี {c('.dockerignore')} ที่กัน {c('node_modules')}, {c('.git')} และไฟล์ build เก่าแล้วหรือยัง และ Dockerfile มี {c('FROM')} 2 บรรทัด (build แบบ 2 ขั้น)</p>
{note('ครั้งแรกที่ build จะช้า (ดาวน์โหลด base image และ dependency) ครั้งต่อไปเร็วขึ้นเพราะ Docker ใช้ cache', '')}
"""


def step6(s):
    img = f"<user>/<project>-{s['kind']}"
    barg = s.get("push_build_arg", "")
    return f"""
<h2 class="pb">ขั้นที่ 6: นำ image ขึ้น Docker Hub</h2>
<p>Docker Hub คือที่เก็บ image ออนไลน์ ให้ server ดึงไปใช้ได้</p>
{note('ในคำสั่งต่อจากนี้ ให้แทนคำในวงเล็บ ' + c('< >') + ' ด้วยค่าจริงและ<b>ไม่ต้องพิมพ์เครื่องหมาย &lt; &gt;</b>: ' + c('<user>') + ' = ชื่อ namespace ที่เก็บ image บน Docker Hub (ทีมที่ใช้ organization ใส่<b>ชื่อ organization</b> ถ้าเก็บในบัญชีตัวเองใส่ username) แต่ตอน ' + c('docker login -u') + ' ใส่ <b>username ของตัวเอง</b> เสมอ, ' + c('<project>') + ' = ชื่อโปรเจกต์ตัวพิมพ์เล็กไม่มีเว้นวรรค เช่น ' + c('shop'), 'warn')}
<h3>6.1 สร้าง Access Token (ทำครั้งเดียว)</h3>
{steps(['เข้า hub.docker.com แล้ว sign in', 'คลิกรูปโปรไฟล์มุมขวาบน → <b>Account settings</b> → <b>Personal access tokens</b> → <b>Generate new token</b>',
        'ตั้งชื่อ token (เช่น ชื่อเครื่อง) เลือกสิทธิ์ <b>Read &amp; Write</b> แล้วกด Generate',
        '<b>copy token เก็บไว้ทันที</b> หน้านี้แสดงครั้งเดียว ใช้แทนรหัสผ่านตอน ' + c('docker login')])}
<h3>6.2 login, build และ push</h3>
{code(f'''# 1) login (ครั้งเดียวต่อเครื่อง) ช่อง Password ให้วาง token (พิมพ์แล้วจะไม่เห็นตัวอักษร เป็นเรื่องปกติ)
docker login -u <dockerhub-username>

# 2) build ให้ตรงกับ CPU ของ server (server ส่วนใหญ่เป็น linux/amd64)
docker build --platform linux/amd64 {barg}\\
  -t {img}:1.0.0 \\
  -t {img}:latest \\
  .

# 3) push ทั้ง 2 tag
docker push {img}:1.0.0
docker push {img}:latest''', 'bash')}
{s.get('push_note', '')}
{table(['เรื่อง', 'รายละเอียด'], [
    ['ชื่อ image', 'ตัวพิมพ์เล็กทั้งหมด ไม่มีเว้นวรรค ขึ้นต้นด้วยชื่อ organization ของทีม (หรือ username ถ้าเก็บในบัญชีตัวเอง) ถ้าบัญชีที่ login ไม่มีสิทธิ์ push เข้า organization นั้น จะขึ้น ' + c('denied') + ' ให้ owner ของ organization เพิ่มสิทธิ์ Read &amp; Write ให้'],
    ['Mac ชิป Apple (M1–M4)', 'ถ้าไม่ใส่ ' + c('--platform linux/amd64') + ' จะได้ image แบบ arm64 เอาไปรันบน server แล้วขึ้น ' + c('exec format error') + ' (build แบบนี้บน Mac จะช้ากว่าปกติ เป็นเรื่องปกติ)'],
    ['Windows / Mac Intel', 'เครื่องเป็น amd64 อยู่แล้ว ใส่ ' + c('--platform linux/amd64') + ' ไว้ก็ไม่เสียหาย'],
    ['tag', 'ใส่ tag ที่บอก version ทุกครั้ง (' + c('1.0.0') + ', ' + c('1.0.1') + ') ไม่ใช้แค่ ' + c('latest') + ' จะได้ย้อนกลับ version เดิมได้'],
    ['ความลับ', 'repo ฟรีเป็น public ใครก็ pull ได้ ห้ามมี ' + c('.env') + ' รหัสผ่าน หรือ API secret ใน image ค่าลับส่งตอนรันบน server เท่านั้น'],
], ['26%', '74%'])}
<p>หรือใช้สคริปต์ {c('scripts/build-push.sh')} ใน Deployment-Setup ที่ build + tag latest + push ให้ในคำสั่งเดียว (ต้องรันใน Git Bash / Terminal)</p>
{code(f'"../Deployment-Setup/scripts/build-push.sh" . {img} 1.0.0 {s.get("script_arg", "")}', 'bash')}
<h3>6.3 ตรวจว่า push สำเร็จ</h3>
{code(f'''docker image inspect {img}:1.0.0 --format '{{{{.Os}}}}/{{{{.Architecture}}}}'
# ต้องได้ linux/amd64''', 'bash')}
{note('ตรวจ: เปิด hub.docker.com → Repositories ต้องเห็น ' + c(f"<project>-{s['kind']}") + ' มี tag ' + c('1.0.0') + ' และ ' + c('latest'), 'ok')}
"""


def step7(s):
    from server import FRONT, backend_env
    import re as _re
    if s['kind'] == 'backend':
        port = s['meta'][1][1]
        env = _re.sub(r"^      ", "", backend_env(s), flags=_re.M)
        vals = table(['ค่า', 'ของ ' + s['title']], [
            ['port ใน container (ใส่ใน nginx.conf)', c(f'proxy_pass http://backend:{port};')],
            ['environment ของ service backend', code(env, 'yaml')],
            ['ฐานข้อมูล', 'PostgreSQL ใช้ service ' + c('postgres') + ' ตามคู่มือ server.pdf ฐานข้อมูลอื่นใช้ค่าจากภาคผนวก ก'],
        ], ['30%', '70%'])
    else:
        name, port, env, build = FRONT[s['id']]
        envv = code(env.replace("      ", "", 1).replace("\n      ", "\n"), 'yaml') if env else 'ไม่มี'
        vals = table(['ค่า', 'ของ ' + s['title']], [
            ['port ใน container (ใส่ใน nginx.conf)', c(f'proxy_pass http://frontend:{port};')],
            ['environment ของ service frontend', envv],
            ['image ที่ใช้', build],
        ], ['30%', '70%'])
    return f"""
<h2 class="pb">ขั้นที่ 7: ดึง image ลง server แล้วรัน</h2>
<p>ขั้นนี้ทำบน server และต้องใช้ image ของ<b>ทั้ง frontend และ backend</b> พร้อมกัน จึงแยกเป็นคู่มือเล่มเดียวที่ใช้ร่วมกันทุก stack: {c('docs/server.pdf')}
ตั้งแต่การเชื่อมต่อ server, ติดตั้ง Docker, ตรวจ image, สร้าง {c('compose.yaml')} / {c('nginx.conf')} / {c('.env')}, รัน, อัปเดต และสำรองข้อมูล</p>
{flow('เชื่อมต่อ server', 'ติดตั้ง Docker', 'ตรวจ image', 'สร้าง 3 ไฟล์', 'pull + up -d', 'เปิดเว็บที่ :8080')}
<p>บน server ใช้ reverse proxy (nginx) รับ port 8080 แล้วส่ง {c('/api/...')} ไป backend ที่เหลือไป frontend ค่าที่ต้องใช้ของ stack นี้ในคู่มือ server.pdf มีดังนี้</p>
{vals}
{note('ตรวจ: ทำตาม ' + c('docs/server.pdf') + ' จนเปิด ' + c('http://localhost:8080') + ' (ผ่าน port forward ของ VS Code) แล้วหน้าเว็บแสดงข้อมูลจาก API', 'ok')}
"""


COMMON_TROUBLES = [
    [c("Cannot connect to the Docker daemon") + " / " + c("error during connect"), "ยังไม่ได้เปิด Docker Desktop หรือยังเปิดไม่เสร็จ รอให้ไอคอนวาฬหยุดกระพริบแล้วลองใหม่"],
    [c("port is already allocated"), "มีโปรแกรมอื่นใช้ port นั้นอยู่ (เช่น ฐานข้อมูลที่ติดตั้งในเครื่อง หรือ container เก่า) ดูด้วย " + c("docker ps") + " แล้ว " + c("docker rm -f <ชื่อ>") + " หรือเปลี่ยน port ฝั่งซ้ายของ " + c("-p")],
    [c("no space left on device") + " / Docker ค้าง", "ดิสก์เต็ม ล้างด้วย " + c("docker system prune -a") + " และ " + c("docker builder prune -a") + " (ลบ image และ cache ที่ไม่ได้ใช้)"],
    [c("exec /...sh: no such file or directory") + " หรือ " + c("$'\\r': command not found"), "ไฟล์สคริปต์ถูกแปลงเป็นแบบ Windows (CRLF) ตอน git checkout บน Windows ใช้ Dockerfile ตัวอย่างที่มีบรรทัด " + c("sed -i 's/\\r$//'") + " และเพิ่มไฟล์ " + c(".gitattributes") + " (" + c("*.sh text eol=lf") + ")"],
    [c("the input device is not a TTY"), "Git Bash ใช้ " + c("docker exec -it") + " ไม่ได้ ใส่ " + c("winpty") + " นำหน้าคำสั่ง"],
    [c("permission denied") + " ตอนอ่านไฟล์ใน container", "ไฟล์ในเครื่องมีสิทธิ์อ่านเฉพาะเจ้าของ (Mac / Linux) รัน " + c("chmod -R go+rX .") + " แล้ว build ใหม่"],
    [c("denied: requested access to the resource is denied"), "ยังไม่ " + c("docker login") + " หรือชื่อ image ไม่ได้ขึ้นต้นด้วย username ของตัวเอง"],
    [c("exec format error") + " บน server", "build บน Mac ชิป Apple โดยไม่ใส่ " + c("--platform linux/amd64") + " → build ใหม่แล้ว push"],
]


def appendix(s):
    rows = s["troubles"] + COMMON_TROUBLES
    return f"""
<h2 class="pb alt">ภาคผนวก{' ข' if s['kind'] == 'backend' else ''}: ปัญหาที่พบบ่อยและ checklist</h2>
{table(['อาการ', 'สาเหตุ / วิธีแก้'], rows, ['38%', '62%'])}
<h3>Checklist ก่อนส่งงาน</h3>
{ul(s['checklist'] + ['ไม่มี ' + c('.env') + ' รหัสผ่าน หรือ API key อยู่ใน repo และใน image', 'image ' + c(f"<user>/<project>-{s['kind']}:1.0.0") + ' อยู่บน Docker Hub และเป็น ' + c('linux/amd64'), 'งานทั้งหมด commit อยู่บน branch ' + c('deploy-setup')], 'check')}
"""


def build_doc(s):
    from dbvariants import appendix_db
    body = cover(s) + step0(s) + step1(s) + step2(s) + step3(s) + step4(s) + step5(s) + step6(s) + step7(s) + appendix_db(s) + appendix(s)
    return page(s["title"], body)
