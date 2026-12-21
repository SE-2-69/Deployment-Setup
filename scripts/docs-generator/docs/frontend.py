from common import *

TOOLS_NODE = [["Node.js", "ติดตั้งเวอร์ชัน LTS จาก nodejs.org (ตรงหรือใหม่กว่าที่โปรเจกต์ใช้)", "ติดตั้งจาก nodejs.org หรือ " + c("brew install node"), c("node -v")]]
CD_FRONT = """# Mac (Terminal) / Windows (Git Bash)
cd ~/Documents/my-project/frontend    # เปลี่ยนเป็น path ของโปรเจกต์
ls                                    # ต้องเห็น {f}"""

WITH_BACKEND = lambda port, url_note: f"""
<h3>5.2 ทดสอบคู่กับ backend (แนะนำ)</h3>
<p>เปิด backend ในเครื่องไว้ (เช่น {c('docker compose up')} ในโฟลเดอร์ backend ตามเอกสารของ backend) แล้วเปิดหน้าเว็บจาก container ที่ {c('http://localhost:8081')}</p>
{ul(['backend ต้องอนุญาต origin ของหน้าเว็บ: ตั้ง ' + c('CORS_ORIGIN=http://localhost:8081') + ' ใน compose.yaml ของ backend แล้วรันใหม่ ไม่งั้น browser จะขึ้น CORS error',
     url_note,
     'กด F12 → แท็บ Network แล้วกดปุ่มที่เรียก API ต้องเห็น request ไปที่ URL ของ backend และได้ status 200'])}
"""


def nginx_test(build_cmd, port_in=80, extra=""):
    return f"""
<h3>5.1 build และเปิดหน้าเว็บจาก container</h3>
{code(f'''{build_cmd}
docker run --rm -p 8081:{port_in} {extra}myapp-frontend:test

# เปิด browser ที่ http://localhost:8081
# กลับมาที่ terminal กด Ctrl+C เพื่อหยุด''', 'bash')}
{note('ตรวจ: หน้าเว็บขึ้นที่ ' + c('http://localhost:8081') + ' ไปหน้าอื่นด้วยเมนูแล้วกด <b>refresh</b> ต้องไม่ขึ้น 404' + ('' if port_in == 80 else ''), 'ok')}
"""


def nginx_server(img, envline=""):
    env = f"\n    environment:\n      {envline}" if envline else ""
    return f"""services:
  frontend:
    image: <user>/{img}:1.0.0
    restart: unless-stopped{env}
    ports:
      - "8081:80"        # reverse proxy บน server ส่งต่อมาที่ port นี้"""


COMMON_FRONT_TROUBLES = [
    ["CORS error ใน browser", "backend ยังไม่อนุญาต origin ของเว็บ ตั้ง " + c("CORS_ORIGIN") + " ของ backend ให้ตรงกับ URL หน้าเว็บ"],
    ["กด refresh แล้ว 404", "ไม่มี " + c("try_files ... /index.html") + " ใน nginx.conf หรือ Dockerfile ไม่ได้ copy nginx.conf"],
    [c("npm ci") + " error: lock file ไม่ตรง", "แก้ package.json แล้วไม่ได้ " + c("npm install") + " ใหม่ หรือไม่ได้ commit package-lock.json"],
    ["image ใหญ่หลายร้อย MB", "ไม่มี .dockerignore หรือไม่ได้ build แบบ 2 ขั้น"],
]

# ====================================================================== Vue + Vite
VUE = dict(
    id="vue-vite", kind="frontend", folder="frontend/vue-vite", side_name="frontend", side_dir="frontend",
    title="Vue 3 + Vite", subtitle="Vue 3, Vite, JavaScript / TypeScript, Vue Router, Pinia → image nginx",
    meta=[("image ที่ได้", "nginx:1.27-alpine"), ("port ใน container", "80"), ("ขนาด image ตัวอย่าง", "76 MB"), ("URL ของ API", "ตั้งตอน build")],
    fits=["Frontend ที่สร้างด้วย Vue 3 + Vite ทั้ง JavaScript และ TypeScript", "ใช้ร่วมกับ Vue Router, Pinia, Tailwind CSS, PrimeVue, Chart.js, Axios ได้โดยไม่ต้องตั้งค่าเพิ่ม",
          "React + Vite ใช้ Dockerfile และ nginx.conf ชุดเดียวกันได้ ต่างกันแค่ไฟล์ที่ตั้ง URL"],
    tools=TOOLS_NODE, root_file="package.json", cd_example=CD_FRONT.format(f="package.json, vite.config.*, src/"),
    overview=f"""<p>Vite แปลงโค้ด Vue ทั้งหมดเป็นไฟล์ HTML/CSS/JS ธรรมดา (โฟลเดอร์ {c('dist/')}) จึงไม่ต้องมี Node ตอนรัน Dockerfile แบ่ง 2 ขั้น: ขั้นแรกใช้ Node build ขั้นที่สองเอาแค่ {c('dist/')} ไปให้ nginx เสิร์ฟ</p>
{flow('node:24-alpine: npm ci + npm run build', 'ได้ dist/', 'nginx:1.27-alpine เสิร์ฟ dist/ ที่ port 80')}
{note('ค่า ' + c('VITE_*') + ' ถูก<b>ฝังลงในไฟล์ JS ตอน build</b> ต้องรู้ URL ของ API ก่อน build และถ้า URL เปลี่ยนต้อง build image ใหม่ (ส่งค่าด้วย ' + c('--build-arg') + ' ไม่ใช่ ' + c('-e') + ')', 'warn')}""",
    prechecks=[
        [c("node -v"), "v20.19 ขึ้นไป (Vite 7 / 8 ต้องการ)", "อัปเดต Node.js"],
        [c("npm ci"), "ติดตั้งครบ ไม่มี error", "lock file ไม่ตรง: " + c("npm install") + " แล้ว commit package-lock.json"],
        [c("npm run build"), "ได้โฟลเดอร์ " + c("dist/") + " ไม่มี error สีแดง", "แก้ error ก่อน เช่น type error, import ผิด, ไฟล์หาย (ตัวพิมพ์เล็ก-ใหญ่ของชื่อไฟล์ต้องตรง)"],
        [c("npm run preview"), "เปิด " + c("http://localhost:4173") + " แล้วหน้าเว็บขึ้น", "ดู error ใน Console ของ browser (F12)"],
    ],
    grep='grep -rn "localhost:" src/',
    changes=f"""
{h3('F1', 'URL ของ API อ่านจาก env')}
<p>หาไฟล์ที่ตั้ง URL ของ API เช่น {c('src/lib/api.ts')}, {c('src/services/http.ts')}, {c('src/plugins/axios.ts')} แล้วเลิกเขียน localhost ตายตัว</p>
{ba('''// src/services/http.ts
import axios from "axios";
export const http = axios.create({
  baseURL: "http://localhost:8080/api",
});''', '''// src/services/http.ts
import axios from "axios";
// ว่าง = เรียกโดเมนเดียวกับหน้าเว็บ (/api/...)
const API_URL = import.meta.env.VITE_API_BASE_URL ?? "";
export const http = axios.create({
  baseURL: `${API_URL}/api`,
});''', 'typescript')}
{ul(['ถ้าใช้ ' + c('fetch') + ' ทำแบบเดียวกัน ตัวอย่างอยู่ที่ ' + c('src/lib/api.ts') + ' ในโฟลเดอร์ตัวอย่าง',
     'ถ้ามีหลายไฟล์เรียก ' + c('http://localhost:...') + ' ตรง ๆ ให้รวมไปใช้ตัวแปรเดียวจากไฟล์กลาง',
     'ชื่อตัวแปรต้องขึ้นต้นด้วย ' + c('VITE_') + ' ไม่งั้น Vite ไม่ส่งค่าเข้าหน้าเว็บ'])}
{h3('F1', 'ประกาศชนิดของตัวแปร env (เฉพาะ TypeScript)')}
{file_block('frontend/vue-vite', 'src/vite-env.d.ts')}
{h3('F3', 'Vue Router ใช้ BASE_URL')}
{ba('''createRouter({
  history: createWebHistory(),
  routes,
})''', '''createRouter({
  // มาจาก --base ตอน build (ปกติคือ /)
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})''', 'typescript')}
<p>F3 ส่วนที่เหลืออยู่ใน {c('nginx.conf')} (ขั้นที่ 4) ที่ส่ง index.html ให้ทุก path</p>
{h3('เช็ค', 'สิ่งที่ไม่ต้องแก้', 'b')}
{ul(['Pinia, Tailwind, PrimeVue, Chart.js ถูก build รวมไปกับ ' + c('npm run build') + ' ไม่ต้องตั้งค่าเพิ่ม',
     'รูปใน ' + c('public/') + ' ใช้ path ' + c('/logo.png') + ' ได้ ถ้าเว็บอยู่ที่ root ของโดเมน'])}
""",
    localtest=dict(intro="Vite อ่านค่าจากไฟล์ " + c(".env.local") + " (สร้างในหัวข้อ ENV) เอง ตั้ง URL ของ backend ในเครื่องไว้ แล้ว build",
                   cmds='''npm run build
npm run preview                    # เปิด http://localhost:4173''',
                   expect=["build ผ่านเหมือนเดิม", "เปิดหน้าเว็บ กด F12 → แท็บ Network เห็น request ไปที่ " + c("http://localhost:3000/api/...") + " (URL ใน .env.local)",
                           "ถ้าขึ้น CORS error: backend ต้องตั้ง " + c("CORS_ORIGIN=http://localhost:4173"), "grep ไม่เหลือ localhost ในโค้ด (เหลือได้ใน .env.example)"]),
    files=[("Dockerfile", None), ("nginx.conf", c("try_files $uri $uri/ /index.html") + " สำคัญมาก ถ้าไม่มี พอกด refresh ที่หน้า /about nginx จะหาไฟล์ about ไม่เจอแล้วขึ้น 404"),
           (".dockerignore", None)],
    edit_points=ul(["ถ้าใช้ pnpm / yarn: เปลี่ยนบรรทัด COPY lock file และ " + c("npm ci") + " ให้ตรง (หรือเปลี่ยนมาใช้ npm แล้ว commit package-lock.json)",
                    "ถ้าผล build ไม่ได้อยู่ที่ " + c("dist/") + " (ดู " + c("build.outDir") + " ใน vite.config) แก้บรรทัด " + c("COPY --from=build /app/dist")]),
    docker_test=nginx_test('docker build --build-arg VITE_API_BASE_URL=http://localhost:3000 -t myapp-frontend:test .') +
                WITH_BACKEND(80, "URL ของ API ถูกฝังตอน build: ถ้าต้องเปลี่ยน ให้ build ใหม่ด้วย " + c("--build-arg VITE_API_BASE_URL=...")),
    push_build_arg="\\\n  --build-arg VITE_API_BASE_URL=https://<DOMAIN> ",
    push_note=note("ค่า " + c("VITE_API_BASE_URL") + " คือ URL ที่ browser ของผู้ใช้จะเรียก ต้องเป็นโดเมนหรือ IP ของ server จริง (ไม่ใช่ localhost) ถ้า frontend กับ backend อยู่โดเมนเดียวกันและ reverse proxy ส่ง /api ไป backend ให้ส่งค่าว่าง " + c('--build-arg VITE_API_BASE_URL=""'), "warn"),
    script_arg="--build-arg VITE_API_BASE_URL=https://<DOMAIN>",
    server_compose=nginx_server("<project>-frontend"), server_env="# frontend แบบ Vite ไม่มีค่าตอนรัน (URL ถูกฝังตอน build)",
    troubles=[["หน้าเว็บเรียก API ไปที่ localhost", "ไม่ได้ส่ง " + c("--build-arg VITE_API_BASE_URL") + " ตอน build (ส่ง -e ตอน docker run ไม่มีผล)"]] + COMMON_FRONT_TROUBLES,
    checklist=["F1–F3 ครบ grep ไม่เหลือ localhost ในโค้ด", "docker run แล้วเปิดเว็บได้ และ refresh หน้าอื่นไม่ 404"],
)

# ====================================================================== Nuxt
NUXT = dict(VUE)
NUXT.update(
    id="nuxt", folder="frontend/nuxt", title="Nuxt (SSR)", subtitle="Nuxt 3 / 4, Vue 3, SSR (รันเป็น Node server)",
    meta=[("image ที่ได้", "node:24-alpine"), ("port ใน container", "3000"), ("ขนาด image ตัวอย่าง", "241 MB"), ("URL ของ API", "ตั้งตอนรัน")],
    fits=["Frontend ที่สร้างด้วย Nuxt 3 หรือ Nuxt 4 แบบ SSR (รันเป็น Node server)", "ใช้ร่วมกับ Nuxt UI, @nuxtjs/tailwindcss, Pinia ได้",
          "ถ้าใช้ " + c("nuxt generate") + " (static ล้วน) ใช้ Dockerfile แบบ Vue + Vite ได้ แค่เปลี่ยน " + c("dist") + " เป็น " + c(".output/public")],
    cd_example=CD_FRONT.format(f="package.json, nuxt.config.ts"),
    overview=f"""<p>Nuxt build ได้โฟลเดอร์ {c('.output/')} ที่มี server ของ Nuxt อยู่ในตัว image สุดท้ายจึงมีแค่ Node + {c('.output/')} ข้อดีของ Nuxt คือ URL ของ API ตั้งตอนรันได้ ({c('NUXT_PUBLIC_*')}) ไม่ต้อง build ใหม่</p>
{flow('npm ci --ignore-scripts', 'npm run build → .output/', 'node .output/server/index.mjs (port 3000)')}""",
    prechecks=[
        [c("node -v"), "v20 ขึ้นไป", "อัปเดต Node.js"],
        [c("npm ci"), "ติดตั้งครบ ไม่มี error", "lock file ไม่ตรง: " + c("npm install") + " แล้ว commit package-lock.json"],
        [c("npm run build"), "ขึ้น " + c("Build complete") + " และได้โฟลเดอร์ " + c(".output/"), "แก้ error ที่แสดง (มักเป็น import ผิด หรือ module ที่ต้องโหลดจากเน็ต)"],
        [c("node .output/server/index.mjs"), "เปิด " + c("http://localhost:3000") + " แล้วหน้าเว็บขึ้น", "ดู error ใน terminal"],
    ],
    precheck_note=note("Nuxt ใช้ port 3000 เหมือน backend ที่เป็น Node หลายตัว ถ้ารัน backend ไว้ที่ 3000 อยู่แล้วให้รัน Nuxt ด้วย " + c("PORT=3001 node .output/server/index.mjs") + " แล้วเปิด " + c("http://localhost:3001"), "warn"),
    grep='grep -rn "localhost:" app/ pages/ components/ composables/ 2>/dev/null',
    changes=f"""
{h3('F1', 'เพิ่ม runtimeConfig ใน nuxt.config.ts')}
{ba('''export default defineNuxtConfig({
  compatibilityDate: "2025-07-15",
  devtools: { enabled: true },
})''', '''export default defineNuxtConfig({
  compatibilityDate: "2025-07-15",
  devtools: { enabled: true },
  runtimeConfig: {
    apiBaseServer: "",              // NUXT_API_BASE_SERVER
    public: {
      apiBase: "http://localhost:3000", // NUXT_PUBLIC_API_BASE
    },
  },
})''', 'typescript')}
<p>ชื่อ env ต้องตรงกับ key: {c('runtimeConfig.public.apiBase')} → {c('NUXT_PUBLIC_API_BASE')}, {c('runtimeConfig.apiBaseServer')} → {c('NUXT_API_BASE_SERVER')}</p>
{h3('F1', 'เรียก API ผ่าน helper ที่อ่าน runtimeConfig')}
{ba('''const { data } = await useFetch(
  "http://localhost:3000/api/items"
)''', '''const config = useRuntimeConfig()
const { data } = await useFetch(
  `${config.public.apiBase}/api/items`
)''', 'typescript')}
<p>ตัวอย่าง composable ที่ใช้ซ้ำได้ (ฝั่ง SSR ใช้ {c('apiBaseServer')} ถ้าตั้งไว้ เช่น {c('http://backend:3000')} ภายใน docker network):</p>
{file_block('frontend/nuxt', 'app/composables/useApi.ts')}
{h3('เช็ค', 'สิ่งที่ต้องระวัง', 'b')}
{ul([c('"postinstall": "nuxt prepare"') + ' ใน package.json: Dockerfile ใช้ ' + c('npm ci --ignore-scripts') + ' เพื่อข้ามขั้นนี้ เพราะตอนนั้นยังไม่ได้ copy โค้ด',
     c('@nuxt/fonts') + ' หรือ Google Fonts ดาวน์โหลดฟอนต์ตอน build เครื่องที่ build ต้องออกอินเทอร์เน็ตได้',
     'Nuxt 3 ใช้โฟลเดอร์ ' + c('pages/') + ', ' + c('composables/') + ' ที่ root ส่วน Nuxt 4 อยู่ใต้ ' + c('app/')])}
""",
    localtest=dict(intro="รันผล build โดยใช้ค่าจากไฟล์ " + c(".env") + " (สร้างในหัวข้อ ENV) แบบเดียวกับที่ Docker จะส่งให้ ให้ Node อ่านด้วย " + c("--env-file"),
                   cmds='''npm run build
PORT=3001 node --env-file=.env .output/server/index.mjs   # เปิด http://localhost:3001''',
                   expect=["F12 → Network เห็น request ไปที่ URL ใน .env", "แก้ค่าใน .env แล้วรันใหม่ (ไม่ต้อง build) URL ต้องเปลี่ยนตาม",
                           "ถ้าขึ้น CORS error: backend ต้องตั้ง " + c("CORS_ORIGIN=http://localhost:3001")]),
    files=[("Dockerfile", None), (".dockerignore", None)],
    edit_points=ul(["ถ้าใช้ pnpm / yarn: เปลี่ยนบรรทัด COPY lock file และคำสั่งติดตั้งให้ตรง"]),
    docker_test=f"""
<h3>5.1 build และเปิดหน้าเว็บจาก container</h3>
{code('''docker build -t myapp-frontend:test .
docker run --rm -p 8081:3000 -e NUXT_PUBLIC_API_BASE=http://localhost:3000 myapp-frontend:test

# เปิด browser ที่ http://localhost:8081   (Ctrl+C เพื่อหยุด)''', 'bash')}
{note('ตรวจ: หน้าเว็บขึ้นที่ ' + c('http://localhost:8081') + ' และ URL ของ API เปลี่ยนตาม ' + c('-e NUXT_PUBLIC_API_BASE') + ' โดยไม่ต้อง build ใหม่', 'ok')}
""" + WITH_BACKEND(3000, "URL ของ API ตั้งตอนรันด้วย " + c("-e NUXT_PUBLIC_API_BASE=...") + " ส่วนฝั่ง SSR ใน docker network ใช้ " + c("NUXT_API_BASE_SERVER=http://backend:3000")),
    push_build_arg="", push_note="", script_arg="",
    server_compose="""services:
  frontend:
    image: <user>/<project>-frontend:1.0.0
    restart: unless-stopped
    environment:
      NUXT_PUBLIC_API_BASE: ${PUBLIC_API_BASE}        # URL ที่ browser เรียก
      NUXT_API_BASE_SERVER: http://backend:3000       # ฝั่ง SSR เรียกภายใน (ชื่อ service)
    ports:
      - "8081:3000\"""",
    server_env="PUBLIC_API_BASE=https://<DOMAIN>",
    troubles=[["ตั้ง env แล้วไม่มีผล", "ชื่อ env ไม่ตรงกับ key ใน runtimeConfig หรือใช้ process.env ตรง ๆ แทน useRuntimeConfig()"],
              [c("npm ci") + " error ตอน nuxt prepare", "ลืม " + c("--ignore-scripts") + " ใน Dockerfile"],
              ["หน้าแรกช้าหรือ error ตอน SSR แต่ใน browser ปกติ", "ฝั่ง server เรียก URL สาธารณะไม่ได้ ตั้ง " + c("NUXT_API_BASE_SERVER") + " ให้ชี้ service ภายใน"],
              ["build fail เรื่องฟอนต์", "เครื่อง build ออกเน็ตไม่ได้ ใช้ฟอนต์ local"]] + COMMON_FRONT_TROUBLES[:1] + COMMON_FRONT_TROUBLES[2:],
    checklist=["F1 ครบ ไม่มี localhost ในหน้าเว็บ", "docker run ด้วย -e NUXT_PUBLIC_API_BASE แล้ว URL เปลี่ยนตาม"],
)

# ====================================================================== Next.js
NEXT = dict(VUE)
NEXT.update(
    id="nextjs", folder="frontend/nextjs", title="Next.js (standalone)", subtitle="Next.js 13 ขึ้นไป (App / Pages Router), React, Node server",
    meta=[("image ที่ได้", "node:24-alpine"), ("port ใน container", "3000"), ("ขนาด image ตัวอย่าง", "351 MB"), ("URL ของ API", "ตั้งตอน build")],
    fits=["Frontend ที่สร้างด้วย Next.js 13 ขึ้นไป ทั้ง App Router และ Pages Router", "JavaScript หรือ TypeScript และใช้ Tailwind CSS หรือ library อื่นได้", "รันเป็น Node server ด้วย output แบบ standalone"],
    cd_example=CD_FRONT.format(f="package.json, next.config.*"),
    overview=f"""<p>Next.js รันเป็น Node server เปิดโหมด {c('output: "standalone"')} แล้ว build จะได้โฟลเดอร์ {c('.next/standalone')} ที่มี server พร้อม dependency ที่ใช้จริง image จึงเล็กกว่าการ copy {c('node_modules')} ทั้งหมดมาก</p>
{flow('npm ci', 'npm run build → .next/standalone', 'copy standalone + .next/static + public', 'node server.js (port 3000)')}
{note('ค่า ' + c('NEXT_PUBLIC_*') + ' ถูก<b>ฝังตอน build</b> เหมือน Vite ต้องส่งด้วย ' + c('--build-arg') + ' และเปลี่ยนแล้วต้อง build ใหม่', 'warn')}""",
    prechecks=[
        [c("node -v"), "v18.18 ขึ้นไป (แนะนำ v20 / 22 / 24)", "อัปเดต Node.js"],
        [c("npm ci"), "ติดตั้งครบ ไม่มี error", "lock file ไม่ตรง: " + c("npm install") + " แล้ว commit package-lock.json"],
        [c("npm run build"), "ขึ้น " + c("Compiled successfully") + " และตารางรายชื่อหน้า", "แก้ ESLint / type error หรือ error ตอน prerender"],
        [c("npm start"), "เปิด " + c("http://localhost:3000") + " แล้วหน้าเว็บขึ้น", "ดู error ใน terminal"],
    ],
    precheck_note=note("Next.js ใช้ port 3000 เหมือน backend ที่เป็น Node หลายตัว ถ้ารัน backend ไว้ที่ 3000 ให้รัน Next ด้วย " + c("npm start -- -p 3001"), "warn"),
    grep='grep -rn "localhost:" src/ app/ pages/ components/ lib/ 2>/dev/null',
    changes=f"""
{h3('F1', 'URL ของ API อ่านจาก env')}
{ba('''// src/lib/api.ts
export const API_URL = "http://localhost:8080";''', '''// src/lib/api.ts
export const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "";
// เรียกใช้: fetch(`${API_URL}/api/items`)''', 'typescript')}
<p>ชื่อตัวแปรต้องขึ้นต้นด้วย {c('NEXT_PUBLIC_')} จึงใช้ในหน้าเว็บ (ฝั่ง browser) ได้</p>
{h3('F2', 'เปิด output: "standalone" ใน next.config')}
{ba('''const nextConfig: NextConfig = {
  /* config options here */
};''', '''const nextConfig: NextConfig = {
  output: "standalone",
  // เผื่อเว็บอยู่ใต้ path ย่อย
  basePath: process.env.NEXT_PUBLIC_BASE_PATH ?? "",
};''', 'typescript')}
<p>ถ้าไฟล์เป็น {c('next.config.js')} หรือ {c('.mjs')} ใส่ {c('output: "standalone"')} ใน object เดียวกัน</p>
{h3('เช็ค', 'จุดที่ทำให้ build ใน Docker fail บ่อย', 'b')}
{ul(['ต้องมีโฟลเดอร์ ' + c('public/') + ' (ว่างได้) เพราะ Dockerfile สั่ง ' + c('COPY public') + ' git ไม่เก็บโฟลเดอร์ว่าง ให้ใส่ไฟล์ ' + c('public/.gitkeep'),
     c('next/font/google') + ' ใน layout ดาวน์โหลดฟอนต์ตอน build เครื่องที่ build ต้องออกเน็ตได้ (ไม่งั้นใช้ ' + c('next/font/local') + ')',
     'ESLint / type error ทำให้ next build fail ต้องแก้ในเครื่องก่อน',
     'Leaflet ใช้ window ต้อง import แบบ ' + c("dynamic(() => import('...'), { ssr: false })") + ' ไม่งั้น build error'])}
""",
    localtest=dict(intro="Next.js อ่านค่าจากไฟล์ " + c(".env.local") + " (สร้างในหัวข้อ ENV) เอง ตั้ง URL ของ backend ในเครื่องไว้ แล้ว build",
                   cmds='''npm run build
ls .next/standalone/server.js       # ต้องมีไฟล์นี้ (เปิด standalone สำเร็จ)
npm start -- -p 3001                # เปิด http://localhost:3001''',
                   expect=["build ผ่าน และมีไฟล์ " + c(".next/standalone/server.js"), "F12 → Network เห็น request ไปที่ URL ใน .env.local",
                           "ขึ้นคำเตือน " + c('"next start" does not work with "output: standalone"') + " ได้ ไม่เป็นไร (ใน Docker รันด้วย server.js)"]),
    files=[("Dockerfile", None), (".dockerignore", None)],
    edit_points=ul(["ถ้าใช้ pnpm / yarn: เปลี่ยนบรรทัด COPY lock file และคำสั่งติดตั้งให้ตรง", "ถ้าไม่มีโฟลเดอร์ public: สร้าง " + c("public/.gitkeep")]),
    docker_test=nginx_test('docker build --build-arg NEXT_PUBLIC_API_URL=http://localhost:3000 -t myapp-frontend:test .', 3000) +
                WITH_BACKEND(3000, "URL ของ API ถูกฝังตอน build: ถ้าต้องเปลี่ยน ให้ build ใหม่ด้วย " + c("--build-arg NEXT_PUBLIC_API_URL=...")),
    push_build_arg="\\\n  --build-arg NEXT_PUBLIC_API_URL=https://<DOMAIN> ",
    push_note=note(c("NEXT_PUBLIC_API_URL") + " คือ URL ที่ browser ของผู้ใช้จะเรียก ต้องเป็นโดเมนหรือ IP ของ server จริง ถ้าอยู่โดเมนเดียวกับเว็บและ reverse proxy ส่ง /api ไป backend ให้ส่งค่าว่าง", "warn"),
    script_arg="--build-arg NEXT_PUBLIC_API_URL=https://<DOMAIN>",
    server_compose="""services:
  frontend:
    image: <user>/<project>-frontend:1.0.0
    restart: unless-stopped
    ports:
      - "8081:3000\"""",
    server_env="# ไม่มีค่าตอนรัน (NEXT_PUBLIC_* ถูกฝังตอน build)",
    troubles=[["หน้าเว็บขึ้นแต่ไม่มี CSS / JS 404", "ลืม COPY .next/static หรือ public ใน Dockerfile"],
              [c("COPY failed: /app/public: not found"), "ไม่มีโฟลเดอร์ public ใน repo ใส่ " + c("public/.gitkeep")],
              [c("Failed to fetch font from Google Fonts"), "เครื่อง build ออกเน็ตไม่ได้ เปลี่ยนเป็น next/font/local"],
              ["เรียก API ไปที่ localhost", "ส่ง NEXT_PUBLIC_API_URL ตอน docker run แทนตอน build"],
              [c("Cannot find module server.js"), "ไม่ได้ตั้ง output: \"standalone\""]] + COMMON_FRONT_TROUBLES[:1],
    checklist=["F1–F2 ครบ มี public/", "docker run แล้วเปิดเว็บได้"],
)

# ====================================================================== Angular
ANGULAR = dict(VUE)
ANGULAR.update(
    id="angular", folder="frontend/angular", title="Angular", subtitle="Angular 17 ขึ้นไป (standalone หรือ NgModule) → image nginx",
    meta=[("image ที่ได้", "nginx:1.27-alpine"), ("port ใน container", "80"), ("ขนาด image ตัวอย่าง", "76 MB"), ("URL ของ API", "ตั้งตอนรัน")],
    fits=["Frontend ที่สร้างด้วย Angular 17 ขึ้นไป (builder " + c("@angular/build:application") + ")", "ใช้ standalone components หรือ NgModule ก็ได้",
          "ต้องการเปลี่ยน URL ของ API ตอนรัน container โดยไม่ต้อง build ใหม่"],
    cd_example=CD_FRONT.format(f="package.json, angular.json"),
    overview=f"""<p>Angular build เป็นไฟล์ static แล้วให้ nginx เสิร์ฟเหมือน Vue แต่แทนที่จะฝัง URL ของ API ตอน build (environment.ts) ตัวอย่างนี้อ่าน URL จากไฟล์ {c('config.js')} ที่สร้างตอน container เริ่ม image เดียวจึงใช้ได้ทุกที่</p>
{flow('npm ci + ng build', 'dist/&lt;ชื่อ&gt;/browser', 'nginx + สร้าง config.js จาก env API_BASE_URL')}""",
    prechecks=[
        [c("node -v"), "v20.19 ขึ้นไป", "อัปเดต Node.js"],
        [c("npm ci"), "ติดตั้งครบ ไม่มี error", "lock file ไม่ตรง: " + c("npm install") + " แล้ว commit package-lock.json"],
        [c("npm run build"), "ขึ้น " + c("Application bundle generation complete"), "แก้ error ที่แสดง (template / type)"],
        [c("ls dist/"), "เห็นชื่อโฟลเดอร์ เช่น " + c("my-app") + " ซึ่งมี " + c("browser/") + " อยู่ข้างใน <b>จดชื่อนี้ไว้</b> ใช้ใน Dockerfile", "–"],
    ],
    grep='grep -rn "localhost:" src/',
    changes=f"""
{h3('F1', 'สร้าง public/config.js (ค่าตอนรันในเครื่อง)')}
{file_block('frontend/angular', 'public/config.js')}
{h3('F1', 'โหลด config.js ใน src/index.html ก่อนแอป')}
{ba('''<head>
  <base href="/">
  ...
</head>''', '''<head>
  <base href="/">
  ...
  <script src="config.js"></script>
</head>''', 'html')}
{h3('F1', 'อ่าน URL จาก config แทน environment.ts')}
{file_block('frontend/angular', 'src/app/core/app-config.ts')}
{ba('''// service เดิม
private api = "http://localhost:8080/api";''', '''import { API_URL } from "../core/app-config";
private api = `${API_URL}/api`;''', 'typescript')}
<p>ถ้าอยากใช้ {c('environment.prod.ts')} ต่อ ให้ใส่ URL จริงในไฟล์นั้น แล้วต้อง build ใหม่ทุกครั้งที่ URL เปลี่ยน (ไม่ต้องใช้ config.js)</p>
""",
    localtest=dict(intro="แก้ URL ใน " + c("public/config.js") + " ให้ตรงกับ backend ในเครื่อง แล้วเปิดด้วย ng serve",
                   cmds='''npm start                           # ng serve → http://localhost:4200''',
                   expect=["F12 → Network เห็น request ไปที่ URL ใน config.js", "แก้ค่าใน public/config.js แล้ว refresh URL ต้องเปลี่ยนตาม",
                           "ถ้าขึ้น CORS error: backend ต้องตั้ง " + c("CORS_ORIGIN=http://localhost:4200")]),
    files=[("Dockerfile", None), ("nginx.conf", None), ("docker/40-runtime-config.sh", "สคริปต์นี้สร้าง config.js จาก env " + c("API_BASE_URL") + " ทุกครั้งที่ container เริ่ม (nginx image รันสคริปต์ใน /docker-entrypoint.d/ ให้อัตโนมัติ)"), (".dockerignore", None)],
    edit_points=ul(["บรรทัด " + c("COPY --from=build /app/dist/angular/browser") + ": เปลี่ยน " + c("angular") + " เป็นชื่อที่จดไว้จาก " + c("ls dist/")]),
    docker_test=nginx_test("docker build -t myapp-frontend:test .", 80, "-e API_BASE_URL=http://localhost:3000 ") +
                WITH_BACKEND(80, "URL ของ API ตั้งตอนรันด้วย " + c("-e API_BASE_URL=...") + " ไม่ต้อง build ใหม่"),
    push_build_arg="", push_note="", script_arg="",
    server_compose=nginx_server("<project>-frontend", "API_BASE_URL: https://<DOMAIN>     # URL ที่ browser เรียก"), server_env="# ไม่มีค่าลับ",
    troubles=[[c("COPY failed: /app/dist/angular/browser: not found"), "ชื่อโปรเจกต์ใน angular.json ไม่ใช่ angular แก้ path ใน Dockerfile"],
              ["config.js ยังเป็น localhost", "ไม่ได้ส่ง " + c("-e API_BASE_URL") + " หรือ browser cache ไว้ (กด Ctrl+Shift+R)"],
              [c("window.__APP_CONFIG__ is undefined"), "ลืมเพิ่ม <script src=\"config.js\"> ใน index.html"]] + COMMON_FRONT_TROUBLES,
    checklist=["F1 ครบ ใช้ config.js", "docker run ด้วย -e API_BASE_URL แล้ว URL เปลี่ยนตาม", "refresh หน้าอื่นไม่ 404"],
)

# ====================================================================== Static HTML
STATIC = dict(VUE)
STATIC.update(
    id="static-html", folder="frontend/static-html", title="HTML / CSS / JavaScript (ไม่มี framework)", subtitle="HTML, CSS, JavaScript (ES Modules), Tailwind CDN, Leaflet → image nginx",
    meta=[("image ที่ได้", "nginx:1.27-alpine"), ("port ใน container", "80"), ("ขนาด image ตัวอย่าง", "76 MB"), ("URL ของ API", "ตั้งตอนรัน")],
    fits=["Frontend ที่เป็นไฟล์ HTML/CSS/JS ธรรมดา ไม่ต้อง build", "ใช้ Tailwind CDN, Leaflet, Google Maps JS API, Supabase JS (anon key) ได้"],
    tools=[], root_file="index.html (หรือโฟลเดอร์ที่มี index.html)", cd_example=CD_FRONT.format(f="index.html (หรือโฟลเดอร์ public/ ที่มี index.html)"),
    overview=f"""<p>ไม่มีขั้น build: copy ไฟล์ทั้งหมดเข้า nginx แล้วเสิร์ฟ URL ของ API อ่านจาก {c('config.js')} ที่สร้างตอน container เริ่ม</p>
{flow('COPY ไฟล์หน้าเว็บ', 'nginx', 'สร้าง config.js จาก env API_BASE_URL')}""",
    prechecks=[
        [c("ls"), "เห็น " + c("index.html") + " (ถ้าไฟล์อยู่ในโฟลเดอร์ย่อย เช่น " + c("public/") + " <b>จดชื่อไว้</b>)", "–"],
        [c("python3 -m http.server 8000") + " (Windows: " + c("python -m http.server 8000") + ")", "เปิด " + c("http://localhost:8000") + " แล้วหน้าเว็บขึ้น (รันในโฟลเดอร์ที่มี index.html)", "ดู error ใน Console ของ browser (F12)"],
    ],
    grep='grep -rn "localhost:" --include=*.js --include=*.html .',
    changes=f"""
{h3('F1', 'สร้าง config.js (ข้าง index.html)')}
{file_block('frontend/static-html', 'public/config.js')}
{h3('F1', 'โหลด config.js ก่อน script หลักในทุกหน้า')}
{ba('''<link rel="stylesheet" href="/css/style.css" />
<script type="module" src="/js/app.js"></script>''', '''<link rel="stylesheet" href="css/style.css" />
<script src="config.js"></script>
<script type="module" src="js/app.js"></script>''', 'html')}
<p>ใช้ path แบบ relative ({c('css/style.css')}) แทน {c('/css/style.css')} จะใช้ได้ทั้งที่ root และ path ย่อย</p>
{h3('F1', 'เลิกเขียน URL ของ API ตายตัวในไฟล์ JS')}
{ba('''// js/api.js
const API = "http://localhost:8080/api";''', '''// js/api.js
export const API_URL =
  window.__APP_CONFIG__?.apiBaseUrl ?? "";
// fetch(`${API_URL}/api/items`)''', 'javascript')}
{h3('เช็ค', 'Key ของ Google Maps / Supabase', 'b')}
<p>key ฝั่ง browser (Google Maps JS API key, Supabase anon key) ทุกคนเห็นได้อยู่แล้ว ใส่ใน config.js ได้ แต่ต้องจำกัดโดเมนใน Google Cloud Console และ<b>ห้าม</b>ใส่ key ฝั่ง server (service role key, secret) ในหน้าเว็บ ถ้าต้องการตั้งค่าตอนรัน ให้เพิ่มตัวแปรในสคริปต์:</p>
{code("window.__APP_CONFIG__ = { apiBaseUrl: '${API_BASE_URL:-}', mapsKey: '${GOOGLE_MAPS_KEY:-}' };", 'javascript', 'docker/40-runtime-config.sh (บรรทัดที่สร้าง config.js)')}
""",
    localtest=dict(intro="แก้ URL ใน config.js ให้ตรงกับ backend ในเครื่อง แล้วเปิดด้วย web server ง่าย ๆ ของ Python",
                   cmds='''python3 -m http.server 8000         # Windows: python -m http.server 8000''',
                   expect=["เปิด " + c("http://localhost:8000") + " แล้ว F12 → Network เห็น request ไปที่ URL ใน config.js", "แก้ค่าใน config.js แล้ว refresh URL ต้องเปลี่ยนตาม", "grep เหลือแค่ใน config.js"]),
    files=[("Dockerfile", None), ("nginx.conf", None), ("docker/40-runtime-config.sh", None), (".dockerignore", None)],
    edit_points=ul(["บรรทัด " + c("COPY public/ /usr/share/nginx/html/") + ": เปลี่ยน " + c("public/") + " เป็นโฟลเดอร์ที่มี index.html (ถ้าอยู่ที่ root ใช้ " + c("COPY . /usr/share/nginx/html/") + " แล้วเพิ่ม Dockerfile, docker/ ใน .dockerignore)"]),
    docker_test=nginx_test("docker build -t myapp-frontend:test .", 80, "-e API_BASE_URL=http://localhost:8080 ") +
                WITH_BACKEND(80, "URL ของ API ตั้งตอนรันด้วย " + c("-e API_BASE_URL=..."))
                ,
    push_build_arg="", push_note="", script_arg="",
    server_compose=nginx_server("<project>-frontend", "API_BASE_URL: https://<DOMAIN>"), server_env="# ไม่มีค่าลับ",
    troubles=[["CSS / JS ไม่โหลดเมื่อเว็บอยู่ใต้ path ย่อย", "ใช้ path ที่ขึ้นต้นด้วย / เปลี่ยนเป็น relative"],
              ["หน้าเว็บว่าง / 403", "COPY ผิดโฟลเดอร์ ไม่มี index.html ใน /usr/share/nginx/html"],
              ["แผนที่ Google ขึ้น For development purposes only", "key ไม่ถูกต้องหรือยังไม่ได้ผูก billing"],
              ["backend เสิร์ฟหน้าเว็บเองอยู่แล้ว", "ไม่ต้องมี image frontend แยก"]] + COMMON_FRONT_TROUBLES[:1],
    checklist=["F1 ครบ ใช้ config.js", "docker run แล้วเปิดเว็บได้"],
)

for _s in (VUE, NUXT, NEXT, ANGULAR):
    _s["tools"] = TOOLS_NODE
FRONTENDS = [VUE, NUXT, NEXT, ANGULAR, STATIC]

VUE.update(env_name=".env.local", env_grep=r'grep -rhoE "import\.meta\.env\.[A-Z_]+" src/ | sort -u')
NEXT.update(env_name=".env.local", env_grep=r'grep -rhoE "process\.env\.[A-Z_]+" --exclude-dir=node_modules --exclude-dir=.next . | sort -u')
NUXT.update(env_name=".env", env_grep='grep -n -A8 "runtimeConfig" nuxt.config.ts     # ชื่อ env = NUXT_ + ชื่อ key ตัวพิมพ์ใหญ่')
ANGULAR["env_name"] = None
STATIC["env_name"] = None
