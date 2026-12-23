from common import *

TOOLS_NODE = [["Node.js", "ติดตั้งเวอร์ชัน LTS จาก nodejs.org (ตรงหรือใหม่กว่าที่โปรเจกต์ใช้)", "ติดตั้งจาก nodejs.org หรือ " + c("brew install node"), c("node -v")]]

CD_BACK = """# Mac (Terminal) / Windows (Git Bash)
cd ~/Documents/my-project/backend     # เปลี่ยนเป็น path ของโปรเจกต์
ls                                    # ต้องเห็น {f}"""


def pg_compose(image, port, env, db_image="postgres:17-alpine"):
    return f"""services:
  postgres:
    image: {db_image}          # ให้ตรงกับ version ที่ใช้ตอน dev
    restart: unless-stopped
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: ${{POSTGRES_PASSWORD}}
      POSTGRES_DB: app_db
    volumes:
      - pgdata:/var/lib/postgresql/data     # ข้อมูลอยู่ถาวรแม้ลบ container
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "app", "-d", "app_db"]
      interval: 5s
      retries: 10

  backend:
    image: <user>/{image}:1.0.0     # ใช้ image จาก registry ไม่ build บน server
    restart: unless-stopped
    environment:
{env}
    ports:
      - "{port}:{port}"
    depends_on:
      postgres:
        condition: service_healthy

volumes:
  pgdata:"""


PG_ENV = """POSTGRES_PASSWORD=<รหัสยาว ๆ สุ่มด้วย openssl rand -hex 24>
CORS_ORIGIN=https://<DOMAIN>
# ค่าลับอื่นของโปรเจกต์ เช่น JWT_SECRET=..."""

DB_LOCAL_NOTE = note("ตอน dev ฐานข้อมูลอยู่ที่ " + c("localhost") + " แต่ใน Docker แต่ละ container มี localhost ของตัวเอง ฐานข้อมูลอยู่อีก container ต้องเรียกด้วย <b>ชื่อ service</b> ใน compose (เช่น " + c("postgres") + ") เพราะฉะนั้นค่าเหล่านี้ต้องมาจาก env เท่านั้น", "warn")


def env_test_intro(how):
    return ("รันในเครื่องโดยใช้ค่าจากไฟล์ " + c(".env") + " ที่สร้างในหัวข้อ ENV (แบบเดียวกับที่ Docker จะส่งให้ตอนรัน) โดย" + how + " ถ้าขั้นนี้ผ่าน แปลว่าโค้ดพร้อมแล้ว ปัญหาที่เหลือ (ถ้ามี) จะอยู่ที่ไฟล์ Docker")


def compose_test(port, health="/api/health", healthdb="/api/health/db", extra=""):
    return f"""
<h3>5.1 ทดสอบ backend พร้อมฐานข้อมูลด้วย docker compose</h3>
<p>{c('compose.yaml')} ที่ copy มา จะ build image จาก Dockerfile แล้วเปิด PostgreSQL ให้ด้วย ถ้า app ใช้ env ตัวอื่นเพิ่ม (เช่น {c('JWT_SECRET')}) ให้เพิ่มใต้ {c('environment:')} ของ service {c('backend')} ถ้าใช้ MySQL / MongoDB / Supabase ใช้ compose.yaml จากภาคผนวก ก แทน</p>
{code(f'''# หยุดฐานข้อมูลจากขั้นที่ 2 ก่อน (กัน port ชนกัน)
docker stop dev-postgres

docker compose up --build        # build + รัน รอจนเห็น log ว่า server เปิดแล้ว

# เปิด Git Bash / Terminal อีกหน้าต่าง ที่โฟลเดอร์เดิม
curl http://localhost:{port}{health}
curl http://localhost:{port}{healthdb}
curl -X POST -H "Content-Type: application/json" -d '{{"name":"test"}}' http://localhost:{port}/api/items
curl http://localhost:{port}/api/items      # ต้องเห็นรายการ "test"

# กลับหน้าต่างแรก กด Ctrl+C เพื่อหยุด''', 'bash')}
{extra}
{note('ตรวจ: ' + c(health) + ' ตอบ ' + c('{"status":"ok"}') + ' และ ' + c(healthdb) + ' ตอบว่าต่อฐานข้อมูลได้ ถ้า container หยุดเองให้ดู log ในหน้าต่างแรก ส่วนใหญ่คือ env ผิดหรือต่อฐานข้อมูลไม่ได้', 'ok')}
{volume_check(port)}
"""


def volume_check(port):
    cmds = f"""docker compose down          # ลบ container ทั้งหมด (ไม่ใส่ -v = เก็บ volume ไว้)
docker volume ls             # ต้องเห็น volume <ชื่อโฟลเดอร์>_pgdata (หรือชื่อ volume ของฐานข้อมูลที่ใช้)
docker compose up -d         # สร้าง container ใหม่ รันเบื้องหลัง

# รอสัก 10 วินาทีให้ server เปิด แล้ว
curl http://localhost:{port}/api/items      # ยังต้องเห็นรายการ "test" อยู่

# ทดสอบเสร็จ ล้างทุกอย่างรวมข้อมูลทดสอบ
docker compose down -v"""
    return ('<h3>5.2 ตรวจว่าข้อมูลอยู่ใน volume (ลบ container แล้วข้อมูลต้องไม่หาย)</h3>'
            '<p>บน server ทุกครั้งที่อัปเดต image, container เดิมจะถูกลบแล้วสร้างใหม่ ทดสอบสถานการณ์นี้ในเครื่องก่อน: '
            'ลบ container ทิ้ง สร้างใหม่ แล้วดูว่าข้อมูล ' + c('test') + ' ที่เพิ่มไว้ในข้อ 5.1 ยังอยู่</p>'
            + code(cmds, 'bash')
            + note('ตรวจ: หลัง ' + c('down') + ' แล้ว ' + c('up') + ' ใหม่ รายการ ' + c('test') + ' ยังอยู่ ถ้าหาย แปลว่าข้อมูลไม่ได้อยู่ใน volume '
                   'ให้ตรวจว่า service ฐานข้อมูลมี ' + c('volumes:') + ' และ path ฝั่งขวาของ ' + c(':') + ' ตรงกับโฟลเดอร์ข้อมูลของฐานข้อมูลนั้น (ตารางในภาคผนวก ก)', 'ok'))


TROUBLE_LOCALHOST = [c("ECONNREFUSED 127.0.0.1:5432") + " / " + c("connection refused"), "ยังต่อฐานข้อมูลที่ localhost (B2) ใน compose ต้องใช้ " + c("@postgres:5432")]

# ====================================================================== NestJS
NEST = dict(
    id="nestjs", kind="backend", folder="backend/nestjs", side_name="backend", side_dir="backend",
    title="NestJS + TypeORM", subtitle="NestJS 10–12, Node.js 20 ขึ้นไป, TypeScript, PostgreSQL",
    meta=[("image ที่ได้", "node:24-alpine"), ("port ใน container", "3000"), ("ขนาด image ตัวอย่าง", "309 MB"), ("คำสั่งเริ่ม", "node dist/main.js")],
    fits=["Backend ที่สร้างด้วย NestJS 10 ขึ้นไป บน Node.js 20 ขึ้นไป", "ใช้ TypeORM กับ PostgreSQL",
          "ใช้ MySQL (TypeORM) หรือ MongoDB (Mongoose) ก็ได้ ดูภาคผนวก ก ถ้าใช้ Prisma ให้ใช้เอกสาร NestJS + Prisma แทน"],
    tools=TOOLS_NODE, root_file="package.json", cd_example=CD_BACK.format(f="package.json, src/, nest-cli.json"),
    overview=f"""<p>NestJS เขียนด้วย TypeScript ต้อง compile เป็น JavaScript ในโฟลเดอร์ {c('dist/')} ก่อนรัน Dockerfile จึงแบ่ง 2 ขั้น: ขั้นแรก build และตัด devDependencies ออก ขั้นที่สองเอาแค่ {c('dist/')} กับ {c('node_modules')} ที่ใช้จริงไปรัน</p>
{flow('npm ci', 'nest build → dist/', 'npm prune --omit=dev', 'image ใหม่: dist + node_modules → node dist/main.js')}""",
    prechecks=[
        [c("node -v"), "v20 ขึ้นไป", "อัปเดต Node.js"],
        [c("npm ci"), "ติดตั้งครบ ไม่มี error", "lock file ไม่ตรงกับ package.json: รัน " + c("npm install") + " แล้ว commit " + c("package-lock.json")],
        [c("npm run build"), "ไม่มี error สีแดง", "แก้ type error ที่แสดง"],
        [c("ls dist"), "เห็น " + c("main.js") + " (หรือ " + c("src/main.js") + ") <b>จด path นี้ไว้</b> ใช้ใน Dockerfile", "ดู " + c("outDir") + " ใน tsconfig.json"],
    ],
    grep='grep -rn "localhost\\|127.0.0.1\\|password" src/',
    changes=f"""
{h3('B1 B3 B4', 'src/main.ts: listen 0.0.0.0, CORS, prefix /api')}
{ba('''async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.enableCors({ origin: "http://localhost:5173" });
  await app.listen(3000);
}''', '''async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.setGlobalPrefix("api");                        // B4
  app.enableCors({
    origin: process.env.CORS_ORIGIN ?? true,         // B3
  });
  await app.listen(process.env.PORT ?? 3000, "0.0.0.0"); // B1
}''', 'typescript')}
{ul(['โปรเจกต์จาก ' + c('nest new') + ' รุ่นใหม่อ่าน ' + c('process.env.PORT') + ' ให้แล้ว แต่ยังไม่ได้ระบุ ' + c('"0.0.0.0"'),
     'ถ้า frontend เรียก path ที่ขึ้นต้นด้วย ' + c('/api') + ' อยู่แล้ว (เช่น controller ชื่อ ' + c("@Controller('api/users')") + ') ไม่ต้องใส่ ' + c('setGlobalPrefix') + ' ซ้ำ ให้ตรวจว่าทุก route ขึ้นต้นด้วย ' + c('/api') + ' ครั้งเดียว',
     'ถ้าเปิด CORS แบบ ' + c('credentials: true') + ' (ส่ง cookie) ต้องระบุ origin เป็นค่าจริง ใช้ ' + c('true') + ' ไม่ได้'])}
{h3('B2 B5', 'src/app.module.ts: ฐานข้อมูลจาก env + สร้างตารางอัตโนมัติ')}
{ba('''TypeOrmModule.forRoot({
  type: "postgres",
  host: "localhost",
  port: 5432,
  username: "postgres",
  password: "1234",
  database: "app_db",
  autoLoadEntities: true,
  synchronize: true,
}),''', '''TypeOrmModule.forRoot({
  type: "postgres",
  url: process.env.DATABASE_URL,        // B2
  autoLoadEntities: true,
  // B5: สร้างตารางตอนเริ่ม ปิดได้ด้วย DB_SYNC=false
  synchronize: process.env.DB_SYNC !== "false",
}),''', 'typescript')}
{DB_LOCAL_NOTE}
{ul(['ถ้าใช้ ' + c('@nestjs/config') + ' (' + c('ConfigService') + ') อยู่แล้ว ใช้ ' + c("config.get('DATABASE_URL')") + ' ใน ' + c('forRootAsync') + ' ได้ ผลเหมือนกัน',
     'ถ้าระบุ ' + c('entities: [...]') + ' แทน ' + c('autoLoadEntities') + ' ห้ามใช้ path ' + c('src/**/*.entity.ts') + ' เพราะใน image ไม่มีโฟลเดอร์ src ให้ใช้ ' + c('autoLoadEntities: true') + ' หรือ ' + c("__dirname + '/**/*.entity.js'")])}
{h3('B6', 'package.json, lock file และความลับ')}
{ul(['ต้องมี ' + c('"build": "nest build"') + ' และ commit ' + c('package-lock.json') + ' (ห้ามอยู่ใน .gitignore)',
     c('.env') + ' ต้องอยู่ใน ' + c('.gitignore') + ' ค่าลับ (JWT_SECRET, SMTP_PASS, API key) อ่านจาก ' + c('process.env') + ' ทั้งหมด',
     'NestJS 11 เป็น CommonJS ส่วน NestJS 12 เป็น ESM (' + c('"type": "module"') + ') Dockerfile ใช้ได้ทั้งคู่'])}
{h3('H', 'เพิ่ม health check (ถ้ายังไม่มี)')}
<p>สร้างไฟล์ {c('src/health.controller.ts')} แล้วใส่ {c('HealthController')} ใน {c('controllers: [...]')} ของ {c('AppModule')} ได้ {c('/api/health')} และ {c('/api/health/db')}</p>
{file_block('backend/nestjs', 'src/health.controller.ts')}
{h3('เช็ค', 'library ที่ต้องระวังเป็นพิเศษ', 'b')}
{table(['library', 'ต้องทำอะไร'], [
    ['sharp', 'ใช้กับ ' + c('node:24-alpine') + ' ได้ ถ้า error เรื่อง libvips ให้เปลี่ยนเป็น ' + c('node:24-slim') + ' ทั้ง 2 บรรทัด FROM'],
    ['bcrypt', 'มีส่วนที่ compile ตอนติดตั้ง ถ้า ' + c('npm ci') + ' ใน Docker error ให้เปลี่ยนไปใช้ ' + c('bcryptjs') + ' (API เหมือนกัน)'],
    ['ws / Socket.IO', 'ไม่ต้องตั้งค่าใน image แต่ reverse proxy บน server ต้องส่งต่อ WebSocket ได้'],
    ['Nodemailer', c('SMTP_HOST') + ' / ' + c('SMTP_USER') + ' / ' + c('SMTP_PASS') + ' ส่งผ่าน env ห้าม commit'],
    ['ไฟล์ที่ upload', 'container ลบแล้วไฟล์หาย ต้องเก็บใน volume บน server (เช่น ' + c('./uploads:/app/uploads') + ')'],
], ['22%', '78%'])}
""",
    localtest=dict(intro=env_test_intro("ให้ Node อ่านไฟล์นั้นด้วย " + c("--env-file") + " (Node 20.6 ขึ้นไป)"),
                   cmds='''npm run build
node --env-file=.env dist/main.js     # หรือ dist/src/main.js ตามที่จดไว้

# เปิด Git Bash / Terminal อีกหน้าต่าง
curl http://localhost:3000/api/health''',
                   expect=["log ขึ้น " + c("Nest application successfully started"), "curl ได้คำตอบจาก route ที่ขึ้นต้นด้วย " + c("/api"), "ตารางถูกสร้างในฐานข้อมูล (ดูด้วย pgAdmin / DBeaver)"]),
    files=[("Dockerfile", None), (".dockerignore", c("*.tsbuildinfo") + " ต้องอยู่ใน .dockerignore เพราะ tsconfig ของ Nest เปิด incremental ถ้าไฟล์นี้หลุดเข้า image " + c("nest build") + " อาจไม่สร้าง dist/ แล้ว container ขึ้น " + c("Cannot find module dist/main.js")),
           ("compose.yaml", "ใช้ทดสอบในเครื่องเท่านั้น (บน server ใช้อีกไฟล์ในขั้นที่ 7)")],
    edit_points=ul([c("CMD") + " ใน Dockerfile: path ของไฟล์เริ่มต้นที่จดไว้ในขั้นที่ 2 (" + c("dist/main.js") + " หรือ " + c("dist/src/main.js") + ")",
                    "Node 26: เปลี่ยน " + c("node:24-alpine") + " เป็น " + c("node:26-alpine") + " ทั้ง 2 บรรทัด FROM",
                    c(".env.example") + " copy ไปแล้วในขั้นที่ 3 (หัวข้อ ENV)"]),
    docker_test=compose_test(3000),
    server_compose=pg_compose("<project>-backend", 3000, """      DATABASE_URL: postgresql://app:${POSTGRES_PASSWORD}@postgres:5432/app_db
      CORS_ORIGIN: ${CORS_ORIGIN}"""),
    server_env=PG_ENV,
    troubles=[
        [c("Cannot find module '/app/dist/main.js'"), "path ใน CMD ไม่ตรงกับผล build (ดู " + c("ls dist") + ") หรือ tsbuildinfo หลุดเข้า image"],
        TROUBLE_LOCALHOST,
        ["เรียก API จากนอก container ไม่ได้", "ยัง listen ที่ localhost (B1)"],
        ["404 ที่ /api/...", "ไม่ได้ setGlobalPrefix('api') (B4) หรือใส่ /api ซ้ำ 2 ชั้น"],
        [c('relation "..." does not exist'), "ตารางยังไม่ถูกสร้าง เปิด synchronize หรือรัน migration (B5)"],
        [c("No metadata for \"Entity\" was found"), "ตั้ง entities เป็น path .ts ใช้ autoLoadEntities แทน"],
    ],
    checklist=["B1–B6 ครบ และ grep ไม่เหลือ localhost/รหัสผ่านในโค้ด", "มี " + c("/api/health") + " และ " + c("/api/health/db"), c("docker compose up --build") + " แล้วเรียก API ได้"],
)

# ====================================================================== NestJS + Prisma
PRISMA = dict(NEST)
PRISMA.update(
    id="nestjs-prisma", folder="backend/nestjs-prisma", title="NestJS + Prisma",
    subtitle="NestJS 10–12, Node.js 20 ขึ้นไป, Prisma 5–7, PostgreSQL",
    meta=[("image ที่ได้", "node:24-slim"), ("port ใน container", "3000"), ("ขนาด image ตัวอย่าง", "863 MB"), ("คำสั่งเริ่ม", "migrate deploy → node")],
    fits=["Backend NestJS (หรือ Express) ที่ใช้ Prisma ORM กับ PostgreSQL (MySQL, MongoDB, Supabase ดูภาคผนวก ก)", "เนื้อหาเขียนตาม Prisma 7 และมีหมายเหตุสำหรับ Prisma 5–6 ซึ่งยังพบได้บ่อย",
          "ใช้ " + c("prisma migrate") + " (มีโฟลเดอร์ prisma/migrations) หรือเคยใช้แค่ " + c("db push") + " ก็ได้ (มีวิธีเปลี่ยนในขั้นที่ 3)"],
    cd_example=CD_BACK.format(f="package.json, prisma/, src/"),
    overview=f"""<p>เหมือน NestJS ปกติ แต่มีเรื่องเพิ่มของ Prisma 3 ข้อ: ต้อง <b>generate client ก่อน build</b>, ต้องมี <b>Prisma CLI ตอนรัน</b> เพื่อสร้างตาราง ({c('migrate deploy')}) และ Prisma ต้องใช้ <b>OpenSSL</b> จึงใช้ image แบบ {c('-slim')} (Debian) แทน alpine</p>
{flow('npm ci', 'prisma generate', 'nest build', 'container เริ่ม: prisma migrate deploy → node dist/main.js')}""",
    prechecks=[
        [c("node -v"), "v20 ขึ้นไป", "อัปเดต Node.js"],
        [c("npm ci"), "ติดตั้งครบ ไม่มี error", "lock file ไม่ตรง: " + c("npm install") + " แล้ว commit lock file"],
        [c("npx prisma -v"), "เห็นเวอร์ชันของ " + c("prisma") + " และ " + c("@prisma/client") + " <b>เลขหลักแรกตรงกัน</b>", "ติดตั้งให้ตรงกัน เช่น " + c("npm install -D prisma@7") + " และ " + c("npm install @prisma/client@7")],
        [c("npx prisma generate"), "ขึ้น " + c("Generated Prisma Client"), "ดูว่า schema.prisma ถูกต้อง"],
        [c("ls prisma/migrations"), "มีโฟลเดอร์ migration อย่างน้อย 1 อัน", "ยังไม่มี: ทำหัวข้อ B5 ในขั้นที่ 3"],
        [c("npm run build") + " แล้ว " + c("ls dist"), "ไม่มี error และเห็น " + c("main.js"), "แก้ type error"],
    ],
    changes=f"""
{h3('B1 B3 B4', 'src/main.ts')}
<p>เหมือนเอกสาร NestJS: {c('setGlobalPrefix("api")')}, {c('enableCors({ origin: process.env.CORS_ORIGIN ?? true })')} และ {c('listen(process.env.PORT ?? 3000, "0.0.0.0")')}</p>
{file_block('backend/nestjs-prisma', 'src/main.ts')}
{h3('B2', 'URL ของฐานข้อมูลอ่านจาก env DATABASE_URL')}
<p>ที่อยู่ของ URL ต่างกันตามเวอร์ชัน Prisma ดูเวอร์ชันจาก {c('npx prisma -v')}</p>
{table(['Prisma', 'URL อยู่ที่ไหน', 'ต้องแก้อะไร'], [
    ['5 / 6', c('prisma/schema.prisma') + ' ใน ' + c('datasource db { url = ... }'), 'ใช้ ' + c('url = env("DATABASE_URL")') + ' (ส่วนใหญ่เป็นแบบนี้อยู่แล้ว) ไม่ต้องใช้ adapter'],
    ['7', c('prisma.config.ts') + ' หรือ ' + c('prisma7.config.ts') + ' (สร้างโดย ' + c('prisma init') + ')', 'ใช้ ' + c('process.env["DATABASE_URL"] ?? ""') + ' และสร้าง PrismaClient ด้วย adapter ตามตัวอย่างด้านล่าง'],
], ['14%', '44%', '42%'])}
{file_block('backend/nestjs-prisma', 'prisma7.config.ts')}
{note('ห้ามใช้ ' + c('env("DATABASE_URL")') + ' ในไฟล์ config ของ Prisma 7 เพราะตอน docker build สั่ง ' + c('prisma generate') + ' ยังไม่มีค่านี้ (ไม่มีไฟล์ .env ใน image) แล้ว build จะ error', 'warn')}
{file_block('backend/nestjs-prisma', 'src/prisma.service.ts')}
{h3('B5', 'สร้างตารางด้วย migration (ต้อง commit โฟลเดอร์ prisma/migrations)')}
<p>container จะรัน {c('prisma migrate deploy')} ก่อนเปิด server ทุกครั้ง ซึ่งใช้ไฟล์ใน {c('prisma/migrations/')} ถ้าโปรเจกต์เคยใช้แค่ {c('npx prisma db push')} จะยังไม่มีโฟลเดอร์นี้ ให้สร้างครั้งแรกด้วยฐานข้อมูลเปล่าจากขั้นที่ 2:</p>
{code('''# ใช้ฐานข้อมูลเปล่า (dev-postgres จากขั้นที่ 2) ถ้ามีตารางเก่าอยู่ให้ลบ container แล้วสร้างใหม่ก่อน
# ค่า DATABASE_URL อ่านจากไฟล์ .env (copy จาก .env.example)
npx prisma migrate dev --name init      # ได้โฟลเดอร์ prisma/migrations/<เวลา>_init/
git add prisma/migrations
git commit -m "add prisma migrations"

# ทุกครั้งที่แก้ schema.prisma
npx prisma migrate dev --name <ชื่อการเปลี่ยนแปลง>''', 'bash')}
{h3('B6', 'package.json: ย้าย prisma ไปไว้ใน dependencies')}
{ba('''"dependencies": {
  "@prisma/client": "^7.10.1",
  ...
},
"devDependencies": {
  "prisma": "^7.10.1",
  ...
}''', '''"dependencies": {
  "@prisma/client": "^7.10.1",
  "prisma": "^7.10.1",   // ใช้ตอนรัน (migrate)
  ...
},
"devDependencies": { ... }''', 'json')}
{code('npm install prisma@7 --save-prod      # ใส่เลขหลักแรกให้ตรงกับ @prisma/client แล้ว commit package.json + package-lock.json', 'bash')}
{ul(['ไม่ commit โค้ดที่ generate (' + c('src/generated') + ' หรือ ' + c('node_modules/.prisma') + ') Dockerfile สั่ง generate ให้เอง',
     'ติดตั้ง Prisma ให้ระบุเวอร์ชันเสมอ เช่น ' + c('prisma@7') + ' เพราะ npm อาจให้ Prisma 8 (ยังเป็นรุ่นทดลอง) ซึ่งเปลี่ยนคำสั่ง init และ migrate ทั้งหมด'])}
{h3('H', 'health check')}
<p>ใช้ไฟล์ {c('src/health.controller.ts')} จากตัวอย่าง (เรียก {c('this.prisma.$queryRaw`SELECT 1`')} เพื่อตรวจฐานข้อมูล) แล้วใส่ใน {c('controllers')} ของ AppModule</p>
""",
    localtest=dict(intro=env_test_intro("รันคำสั่งด้านล่าง (Prisma อ่าน " + c(".env") + " เอง ส่วน Node ใช้ " + c("--env-file") + ")"),
                   cmds='''npx prisma generate && npm run build
npx prisma migrate deploy                # สร้างตารางตาม migrations
node --env-file=.env dist/main.js

# อีกหน้าต่าง
curl http://localhost:3000/api/health''',
                   expect=[c("migrate deploy") + " ขึ้นว่า apply migration สำเร็จ หรือ " + c("No pending migrations"), "server เปิดได้และ curl ได้คำตอบ"]),
    files=[("Dockerfile", None), (".dockerignore", None), ("compose.yaml", "ใช้ทดสอบในเครื่องเท่านั้น")],
    edit_points=ul(["บรรทัด " + c("COPY --from=build /app/prisma7.config.ts ./") + ": เปลี่ยนเป็นชื่อไฟล์ config ของโปรเจกต์ (" + c("prisma.config.ts") + ") หรือ<b>ลบบรรทัดนี้</b>ถ้าเป็น Prisma 5–6 ที่ไม่มีไฟล์ config",
                    c("CMD") + ": path ของ main.js ตามที่จดไว้",
                    "Node 26: เปลี่ยน " + c("node:24-slim") + " เป็น " + c("node:26-slim") + " ทั้ง 2 บรรทัด"]),
    docker_test=compose_test(3000),
    server_compose=pg_compose("<project>-backend", 3000, """      DATABASE_URL: postgresql://app:${POSTGRES_PASSWORD}@postgres:5432/app_db
      CORS_ORIGIN: ${CORS_ORIGIN}"""),
    troubles=[
        [c("Cannot find module './generated/prisma/client.js'") + " / " + c("@prisma/client did not initialize"), "ลืม " + c("RUN npx prisma generate") + " ก่อน npm run build"],
        [c("prisma: not found") + " ตอน container เริ่ม", "prisma อยู่ใน devDependencies แล้วโดน " + c("npm prune") + " ตัด ย้ายไป dependencies (B6)"],
        [c("libssl") + " / " + c("openssl") + " not found", "ใช้ alpine เปลี่ยนเป็น " + c("node:24-slim") + " + ติดตั้ง openssl ตามตัวอย่าง"],
        ["ตารางไม่ถูกสร้าง / " + c("No migration found"), "ไม่มี prisma/migrations ใน repo (B5)"],
        [c("datasource.url") + " error ตอน build", "ใช้ env() ในไฟล์ config เปลี่ยนเป็น " + c('process.env["DATABASE_URL"] ?? ""')],
        [c("COPY failed: ... prisma7.config.ts: not found"), "ชื่อไฟล์ config ไม่ตรง แก้บรรทัด COPY หรือลบทิ้ง (Prisma 5–6)"],
        TROUBLE_LOCALHOST,
    ],
    checklist=["B1–B6 ครบ", "มีโฟลเดอร์ " + c("prisma/migrations") + " ใน repo", c("prisma") + " อยู่ใน dependencies", c("docker compose up --build") + " แล้ว " + c("/api/health/db") + " ผ่าน"],
)

# ====================================================================== Express
EXPRESS = dict(NEST)
EXPRESS.update(
    id="express", folder="backend/express", title="Express",
    subtitle="Express 4 / 5, Node.js 20 ขึ้นไป, JavaScript หรือ TypeScript, PostgreSQL (pg)",
    meta=[("image ที่ได้", "node:24-alpine"), ("port ใน container", "3000"), ("ขนาด image ตัวอย่าง", "252 MB"), ("คำสั่งเริ่ม", "node src/index.js")],
    fits=["Backend ที่เขียนด้วย Express บน Node.js (JavaScript หรือ TypeScript)", "ต่อ PostgreSQL ด้วย " + c("pg") + ", Sequelize, Knex, TypeORM หรือ Prisma",
          "ใช้ MySQL (mysql2) หรือ MongoDB (Mongoose) ก็ได้ ดูภาคผนวก ก"],
    cd_example=CD_BACK.format(f="package.json และไฟล์เริ่มต้น เช่น index.js / server.js"),
    overview=f"""<p>Express แบบ JavaScript ไม่ต้อง compile จึงใช้ Dockerfile ขั้นเดียว: ติดตั้งเฉพาะ dependencies ที่ใช้ตอนรัน แล้ว copy โค้ดเข้าไป ถ้าเป็น TypeScript ให้ใช้ Dockerfile แบบ 2 ขั้นของเอกสาร NestJS (build → dist)</p>
{flow('npm ci --omit=dev', 'copy โค้ด', 'node src/index.js')}""",
    prechecks=[
        [c("node -v"), "v20 ขึ้นไป", "อัปเดต Node.js"],
        [c("npm ci"), "ติดตั้งครบ ไม่มี error", "lock file ไม่ตรง: " + c("npm install") + " แล้ว commit lock file"],
        [c("cat package.json"), "มี " + c('"start"') + " ใน scripts และรู้ว่าไฟล์เริ่มต้นคืออะไร <b>จดไว้</b> ใช้ใน Dockerfile", "เพิ่ม " + c('"start": "node <ไฟล์เริ่มต้น>"')],
        [c("npm start"), "server เปิดได้ (เปิดฐานข้อมูลตามหัวข้อ 2.2 ก่อน)", "ดู error ใน terminal"],
        [c("npm run build") + " (เฉพาะ TypeScript)", "ไม่มี error และรู้ว่าไฟล์ผลลัพธ์อยู่ไหน", "แก้ type error"],
    ],
    precheck_note=note("ถ้า " + c("start") + " เรียก " + c("nodemon") + " ให้แยกเป็น " + c('"dev": "nodemon ..."') + " และ " + c('"start": "node ..."') + " เพราะใน image ไม่มี nodemon (เป็น devDependency)", "warn"),
    changes=f"""
{h3('B1 B3 B4', 'ไฟล์ที่เรียก app.listen (index.js / server.js / app.js)')}
{ba('''app.use(cors({ origin: "http://localhost:5173" }));
app.use(router);

app.listen(3000, () => console.log("ok"));''', '''app.use(cors({ origin: process.env.CORS_ORIGIN ?? true })); // B3
app.use("/api", router);                                     // B4

const port = Number(process.env.PORT ?? 3000);
app.listen(port, "0.0.0.0");                                 // B1''', 'javascript')}
{h3('B2 B5', 'ไฟล์สร้าง connection (db.js)')}
{ba('''const pool = new Pool({
  host: "localhost",
  user: "postgres",
  password: "1234",
  database: "app_db",
});''', '''const pool = new Pool({
  connectionString: process.env.DATABASE_URL,   // B2
});

// B5: สร้างตารางตอนเริ่ม (ทุกตารางของโปรเจกต์)
export async function migrate() {
  await pool.query(`CREATE TABLE IF NOT EXISTS items (
    id SERIAL PRIMARY KEY, name TEXT NOT NULL)`);
}''', 'javascript')}
{DB_LOCAL_NOTE}
{ul(['ถ้ามีไฟล์ ' + c('schema.sql') + ' อยู่แล้ว ให้อ่านไฟล์นั้นแล้ว ' + c('pool.query(sql)') + ' ตอนเริ่ม (ใช้ ' + c('CREATE TABLE IF NOT EXISTS') + ' เพื่อรันซ้ำได้)',
     'ตัวอย่างเรียก ' + c('await migrate()') + ' ก่อน ' + c('app.listen') + ' ซึ่งใช้ได้กับ ES module (' + c('"type": "module"') + ') ถ้าเป็น CommonJS (' + c('require') + ') ให้เขียน ' + c('migrate().then(() => app.listen(...))'),
     'ใช้ Sequelize: ' + c('new Sequelize(process.env.DATABASE_URL)') + ' + ' + c('await sequelize.sync()') + ' ใช้ Prisma: ดูเอกสาร NestJS + Prisma'])}
{h3('B6', 'ความลับ')}
<p>{c('JWT_SECRET')} และรหัสผ่านทั้งหมดอ่านจาก {c('process.env')} ถ้าใช้ {c('dotenv')} ไม่ต้อง copy .env เข้า image ({c('.dockerignore')} กันไว้แล้ว) ค่าจะมาจาก env ตอนรัน</p>
{h3('H', 'health check')}
{code('''router.get("/health", (_req, res) => res.json({ status: "ok" }));
router.get("/health/db", async (_req, res) => {
  await pool.query("SELECT 1");
  res.json({ status: "ok", database: "connected" });
});''', 'javascript', 'routes.js (อยู่ใต้ /api)')}
""",
    localtest=dict(intro=env_test_intro("ให้ Node อ่านไฟล์นั้นด้วย " + c("--env-file") + " (Node 20.6 ขึ้นไป)"),
                   cmds='''node --env-file=.env src/index.js        # เปลี่ยนเป็นไฟล์เริ่มต้นของโปรเจกต์

# อีกหน้าต่าง
curl http://localhost:3000/api/health''',
                   expect=["server เปิดได้ และ curl ได้คำตอบจาก route ที่ขึ้นต้นด้วย " + c("/api"), "ตารางถูกสร้างในฐานข้อมูลตอนเริ่ม"]),
    files=[("Dockerfile", None), (".dockerignore", None), ("compose.yaml", "ใช้ทดสอบในเครื่องเท่านั้น")],
    edit_points=ul([c("CMD") + ": ไฟล์เริ่มต้นที่จดไว้ (เช่น " + c('["node", "server.js"]') + ")",
                    "TypeScript: ใช้ Dockerfile จาก " + c("after setup/backend/nestjs") + " แทน แล้วแก้ CMD ให้ชี้ไฟล์ใน dist/"]),
    docker_test=compose_test(3000),
    troubles=[
        [c("Cannot find module '/app/src/index.js'"), "CMD ไม่ตรงกับไฟล์เริ่มต้นของโปรเจกต์"],
        TROUBLE_LOCALHOST,
        [c("Cannot find package 'nodemon'"), "CMD เรียก script dev ที่ใช้ devDependency ให้ใช้ " + c("node") + " ตรง ๆ"],
        [c("await is only valid in async functions"), "โปรเจกต์เป็น CommonJS ใช้ " + c("migrate().then(...)") + " แทน top-level await"],
    ],
    checklist=["B1–B6 ครบ", "script " + c("start") + " ใช้ node ไม่ใช่ nodemon", c("docker compose up --build") + " แล้วเรียก API ได้"],
)

# ====================================================================== Go
GO = dict(NEST)
GO.update(
    id="golang", folder="backend/golang", title="Go (Gin / Echo / net/http)",
    subtitle="Go 1.22 ขึ้นไป, Gin, Echo, net/http, GORM หรือ pgx, PostgreSQL",
    meta=[("image ที่ได้", "distroless/static"), ("port ใน container", "8080"), ("ขนาด image ตัวอย่าง", "39 MB"), ("คำสั่งเริ่ม", "/app (ไฟล์เดียว)")],
    fits=["Backend ที่เขียนด้วย Go ทุก framework เช่น Gin, Echo, Fiber, Chi, net/http", "ใช้ GORM, pgx หรือ database/sql กับ PostgreSQL",
          "ใช้ MySQL, MongoDB, Supabase หรือ SQLite ก็ได้ ดูภาคผนวก ก"],
    tools=[["Go", "ติดตั้งจาก go.dev/dl (ตรงหรือใหม่กว่าบรรทัด " + c("go 1.xx") + " ใน go.mod)", "ติดตั้งจาก go.dev/dl หรือ " + c("brew install go"), c("go version")]],
    root_file="go.mod", cd_example=CD_BACK.format(f="go.mod, go.sum"),
    overview=f"""<p>Go compile เป็นไฟล์โปรแกรมไฟล์เดียว Dockerfile ขั้นแรกใช้ image ที่มี Go compile ขั้นที่สองเอาแค่ไฟล์นั้นใส่ image เปล่า (distroless) จึงได้ image เล็กมาก</p>
{flow('go mod download', 'CGO_ENABLED=0 go build', 'distroless: /app')}""",
    prechecks=[
        [c("go version"), "เลขเดียวกับบรรทัด " + c("go 1.xx") + " ใน go.mod หรือใหม่กว่า", "อัปเดต Go"],
        [c("go mod tidy") + " แล้ว " + c("git status"), "ไม่มี error และ go.mod / go.sum ไม่เปลี่ยน", "ถ้าเปลี่ยน ให้ commit ทั้ง 2 ไฟล์"],
        [c("go build ./..."), "ไม่มี error", "แก้ compile error"],
        [c('grep -rln "func main()" .'), "รู้ว่า main อยู่โฟลเดอร์ไหน เช่น " + c("./cmd/server") + " หรือ " + c(".") + " <b>จดไว้</b> ใช้ใน Dockerfile", "–"],
    ],
    grep='grep -rn "localhost\\|127.0.0.1\\|password" --include=*.go .',
    changes=f"""
{h3('B1', 'main.go: ฟังทุก network และอ่าน port จาก env')}
{ba('''r := gin.Default()
// ...
r.Run("localhost:8080")''', '''r := gin.Default()
// ...
port := os.Getenv("SERVER_PORT")
if port == "" {
    port = "8080"
}
r.Run(":" + port) // ":" = ทุก network''', 'go')}
{h3('B2 B5', 'ไฟล์เปิดฐานข้อมูล: DSN จาก env + AutoMigrate')}
{ba('''dsn := "host=localhost user=postgres " +
  "password=1234 dbname=app port=5432 " +
  "sslmode=disable"
db, _ := gorm.Open(postgres.Open(dsn))''', '''dsn := os.Getenv("DATABASE_URL")
if dsn == "" {
    dsn = fmt.Sprintf(
        "host=%s user=%s password=%s dbname=%s port=%s sslmode=disable",
        os.Getenv("DB_HOST"), os.Getenv("DB_USER"),
        os.Getenv("DB_PASSWORD"), os.Getenv("DB_NAME"),
        os.Getenv("DB_PORT"))
}
db, err := gorm.Open(postgres.Open(dsn))
// B5: ใส่ทุก model ของโปรเจกต์
db.AutoMigrate(&models.User{}, &models.Item{})''', 'go')}
{DB_LOCAL_NOTE}
<p>ตัวอย่างเต็ม (มีฟังก์ชัน {c('getenv')} ใส่ค่าเริ่มต้นให้): {c('internal/database/db.go')} ส่วนชื่อ env เลือกใช้แบบที่โปรเจกต์มีอยู่แล้วได้ ({c('DB_HOST')}… หรือ {c('DATABASE_URL')}) แต่ต้องตรงกับ compose.yaml</p>
{h3('B3 B4', 'CORS และ route ใต้ /api (ตัวอย่าง Gin)')}
{file_block('backend/golang', 'cmd/server/main.go')}
{h3('อื่น ๆ', 'แต่ละ framework ต่างกันตรงไหน', 'b')}
{table(['แบบ', 'B1 listen', 'B3 CORS', 'B4 /api'], [
    ['Gin', c('r.Run(":" + port)'), c('gin-contrib/cors'), c('r.Group("/api")')],
    ['Echo v4/v5', c('e.Start(":" + port)'), c('middleware.CORSWithConfig(...)') + ' ใส่ ' + c('os.Getenv("CORS_ORIGIN")'), c('e.Group("/api")')],
    ['Fiber', c('app.Listen(":" + port)'), c('cors.New(cors.Config{...})'), c('app.Group("/api")')],
    ['net/http', c('http.ListenAndServe(":"+port, mux)'), 'middleware ใส่ header ' + c('Access-Control-Allow-Origin'), c('mux.Handle("/api/", ...)')],
    ['pgx (ไม่ใช้ GORM)', '–', '–', 'B2: ' + c('pgxpool.New(ctx, os.Getenv("DATABASE_URL"))') + ' และ B5: รัน CREATE TABLE IF NOT EXISTS ตอนเริ่ม'],
], ['16%', '28%', '30%', '26%'])}
{table(['กรณีพิเศษ', 'ต้องทำอะไร'], [
    ['go.mod เป็น Go 1.27', 'เปลี่ยน ' + c('golang:1.26-alpine') + ' ใน Dockerfile เป็น ' + c('golang:1.27-alpine')],
    ['golang-migrate', c('COPY --from=build /src/migrations /migrations') + ' แล้วให้โปรแกรมรัน migrate ตอนเริ่ม'],
    ['swag (Swagger)', 'commit โฟลเดอร์ docs/ จาก ' + c('swag init') + ' หรือสั่ง ' + c('swag init') + ' ใน Dockerfile ก่อน go build'],
    ['อ่านไฟล์อื่นตอนรัน (template, static, fonts)', 'distroless มีแค่ /app ต้อง ' + c('COPY --from=build /src/<โฟลเดอร์> /<โฟลเดอร์>')],
], ['30%', '70%'])}
{h3('H', 'health check')}
<p>ตัวอย่างใน {c('internal/handlers/handlers.go')}: {c('Health')} ตอบ {c('{"status":"ok"}')} และ {c('HealthDB')} เรียก {c('sqlDB.Ping()')}</p>
""",
    localtest=dict(intro=env_test_intro("ให้ shell อ่านไฟล์นั้นด้วย " + c("set -a; source <(tr -d '\\r' < .env); set +a") + " (Go ไม่อ่าน .env เอง)"),
                   cmds='''set -a; source <(tr -d '\\r' < .env); set +a     # โหลดค่าใน .env เป็น env (tr ลบ \\r ของ Windows)
go run ./cmd/server                      # เปลี่ยนเป็นโฟลเดอร์ที่มี func main

# อีกหน้าต่าง
curl http://localhost:8080/api/health''',
                   expect=["log ขึ้น " + c("Listening and serving HTTP on :8080") + " (ต้องเป็น " + c(":8080") + " ไม่ใช่ " + c("localhost:8080") + ")", "curl ได้คำตอบ และ AutoMigrate สร้างตารางครบทุก model"]),
    files=[("Dockerfile", None), (".dockerignore", None), ("compose.yaml", "ใช้ทดสอบในเครื่องเท่านั้น")],
    edit_points=ul(["บรรทัด " + c("FROM golang:1.26-alpine") + ": ให้ตรงกับ " + c("go 1.xx") + " ใน go.mod",
                    "บรรทัด " + c("go build ... ./cmd/server") + ": โฟลเดอร์ที่มี func main ที่จดไว้ (ถ้าอยู่ที่ root ใช้ " + c(".") + ")",
                    c("compose.yaml") + ": ชื่อ env ให้ตรงกับที่โค้ดอ่าน"]),
    docker_test=compose_test(8080),
    server_compose=pg_compose("<project>-backend", 8080, """      DB_HOST: postgres
      DB_PORT: "5432"
      DB_USER: app
      DB_PASSWORD: ${POSTGRES_PASSWORD}
      DB_NAME: app_db
      CORS_ORIGIN: ${CORS_ORIGIN}""", "postgres:16-alpine"),
    troubles=[
        [c("go.mod requires go >= 1.27"), "image ใน Dockerfile เก่ากว่า go.mod เปลี่ยนเลขใน FROM"],
        [c("missing go.sum entry"), "ไม่ได้ commit go.sum หรือ go.sum ไม่อัปเดต รัน " + c("go mod tidy") + " แล้ว commit"],
        [c("no Go files in /src"), "path ใน go build ผิด ต้องชี้โฟลเดอร์ที่มี func main"],
        [c("open templates/...: no such file"), "distroless ไม่มีไฟล์อื่น ต้อง COPY โฟลเดอร์นั้นเข้า image"],
        TROUBLE_LOCALHOST,
    ],
    checklist=["B1–B6 ครบ, go.sum อยู่ใน repo", "AutoMigrate ใส่ครบทุก model", c("docker compose up --build") + " แล้วเรียก API ได้"],
)

# ====================================================================== Bun
BUN = dict(NEST)
BUN.update(
    id="bun-elysia", folder="backend/bun-elysia", title="Bun + Elysia + Drizzle",
    subtitle="Bun 1.1 ขึ้นไป, Elysia, Drizzle ORM, PostgreSQL",
    meta=[("image ที่ได้", "oven/bun:1-alpine"), ("port ใน container", "4000"), ("ขนาด image ตัวอย่าง", "220 MB"), ("คำสั่งเริ่ม", "bun src/index.ts")],
    fits=["Backend ที่รันด้วย Bun (Elysia, Hono หรือ Bun.serve)", "ใช้ Drizzle ORM (หรือ pg / postgres.js) กับ PostgreSQL (MySQL, Supabase ดูภาคผนวก ก)"],
    tools=[["Bun", "PowerShell: " + c('powershell -c "irm bun.sh/install.ps1|iex"'), c("curl -fsSL https://bun.sh/install | bash"), c("bun --version")]],
    root_file="package.json", cd_example=CD_BACK.format(f="package.json, bun.lock"),
    overview=f"""<p>Bun รันไฟล์ TypeScript ได้ตรง ๆ ไม่ต้อง build จึงใช้ Dockerfile ขั้นเดียว: ติดตั้ง dependencies ตาม {c('bun.lock')} แล้ว copy โค้ดพร้อมโฟลเดอร์ migration ({c('drizzle/')}) เข้าไป</p>
{flow('bun install --frozen-lockfile --production', 'copy โค้ด + drizzle/', 'bun src/index.ts (migrate → listen)')}""",
    prechecks=[
        [c("bun --version"), "1.1 ขึ้นไป", "อัปเดต Bun (" + c("bun upgrade") + ")"],
        [c("bun install --frozen-lockfile"), "ติดตั้งครบ ไม่มี error", "lockfile ไม่ตรง: " + c("bun install") + " แล้ว commit bun.lock"],
        [c("ls drizzle"), "มีไฟล์ .sql และโฟลเดอร์ meta/", "ยังไม่มี: ทำหัวข้อ B5 ในขั้นที่ 3"],
        [c("bun src/index.ts"), "server เปิดได้ (เปิดฐานข้อมูลตามหัวข้อ 2.2 ก่อน)", "ดู error ใน terminal"],
    ],
    changes=f"""
{h3('B1 B3 B4', 'src/index.ts')}
{ba('''const app = new Elysia()
  .use(cors())
  .get("/items", ...)
  .listen(3000);''', '''const app = new Elysia({ prefix: "/api" })              // B4
  .use(cors({ origin: process.env.CORS_ORIGIN ?? true })) // B3
  .get("/items", ...);

app.listen({
  port: Number(process.env.PORT ?? 4000),
  hostname: "0.0.0.0",                                  // B1
});''', 'typescript')}
{h3('B2 B5', 'src/db/index.ts: เชื่อมจาก env + รัน migration ตอนเริ่ม')}
{file_block('backend/bun-elysia', 'src/db/index.ts')}
{file_block('backend/bun-elysia', 'drizzle.config.ts')}
{h3('B5', 'สร้างไฟล์ migration แล้ว commit')}
{code('''# ทุกครั้งที่แก้ src/db/schema.ts (Bun อ่าน DATABASE_URL จาก .env เอง)
bunx drizzle-kit generate          # ได้ไฟล์ .sql ในโฟลเดอร์ drizzle/
git add drizzle/''', 'bash')}
{note(c('drizzle-kit push') + ' ใช้ตอน dev ได้ แต่บน server ต้องใช้ไฟล์ migration (generate + migrate()) ตารางจะได้ตรงกันทุกเครื่อง', 'warn')}
{h3('เช็ค', 'PDFKit + ภาษาไทย', 'b')}
<p>image ไม่มีฟอนต์ไทย ต้องใส่ไฟล์ฟอนต์ในโปรเจกต์ (เช่น {c('assets/fonts/THSarabunNew.ttf')}) แล้วใช้ {c('doc.font("assets/fonts/THSarabunNew.ttf")')}</p>
""",
    localtest=dict(intro=env_test_intro("รัน (Bun อ่านไฟล์ .env เอง)"),
                   cmds='''bun src/index.ts

# อีกหน้าต่าง
curl http://localhost:4000/api/health''',
                   expect=["migration ทำงานตอนเริ่ม แล้ว server เปิดได้", "curl ได้คำตอบจาก route ที่ขึ้นต้นด้วย " + c("/api")]),
    files=[("Dockerfile", None), (".dockerignore", None), ("compose.yaml", "ใช้ทดสอบในเครื่องเท่านั้น")],
    edit_points=ul([c("CMD") + ": ไฟล์เริ่มต้นของโปรเจกต์", "port: ถ้าโปรเจกต์ใช้ port อื่น แก้ " + c("PORT") + " และ " + c("EXPOSE") + " ใน Dockerfile และ ports ใน compose.yaml ให้ตรงกัน"]),
    docker_test=compose_test(4000),
    server_compose=pg_compose("<project>-backend", 4000, """      DATABASE_URL: postgresql://app:${POSTGRES_PASSWORD}@postgres:5432/app_db
      CORS_ORIGIN: ${CORS_ORIGIN}""", "postgres:16-alpine"),
    troubles=[
        [c("lockfile had changes, but lockfile is frozen"), "แก้ package.json แล้วไม่ได้ bun install ใหม่ หรือไม่ได้ commit bun.lock"],
        [c("Can't find meta/_journal.json"), "ไม่ได้ commit โฟลเดอร์ drizzle/"],
        ["PDF ภาษาไทยเป็นกล่องสี่เหลี่ยม", "ไม่มีไฟล์ฟอนต์ไทยใน image"],
        ["เรียก API จากนอก container ไม่ได้", "ไม่ได้ใส่ " + c('hostname: "0.0.0.0"') + " (B1)"],
        TROUBLE_LOCALHOST,
    ],
    checklist=["B1–B6 ครบ, bun.lock และ drizzle/ อยู่ใน repo", c("docker compose up --build") + " แล้วเรียก API ได้"],
)

# ====================================================================== Spring Boot
SPRING = dict(NEST)
SPRING.update(
    id="spring-boot", folder="backend/spring-boot", title="Spring Boot + JPA",
    subtitle="Java 17 / 21, Spring Boot 3 / 4, Maven, Spring Data JPA, PostgreSQL",
    meta=[("image ที่ได้", "eclipse-temurin:17-jre"), ("port ใน container", "8080"), ("ขนาด image ตัวอย่าง", "~500 MB"), ("คำสั่งเริ่ม", "java -jar app.jar")],
    fits=["Backend ที่สร้างด้วย Spring Boot 3 หรือ 4 บน Java 17 หรือ 21 และ build ด้วย Maven",
          "ใช้ Spring Data JPA กับ PostgreSQL (ตัวอย่างสร้างจาก Spring Initializr: Spring Web, Spring Data JPA, PostgreSQL Driver, Actuator)",
          "ใช้ MySQL (JPA) หรือ MongoDB (Spring Data MongoDB) ก็ได้ ดูภาคผนวก ก"],
    tools=[["Java (JDK)", "ติดตั้ง JDK ให้ตรงกับ " + c("<java.version>") + " ใน pom.xml จาก adoptium.net", "adoptium.net หรือ " + c("brew install --cask temurin@17"), c("java -version")]],
    root_file="pom.xml", cd_example=CD_BACK.format(f="pom.xml, mvnw, src/"),
    overview=f"""<p>ขั้นแรกใช้ image ที่มี JDK build ด้วย {c('./mvnw')} (Maven Wrapper ที่ Spring Initializr สร้างให้) ได้ไฟล์ {c('app.jar')} ขั้นที่สองใช้แค่ JRE รัน jar Spring Boot ฟังที่ {c('0.0.0.0')} อยู่แล้ว และอ่าน {c('${ENV:ค่าเริ่มต้น}')} ใน application.properties ได้เลย</p>
{flow('eclipse-temurin:17-jdk: ./mvnw dependency:go-offline', './mvnw package → target/app.jar', 'eclipse-temurin:17-jre: java -jar app.jar')}""",
    prechecks=[
        [c("java -version"), "เลขเดียวกับ " + c("<java.version>") + " ใน pom.xml", "ติดตั้ง JDK ให้ตรง"],
        [c("ls mvnw .mvn"), "มีทั้ง 2 อย่าง (Maven Wrapper)", "ไม่มี: ดูหมายเหตุในขั้นที่ 4"],
        [c("./mvnw -B package -DskipTests"), "ขึ้น " + c("BUILD SUCCESS"), "แก้ compile error ที่แสดง"],
        [c("ls target/*.jar"), "เห็นไฟล์ jar", "ดู " + c("<packaging>jar</packaging>") + " ใน pom.xml"],
        [c("./mvnw spring-boot:run"), "log ขึ้น " + c("Started ...Application") + " (เปิดฐานข้อมูลตามหัวข้อ 2.2 ก่อน)", "ดู error ใน terminal"],
    ],
    precheck_note=note("ใช้ " + c("-DskipTests") + " ตอนตรวจ เพราะ test เริ่มต้นของ Spring (" + c("contextLoads") + ") ต้องต่อฐานข้อมูลได้ ถ้าเปิดฐานข้อมูลแล้วจะรัน " + c("./mvnw package") + " แบบมี test ก็ได้ ผู้ใช้ Windows ต้องรันใน Git Bash (" + c("./mvnw") + ") ถ้าใช้ PowerShell ให้ใช้ " + c(".\\mvnw.cmd") + " แทน", ""),
    grep='grep -rn "localhost\\|CrossOrigin\\|password" src/main/',
    changes=f"""
{h3('B1 B2 B4 B5', 'src/main/resources/application.properties')}
{ba('''server.port=8080
spring.datasource.url=jdbc:postgresql://localhost:5432/app_db
spring.datasource.username=app
spring.datasource.password=change-me
spring.jpa.hibernate.ddl-auto=update''', '''server.port=${PORT:8080}
server.servlet.context-path=/api
spring.datasource.url=${DB_URL:jdbc:postgresql://localhost:5432/app_db}
spring.datasource.username=${DB_USER:app}
spring.datasource.password=${DB_PASSWORD:change-me}
spring.jpa.hibernate.ddl-auto=${DDL_AUTO:update}
app.cors-origin=${CORS_ORIGIN:*}''', 'properties')}
<p>รูปแบบ {c('${ชื่อENV:ค่าเริ่มต้น}')} = ถ้ามี env ใช้ค่า env ถ้าไม่มีใช้ค่าหลัง {c(':')} (ตอน dev ในเครื่อง) ถ้าใช้ {c('application.yml')} เขียนค่าเดียวกันในรูปแบบ yaml</p>
{DB_LOCAL_NOTE}
{ul([c('ddl-auto=update') + ' สร้างและเพิ่มคอลัมน์ให้ตาม @Entity ตอนเริ่ม (B5) ถ้าใช้ Flyway อยู่แล้วให้ตั้ง ' + c('validate'),
     c('server.servlet.context-path=/api') + ' ทำให้ทุก path ขึ้นต้นด้วย /api ถ้า controller เขียน ' + c('@RequestMapping("/api/...")') + ' อยู่แล้ว ไม่ต้องตั้งค่านี้ (ไม่งั้นเป็น /api/api)'])}
{h3('B3', 'CORS อ่านจาก env แทน @CrossOrigin ตายตัว')}
{ba('''@CrossOrigin(origins = "http://localhost:4200")
@RestController
public class ItemController { ... }''', '''// ลบ @CrossOrigin ออกจากทุก controller
// แล้วเพิ่มคลาส CorsConfig (ด้านล่าง)
@RestController
public class ItemController { ... }''', 'java')}
{file_block('backend/spring-boot', 'src/main/java/com/example/backend/CorsConfig.java')}
{note('ถ้าใช้ Spring Security ต้องเปิด ' + c('http.cors(Customizer.withDefaults())') + ' และ ' + c('permitAll()') + ' ให้ path ที่ไม่ต้อง login เช่น ' + c('/actuator/health'))}
{h3('B6', 'pom.xml: ตั้งชื่อ jar ให้คงที่')}
{ba('''<build>
  <plugins>
    <plugin>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-maven-plugin</artifactId>
    </plugin>
  </plugins>
</build>''', '''<build>
  <finalName>app</finalName>  <!-- ได้ target/app.jar เสมอ -->
  <plugins>
    <plugin>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-maven-plugin</artifactId>
    </plugin>
  </plugins>
</build>''', 'xml')}
{ul(['commit ' + c('mvnw') + ', ' + c('mvnw.cmd') + ' และโฟลเดอร์ ' + c('.mvn/'), 'ค่าลับ (' + c('jwt.secret=${JWT_SECRET}') + ', API key) อ่านจาก env ห้ามใส่ค่าจริงใน properties ที่ commit'])}
{h3('H', 'health check')}
<p>ใช้ Spring Boot Actuator: เพิ่ม dependency {c('spring-boot-starter-actuator')} แล้วตั้ง {c('management.endpoints.web.exposure.include=health')} จะได้ {c('/api/actuator/health')} ซึ่งตรวจการเชื่อมต่อฐานข้อมูลให้ด้วย</p>
""",
    localtest=dict(intro=env_test_intro("ให้ shell อ่านไฟล์นั้นด้วย " + c("set -a; source <(tr -d '\\r' < .env); set +a")),
                   cmds='''set -a; source <(tr -d '\\r' < .env); set +a
./mvnw spring-boot:run

# อีกหน้าต่าง
curl http://localhost:8080/api/actuator/health''',
                   expect=["log ขึ้น " + c("Tomcat started on port 8080"), "curl ได้ " + c('{"status":"UP"}') + " และตารางถูกสร้างในฐานข้อมูล"]),
    files=[("Dockerfile", None), (".dockerignore", None), ("compose.yaml", "ใช้ทดสอบในเครื่องเท่านั้น")],
    edit_points=ul(["เลข " + c("17") + " ใน 2 บรรทัด FROM ให้ตรงกับ " + c("<java.version>") + " (เช่น 21)",
                    "ถ้าโปรเจกต์ไม่มี " + c("mvnw") + ": สร้างด้วย " + c("mvn -N wrapper:wrapper") + " (ต้องมี Maven ในเครื่อง) หรือเปลี่ยน FROM บรรทัดแรกเป็น " + c("maven:3.9-eclipse-temurin-17") + " และใช้ " + c("mvn") + " แทน " + c("./mvnw")]),
    files_note=note("ใช้ " + c("eclipse-temurin:17-jre") + " ไม่ใช้ " + c("17-jre-alpine") + " เพราะ alpine ของ Java 17 ไม่มี image สำหรับ ARM (Mac M1–M4) จะขึ้น " + c("no match for platform in manifest"), "warn"),
    docker_test=compose_test(8080, "/api/actuator/health", "/api/actuator/health", note("ครั้งแรกนาน (หลายนาที) เพราะ Maven ดาวน์โหลด dependency ทั้งหมด")),
    server_compose=pg_compose("<project>-backend", 8080, """      DB_URL: jdbc:postgresql://postgres:5432/app_db
      DB_USER: app
      DB_PASSWORD: ${POSTGRES_PASSWORD}
      CORS_ORIGIN: ${CORS_ORIGIN}"""),
    server_env=PG_ENV + "\n# JWT_SECRET=...",
    troubles=[
        [c("no match for platform in manifest"), "ใช้ image -alpine ที่ไม่มี ARM เปลี่ยนเป็น " + c("eclipse-temurin:17-jre")],
        [c("COPY failed: target/app.jar not found"), "ไม่ได้ตั้ง " + c("<finalName>app</finalName>") + " ใน pom.xml"],
        [c("release version 21 not supported"), "pom.xml ใช้ Java 21 แต่ Dockerfile ใช้ temurin-17"],
        [c("./mvnw: not found") + " / " + c("Permission denied"), "ไม่ได้ commit mvnw/.mvn หรือไฟล์เป็น CRLF (Dockerfile ตัวอย่างแก้ให้แล้วด้วย sed)"],
        [c("Connection to localhost:5432 refused"), "ยังไม่ได้ใช้ " + c("${DB_URL}") + " (B2) หรือ compose ไม่ได้ส่ง DB_URL"],
        ["CORS error ทั้งที่ตั้งแล้ว", "มี @CrossOrigin ค้างใน controller หรือ Spring Security ยังไม่เปิด cors()"],
        ["path เป็น /api/api/...", "ตั้ง context-path=/api ซ้ำกับ @RequestMapping(\"/api\")"],
    ],
    checklist=["B1–B6 ครบ, mvnw และ .mvn อยู่ใน repo", "ไม่มี @CrossOrigin ค้าง", c("docker compose up --build") + " แล้ว " + c("/api/actuator/health") + " ได้ UP"],
)

BACKENDS = [NEST, PRISMA, EXPRESS, GO, BUN, SPRING]
for _s in BACKENDS:
    _s.setdefault("server_env", PG_ENV)

# ====================================================================== database variants (ภาคผนวก ก)
NODE_SSL_NOTE = note("Supabase ต้องใช้ SSL: library " + c("pg") + " ของ Node จะตรวจใบรับรองแล้วขึ้น " + c("self-signed certificate in certificate chain") + " จึงเปิด SSL ผ่านโค้ดด้วย env " + c("DB_SSL=true") + " ตามตัวอย่าง (ตอนใช้ PostgreSQL ใน container ไม่ต้องตั้ง)", "warn")

SUPA_ENV = """# Supabase → Project Settings → Database → Connection string → Session pooler
DATABASE_URL=postgresql://postgres.<project-ref>:<รหัส>@aws-0-<region>.pooler.supabase.com:5432/postgres
DB_SSL=true
CORS_ORIGIN=http://<IP ของ server>:8080"""


def supa_compose(port, env):
    return f"""services:
  backend:
    build: .                                   # บน server ใช้ image: <user>/<project>-backend:1.0.0
    env_file: .env                             # อ่านค่าจากไฟล์ .env ข้าง compose.yaml
    ports:
      - "{port}:{port}\""""


NEST["db_variants"] = {
    "mysql": dict(code=code('npm uninstall pg && npm install mysql2', 'bash') + ba('''TypeOrmModule.forRoot({
  type: "postgres",
  url: process.env.DATABASE_URL,
  ...
})''', '''TypeOrmModule.forRoot({
  type: "mysql",
  url: process.env.DATABASE_URL,  // mysql://app:<รหัส>@mysql:3306/app_db
  autoLoadEntities: true,
  synchronize: process.env.DB_SYNC !== "false",
})''', 'typescript', 'ตัวอย่าง (PostgreSQL)', 'MySQL: src/app.module.ts'),
                  env_dc="      DATABASE_URL: mysql://app:change-me@mysql:3306/app_db\n      CORS_ORIGIN: http://localhost:5173",
                  env_server="      DATABASE_URL: mysql://app:${DB_PASSWORD}@mysql:3306/app_db\n      CORS_ORIGIN: ${CORS_ORIGIN}"),
    "mongo": dict(code=ba('''MongooseModule.forRoot(
  "mongodb://localhost:27017/app_db"
),''', '''MongooseModule.forRoot(
  process.env.MONGODB_URI ?? "mongodb://localhost:27017/app_db"
),''', 'typescript', 'เดิม (src/app.module.ts)', 'แก้เป็น (B2)') + ul([
        'B5 ไม่ต้องทำ: MongoDB สร้าง collection เองเมื่อบันทึกครั้งแรก (index ที่ประกาศใน Schema Mongoose สร้างให้ตอนเริ่ม)',
        'health check ฐานข้อมูล: inject ' + c('@InjectConnection() private conn: Connection') + ' แล้วตอบ ' + c('{ database: this.conn.readyState === 1 ? "connected" : "disconnected" }'),
        'ไม่ต้องมี ' + c('@nestjs/typeorm') + ' / ' + c('pg') + ' (ตัวอย่างใช้ TypeORM เพราะเป็น PostgreSQL)']),
                  env_dc="      MONGODB_URI: mongodb://mongo:27017/app_db\n      CORS_ORIGIN: http://localhost:5173",
                  env_server="      MONGODB_URI: mongodb://app:${DB_PASSWORD}@mongo:27017/app_db?authSource=admin\n      CORS_ORIGIN: ${CORS_ORIGIN}"),
    "supabase": dict(code=code('''TypeOrmModule.forRoot({
  type: "postgres",
  url: process.env.DATABASE_URL,
  ssl: process.env.DB_SSL === "true" ? { rejectUnauthorized: false } : false,
  autoLoadEntities: true,
  synchronize: process.env.DB_SYNC !== "false",
}),''', 'typescript', 'src/app.module.ts') + NODE_SSL_NOTE, compose=supa_compose(3000, ""), env=SUPA_ENV),
}

PRISMA["db_variants"] = {
    "mysql": dict(code=ul(['schema.prisma: ' + c('provider = "mysql"') + ' แล้ว<b>สร้าง migration ใหม่</b>ด้วยฐานข้อมูล MySQL (' + c('npx prisma migrate dev --name init') + ') เพราะ migration ผูกกับชนิดฐานข้อมูล',
                              'Prisma 5 / 6: แค่ ' + c('url = env("DATABASE_URL")') + ' ไม่ต้องใช้ adapter',
                              'Prisma 7: ใช้ adapter ของ MySQL ' + c('npm install @prisma/adapter-mariadb') + ' แทน ' + c('@prisma/adapter-pg')]) + code('''import { PrismaMariaDb } from "@prisma/adapter-mariadb";

const url = new URL(process.env.DATABASE_URL!);   // mysql://app:<รหัส>@mysql:3306/app_db
const adapter = new PrismaMariaDb({
  host: url.hostname, port: Number(url.port || 3306),
  user: url.username, password: decodeURIComponent(url.password),
  database: url.pathname.slice(1),
});
// super({ adapter })''', 'typescript', 'Prisma 7: src/prisma.service.ts'),
                  env_dc="      DATABASE_URL: mysql://app:change-me@mysql:3306/app_db\n      CORS_ORIGIN: http://localhost:5173",
                  env_server="      DATABASE_URL: mysql://app:${DB_PASSWORD}@mysql:3306/app_db\n      CORS_ORIGIN: ${CORS_ORIGIN}"),
    "mongo": dict(code=ul(['Prisma 7 ยังไม่รองรับ MongoDB ให้ใช้ Prisma 6 (' + c('npm install prisma@6 @prisma/client@6') + ') schema.prisma ใช้ ' + c('provider = "mongodb"') + ' และ ' + c('url = env("DATABASE_URL")'),
                              'MongoDB ไม่มี migration: ใน Dockerfile เปลี่ยน CMD เป็น ' + c('["sh", "-c", "npx prisma db push --skip-generate && node dist/main.js"]') + ' (สร้าง index ตาม schema) และลบบรรทัด COPY ไฟล์ config ของ Prisma 7',
                              'Prisma กับ MongoDB ต้องเปิด replica set (ใช้ transaction) image ' + c('mongo') + ' ต้องรันด้วย ' + c('command: ["--replSet", "rs0"]') + ' และ init ครั้งแรก ถ้าไม่สะดวกให้ใช้ MongoDB Atlas (cloud) แทน container']),
                  env_dc="      DATABASE_URL: mongodb://mongo:27017/app_db?directConnection=true\n      CORS_ORIGIN: http://localhost:5173",
                  env_server="      DATABASE_URL: mongodb://app:${DB_PASSWORD}@mongo:27017/app_db?authSource=admin&directConnection=true\n      CORS_ORIGIN: ${CORS_ORIGIN}"),
    "supabase": dict(code=code('''// Prisma 7: src/prisma.service.ts
super({
  adapter: new PrismaPg({
    connectionString: process.env.DATABASE_URL,
    ssl: process.env.DB_SSL === "true" ? { rejectUnauthorized: false } : undefined,
  }),
});
// Prisma 5 / 6: ไม่ต้องแก้โค้ด ใส่ ?sslmode=require ท้าย DATABASE_URL''', 'typescript') + note('ใช้ Session pooler (port 5432) ' + c('prisma migrate deploy') + ' ทำงานได้ ถ้าใช้ Transaction pooler (port 6543) migrate จะค้าง', 'warn'),
                     compose=supa_compose(3000, ""), env=SUPA_ENV),
}

EXPRESS["db_variants"] = {
    "mysql": dict(code=code('npm uninstall pg && npm install mysql2', 'bash') + code('''import mysql from "mysql2/promise";

// B2: mysql2 รับ URL ได้ตรง ๆ  mysql://app:<รหัส>@mysql:3306/app_db
export const pool = mysql.createPool(process.env.DATABASE_URL);

// B5: สร้างตารางตอนเริ่ม
export async function migrate() {
  await pool.query(`CREATE TABLE IF NOT EXISTS items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL)`);
}

// query ของ mysql2 คืน [rows, fields] และใช้ ? เป็น placeholder
// const [rows] = await pool.query("SELECT * FROM items WHERE id = ?", [id]);''', 'javascript', 'src/db.js (MySQL)') + note('ถ้าใช้ Sequelize / Knex / TypeORM อยู่แล้ว ไม่ต้องแก้ query แค่ส่ง URL จาก env (' + c("new Sequelize(process.env.DATABASE_URL)") + ')'),
                  env_dc="      DATABASE_URL: mysql://app:change-me@mysql:3306/app_db\n      CORS_ORIGIN: http://localhost:5173",
                  env_server="      DATABASE_URL: mysql://app:${DB_PASSWORD}@mysql:3306/app_db\n      CORS_ORIGIN: ${CORS_ORIGIN}"),
    "mongo": dict(code=code('''import mongoose from "mongoose";

// B2: อ่าน URL จาก env
await mongoose.connect(process.env.MONGODB_URI ?? "mongodb://localhost:27017/app_db");
// B5 ไม่ต้องทำ: collection ถูกสร้างเมื่อบันทึกครั้งแรก''', 'javascript', 'ไฟล์เชื่อมต่อ (Mongoose)'),
                  env_dc="      MONGODB_URI: mongodb://mongo:27017/app_db\n      CORS_ORIGIN: http://localhost:5173",
                  env_server="      MONGODB_URI: mongodb://app:${DB_PASSWORD}@mongo:27017/app_db?authSource=admin\n      CORS_ORIGIN: ${CORS_ORIGIN}"),
    "supabase": dict(code=code('''export const pool = new pg.Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: process.env.DB_SSL === "true" ? { rejectUnauthorized: false } : false,
});''', 'javascript', 'src/db.js') + NODE_SSL_NOTE, compose=supa_compose(3000, ""), env=SUPA_ENV),
}

GO["db_variants"] = {
    "mysql": dict(code=code('go get gorm.io/driver/mysql', 'bash') + code('''import "gorm.io/driver/mysql"

// B2: DSN ของ MySQL เป็นรูปแบบของ Go driver (ไม่ใช่ URL)
// app:<รหัส>@tcp(mysql:3306)/app_db?charset=utf8mb4&parseTime=True&loc=Local
db, err := gorm.Open(mysql.Open(os.Getenv("DB_DSN")), &gorm.Config{})
// B5: AutoMigrate เหมือนเดิม
db.AutoMigrate(&models.User{}, &models.Item{})''', 'go', 'internal/database/db.go (MySQL)'),
                  env_dc="      DB_DSN: app:change-me@tcp(mysql:3306)/app_db?charset=utf8mb4&parseTime=True&loc=Local\n      CORS_ORIGIN: http://localhost:5173",
                  env_server="      DB_DSN: app:${DB_PASSWORD}@tcp(mysql:3306)/app_db?charset=utf8mb4&parseTime=True&loc=Local\n      CORS_ORIGIN: ${CORS_ORIGIN}"),
    "mongo": dict(code=code('''import (
    "go.mongodb.org/mongo-driver/v2/mongo"
    "go.mongodb.org/mongo-driver/v2/mongo/options"
)

// B2: อ่าน URL จาก env
client, err := mongo.Connect(options.Client().ApplyURI(os.Getenv("MONGODB_URI")))
db := client.Database("app_db")
// B5 ไม่ต้องทำ: collection ถูกสร้างเมื่อบันทึกครั้งแรก''', 'go', 'ไฟล์เชื่อมต่อ (MongoDB Go driver v2)'),
                  env_dc="      MONGODB_URI: mongodb://mongo:27017/app_db\n      CORS_ORIGIN: http://localhost:5173",
                  env_server="      MONGODB_URI: mongodb://app:${DB_PASSWORD}@mongo:27017/app_db?authSource=admin\n      CORS_ORIGIN: ${CORS_ORIGIN}"),
    "supabase": dict(code="<p>ตัวอย่างอ่าน " + c("DATABASE_URL") + " ก่อนเสมอ (ดู " + c("internal/database/db.go") + ") แค่ตั้งค่าเป็น connection string ของ Supabase ที่ต่อท้ายด้วย " + c("?sslmode=require") + " ไม่ต้องแก้โค้ด และไม่ต้องตั้ง DB_SSL</p>",
                     compose=supa_compose(8080, ""), env=SUPA_ENV.replace("/postgres\nDB_SSL=true", "/postgres?sslmode=require")),
    "sqlite": dict(code=ul(['ใช้ driver แบบ pure Go ' + c('github.com/glebarez/sqlite') + ' จึง build ด้วย ' + c('CGO_ENABLED=0') + ' ได้ตามตัวอย่าง (ถ้าใช้ ' + c('gorm.io/driver/sqlite') + ' ที่พึ่ง mattn/go-sqlite3 ต้องเปิด CGO และเปลี่ยน image สุดท้ายเป็น alpine)',
                               'path ของไฟล์ฐานข้อมูลอ่านจาก env เช่น ' + c('SQLITE_PATH=/data/app.db') + ' และไฟล์ต้องอยู่ใน <b>volume</b> ไม่งั้นข้อมูลหายทุกครั้งที่สร้าง container ใหม่',
                               'ไม่ต้องมี service ฐานข้อมูลใน compose แต่รัน backend ได้ทีละ 1 ตัว (SQLite ไม่รองรับหลายเครื่องเขียนพร้อมกัน)',
                               'ถ้าโปรเจกต์ใช้ SQLite เป็น "fallback" ตอนไม่มี DATABASE_URL บน server ให้ตั้ง DATABASE_URL เสมอ แล้วใช้ fallback แค่ตอน dev']) +
                   code('''# Dockerfile: เตรียมโฟลเดอร์ /data ให้ user nonroot ของ distroless เขียนได้
# ขั้นที่ 1 (build) เพิ่ม:
RUN mkdir -p /out/data
# ขั้นที่ 2 (distroless) เพิ่ม:
COPY --from=build --chown=65532:65532 /out/data /data
ENV SQLITE_PATH=/data/app.db''', 'docker', 'Dockerfile (เพิ่ม)') +
                   code('''services:
  backend:
    image: <user>/<project>-backend:1.0.0
    restart: unless-stopped
    environment:
      SQLITE_PATH: /data/app.db
      CORS_ORIGIN: ${CORS_ORIGIN}
    volumes:
      - sqlitedata:/data          # ไฟล์ app.db อยู่ถาวร
    ports:
      - "8080:8080"

volumes:
  sqlitedata:''', 'yaml', 'compose.yaml (ทดสอบใช้ build: . แทน image)')),
}

BUN["db_variants"] = {
    "mysql": dict(code=code('bun remove pg @types/pg && bun add mysql2', 'bash') + code('''import { drizzle } from "drizzle-orm/mysql2";
import { migrate } from "drizzle-orm/mysql2/migrator";
import mysql from "mysql2/promise";

// B2: mysql://app:<รหัส>@mysql:3306/app_db
export const pool = mysql.createPool(process.env.DATABASE_URL!);
export const db = drizzle(pool);
export const runMigrations = () => migrate(db, { migrationsFolder: "./drizzle" });''', 'typescript', 'src/db/index.ts (MySQL)') +
                  ul(['drizzle.config.ts: ' + c('dialect: "mysql"') + ' และ schema ใช้ ' + c('mysqlTable') + ' จาก ' + c('drizzle-orm/mysql-core'), 'สร้างไฟล์ migration ใหม่ด้วย ' + c('bunx drizzle-kit generate') + ' (migration ผูกกับชนิดฐานข้อมูล)']),
                  env_dc="      DATABASE_URL: mysql://app:change-me@mysql:3306/app_db\n      CORS_ORIGIN: http://localhost:5173",
                  env_server="      DATABASE_URL: mysql://app:${DB_PASSWORD}@mysql:3306/app_db\n      CORS_ORIGIN: ${CORS_ORIGIN}"),
    "supabase": dict(code=code('''export const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: process.env.DB_SSL === "true" ? { rejectUnauthorized: false } : false,
});''', 'typescript', 'src/db/index.ts') + NODE_SSL_NOTE, compose=supa_compose(4000, ""), env=SUPA_ENV),
}

SPRING["db_variants"] = {
    "mysql": dict(code=code('''<!-- pom.xml: แทน org.postgresql:postgresql -->
<dependency>
  <groupId>com.mysql</groupId>
  <artifactId>mysql-connector-j</artifactId>
  <scope>runtime</scope>
</dependency>''', 'xml') + code('''spring.datasource.url=${DB_URL:jdbc:mysql://localhost:3306/app_db}
spring.datasource.username=${DB_USER:app}
spring.datasource.password=${DB_PASSWORD:change-me}
spring.jpa.hibernate.ddl-auto=${DDL_AUTO:update}''', 'properties', 'application.properties (MySQL)'),
                  env_dc="      DB_URL: jdbc:mysql://mysql:3306/app_db\n      DB_USER: app\n      DB_PASSWORD: change-me\n      CORS_ORIGIN: http://localhost:4200",
                  env_server="      DB_URL: jdbc:mysql://mysql:3306/app_db\n      DB_USER: app\n      DB_PASSWORD: ${DB_PASSWORD}\n      CORS_ORIGIN: ${CORS_ORIGIN}"),
    "mongo": dict(code=code('''<!-- pom.xml: ใช้แทน spring-boot-starter-data-jpa และ postgresql -->
<dependency>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-starter-data-mongodb</artifactId>
</dependency>''', 'xml') + code('''# B2: Spring Boot 4 ใช้ชื่อนี้
spring.mongodb.uri=${MONGODB_URI:mongodb://localhost:27017/app_db}
# Spring Boot 3 ใช้ชื่อนี้แทน
# spring.data.mongodb.uri=${MONGODB_URI:mongodb://localhost:27017/app_db}''', 'properties', 'application.properties (MongoDB)') +
                  ul(['ดูเวอร์ชันจาก ' + c('<parent><version>') + ' ใน pom.xml ถ้าใช้ชื่อ property ผิดเวอร์ชัน Spring จะไม่สนใจค่านี้และต่อ ' + c('localhost:27017') + ' เสมอ (อาการ: ต่อได้ในเครื่องแต่พังใน Docker)',
                      'B5 ไม่ต้องทำ: collection ถูกสร้างเมื่อบันทึกครั้งแรก (ถ้าใช้ ' + c('@Indexed') + ' ให้ตั้ง ' + c('spring.data.mongodb.auto-index-creation=true') + ')',
                      c('/api/actuator/health') + ' ตรวจการเชื่อมต่อ MongoDB ให้อัตโนมัติ',
                      'Spring Boot 4 + test starter: ใช้ ' + c('spring-boot-starter-data-mongodb-test')]),
                  env_dc="      MONGODB_URI: mongodb://mongo:27017/app_db\n      CORS_ORIGIN: http://localhost:4200",
                  env_server="      MONGODB_URI: mongodb://app:${DB_PASSWORD}@mongo:27017/app_db?authSource=admin\n      CORS_ORIGIN: ${CORS_ORIGIN}"),
    "supabase": dict(code="<p>โค้ดเหมือนตัวอย่าง PostgreSQL ทุกอย่าง ตั้งแค่ env (JDBC ต้องแยก user / password ออกจาก URL)</p>",
                     compose=supa_compose(8080, ""),
                     env="""# Supabase → Connection string → Session pooler แล้วแยกส่วนเป็น 3 ค่า
DB_URL=jdbc:postgresql://aws-0-<region>.pooler.supabase.com:5432/postgres?sslmode=require
DB_USER=postgres.<project-ref>
DB_PASSWORD=<รหัส>
CORS_ORIGIN=http://<IP ของ server>:8080"""),
}

_G = {
    "nestjs": r'grep -rhoE "process\.env\.[A-Z_]+" src/ | sort -u',
    "nestjs-prisma": r'grep -rhoE "process\.env\.[A-Z_]+" src/ | sort -u',
    "express": r'grep -rhoE "process\.env\.[A-Z_]+" --exclude-dir=node_modules . | sort -u',
    "golang": r'grep -rhoE "Getenv\(\"[A-Z_]+" --include=*.go . | sort -u',
    "bun-elysia": r'grep -rhoE "(process|Bun)\.env\.[A-Z_]+" src/ | sort -u',
    "spring-boot": r'grep -rhoE "\$\{[A-Z_]+" src/main/resources/ | sort -u',
}
for _s in BACKENDS:
    _s["env_name"] = ".env"; _s["env_grep"] = _G[_s["id"]]
