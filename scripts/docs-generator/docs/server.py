"""server.pdf: ขั้นที่ 7 deploy บน server (ใช้ร่วมกันทุก stack)."""
import re
from common import *

# ---------------------------------------------------------------- ค่าเฉพาะของแต่ละ stack
FRONT = {
    # id: (ชื่อ, port ใน container, environment ใน compose (yaml) หรือ "", หมายเหตุตอน build image)
    "vue-vite": ("Vue + Vite", 80, "",
                 "build image <b>โดยไม่ใส่</b> " + "<code>--build-arg VITE_API_BASE_URL</code>" + " (ค่าว่าง = เรียก " + "<code>/api</code>" + " ที่โดเมนเดียวกับหน้าเว็บ)"),
    "nextjs": ("Next.js", 3000, "",
               "build image <b>โดยไม่ใส่</b> " + "<code>--build-arg NEXT_PUBLIC_API_URL</code>" + " (ค่าว่าง = โดเมนเดียวกับหน้าเว็บ)"),
    "nuxt": ("Nuxt", 3000,
             '      NUXT_PUBLIC_API_BASE: ""                    # browser เรียก /api ที่โดเมนเดียวกับหน้าเว็บ\n'
             '      NUXT_API_BASE_SERVER: http://backend:<port backend>   # ฝั่ง SSR เรียก backend ตรง',
             "ตั้งค่าตอนรัน ใช้ image เดิมได้"),
    "angular": ("Angular", 80, '      API_BASE_URL: ""      # ค่าว่าง = เรียก /api ที่โดเมนเดียวกับหน้าเว็บ', "ตั้งค่าตอนรัน ใช้ image เดิมได้"),
    "static-html": ("HTML + JS", 80, '      API_BASE_URL: ""      # ค่าว่าง = เรียก /api ที่โดเมนเดียวกับหน้าเว็บ', "ตั้งค่าตอนรัน ใช้ image เดิมได้"),
}


def backend_env(s):
    """ดึงบรรทัด environment ของ backend จาก server_compose เดิมของแต่ละ stack"""
    sc = s["server_compose"]
    part = sc[sc.index("  backend:"):]
    m = re.search(r"environment:\n(.*?)\n    ports:", part, re.S)
    return m.group(1)


def front_service(fid):
    name, port, env, _ = FRONT[fid]
    envb = f"\n    environment:\n{env}" if env else ""
    return f"""  frontend:
    image: ${{DOCKERHUB_USER}}/${{PROJECT}}-frontend:${{FRONTEND_TAG}}
    restart: unless-stopped{envb}"""


def back_service(s, env=None):
    return f"""  backend:
    image: ${{DOCKERHUB_USER}}/${{PROJECT}}-backend:${{BACKEND_TAG}}
    restart: unless-stopped
    environment:
{env or backend_env(s)}
    depends_on:
      postgres:
        condition: service_healthy"""


PG_SERVICE = """  postgres:
    image: postgres:17-alpine          # ให้ตรงกับ version ที่ใช้ตอน dev
    restart: unless-stopped
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: app_db
    volumes:
      - pgdata:/var/lib/postgresql/data     # ข้อมูลอยู่ถาวรแม้ลบหรืออัปเดต container
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "app", "-d", "app_db"]
      interval: 5s
      retries: 10"""


def compose_full(front_svc, back_svc):
    return f"""services:
  proxy:
    image: nginx:1.27-alpine
    restart: unless-stopped
    ports:
      - "8080:80"                      # port เดียวที่เปิดออกนอก server
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro
    depends_on: [frontend, backend]

{front_svc}

{back_svc}

{PG_SERVICE}

volumes:
  pgdata:"""


def nginx_conf(back_port="3000", front_port="80"):
    return f"""server {{
    listen 80;
    client_max_body_size 20m;          # ขนาดไฟล์ upload สูงสุด

    # /api/... → backend (path ส่งต่อไปทั้งก้อน backend จึงได้ /api/... ตามเดิม)
    location /api/ {{
        proxy_pass http://backend:{back_port};     # [แก้] port ของ backend ใน container
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }}

    # อย่างอื่นทั้งหมด → frontend
    location / {{
        proxy_pass http://frontend:{front_port};       # [แก้] port ของ frontend ใน container
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }}
}}"""


ENV_CMD = """cat > .env <<EOF
DOCKERHUB_USER=<user>
PROJECT=<project>
FRONTEND_TAG=1.0.0
BACKEND_TAG=1.0.0
POSTGRES_PASSWORD=$(openssl rand -hex 24)
CORS_ORIGIN=http://<IP ของ server>:8080
EOF
chmod 600 .env        # ให้อ่านได้เฉพาะเจ้าของ"""

DOCKER_INSTALL = r"""# 1) เพิ่ม repository ทางการของ Docker
sudo apt-get update
sudo apt-get install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}") stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 2) ติดตั้ง Docker Engine + Compose + Buildx
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# 3) ให้ Docker เปิดเองทุกครั้งที่ server เปิดเครื่อง
sudo systemctl enable --now docker

# 4) ตรวจ
docker --version
docker compose version
sudo docker run --rm hello-world      # ต้องเห็นข้อความ Hello from Docker!"""

TROUBLES = [
    [c("permission denied while trying to connect to the docker API"),
     "เพิ่ม user เข้า group " + c("docker") + " แล้วแต่ยังไม่ได้เชื่อมต่อ server ใหม่ ทำข้อ 7.2 ขั้น ค ให้ครบ (Kill VS Code Server แล้วต่อใหม่)"],
    [c("unauthorized: incorrect username or password"),
     "login ด้วยชื่อ organization แทน username ของตัวเอง หรือวาง token ผิด (ข้อ 7.3)"],
    [c("pull access denied") + " / " + c("repository does not exist"),
     "ชื่อใน " + c(".env") + " (" + c("DOCKERHUB_USER") + ", " + c("PROJECT") + ", tag) ไม่ตรงกับบน Docker Hub หรือบัญชียังไม่มีสิทธิ์อ่าน repo ของ organization (ภาคผนวก ข)"],
    [c("no matching manifest for linux/amd64") + " / " + c("exec format error"),
     "image เป็น arm64 (build บน Mac ชิป Apple โดยไม่ใส่ " + c("--platform linux/amd64") + ") build ใหม่ตามภาคผนวก ข"],
    [c("port is already allocated"),
     "มีโปรแกรมอื่นใช้ 8080 อยู่ ดูด้วย " + c("sudo ss -tlnp | grep :8080") + " และ " + c("docker ps") + " แล้วหยุดตัวเก่า"],
    [c("502 Bad Gateway"),
     "port ใน " + c("nginx.conf") + " ไม่ตรงกับ port ของ frontend/backend (ภาคผนวก ก) หรือ container นั้นหยุดเอง ดู " + c("docker compose logs backend")],
    ["หน้าเว็บขึ้น แต่ข้อมูลไม่มา",
     "frontend ยังเรียก API ที่ " + c("localhost") + " หรือ URL ที่ฝังไว้ตอน build (ภาคผนวก ข) หรือ environment ของ frontend ไม่ตรงตามภาคผนวก ก"],
    ["backend หยุดเอง log ว่าต่อฐานข้อมูลไม่ได้",
     "host ใน environment ของ backend ต้องเป็น " + c("postgres") + " (ชื่อ service) ไม่ใช่ " + c("localhost")],
    ["เปลี่ยน " + c("POSTGRES_PASSWORD") + " แล้วต่อฐานข้อมูลไม่ได้",
     "PostgreSQL จำรหัสผ่านที่ตั้งครั้งแรกไว้ใน volume ถ้ายังไม่มีข้อมูลสำคัญ ลบแล้วสร้างใหม่ด้วย " + c("docker compose down -v") + " (ข้อมูลหายทั้งหมด)"],
    ["เปิด " + c("http://<IP>:8080") + " ไม่ได้ (แต่ port forward ได้)",
     "firewall ของ server ปิด 8080 (ภาคผนวก ข) หรือเครื่องที่เปิดไม่ได้อยู่ในเครือข่ายมหาวิทยาลัย"],
    [c("no space left on device"), "ดิสก์ server เต็ม ล้าง image เก่าด้วย " + c("docker image prune -a")],
]


def ok(t):
    return note(t, 'ok', 'ผลที่ต้องได้')


def build():
    from frontend import FRONTENDS
    from backend import BACKENDS
    ex_back = next(b for b in BACKENDS if b["id"] == "nestjs")
    front_ex = front_service("vue-vite").replace(
        "restart: unless-stopped", "restart: unless-stopped\n    # ① ถ้า frontend มี environment ให้ใส่ตรงนี้ (ภาคผนวก ก)")
    back_ex = back_service(ex_back).replace(
        "    environment:\n", "    environment:                     # ② แทน 2 บรรทัดด้านล่างด้วยค่าของ backend ตัวเอง (ภาคผนวก ก)\n", 1)
    ex_compose = compose_full(front_ex, back_ex)
    nginx_ex = nginx_conf().replace("# [แก้] port ของ backend ใน container", "# ③ port ของ backend (ภาคผนวก ก)") \
                           .replace("# [แก้] port ของ frontend ใน container", "# ④ port ของ frontend (ภาคผนวก ก)")

    fports = table(["Frontend", "port (ใส่ที่ ④)", "environment (ใส่ที่ ①)"],
                   [[FRONT[f["id"]][0], c(str(FRONT[f["id"]][1])),
                     (code(FRONT[f["id"]][2].replace("      ", "", 1).replace("\n      ", "\n"), "yaml") if FRONT[f["id"]][2] else "ไม่มี ไม่ต้องใส่")]
                    for f in FRONTENDS], ["18%", "16%", "66%"])
    bports = table(["Backend", "port (ใส่ที่ ③)", "environment (ใส่แทนที่ ②)"],
                   [[("NestJS + Prisma" if b["id"] == "nestjs-prisma" else b["title"].split(" (")[0].split(" + ")[0]), c(str(b["meta"][1][1])),
                     code(re.sub(r"^      ", "", backend_env(b), flags=re.M), "yaml")] for b in BACKENDS],
                   ["18%", "16%", "66%"])

    body = f"""
<div class="kicker">Deployment Setup: ขั้นที่ 7 (ใช้ร่วมกันทุก stack)</div>
<h1>Deploy บน Server</h1>
<div class="sub">นำ image ของ frontend และ backend จาก Docker Hub มารันบน server ของทีม แล้วเปิดเว็บได้ที่ port 8080</div>

<h3>ภาพรวม: 8 ข้อ</h3>
{flow('7.1 ต่อ server', '7.2 Docker', '7.3 login', '7.4 ตรวจ image', '7.5 สร้างไฟล์', '7.6 รัน', '7.7 เปิดเว็บ', '7.8 อัปเดต')}
<p>ทุกข้อมี <b>ผลที่ต้องได้</b> (กล่องสีเขียว) ได้ผลตามนั้นแล้วค่อยไปข้อถัดไป ถ้าติด ดู <b>ภาคผนวก ค: ปัญหาที่พบบ่อย</b></p>

<h3>ต้องมีก่อนเริ่ม</h3>
{ul(['image ของ <b>frontend และ backend</b> อยู่บน Docker Hub แล้ว (ทำขั้นที่ 6 ครบทั้งสองฝั่ง)',
     'ข้อมูล server ของทีมจากอาจารย์ และโปรแกรม <b>VS Code</b> บนเครื่องตัวเอง'], 'check')}

<h3>จดค่าเหล่านี้ไว้ก่อน (ใช้แทนคำใน &lt; &gt; ทั้งเล่ม)</h3>
{table(['คำในคู่มือ', 'คืออะไร', 'ตัวอย่าง', 'ของทีม'], [
    [c('<IP>'), 'IP ของ server', c('10.56.192.26'), ''],
    [c('<username>'), 'user ที่ใช้เข้า server', c('se-cpe'), ''],
    [c('<user>'), 'ชื่อ <b>organization</b> บน Docker Hub (ส่วนหน้าของชื่อ image)', c('se-team01'), ''],
    [c('<dockerhub-username>'), 'username Docker Hub <b>ของตัวเอง</b> (ใช้ login)', c('somchai99'), ''],
    [c('<project>'), 'ชื่อโปรเจกต์ในชื่อ image', c('shop') + ' ใน ' + c('se-team01/shop-backend'), ''],
    ['tag', 'เวอร์ชันของ image ที่ push ไว้', c('1.0.0'), ''],
    ['stack', 'frontend / backend ที่ทีมใช้', 'Vue + Vite / NestJS', ''],
], ['20%', '38%', '26%', '16%'])}
{note('พิมพ์ค่าจริง<b>โดยไม่ต้องมีเครื่องหมาย &lt; &gt;</b> เช่น ' + c('ssh <username>@<IP>') + ' → ' + c('ssh se-cpe@10.56.192.26'), 'warn')}

<h2 class="pb">ระบบบน server หน้าตาแบบนี้</h2>
<p>server เปิดให้ใช้ port เดียวคือ <b>8080</b> แต่เรามีทั้ง frontend และ backend จึงให้ <b>nginx</b> ยืนหน้าประตูที่ 8080 แล้วแยกทาง:</p>
{code('''browser ──▶ :8080 ──▶ nginx ──┬── /api/...  ──▶ backend ──▶ postgres
                             └── อย่างอื่น ──▶ frontend''', 'text')}
{ul(['request ที่ขึ้นต้นด้วย ' + c('/api') + ' ไปที่ <b>backend</b> ที่เหลือไปที่ <b>frontend</b>',
     'frontend, backend และ postgres ไม่เปิด port ออกนอก คุยกันข้างในด้วยชื่อ service',
     'บน server <b>ไม่มี source code</b> มีแค่ Docker กับ 3 ไฟล์ในโฟลเดอร์ ' + c('~/app') + ': ' + c('compose.yaml') + ', ' + c('nginx.conf') + ', ' + c('.env')])}

<h2>7.1 เชื่อมต่อ server ด้วย VS Code</h2>
{steps(['VS Code → Extensions (' + c('Ctrl+Shift+X') + ' / ' + c('Cmd+Shift+X') + ') → ติดตั้ง <b>Remote - SSH</b> (ของ Microsoft)',
        c('Ctrl+Shift+P') + ' (Mac ' + c('Cmd+Shift+P') + ') → <b>Remote-SSH: Connect to Host...</b> → <b>Add New SSH Host...</b> → พิมพ์ ' + c('ssh <username>@<IP>') + ' → Enter',
        'กด <b>Connect</b> → เลือก <b>Linux</b> → ถ้าถาม fingerprint ตอบ <b>Continue</b> → ใส่รหัสผ่าน',
        'มุมซ้ายล่างขึ้น ' + c('SSH: <IP>') + ' แล้วเปิด Terminal ด้วย ' + c('Ctrl+`') + ' <b>Terminal นี้คือของ server</b>'])}
{code('''whoami      # ได้ <username>
uname -m    # ได้ x86_64 (ถ้าได้ aarch64 ดูภาคผนวก ข)''', 'bash')}
{ok(c('whoami') + ' แสดง username ของ server และ ' + c('uname -m') + ' แสดง ' + c('x86_64'))}

<h2 class="pb">7.2 เตรียม Docker บน server</h2>
<h3>ก. มี Docker อยู่แล้วหรือยัง</h3>
{code('docker --version && docker compose version', 'bash')}
<p>ขึ้นเลขเวอร์ชันทั้ง 2 บรรทัด → <b>ข้ามไปขั้น ค</b> ถ้าขึ้น {c('command not found')} → ทำขั้น ข</p>
<h3>ข. ติดตั้ง Docker (Ubuntu)</h3>
<p>copy ทั้งก้อนไปวางใน Terminal ระบบจะถามรหัสผ่าน (ตอนพิมพ์จะไม่เห็นตัวอักษร เป็นเรื่องปกติ)</p>
{code(DOCKER_INSTALL, 'bash')}
<h3>ค. ใช้ docker ได้โดยไม่ต้องพิมพ์ sudo</h3>
{code('sudo usermod -aG docker $USER', 'bash')}
{note('<b>ต้องเชื่อมต่อ server ใหม่ ถึงจะมีผล</b> ปิดแค่ Terminal ไม่พอ: ' + c('Ctrl+Shift+P') + ' → <b>Remote-SSH: Kill VS Code Server on Host...</b> → เลือก server → เชื่อมต่อใหม่ แล้วเปิด Terminal', 'warn')}
{code('docker ps    # ต้องไม่ขึ้น permission denied (ได้ตารางว่างถือว่าผ่าน)', 'bash')}
{ok(c('docker ps') + ' ทำงานได้โดยไม่ต้องใส่ ' + c('sudo'))}

<h2>7.3 login Docker Hub บน server</h2>
<p>repo ของทีมเป็น <b>private</b> ใน organization จึงต้อง login ก่อน pull โดยใช้ <b>token แบบ Read-only</b> แทนรหัสผ่าน</p>
<h3>ก. สร้าง token (ทำบน browser)</h3>
{steps(['เข้า <b>hub.docker.com</b> → sign in ด้วย<b>บัญชีของตัวเอง</b>',
        'รูปโปรไฟล์มุมขวาบน → <b>Account settings</b> → <b>Personal access tokens</b> → <b>Generate new token</b>',
        'ตั้งชื่อ เช่น ' + c('server-<ชื่อทีม>') + ' → Access permissions เลือก <b>Read-only</b> → <b>Generate</b>',
        '<b>copy token เก็บไว้ทันที</b> (ขึ้นต้นด้วย ' + c('dckr_pat_') + ') หน้านี้แสดงครั้งเดียว'])}
<h3>ข. login</h3>
{code('''docker login -u <dockerhub-username>
# Password: วาง token แล้วกด Enter''', 'bash')}
{note('ใช้ <b>username ของตัวเอง</b> ไม่ใช่ชื่อ organization และใช้ token <b>Read-only ตัวใหม่</b> ไม่ใช่ตัวที่ใช้ push (token ถูกเก็บไว้บน server ถ้าหลุดไปก็ทำได้แค่ pull)', 'warn')}
{ok('ขึ้น ' + c('Login Succeeded') + ' (login ครั้งเดียวใช้ได้ตลอด)')}

<h2 class="pb">7.4 ตรวจ image</h2>
{code('''docker buildx imagetools inspect <user>/<project>-backend:<tag>  | grep Platform
docker buildx imagetools inspect <user>/<project>-frontend:<tag> | grep Platform''', 'bash')}
{table(['เห็นอะไร', 'ทำอะไรต่อ'], [
    ['มี ' + c('linux/amd64') + ' ทั้ง 2 ตัว', '<b>ผ่าน ไปข้อ 7.5 ได้เลย</b> (บรรทัด ' + c('unknown/unknown') + ' ไม่ต้องสนใจ)'],
    ['มีแค่ ' + c('linux/arm64'), 'image ใช้กับ server ไม่ได้ build ใหม่ตาม<b>ภาคผนวก ข</b>'],
    [c('unauthorized') + ' / ' + c('not found'), 'ชื่อ / tag ผิด หรือยังไม่ได้ login (7.3) หรือไม่มีสิทธิ์ใน organization (ภาคผนวก ข)'],
], ['34%', '66%'])}
{ok('image ทั้ง frontend และ backend มี ' + c('linux/amd64'))}

<h2>7.5 สร้างไฟล์ 3 ไฟล์</h2>
{code('mkdir -p ~/app && cd ~/app', 'bash')}
<p>ใน VS Code: <b>File → Open Folder...</b> → เลือก {c('/home/<username>/app')} แล้วสร้างไฟล์จากแถบ Explorer ด้านซ้าย</p>
<p>ไฟล์มีจุดที่ต้องแก้ตาม stack ของทีม 4 จุด คือ <b>①</b> <b>②</b> ใน compose.yaml และ <b>③</b> <b>④</b> ใน nginx.conf ค่าของแต่ละ stack อยู่ใน<b>ภาคผนวก ก</b> ตัวอย่างนี้เป็น Vue + Vite กับ NestJS</p>
<h3>ไฟล์ที่ 1: compose.yaml</h3>
{code(ex_compose, 'yaml', '~/app/compose.yaml', long=True)}
<h3>ไฟล์ที่ 2: nginx.conf</h3>
{code(nginx_ex, 'nginx', '~/app/nginx.conf')}
{note('หลังเลข port <b>ห้ามมี / ต่อท้าย</b> (เขียน ' + c('http://backend:3000') + ' ไม่ใช่ ' + c('http://backend:3000/') + ')', 'warn')}
<h3>ไฟล์ที่ 3: .env (ค่าจริงของ server)</h3>
<p>สร้างด้วยคำสั่งนี้ใน Terminal (รหัสผ่านฐานข้อมูลถูกสุ่มให้) แล้วเปิดไฟล์ {c('.env')} แก้ 4 บรรทัดแรกและ IP ให้เป็นค่าที่จดไว้</p>
{code(ENV_CMD, 'bash')}
{code('''ls -a ~/app                   # เห็น compose.yaml  nginx.conf  .env
docker compose config -q      # ไม่แสดงอะไร = ไฟล์ถูกต้อง''', 'bash', 'ตรวจไฟล์')}
{ok(c('docker compose config -q') + ' ไม่แสดงข้อความใด ๆ (ถ้ามี error ส่วนใหญ่คือย่อหน้าผิด ต้องใช้ช่องว่าง ห้ามใช้ Tab)')}

<h2 class="pb">7.6 ดึง image แล้วรัน</h2>
{code('''cd ~/app
docker compose pull      # ดาวน์โหลด image
docker compose up -d     # รันเบื้องหลัง
docker compose ps        # ดูสถานะ''', 'bash')}
{ok('เห็น 4 service: ' + c('proxy') + ', ' + c('frontend') + ', ' + c('backend') + ', ' + c('postgres') + ' สถานะ ' + c('Up') + ' และ postgres เป็น ' + c('(healthy)'))}
<p>ถ้าตัวไหนเป็น {c('Restarting')} หรือ {c('Exited')} ให้ดู log ของตัวนั้น เช่น {c('docker compose logs backend --tail 50')}</p>
{code('''curl http://localhost:8080/api/health    # backend ตอบ (Spring Boot ใช้ /api/actuator/health)
curl -I http://localhost:8080/           # frontend ตอบ HTTP/1.1 200 OK''', 'bash', 'ทดสอบผ่าน nginx')}

<h2>7.7 เปิดเว็บ</h2>
{table(['ใครเปิด', 'เปิดที่', 'วิธี'], [
    ['ทีม (ทดสอบ)', c('http://localhost:8080'), 'VS Code ที่ต่อ server อยู่ → แผงด้านล่าง แท็บ <b>Ports</b> → ถ้ายังไม่มี 8080 กด <b>Add Port</b> พิมพ์ ' + c('8080')],
    ['คนอื่นในเครือข่ายมหาวิทยาลัย', c('http://<IP>:8080'), 'เปิดใน browser ได้เลย (ถ้าเปิดไม่ได้ ดู firewall ในภาคผนวก ข)'],
], ['24%', '24%', '52%'])}
{ok('เปิดเว็บได้ และหน้าเว็บแสดงข้อมูลจาก API (F12 → Network ไม่มี request ไปที่ ' + c('localhost:3000') + ' หรือ port อื่นนอกจาก 8080)')}

<h2 class="pb">7.8 อัปเดต, ย้อนกลับ และสำรองข้อมูล</h2>
<h3>อัปเดตเป็นเวอร์ชันใหม่</h3>
{steps(['<b>เครื่องตัวเอง:</b> build และ push tag ใหม่ เช่น ' + c('1.0.1') + ' (ขั้นที่ 6)',
        '<b>server:</b> แก้ ' + c('FRONTEND_TAG') + ' หรือ ' + c('BACKEND_TAG') + ' ใน ' + c('.env') + ' เป็น tag ใหม่',
        'รันคำสั่งด้านล่าง'])}
{code('''cd ~/app
docker compose pull && docker compose up -d''', 'bash')}
<p><b>ย้อนกลับ:</b> แก้ tag ใน {c('.env')} กลับเป็นเวอร์ชันเดิม แล้วรัน 2 คำสั่งเดิม (image เก่ายังอยู่บน Docker Hub)</p>
{note('ห้ามใช้ ' + c('docker compose down -v') + ' บน server: ' + c('-v') + ' ลบข้อมูลในฐานข้อมูลทั้งหมด ถ้าจะหยุดระบบใช้ ' + c('docker compose down'), 'warn')}
<h3>สำรองข้อมูล (ทำก่อนอัปเดตทุกครั้ง)</h3>
{code('''cd ~/app
docker compose exec -T postgres pg_dump -U app app_db > backup-$(date +%F).sql   # สำรอง
docker compose exec -T postgres psql -U app app_db < backup-<วันที่>.sql            # กู้คืน''', 'bash')}
<p>ไฟล์ backup ดาวน์โหลดมาเก็บที่เครื่องตัวเองได้: คลิกขวาที่ไฟล์ใน Explorer ของ VS Code → <b>Download...</b></p>
<h3>คำสั่งที่ใช้บ่อย</h3>
{table(['คำสั่ง', 'ใช้ทำอะไร'], [
    [c('docker compose ps'), 'ดูสถานะทุก service'],
    [c('docker compose logs -f backend'), 'ดู log ของ backend (Ctrl+C เพื่อออก)'],
    [c('docker compose restart backend'), 'รีสตาร์ทเฉพาะ backend'],
    [c('docker compose down'), 'หยุดระบบ (ข้อมูลยังอยู่)'],
    [c('docker image prune -f'), 'ลบ image เก่า คืนพื้นที่ดิสก์'],
], ['42%', '58%'])}

<h2 class="pb alt">ภาคผนวก ก: ค่าของแต่ละ stack</h2>
<p>ใช้แทนจุด ① ② ใน compose.yaml และ ③ ④ ใน nginx.conf (ข้อ 7.5)</p>
<h3>Frontend</h3>
{fports}
{note('Vue + Vite และ Next.js ต้อง build image <b>โดยไม่ใส่</b> ' + c('--build-arg') + ' URL ของ API (ค่าว่าง = เรียก ' + c('/api') + ' ที่โดเมนเดียวกับหน้าเว็บ) ถ้าเคยใส่ไว้ ดูภาคผนวก ข', '')}
<h3>Backend (ใช้ PostgreSQL)</h3>
{bports}
<p>ถ้า backend มี env อื่นเพิ่ม เช่น {c('JWT_SECRET')} ให้เพิ่มบรรทัด {c('JWT_SECRET: ${JWT_SECRET}')} ใต้ environment ของ backend แล้วใส่ค่าจริงใน {c('.env')}</p>

<h2 class="pb alt">ภาคผนวก ข: กรณีพิเศษ</h2>
<p>ทำเฉพาะหัวข้อที่ตรงกับทีม</p>
<h3>image มีแค่ linux/arm64 (ข้อ 7.4 ไม่ผ่าน)</h3>
<p>build ใหม่บน<b>เครื่องตัวเอง</b> เฉพาะ image ที่ไม่ผ่าน แล้วใช้ tag ใหม่ ({c('1.0.1')}) ใน {c('.env')} ตัวอย่างเป็น backend ถ้าเป็น frontend ให้รันที่ root ของ frontend และเปลี่ยน {c('-backend')} เป็น {c('-frontend')}</p>
{code('''# รันที่ root ของ backend บนเครื่องตัวเอง (เปิด Docker Desktop ไว้)
docker login -u <dockerhub-username>      # token แบบ Read & Write จากขั้นที่ 6
docker buildx build --platform linux/amd64,linux/arm64 \\
  -t <user>/<project>-backend:1.0.1 -t <user>/<project>-backend:latest --push .''', 'bash')}
<p>ถ้าขึ้น {c('Multi-platform build is not supported')} ให้รัน {c('docker buildx create --use')} แล้วสั่งใหม่</p>
<h3>frontend Vue / Next.js ที่ตอน build ใส่ URL ของ API ไว้</h3>
<p>ถ้าตอนขั้นที่ 6 ใส่ {c('--build-arg VITE_API_BASE_URL=...')} หรือ {c('NEXT_PUBLIC_API_URL=...')} ไว้ หน้าเว็บบน server จะเรียก API ไม่ได้ ให้ build frontend ใหม่<b>โดยไม่ใส่ build-arg นั้น</b> แล้ว push เป็น tag ใหม่ (ถ้าไม่ได้ใส่ ไม่ต้องทำ)</p>
<h3>บัญชีไม่มีสิทธิ์อ่าน repo ของ organization</h3>
<p>ให้ owner ของ organization เปิด repository บน hub.docker.com → แท็บ <b>Settings</b> (หรือ <b>Permissions</b>) → เพิ่ม team ของสมาชิก ให้สิทธิ์อย่างน้อย <b>Read-only</b></p>
<h3>ใช้ MySQL, MongoDB หรือ Supabase</h3>
<p>แทน service {c('postgres')} และ environment ของ backend ด้วยค่าจาก<b>ภาคผนวก ก ในคู่มือ backend</b> ของตัวเอง แล้วแก้ {c('depends_on')} และชื่อ volume ท้ายไฟล์ให้ตรง ถ้าเป็น Supabase ให้ลบ service {c('postgres')}, {c('depends_on')} และ {c('volumes:')} ท้ายไฟล์ แล้วใช้ {c('env_file: .env')} แทน environment ของ backend</p>
<h3>server เป็น Debian หรือ CPU เป็น aarch64</h3>
<p><b>Debian:</b> ในคำสั่งติดตั้ง Docker เปลี่ยนคำว่า {c('ubuntu')} ใน URL 2 จุดเป็น {c('debian')} &nbsp; <b>aarch64:</b> image ต้องมี {c('linux/arm64')} (build แบบ 2 platform ตามหัวข้อแรกของภาคผนวกนี้)</p>
<h3>เปิดด้วย IP แล้วไม่ได้ (firewall)</h3>
{code('''sudo ufw status            # inactive = ไม่ได้เปิด firewall ไม่ต้องทำอะไร
sudo ufw allow 8080/tcp    # ถ้าเป็น active และยังไม่มี 8080''', 'bash')}
<p>ห้ามสั่ง {c('sudo ufw enable')} ถ้ายังไม่ได้ {c('sudo ufw allow OpenSSH')} ไม่งั้นจะเข้า server ไม่ได้อีก</p>
<h3>ไม่ใช้ VS Code</h3>
<p>เปิด Git Bash / Terminal แล้วพิมพ์ {c('ssh <username>@<IP>')} แก้ไฟล์ด้วย {c('nano <ชื่อไฟล์>')} (บันทึก {c('Ctrl+O')} ออก {c('Ctrl+X')}) และเปิดเว็บด้วย {c('http://<IP>:8080')}</p>

<h2 class="pb alt">ภาคผนวก ค: ปัญหาที่พบบ่อย และ checklist</h2>
{table(['อาการ', 'สาเหตุ / วิธีแก้'], TROUBLES, ['36%', '64%'])}
<h3>Checklist ก่อนส่งงาน</h3>
{ul(['เชื่อมต่อ server ด้วย VS Code ได้ และ ' + c('docker ps') + ' ไม่ต้องใช้ sudo',
     'login Docker Hub บน server ด้วย token แบบ Read-only',
     'image ทั้ง 2 ตัวมี ' + c('linux/amd64') + ' และมี tag เวอร์ชัน',
     c('~/app') + ' มี ' + c('compose.yaml') + ', ' + c('nginx.conf') + ', ' + c('.env') + ' (' + c('.env') + ' ไม่อยู่ใน git)',
     c('docker compose ps') + ' ทุก service ' + c('Up') + ' และ postgres ' + c('(healthy)'),
     'เปิด ' + c('http://localhost:8080') + ' และ ' + c('http://<IP>:8080') + ' แล้วหน้าเว็บแสดงข้อมูลจาก API',
     'สำรองข้อมูลด้วย ' + c('pg_dump') + ' ได้'], 'check')}
"""
    return page("Deploy บน Server", body)
