import sys
sys.path.insert(0, "/home/claude/slides")
from lib import *

D = Deck("/home/claude/slides/tpl.pptx")
P = D.prs

# ---------------------------------------------------------------- cover
cover = P.slides[0]
def set_text(shape, t):
    p = shape.text_frame.paragraphs[0]; runs = p.runs; runs[0].text = t
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
for sh in cover.shapes:
    if sh.has_text_frame and sh.text_frame.text == "Week 04":
        set_text(sh, "Mini Lab")
    if sh.has_text_frame and sh.text_frame.text == "REST API Design and Security":
        set_text(sh, "เตรียมโปรเจกต์ให้พร้อม Deploy ด้วย Docker")
cover.notes_slide.notes_text_frame.text = (
    "คาบนี้เป็น Mini Lab เตรียมโปรเจกต์ของแต่ละกลุ่มให้พร้อม deploy\n\n"
    "ช่วงแรกอาจารย์จะอธิบายหลักการและเครื่องมือที่ต้องใช้ ช่วงที่เหลือให้ทุกกลุ่มลงมือทำเองตามเอกสารใน repo Deployment-Setup "
    "ซึ่งเขียนไว้ทีละขั้นสำหรับคนที่ไม่เคยใช้ Docker มาก่อน\n\n"
    "เป้าหมายคือทุกกลุ่มได้ Docker image ของ frontend และ backend บน Docker Hub ส่วนการนำไปรันบน server ทำในคาบถัดไป")

# ---------------------------------------------------------------- 2 outcomes
s = D.new(title="สิ่งที่จะทำได้หลังจบ Lab", notes=(
    "เป้าหมายของคาบนี้มี 3 ข้อ\n\n"
    "1. อธิบายได้ว่าทำไมต้องใช้ container และทำไมโค้ดที่รันในเครื่องได้ ยังรันใน container ไม่ได้\n"
    "2. รู้จักเครื่องมือที่ใช้ ได้แก่ Docker, Docker Compose, Docker Hub และใช้คำสั่งพื้นฐานได้\n"
    "3. เตรียมโปรเจกต์ของกลุ่มเองจนได้ image บน Docker Hub โดยทำตามเอกสาร"))
items = [
    [{"t": "อธิบาย", "b": True, "c": ORANGE}, " หลักการของ container และสิ่งที่โค้ดต้องเปลี่ยนเพื่อให้รันได้ทุกที่: ค่าตั้งค่าจาก environment variable, localhost, port"],
    [{"t": "ใช้", "b": True, "c": ORANGE}, " เครื่องมือ Docker, Docker Compose และ Docker Hub ด้วยคำสั่งพื้นฐาน: build, run, compose, login, push"],
    [{"t": "เตรียม", "b": True, "c": ORANGE}, " โปรเจกต์ของกลุ่มเองตามเอกสาร Deployment-Setup จนได้ image ของ frontend และ backend บน Docker Hub"],
]
for i, para in enumerate(items):
    y = 2.6 + i * 2.25
    box(s, 1.1, y, 17.8, 1.95, CARD)
    circle_num(s, 1.4, y + 0.5, 0.95, i + 1)
    text(s, 2.7, y, 15.8, 1.95, [para], size=24, anchor="m")

# ---------------------------------------------------------------- 3 format
s = D.new(title="รูปแบบของคาบ", notes=(
    "คาบนี้ 2 ชั่วโมงครึ่ง แบ่งเป็น 3 ช่วง\n\n"
    "ช่วงแรกประมาณ 40 นาที อาจารย์อธิบายหลักการและเครื่องมือ ช่วงที่สองประมาณ 1 ชั่วโมง 40 นาที แต่ละกลุ่มลงมือทำเองตามเอกสาร "
    "เพราะแต่ละกลุ่มใช้ stack ต่างกัน เอกสารแยกตาม stack และมีหัวข้อตรวจในทุกขั้น ช่วงท้าย 10 นาทีเช็คความคืบหน้าและปัญหาที่พบ\n\n"
    "ระหว่างทำ ถ้าติดให้ดูภาคผนวกปัญหาที่พบบ่อยในเอกสารก่อน แล้วค่อยยกมือถาม"))
phases = [("40 นาที", "หลักการและเครื่องมือ", "อาจารย์อธิบาย: ทำไมต้องใช้ container, หลักการเตรียมโค้ด, Docker / Compose / Docker Hub", GRAY),
          ("1 ชม. 40 นาที", "ลงมือทำเองตามเอกสาร", "แต่ละกลุ่มเปิดเอกสารของ stack ตัวเอง ทำขั้นที่ 0 ถึง 6 ทุกขั้นมีหัวข้อตรวจ", ORANGE),
          ("10 นาที", "เช็คความคืบหน้า", "ดู checklist ร่วมกัน รวบรวมปัญหาที่พบบ่อย นัดสิ่งที่ต้องทำต่อ", BROWN)]
for i, (t, h, d, col) in enumerate(phases):
    x = 1.1 + i * 6.0
    box(s, x, 2.6, 5.8, 1.2, col)
    text(s, x, 2.6, 5.8, 1.2, t, size=30, bold=True, color=WHITE, align="c", anchor="m")
    box(s, x, 3.95, 5.8, 3.4, CARD)
    text(s, x + 0.35, 4.2, 5.1, 0.6, h, size=23, bold=True)
    text(s, x + 0.35, 4.95, 5.1, 2.3, d, size=19)
box(s, 1.1, 7.65, 17.8, 1.75, PEACH)
text(s, 1.45, 7.65, 17.1, 1.75, [[{"t": "ถ้าติดปัญหา: ", "b": True, "c": ORANGE}, "อ่าน error ให้จบ → ดูภาคผนวก \"ปัญหาที่พบบ่อย\" ท้ายเอกสาร → เทียบกับไฟล์ในโฟลเดอร์ after setup → แล้วค่อยถาม"]], size=20, anchor="m")

# ================================================================ PART 1
D.section("01", "PART 1", "หลักการ", notes="ส่วนแรก หลักการที่ต้องเข้าใจก่อนลงมือ")

# ---------------------------------------------------------------- works on my machine
s = D.new(title="ปัญหา: \"เครื่องฉันรันได้\"", notes=(
    "ปัญหาคลาสสิกของการ deploy คือ เครื่องนักพัฒนารันได้ แต่ server รันไม่ได้\n\n"
    "สาเหตุคือแต่ละเครื่องต่างกัน ทั้งเวอร์ชัน Node หรือ Java, library ของระบบ, ไฟล์ตั้งค่าที่อยู่แค่ในเครื่องเรา และฐานข้อมูลที่ตั้งไว้ตอน dev\n\n"
    "container แก้ปัญหานี้โดยแพ็กโปรแกรมพร้อม runtime และ dependency ทั้งหมดเป็น image ก้อนเดียว เอาไปรันที่ไหนก็ได้ผลเหมือนกัน "
    "สิ่งที่ต่างกันระหว่างเครื่องมีแค่ค่าตั้งค่าที่ส่งเข้าไปตอนรัน"))
card(s, 1.1, 2.5, 8.7, 4.7, "ไม่ใช้ container", [
    {"p": "ติดตั้ง Node / Java / Go บน server ให้ตรงเวอร์ชันเอง", "bullet": True, "after": 8},
    {"p": "dependency ของระบบต่างกัน (OpenSSL, libc, ฟอนต์)", "bullet": True, "after": 8},
    {"p": "ไฟล์ .env และค่าตั้งค่าอยู่แค่ในเครื่องเรา", "bullet": True, "after": 8},
    {"p": "อัปเดตแล้วพัง ย้อนกลับยาก", "bullet": True}], fill=CARD, tcolor=DARK, tsize=24, bsize=20)
card(s, 10.2, 2.5, 8.7, 4.7, "ใช้ container", [
    {"p": "image มี runtime + dependency ครบในตัว", "bullet": True, "after": 8},
    {"p": "server ต้องมีแค่ Docker", "bullet": True, "after": 8},
    {"p": "ค่าที่ต่างกันส่งผ่าน environment variable", "bullet": True, "after": 8},
    {"p": "มี tag เวอร์ชัน ย้อนกลับได้ทันที", "bullet": True}], fill=PEACH, tsize=24, bsize=20)
box(s, 1.1, 7.5, 17.8, 1.9, ORANGE)
text(s, 1.5, 7.5, 17.0, 1.9, [[{"t": "หลักการ: ", "b": True, "c": WHITE}, {"t": "build ครั้งเดียว ได้ image ที่รันได้ทุกที่ (Build once, run anywhere) ต่างกันแค่ค่าที่ส่งเข้าไปตอนรัน", "c": WHITE}]], size=22, anchor="m")

# ---------------------------------------------------------------- terms
s = D.new(title="คำศัพท์ของ Docker", notes=(
    "คำศัพท์ 6 คำนี้ใช้ตลอดคาบ\n\n"
    "เปรียบเทียบ: Dockerfile คือสูตรอาหาร image คืออาหารที่แพ็กแช่แข็งแล้ว container คืออาหารที่อุ่นแล้วกำลังเสิร์ฟ "
    "registry คือคลังเก็บ tag คือฉลากบอกรุ่น\n\n"
    "image 1 ตัวรันเป็น container ได้หลายตัว และ container แต่ละตัวมี network และ localhost ของตัวเอง ข้อนี้สำคัญมากในหน้าถัดไป"))
terms = [("Dockerfile", "สูตรสร้าง image: base image, copy ไฟล์, คำสั่ง build, คำสั่งเริ่ม", PEACH, ORANGE),
         ("Image", "แพ็กเกจที่มีโค้ด runtime และ dependency พร้อมรัน สร้างแล้วแก้ไม่ได้", TAN, BROWN),
         ("Container", "image ที่กำลังรัน มี filesystem, network และ localhost ของตัวเอง", CARD, DARK),
         ("Registry", "ที่เก็บ image ออนไลน์ เช่น Docker Hub ให้ server ดึง (pull) ไปใช้", PEACH, ORANGE),
         ("Tag", "ชื่อเวอร์ชันของ image เช่น 1.0.0, 1.0.1, latest", TAN, BROWN),
         ("Environment variable", "ค่าที่ส่งเข้า container เช่น PORT, DATABASE_URL, CORS_ORIGIN", CARD, DARK)]
for i, (t, b, f, cl) in enumerate(terms):
    card(s, 1.1 + (i % 3) * 6.0, 2.55 + (i // 3) * 3.55, 5.8, 3.3, t, b, fill=f, tcolor=cl, tsize=24, bsize=21)

# ---------------------------------------------------------------- pipeline
s = D.new(title="จาก Source Code ถึง Server", notes=(
    "ภาพรวมเส้นทางของโค้ดจากเครื่องเราไปถึง server\n\n"
    "1. เขียน Dockerfile บอกวิธีสร้าง image\n2. docker build ได้ image ในเครื่อง\n3. ทดสอบด้วย docker run หรือ docker compose\n"
    "4. docker push ขึ้น Docker Hub\n5. บน server ใช้ docker pull แล้วรัน\n\n"
    "วันนี้ทำถึงขั้นที่ 4 ขั้นที่ 5 ทำคาบถัดไป สังเกตว่า server ไม่ต้องมี source code เลย มีแค่ image กับค่าตั้งค่า"))
steps = [("Source code", "+ Dockerfile"), ("docker build", "ได้ image"), ("docker run", "ทดสอบในเครื่อง"), ("docker push", "Docker Hub"), ("docker pull", "รันบน server")]
for i, (t1, t2) in enumerate(steps):
    x = 1.1 + i * 3.6
    shp = box(s, x, 2.7, 3.45, 1.9, ORANGE if i < 4 else GRAY, shape=MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON)
    shp.adjustments[0] = 0.28
    text(s, x + (0.6 if i else 0.3), 2.7, 2.5, 1.9, [[{"t": t1, "b": True, "c": WHITE, "size": 20}], [{"t": t2, "c": WHITE, "size": 17}]], anchor="m")
label(s, 1.1, 4.9, 13.7, 0.6, "วันนี้: ขั้นที่ 1–4 บนเครื่องของเรา", fill=ORANGE, size=17)
label(s, 15.5, 4.9, 3.4, 0.6, "คาบถัดไป", fill=GRAY, size=17)
card(s, 1.1, 5.9, 8.7, 3.5, "บนเครื่องเรา", "source code, Dockerfile, .dockerignore, compose.yaml สำหรับทดสอบ, ฐานข้อมูลทดสอบ", fill=PEACH, bsize=20)
card(s, 10.2, 5.9, 8.7, 3.5, "บน server", "แค่ Docker, compose.yaml ที่อ้างถึง image ด้วยชื่อและ tag, ไฟล์ .env ที่เก็บค่าจริง ไม่มี source code", fill=CARD, tcolor=DARK, bsize=20)

# ---------------------------------------------------------------- config from env
s = D.new(title="หลัก: ค่าตั้งค่ามาจาก Environment", notes=(
    "หลักการที่สำคัญที่สุดของวันนี้ มาจากแนวคิด 12-Factor App ข้อ Config\n\n"
    "โค้ดต้องเหมือนกันทุกที่ สิ่งที่ต่างกันระหว่างเครื่องเรา, container ทดสอบ และ server เช่น URL ฐานข้อมูล, port, โดเมนที่อนุญาต, รหัสผ่าน "
    "ต้องไม่เขียนไว้ในโค้ด แต่ส่งเข้ามาทาง environment variable\n\n"
    "ตารางนี้ยกตัวอย่างค่าเดียวกันในแต่ละที่ ถ้าเขียนตายตัวในโค้ด ก็ต้องแก้โค้ดทุกครั้งที่ย้ายที่ ซึ่งผิดหลัก"))
table(s, 1.1, 2.5, [3.6, 4.8, 4.8, 4.6], [
    ["ค่า", "บนเครื่องเรา", "docker compose", "server"],
    ["DATABASE_URL", "...@localhost:5432/app_db", "...@postgres:5432/app_db", "...@postgres:5432/app_db"],
    ["PORT", "3000", "3000", "3000"],
    ["CORS_ORIGIN", "http://localhost:5173", "http://localhost:8081", "https://<โดเมนจริง>"],
    ["รหัสผ่าน / JWT_SECRET", "ค่าทดสอบใน .env", "ค่าทดสอบใน compose", ".env บน server เท่านั้น"],
], head_fills=[DARK, BROWN, ORANGE, GRAY], size=17, head_size=18, row_h=0.95, head_h=0.7, fonts={1: MONO, 2: MONO, 3: MONO})
card(s, 1.1, 7.3, 8.7, 2.1, "ห้าม", "เขียน localhost, รหัสผ่าน หรือ URL ของ API ไว้ในโค้ด", fill=CARD, tcolor=DARK, bsize=20)
card(s, 10.2, 7.3, 8.7, 2.1, "ให้ทำ", "อ่านจาก env แล้วใส่ค่าเริ่มต้นสำหรับ dev ไว้ใน .env.example", fill=PEACH, bsize=20)

# ---------------------------------------------------------------- localhost
s = D.new(title="localhost ใน Container ไม่ใช่เครื่องเรา", notes=(
    "จุดที่พลาดบ่อยที่สุด\n\n"
    "ตอน dev backend กับฐานข้อมูลอยู่เครื่องเดียวกัน เรียก localhost:5432 ได้ "
    "แต่ใน Docker แต่ละ container เป็นเครื่องแยก localhost ของ backend คือตัว backend เอง ไม่มีฐานข้อมูลอยู่ จึงขึ้น ECONNREFUSED\n\n"
    "docker compose สร้าง network ให้ทุก service และมี DNS ภายใน เรียกกันด้วยชื่อ service เช่น postgres\n\n"
    "อีกเรื่องคือโปรแกรมต้อง listen ที่ 0.0.0.0 ถ้า listen ที่ localhost จะรับได้เฉพาะจากในตัว container เอง เรียกจากนอก container ไม่ได้"))
card(s, 1.1, 2.45, 8.7, 3.5, "บนเครื่องเรา (dev)", None, fill=CARD, tcolor=DARK)
box(s, 1.5, 3.5, 3.1, 1.2, WHITE); text(s, 1.5, 3.5, 3.1, 1.2, "backend", size=20, bold=True, align="c", anchor="m")
box(s, 6.3, 3.5, 3.1, 1.2, WHITE); text(s, 6.3, 3.5, 3.1, 1.2, "PostgreSQL", size=20, bold=True, align="c", anchor="m")
arrow(s, 4.65, 4.1, 6.25, 4.1)
text(s, 1.5, 4.9, 7.9, 0.8, "localhost:5432", size=20, font=MONO, color=GRAY, align="c")
card(s, 10.2, 2.45, 8.7, 3.5, "ใน docker compose", None, fill=PEACH, tcolor=ORANGE)
box(s, 10.6, 3.5, 3.1, 1.2, WHITE, line=ORANGE); text(s, 10.6, 3.5, 3.1, 1.2, "backend", size=20, bold=True, align="c", anchor="m")
box(s, 15.4, 3.5, 3.1, 1.2, WHITE, line=ORANGE); text(s, 15.4, 3.5, 3.1, 1.2, "postgres", size=20, bold=True, align="c", anchor="m")
arrow(s, 13.75, 4.1, 15.35, 4.1, color=ORANGE)
text(s, 10.6, 4.9, 7.9, 0.8, "postgres:5432  (ชื่อ service)", size=20, font=MONO, color=ORANGE, align="c")
for i, (t, d) in enumerate([("เรียกฐานข้อมูล", "ใช้ชื่อ service ใน compose แทน localhost"),
                            ("listen", "ใช้ 0.0.0.0 ไม่ใช่ localhost ไม่งั้นเรียกจากนอก container ไม่ได้"),
                            ("port mapping", "-p 8081:80 = port เครื่องเรา : port ใน container")]):
    x = 1.1 + i * 6.0
    card(s, x, 6.25, 5.8, 3.15, t, d, fill=[PEACH, TAN, CARD][i], tcolor=[ORANGE, BROWN, DARK][i], bsize=20)

# ---------------------------------------------------------------- multi-stage
s = D.new(title="Dockerfile แบบ 2 ขั้น (Multi-stage)", notes=(
    "Dockerfile ของทุก stack ใช้โครงเดียวกัน คือแบ่งเป็น 2 ขั้น\n\n"
    "ขั้น build ใช้ image ที่มีเครื่องมือครบ ติดตั้ง dependency แล้ว compile หรือ build\n"
    "ขั้น run เริ่ม image ใหม่ที่สะอาด copy มาแค่ผลลัพธ์ที่ใช้รัน\n\n"
    "ผลคือ image เล็กกว่ามาก และไม่มี source code หรือเครื่องมือ build ติดไป ปลอดภัยกว่า\n\n"
    "ตัวเลขขนาดเป็นของโปรเจกต์ตัวอย่าง frontend ที่ใช้ nginx เหลือ 76 MB, Go เหลือ 39 MB"))
code(s, 1.1, 2.45, 9.4, 6.95, """# ---------- ขั้นที่ 1: build ----------
FROM node:24-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# ---------- ขั้นที่ 2: run ----------
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80""", size=19, hl=("AS build", "--from=build"))
for i, (t, d, f, cl) in enumerate([("ขั้น build", "มี Node และ node_modules ทั้งหมด ใช้แล้วทิ้ง", PEACH, ORANGE),
                                   ("ขั้น run", "มีแค่ผล build + nginx image เล็กและปลอดภัย", TAN, BROWN),
                                   ("ขนาด image ตัวอย่าง", "Vue/Angular 76 MB, Go 39 MB, NestJS 309 MB, Spring ~500 MB", CARD, DARK)]):
    card(s, 10.8, 2.45 + i * 2.35, 8.1, 2.15, t, d, fill=f, tcolor=cl, bsize=19)

# ---------------------------------------------------------------- build vs run env
s = D.new(title="Frontend: ค่าถูกฝังตอน Build หรืออ่านตอนรัน", notes=(
    "frontend มีเรื่องที่ต่างจาก backend คือโค้ดไปทำงานใน browser ของผู้ใช้ ไม่ได้อยู่ใน container\n\n"
    "Vite และ Next.js อ่านค่าตอน build แล้วฝังลงไฟล์ JavaScript เปลี่ยน URL ต้อง build image ใหม่ ส่งค่าด้วย --build-arg\n"
    "Nuxt, Angular และ HTML ในตัวอย่างของเรา อ่านค่าตอน container เริ่ม image เดียวใช้ได้ทุกที่ ส่งค่าด้วย -e\n\n"
    "อีกเรื่องคือ URL ของ API ใน frontend คือที่อยู่ที่ browser ของผู้ใช้เรียก ต้องเป็นโดเมนของ server ไม่ใช่ชื่อ service ภายใน"))
card(s, 1.1, 2.45, 8.7, 2.7, "อ่านตอน build", [[{"t": "ค่าถูกฝังลงไฟล์ JS ตอน npm run build เปลี่ยน URL ต้อง build image ใหม่ ส่งด้วย "}, {"t": "--build-arg", "font": MONO, "c": ORANGE, "b": True}]], fill=PEACH, tsize=24, bsize=19)
card(s, 10.2, 2.45, 8.7, 2.7, "อ่านตอนรัน", [[{"t": "ค่าถูกอ่านตอน container เริ่ม image เดียวใช้ได้ทุกที่ ส่งด้วย "}, {"t": "-e", "font": MONO, "c": BROWN, "b": True}]], fill=TAN, tcolor=BROWN, tsize=24, bsize=19)
table(s, 1.1, 5.45, [4.0, 7.4, 3.2, 3.2], [
    ["Framework", "ตัวแปร URL ของ API", "อ่านตอน", "image"],
    ["Vue + Vite", "VITE_API_BASE_URL", "build", "nginx"],
    ["Next.js", "NEXT_PUBLIC_API_URL", "build", "Node"],
    ["Nuxt", "NUXT_PUBLIC_API_BASE", "รัน", "Node"],
    ["Angular, HTML", "API_BASE_URL → config.js", "รัน", "nginx"],
], head_fills=[DARK] * 4, size=18, head_size=18, row_h=0.72, head_h=0.62, fonts={1: MONO},
    fills={(1, 2): PEACH, (2, 2): PEACH, (3, 2): TAN, (4, 2): TAN})

# ---------------------------------------------------------------- checklist B/F
s = D.new(title="สิ่งที่ต้องแก้ในโค้ด: B1–B6 และ F1–F3", notes=(
    "จากหลักการทั้งหมด สรุปเป็น checklist ที่เอกสารทุก stack ใช้ชุดเดียวกัน\n\n"
    "backend 6 ข้อ: listen 0.0.0.0 และ port จาก env, ฐานข้อมูลจาก env, CORS จาก env, route ขึ้นต้นด้วย /api, สร้างตารางเองตอนเริ่ม, commit lock file และไม่ commit .env\n\n"
    "frontend 3 ข้อ: URL ของ API จาก env หรือ config, ตั้งค่า build ของ framework, และ router ทำงานเมื่อ refresh\n\n"
    "วิธีแก้ของแต่ละ stack อยู่ในขั้นที่ 3 ของเอกสาร พร้อมตัวอย่างก่อนแก้และหลังแก้"))
table(s, 1.1, 2.45, [1.2, 7.4], [
    ["", "Backend"],
    ["B1", "listen 0.0.0.0 และอ่าน PORT จาก env"],
    ["B2", "ฐานข้อมูลจาก env (DATABASE_URL)"],
    ["B3", "CORS origin จาก env"],
    ["B4", "ทุก route ขึ้นต้นด้วย /api"],
    ["B5", "สร้างตารางเองตอนเริ่ม"],
    ["B6", "commit lock file ห้าม commit .env"],
], head_fills=[ORANGE, ORANGE], size=19, head_size=19, row_h=0.88, head_h=0.65, first_col_color=ORANGE)
table(s, 10.3, 2.45, [1.2, 7.4], [
    ["", "Frontend"],
    ["F1", "URL ของ API จาก env / config.js"],
    ["F2", "ตั้งค่า build ของ framework (เช่น Next standalone)"],
    ["F3", "refresh หน้าอื่นไม่ 404 (nginx try_files)"],
], head_fills=[BROWN, BROWN], size=19, head_size=19, row_h=0.88, head_h=0.65, first_col_color=BROWN)
box(s, 10.3, 6.4, 8.6, 2.95, CARD)
text(s, 10.6, 6.6, 8.0, 2.6, [[{"t": "ดูได้จากตัวอย่าง", "b": True}], [{"t": "ทุกจุดที่แก้ในโฟลเดอร์ after setup มีคอมเมนต์ [DEPLOY] ค้นด้วย", "size": 18}], [{"t": 'grep -rn "\\[DEPLOY\\]" .', "font": MONO, "c": ORANGE, "size": 18}]], size=20)

# ---------------------------------------------------------------- databases
s = D.new(title="ฐานข้อมูล: ใช้ของเดิมได้ทุกแบบ", notes=(
    "แต่ละทีมใช้ฐานข้อมูลเดิมของตัวเองได้ ไม่ต้องย้าย หลักการเหมือนกันทุกแบบ\n\n"
    "ฐานข้อมูลเป็นอีก container หนึ่ง ใช้ image ทางการ ไม่ต้อง build เอง backend เรียกด้วยชื่อ service ค่าเชื่อมต่อส่งผ่าน env และข้อมูลเก็บใน volume\n\n"
    "ต่างกันแค่ image, port, env ของ image และรูปแบบ URL ตามตาราง MongoDB ไม่ต้องสร้างตารางเอง ส่วน Supabase อยู่บน cloud จึงไม่มี container ฐานข้อมูล ต้องใช้ Session pooler และ SSL\n\n"
    "โค้ดเชื่อมต่อของแต่ละ stack อยู่ในภาคผนวก ก ของเอกสาร backend และสรุปรวมใน database.pdf"))
table(s, 1.1, 2.45, [3.4, 4.6, 4.6, 5.2], [
    ["", "PostgreSQL", "MySQL", "MongoDB"],
    ["image", "postgres:17-alpine", "mysql:8.4", "mongo:8"],
    ["host:port ใน compose", "postgres:5432", "mysql:3306", "mongo:27017"],
    ["URL", "postgresql://u:p@postgres/db", "mysql://u:p@mysql/db", "mongodb://u:p@mongo/db"],
    ["volume", "/var/lib/postgresql/data", "/var/lib/mysql", "/data/db"],
    ["B5 สร้างตาราง", "ต้องทำ", "ต้องทำ", "ไม่ต้อง"],
], head_fills=[DARK, ORANGE, BROWN, GRAY], size=16, head_size=18, row_h=0.72, head_h=0.62, fonts={1: MONO, 2: MONO, 3: MONO})
card(s, 1.1, 7.0, 8.7, 2.4, "Supabase / SQLite", "Supabase: ไม่มี container ใช้ Session pooler + SSL   SQLite: ไฟล์ต้องอยู่ใน volume", fill=CARD, tcolor=DARK, bsize=18)
card(s, 10.2, 7.0, 8.7, 2.4, "ดูโค้ดของแต่ละ stack", "ภาคผนวก ก ของเอกสาร backend และ docs/database.pdf", fill=PEACH, bsize=18)

# ---------------------------------------------------------------- naming, tag, platform, secrets
s = D.new(title="ชื่อ Image, Tag, CPU และความลับ", notes=(
    "ชื่อ image มี 4 ส่วน registry, username, ชื่อ repository และ tag ถ้าไม่ใส่ registry จะหมายถึง Docker Hub และ username ต้องตรงกับบัญชีที่ login\n\n"
    "tag ต้องเป็นเลขเวอร์ชันเสมอ เพื่อให้ย้อนกลับได้\n\n"
    "Mac ชิป Apple เป็น CPU แบบ arm64 แต่ server ส่วนใหญ่เป็น amd64 ต้อง build ด้วย --platform linux/amd64\n\n"
    "Docker Hub แบบฟรีเป็น public ใครก็ pull และเปิดดูข้างใน image ได้ ห้ามมีรหัสผ่านหรือไฟล์ .env อยู่ใน image"))
segs = [("docker.io/", GRAY, "registry", "ไม่ใส่ = Docker Hub"), ("myuser/", ORANGE, "user", "ตรงกับบัญชีที่ login"),
        ("shop-backend", BROWN, "repository", "<project>-frontend / -backend"), (":1.0.0", DARK, "tag", "เวอร์ชันของ image")]
for (t, cl, lb, d), x, w in zip(segs, [1.1, 4.95, 8.8, 14.0], [3.7, 3.7, 5.05, 4.9]):
    box(s, x, 2.5, w, 1.5, CARD)
    text(s, x, 2.5, w, 1.5, t, size=30, bold=True, font=MONO, color=cl, align="c", anchor="m")
    text(s, x, 4.15, w, 0.5, lb, size=19, bold=True, color=cl, align="c")
    text(s, x, 4.65, w, 0.8, d, size=16, color=GRAY, align="c")
for i, (t, d, f, cl) in enumerate([("Tag = เวอร์ชัน", "ใช้ 1.0.0, 1.0.1 ไม่ใช้แค่ latest จะได้ย้อนกลับเวอร์ชันเดิมได้", PEACH, ORANGE),
                                   ("CPU ของ server", "Mac ชิป Apple ต้อง build ด้วย --platform linux/amd64 ไม่งั้นขึ้น exec format error", TAN, BROWN),
                                   ("ความลับ", "image บน Docker Hub ฟรีเป็น public ห้ามมี .env รหัสผ่าน หรือ API key", CARD, DARK)]):
    card(s, 1.1 + i * 6.0, 5.85, 5.8, 3.55, t, d, fill=f, tcolor=cl, tsize=22, bsize=19)

# ================================================================ PART 2 tools
D.section("02", "PART 2", "เครื่องมือที่ใช้", notes="ส่วนที่สอง เครื่องมือที่จะใช้ใน Lab")

# ---------------------------------------------------------------- tools overview
s = D.new(title="เครื่องมือใน Lab นี้", notes=(
    "เครื่องมือที่ต้องมีในเครื่องทุกคน\n\n"
    "Docker Desktop คือโปรแกรมหลัก มีทั้ง Docker Engine, คำสั่ง docker และ docker compose\n"
    "Docker Hub คือ registry ที่เก็บ image ต้องสมัครบัญชีและสร้าง access token\n"
    "Git ใช้จัดการโค้ด ผู้ใช้ Windows จะได้ Git Bash มาด้วย ใช้รันคำสั่งในเอกสาร\n"
    "VS Code แนะนำมี extension Docker ไว้ดู container\n"
    "pgAdmin หรือ DBeaver ใช้ดูข้อมูลใน PostgreSQL\n"
    "curl และ DevTools ของ browser ใช้ทดสอบ API และดู request"))
table(s, 1.1, 2.45, [4.2, 8.6, 5.0], [
    ["เครื่องมือ", "ใช้ทำอะไร", "ตรวจว่าพร้อม"],
    ["Docker Desktop", "รัน container, คำสั่ง docker และ docker compose", "docker version"],
    ["Docker Hub", "เก็บ image ให้ server ดึงไปใช้", "สมัครบัญชี + access token"],
    ["Git / Git Bash", "จัดการโค้ด, Windows ใช้ Git Bash รันคำสั่ง", "git --version"],
    ["VS Code", "แก้โค้ด, terminal, extension Docker", "–"],
    ["DBeaver / Compass", "ดูข้อมูลในฐานข้อมูล (Compass สำหรับ MongoDB)", "ต่อ localhost ได้"],
    ["curl / DevTools (F12)", "เรียก API, ดู request และ CORS error", "curl --version"],
], head_fills=[DARK, ORANGE, BROWN], size=18, head_size=19, row_h=0.88, head_h=0.65, fonts={2: MONO})
text(s, 1.1, 8.95, 17.8, 0.5, "พื้นที่ดิสก์ว่างอย่างน้อย 15 GB (build image ใช้พื้นที่มาก ถ้าดิสก์เต็ม Docker จะค้าง)", size=17, color=GRAY)

# ---------------------------------------------------------------- windows / mac
s = D.new(title="ตั้งค่าเครื่อง Windows และ Mac", notes=(
    "Windows: Docker Desktop ต้องใช้ WSL 2 ถ้ายังไม่มี ให้เปิด PowerShell แบบ Run as administrator แล้วพิมพ์ wsl --install แล้วรีสตาร์ทเครื่อง\n"
    "คำสั่งในเอกสารทั้งหมดเขียนแบบ bash ให้ใช้ Git Bash เพราะ PowerShell เขียนการตั้ง env, การขึ้นบรรทัดใหม่ และ curl ต่างกัน\n"
    "อีกเรื่องคือ git บน Windows แปลงไฟล์เป็น CRLF ไฟล์สคริปต์ที่รันใน Linux จะพัง ตัวอย่างใส่ .gitattributes และ sed ใน Dockerfile แก้ไว้แล้ว\n\n"
    "Mac: ดาวน์โหลด Docker Desktop ให้ตรงชิป และตอน push ต้องใส่ --platform linux/amd64"))
card(s, 1.1, 2.45, 8.7, 6.95, "Windows", [
    {"p": [{"t": "Docker Desktop ใช้ WSL 2: ", "b": True}, "PowerShell (Run as administrator) → wsl --install → รีสตาร์ท"], "bullet": True, "after": 10},
    {"p": [{"t": "ใช้ Git Bash รันทุกคำสั่ง ", "b": True}, "(มากับ Git for Windows) หรือเลือก Git Bash ใน terminal ของ VS Code"], "bullet": True, "after": 10},
    {"p": [{"t": "ไฟล์ .sh / mvnw ต้องเป็น LF: ", "b": True}, "ใช้ .gitattributes จากตัวอย่าง"], "bullet": True, "after": 10},
    {"p": [{"t": "มี PostgreSQL ติดตั้งในเครื่องอยู่แล้ว: ", "b": True}, "port 5432 ชน ใช้ 5433 แทน"], "bullet": True},
], fill=CARD, tcolor=DARK, tsize=26, bsize=21)
card(s, 10.2, 2.45, 8.7, 6.95, "Mac", [
    {"p": [{"t": "Docker Desktop ให้ตรงชิป: ", "b": True}, "Apple Silicon (M1–M4) หรือ Intel"], "bullet": True, "after": 10},
    {"p": [{"t": "ใช้ Terminal ", "b": True}, "คำสั่งในเอกสารใช้ได้ทันที"], "bullet": True, "after": 10},
    {"p": [{"t": "ตอน push ใส่ --platform linux/amd64 ", "b": True}, "server ส่วนใหญ่เป็น amd64 (build จะช้ากว่าปกติ)"], "bullet": True, "after": 10},
    {"p": [{"t": "ไฟล์ที่สิทธิ์อ่านเฉพาะเจ้าของ: ", "b": True}, "chmod -R go+rX . ก่อน build"], "bullet": True},
], fill=PEACH, tsize=26, bsize=21)

# ---------------------------------------------------------------- docker CLI
s = D.new(title="คำสั่ง Docker ที่ใช้บ่อย", notes=(
    "คำสั่งที่จะใช้ใน Lab มีไม่มาก\n\n"
    "build สร้าง image, run รัน container, ps ดูว่ามีอะไรรันอยู่, logs ดู log เวลาพัง, exec เข้าไปรันคำสั่งใน container "
    "images ดูขนาด, login push ส่งขึ้น Docker Hub และ system prune ล้างพื้นที่เมื่อดิสก์เต็ม"))
table(s, 1.1, 2.45, [8.6, 9.2], [
    ["คำสั่ง", "ใช้ทำอะไร"],
    ["docker build -t myapp:test .", "สร้าง image จาก Dockerfile ในโฟลเดอร์นี้"],
    ["docker run --rm -p 8081:80 -e KEY=ค่า myapp:test", "รัน container, map port, ส่ง env"],
    ["docker ps   /   docker ps -a", "ดู container ที่รันอยู่ / ทั้งหมด"],
    ["docker logs -f <ชื่อ>", "ดู log ของ container (เวลาพัง)"],
    ["docker exec -it <ชื่อ> sh", "เข้าไปรันคำสั่งใน container"],
    ["docker images", "ดู image และขนาด"],
    ["docker login   /   docker push <ชื่อ>:<tag>", "ส่ง image ขึ้น Docker Hub"],
    ["docker system prune -a", "ล้าง image และ cache ที่ไม่ใช้ (ดิสก์เต็ม)"],
], head_fills=[ORANGE, DARK], size=17, head_size=18, row_h=0.74, head_h=0.6, fonts={0: MONO}, first_col_bold=False)

# ---------------------------------------------------------------- compose
s = D.new(title="Docker Compose: รันหลาย Container พร้อมกัน", notes=(
    "backend ต้องมีฐานข้อมูล จึงใช้ docker compose รันทั้ง 2 อย่างพร้อมกันจากไฟล์ compose.yaml\n\n"
    "แต่ละ service คือ container 1 ตัว image ใช้ image ที่มีอยู่ build ใช้ Dockerfile ในโฟลเดอร์ environment ส่งค่า ports map port "
    "และ depends_on รอให้ฐานข้อมูลพร้อมก่อน\n\n"
    "ทุก service อยู่ใน network เดียวกัน เรียกกันด้วยชื่อ service ใน Lab ใช้ไฟล์นี้ทดสอบในเครื่อง ส่วนบน server ใช้อีกไฟล์ที่อ้างถึง image จาก Docker Hub แทน build"))
code(s, 1.1, 2.45, 9.6, 6.95, """services:
  postgres:
    image: postgres:17-alpine
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: change-me
      POSTGRES_DB: app_db

  backend:
    build: .
    environment:
      DATABASE_URL: postgresql://app:change-me@postgres:5432/app_db
    ports:
      - "3000:3000"
    depends_on:
      - postgres""", size=14.5, hl=("@postgres", "build: ."))
for i, (t, d) in enumerate([("service", "container 1 ตัว เรียกกันด้วยชื่อ service"), ("image / build", "ใช้ image ที่มีอยู่ หรือ build จาก Dockerfile"),
                            ("environment / ports", "ส่งค่า env และ map port"), ("คำสั่ง", "docker compose up --build / down -v")]):
    card(s, 11.0, 2.45 + i * 1.78, 7.9, 1.6, t, d, fill=PEACH if i % 2 == 0 else TAN, tcolor=ORANGE if i % 2 == 0 else BROWN, bsize=18, pad=0.22, gap=0.02)

# ---------------------------------------------------------------- docs
s = D.new(title="เอกสาร Deployment-Setup", notes=(
    "เครื่องมือสุดท้ายคือ repo Deployment-Setup ที่จะใช้ทำ Lab\n\n"
    "docs มีเอกสาร PDF แยกตาม stack 11 ไฟล์และเอกสารฐานข้อมูล ทุกไฟล์มีขั้นที่ 0 ถึง 7 เหมือนกัน "
    "ขั้นที่ 0 เตรียมเครื่อง ขั้นที่ 2 ตรวจ ขั้นที่ 3 แก้โค้ด ขั้นที่ 4 เพิ่มไฟล์ Docker ขั้นที่ 5 ทดสอบ ขั้นที่ 6 push ส่วนขั้นที่ 7 ไว้คาบหน้า\n\n"
    "after setup และ before setup เป็นแค่ตัวอย่าง after setup แก้ครบแล้ว ใช้ copy ไฟล์ Docker และดูเทียบ before setup คือก่อนแก้ ไว้ลองฝึก งานจริงทุกทีมทำกับโปรเจกต์ของตัวเอง"))
code(s, 1.1, 2.45, 8.4, 6.95, """Deployment-Setup/
├── docs/
│   ├── database.pdf
│   ├── frontend-<stack>.pdf
│   └── backend-<stack>.pdf
├── after setup/     แก้ครบแล้ว
│   ├── frontend/<stack>/
│   └── backend/<stack>/
├── before setup/    ก่อนแก้
└── scripts/""", size=20)
for i, (t, d, f, cl) in enumerate([("ขั้นในเอกสาร", "0 เตรียมเครื่อง, 2 ตรวจ, 3 แก้โค้ด, 4 ไฟล์ Docker, 5 ทดสอบ, 6 push (7 คาบหน้า)", PEACH, ORANGE),
                                   ("ทุกขั้นมี \"ตรวจ\"", "บอกผลที่ควรได้ ไม่ได้ผลตามนั้นอย่าเพิ่งไปขั้นถัดไป", TAN, BROWN),
                                   ("after / before setup = ตัวอย่าง", "ใช้ดูเทียบและ copy ไฟล์ Docker งานจริงทำกับโปรเจกต์ของทีม", CARD, DARK)]):
    card(s, 9.8, 2.45 + i * 2.35, 9.1, 2.15, t, d, fill=f, tcolor=cl, bsize=19)

# ================================================================ PART 3 mission
D.section("03", "LAB", "ภารกิจของแต่ละกลุ่ม", notes="ส่วนสุดท้าย สิ่งที่แต่ละกลุ่มต้องทำในเวลาที่เหลือ")

s = D.new(title="ภารกิจและผลลัพธ์", notes=(
    "แต่ละกลุ่มทำตามลำดับนี้\n\n"
    "งานทั้งหมดทำกับโปรเจกต์ของทีมเอง โฟลเดอร์ตัวอย่างใช้ดูเทียบและ copy ไฟล์ Docker ทำเอกสารของ backend และ frontend ของตัวเองตั้งแต่ขั้นที่ 0 ถึง 6 ถ้าฐานข้อมูลไม่ใช่ PostgreSQL ดูภาคผนวก ก "
    "แบ่งคนในกลุ่มทำ frontend และ backend พร้อมกันได้\n\n"
    "ผลลัพธ์ที่ต้องได้คือ image 2 ตัวบน Docker Hub เป็น linux/amd64 และงานทั้งหมด commit อยู่บน branch deploy-setup "
    "ถ้าทำไม่เสร็จในคาบ ให้ทำต่อให้เสร็จก่อนคาบถัดไป เพราะคาบหน้าจะเริ่มจาก pull image ไปรันบน server ทันที"))
mission = [("0", "ทำกับโปรเจกต์ของทีม (ตัวอย่างใช้แค่ดูเทียบ)", "after setup/<frontend|backend>/<stack>/"),
           ("1", "เตรียม backend ขั้นที่ 0–6 (+ ภาคผนวก ก ถ้าไม่ใช่ PostgreSQL)", "docs/backend-<stack>.pdf"),
           ("2", "เตรียม frontend ขั้นที่ 0–6", "docs/frontend-<stack>.pdf"),
           ("3", "ทดสอบ frontend คู่กับ backend ในเครื่อง", "CORS_ORIGIN=http://localhost:8081")]
for i, (n, t, d) in enumerate(mission):
    y = 2.45 + i * 1.32
    box(s, 1.1, y, 11.3, 1.17, CARD)
    circle_num(s, 1.35, y + 0.23, 0.7, n)
    text(s, 2.3, y, 9.9, 1.17, [[{"t": t, "b": True, "size": 20}], [{"t": d, "font": MONO, "size": 16, "c": ORANGE}]], anchor="m", spacing=1.0)
box(s, 12.7, 2.45, 6.2, 6.95, PEACH)
label(s, 13.0, 2.75, 3.0, 0.55, "ผลลัพธ์", fill=ORANGE, size=16)
text(s, 13.0, 3.55, 5.6, 5.6, [{"p": d, "bullet": True, "after": 8} for d in [
    "<user>/<project>-backend:1.0.0 บน Docker Hub", "<user>/<project>-frontend:1.0.0 บน Docker Hub", "ทั้งคู่เป็น linux/amd64",
    "ไม่มี .env หรือรหัสผ่านใน repo และ image", "งาน commit บน branch deploy-setup"]], size=18)
text(s, 1.1, 7.85, 11.3, 1.5, "แบ่งคนทำ frontend และ backend พร้อมกันได้ ทำไม่เสร็จในคาบให้ทำต่อก่อนคาบถัดไป", size=18, color=GRAY)

# ---------------------------------------------------------------- debugging
s = D.new(title="เมื่อติดปัญหา", notes=(
    "วิธีหาสาเหตุเวลาติด\n\n"
    "1. อ่าน error ให้จบ บรรทัดสุดท้ายมักบอกสาเหตุ\n2. ถ้า container หยุดเอง ดู log ด้วย docker compose logs\n"
    "3. ปัญหาฝั่งหน้าเว็บ เปิด F12 ดูแท็บ Console และ Network\n4. เทียบไฟล์ของเรากับไฟล์ใน after setup\n5. ดูภาคผนวกปัญหาที่พบบ่อยในเอกสาร\n\n"
    "ตารางขวาคืออาการที่เจอบ่อยที่สุดและสาเหตุ"))
for i, t in enumerate(["อ่าน error ให้จบ", "ดู log: docker compose logs", "หน้าเว็บ: F12 → Console / Network", "เทียบกับ after setup", "ดูภาคผนวกในเอกสาร"]):
    y = 2.45 + i * 1.42
    box(s, 1.1, y, 6.6, 1.25, CARD)
    circle_num(s, 1.35, y + 0.27, 0.7, i + 1)
    text(s, 2.3, y, 5.3, 1.25, t, size=18, bold=True, anchor="m")
table(s, 8.0, 2.45, [5.4, 5.5], [
    ["อาการ", "สาเหตุ"],
    ["ECONNREFUSED 127.0.0.1:5432", "ยังต่อฐานข้อมูลที่ localhost"],
    ["CORS error ใน browser", "CORS_ORIGIN ไม่ตรงกับ URL เว็บ"],
    ["refresh แล้ว 404", "ไม่มี try_files ใน nginx.conf"],
    ["Cannot connect to Docker daemon", "ยังไม่ได้เปิด Docker Desktop"],
    ["port is already allocated", "port ชนกับโปรแกรมอื่น"],
    ["exec format error (server)", "ไม่ได้ใส่ --platform linux/amd64"],
    ["no space left on device", "ดิสก์เต็ม: docker system prune"],
], head_fills=[DARK, ORANGE], size=15.5, head_size=17, row_h=0.83, head_h=0.6, fonts={0: MONO}, first_col_bold=False)

D.drop_template_slides()
D.save("/home/claude/slides/raw.pptx")
print("slides:", len(D.prs.slides))
