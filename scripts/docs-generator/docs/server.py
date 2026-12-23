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
     "user ยังไม่อยู่ใน group " + c("docker") + " หรือเพิ่มแล้วแต่ยังไม่ได้เชื่อมต่อใหม่ ทำข้อ 7.4 ให้ครบ (ต้อง Kill VS Code Server แล้วต่อใหม่)"],
    [c("no matching manifest for linux/amd64") + " หรือ " + c("exec format error"),
     "image ถูก build เป็น arm64 (Mac ชิป Apple ไม่ได้ใส่ " + c("--platform linux/amd64") + ") build ใหม่บนเครื่องตัวเองแล้ว push tag ใหม่ (ข้อ 7.5)"],
    [c("pull access denied") + " / " + c("repository does not exist"),
     "ชื่อ " + c("DOCKERHUB_USER") + " / " + c("PROJECT") + " / tag ใน " + c(".env") + " ไม่ตรงกับบน Docker Hub, ยังไม่ได้ " + c("docker login") + " บน server หรือบัญชีที่ login ยังไม่มีสิทธิ์อ่าน repo ของ organization (ข้อ 7.5)"],
    [c("Bind for 0.0.0.0:8080 failed: port is already allocated"),
     "มีโปรแกรมอื่นใช้ 8080 อยู่ ดูด้วย " + c("sudo ss -tlnp | grep :8080") + " และ " + c("docker ps") + " แล้วหยุดตัวเก่า"],
    ["เปิดเว็บได้ " + c("502 Bad Gateway"),
     "proxy ต่อ frontend/backend ไม่ได้: port ใน " + c("nginx.conf") + " ไม่ตรงกับ port ใน container หรือ container นั้นยังไม่ขึ้น/หยุดเอง ดู " + c("docker compose logs backend")],
    ["หน้าเว็บขึ้น แต่ข้อมูลไม่มา / เรียก API ไม่ได้",
     "frontend ยังเรียก " + c("http://localhost:...") + " หรือโดเมนอื่นที่ฝังไว้ตอน build (Vue/Next) ต้อง build ใหม่แบบค่าว่าง หรือ env ของ frontend (Nuxt/Angular/HTML) ยังไม่ใช่ค่าว่าง"],
    ["backend หยุดเอง log ว่าต่อฐานข้อมูลไม่ได้",
     "ชื่อ host ใน env ของ backend ต้องเป็นชื่อ service (" + c("postgres") + ") ไม่ใช่ " + c("localhost") + " และรหัสผ่านต้องตรงกับ " + c("POSTGRES_PASSWORD")],
    ["เปลี่ยน " + c("POSTGRES_PASSWORD") + " แล้วต่อฐานข้อมูลไม่ได้",
     "PostgreSQL ใช้รหัสผ่านที่ตั้งตอนสร้าง volume ครั้งแรกเท่านั้น ถ้ายังไม่มีข้อมูลสำคัญ ลบ volume แล้วสร้างใหม่ด้วย " + c("docker compose down -v") + " (ข้อมูลหายทั้งหมด)"],
    ["เปิดผ่าน port forward ได้ แต่เปิดด้วย " + c("http://<IP>:8080") + " ไม่ได้",
     "firewall ของ server ปิด 8080 (ดูข้อ 7.8) หรือเครื่องที่เปิดไม่ได้อยู่ในเครือข่ายมหาวิทยาลัย (IP แบบ 10.x ใช้ได้เฉพาะในเครือข่าย)"],
    [c("no space left on device"), "ดิสก์ server เต็ม ล้าง image เก่าด้วย " + c("docker image prune -a")],
]


def build():
    from frontend import FRONTENDS
    from backend import BACKENDS
    ex_back = next(b for b in BACKENDS if b["id"] == "nestjs")
    ex_compose = compose_full(front_service("vue-vite"), back_service(ex_back))

    ftable = table(["Frontend", "port ใน container", "environment ของ service frontend", "image จากขั้นที่ 6"],
                   [[FRONT[f["id"]][0], c(str(FRONT[f["id"]][1])),
                     (code(FRONT[f["id"]][2].replace("      ", "", 1).replace("\n      ", "\n"), "yaml") if FRONT[f["id"]][2] else "ไม่มี (ลบบรรทัด environment ออก)"),
                     FRONT[f["id"]][3]] for f in FRONTENDS],
                   ["14%", "12%", "44%", "30%"])
    btable = table(["Backend", "port ใน container", "environment ของ service backend (PostgreSQL)"],
                   [[b["title"].split(" + ")[0] if b["id"] != "nestjs-prisma" else "NestJS + Prisma", c(str(b["meta"][1][1])),
                     code(re.sub(r"^      ", "", backend_env(b), flags=re.M), "yaml")] for b in BACKENDS],
                   ["18%", "12%", "70%"])

    body = f"""
<div class="kicker">Deployment Setup: คู่มือขั้นที่ 7 (ใช้ร่วมกันทุก stack)</div>
<h1>Deploy บน Server</h1>
<div class="sub">เตรียม server, ดึง image จาก Docker Hub แล้วรัน frontend + backend + ฐานข้อมูลด้วย docker compose</div>
<h3>ต้องมีก่อนเริ่ม</h3>
{ul(['image ของ <b>ทั้ง frontend และ backend</b> อยู่บน Docker Hub แล้ว (ทำขั้นที่ 6 ของคู่มือทั้งสองฝั่งครบ)',
     'ข้อมูล server ของทีมจากอาจารย์: <b>IP</b>, <b>username</b> และ <b>รหัสผ่าน</b> (user ต้องใช้ ' + c('sudo') + ' ได้)',
     'โปรแกรม <b>VS Code</b> บนเครื่องตัวเอง',
     'บัญชี Docker Hub ของตัวเองที่เป็นสมาชิก organization ของทีม และชื่อ image ที่ push ไว้ (' + c('<user>/<project>-frontend') + ', ' + c('<user>/<project>-backend') + ') พร้อม tag'], 'check')}
<h3>เนื้อหา</h3>
<ul class="toc">{''.join(f'<li>{t}</li>' for t in [
    '7.0 ภาพรวม: บน server มีอะไรบ้าง', '7.1 เชื่อมต่อ server ด้วย VS Code', '7.2 ตรวจ server',
    '7.3 ติดตั้ง Docker', '7.4 ใช้ docker โดยไม่ต้องพิมพ์ sudo', '7.5 login Docker Hub และตรวจ image',
    '7.6 สร้างไฟล์บน server', '7.7 ดึง image แล้วรัน', '7.8 เปิดเว็บ', '7.9 อัปเดตและย้อนกลับ', '7.10 ดูแลระบบ',
    'ภาคผนวก: ปัญหาที่พบบ่อย และ checklist'])}</ul>
{note('ทุกคำสั่งในคู่มือนี้รันใน <b>Terminal ของ server</b> (ผ่าน VS Code ที่เชื่อมต่อ server แล้ว) ยกเว้นที่เขียนว่า <b>บนเครื่องตัวเอง</b> ' +
      'ทำตามลำดับจากบนลงล่าง ทุกข้อมีหัวข้อ <b>ตรวจ</b> ถ้ายังไม่ได้ผลตามนั้นอย่าเพิ่งไปข้อถัดไป', 'ok', 'อ่านก่อนเริ่ม')}
{note('ในคำสั่งต่อจากนี้ ให้แทนคำในวงเล็บ ' + c('< >') + ' ด้วยค่าจริงและ<b>ไม่ต้องพิมพ์เครื่องหมาย &lt; &gt;</b> เช่น ' + c('<user>') + ' = ชื่อ organization บน Docker Hub ที่เก็บ image ของทีม, ' + c('<dockerhub-username>') + ' = username Docker Hub ของตัวเอง, ' + c('<project>') + ' = ชื่อโปรเจกต์ที่ใช้ตั้งชื่อ image, ' + c('<IP ของ server>') + ' = IP ที่ได้จากอาจารย์', 'warn')}

<h2 class="pb">7.0 ภาพรวม: บน server มีอะไรบ้าง</h2>
<p>server มี port ให้ใช้ port เดียวคือ <b>8080</b> แต่ระบบมีทั้ง frontend และ backend จึงใช้ <b>reverse proxy</b> (nginx) เป็นประตูหน้าตัวเดียว รับทุก request ที่ 8080 แล้วแยกทางตาม path:
request ที่ขึ้นต้นด้วย {c('/api')} ส่งไป backend ที่เหลือส่งไป frontend ส่วน frontend, backend และฐานข้อมูลไม่เปิด port ออกนอก เรียกกันด้วยชื่อ service ภายใน network ของ compose</p>
{code('''browser ──▶ :8080 ──▶ proxy (nginx) ──┬── /api/...  ──▶ backend ──▶ postgres
                                      └── อย่างอื่น ──▶ frontend
             เปิดออกนอกแค่ตัวนี้           ไม่เปิด port เรียกกันด้วยชื่อ service''', 'text', 'ภาพระบบบน server')}
{table(['ไฟล์บน server (ในโฟลเดอร์ ~/app)', 'ทำอะไร'], [
    [c('compose.yaml'), 'บอกว่ามี 4 service อะไรบ้าง ใช้ image ไหน: proxy, frontend, backend, postgres'],
    [c('nginx.conf'), 'กฎของ reverse proxy: ' + c('/api') + ' ไป backend ที่เหลือไป frontend'],
    [c('.env'), 'ค่าจริงของ server: ชื่อ image, tag, รหัสผ่านฐานข้อมูล (<b>ห้ามอยู่ใน git</b>)'],
], ['36%', '64%'])}
{note('บน server <b>ไม่มี source code</b> ไม่ต้อง git clone และไม่ต้องติดตั้ง Node, Go หรือ Java มีแค่ Docker กับ 3 ไฟล์นี้ image ทั้งหมดดึงมาจาก Docker Hub', 'ok')}
{note('เพราะหน้าเว็บกับ API อยู่ที่เดียวกัน (' + c('http://<IP>:8080') + ' และ ' + c('http://<IP>:8080/api') + ') frontend จึงควรเรียก API แบบ <b>path ลอย ๆ</b> (' + c('/api/...') + ') ไม่ใส่ IP หรือโดเมน วิธีนี้ใช้ได้ทั้งตอนเปิดผ่าน port forward (' + c('localhost:8080') + ') และเปิดตรงด้วย IP และไม่ติด CORS ดูวิธีตั้งของแต่ละ frontend ในข้อ 7.6', 'warn', 'URL ของ API ใน frontend')}

<h2 class="pb">7.1 เชื่อมต่อ server ด้วย VS Code</h2>
<p>ใช้ส่วนขยาย <b>Remote - SSH</b> ของ VS Code: เปิดไฟล์และ Terminal บน server ได้เหมือนเปิดโฟลเดอร์ในเครื่อง และ forward port ของ server มาที่เครื่องตัวเองได้</p>
{steps(['เปิด VS Code → แท็บ Extensions (' + c('Ctrl+Shift+X') + ' / ' + c('Cmd+Shift+X') + ') ค้นหา <b>Remote - SSH</b> (ของ Microsoft) แล้วกด Install',
        'กด ' + c('Ctrl+Shift+P') + ' (Mac: ' + c('Cmd+Shift+P') + ') พิมพ์ <b>Remote-SSH: Connect to Host...</b> → <b>Add New SSH Host...</b> แล้วพิมพ์ ' + c('ssh <username>@<IP ของ server>') + ' กด Enter และเลือกไฟล์ config ตัวแรก',
        'กด <b>Connect</b> ที่มุมขวาล่าง (หรือทำข้อ 2 ใหม่แล้วเลือก host ที่เพิ่ม) เลือกระบบเป็น <b>Linux</b> ครั้งแรกจะถาม fingerprint ให้ตอบ <b>Continue</b> แล้วใส่รหัสผ่าน',
        'รอจนมุมซ้ายล่างขึ้น ' + c('SSH: <IP ของ server>') + ' แล้วเปิด Terminal ด้วย ' + c('Ctrl+`') + ' (Terminal นี้คือ Terminal ของ server)'])}
{code('''whoami        # ต้องได้ username ที่ใช้เชื่อมต่อ
hostname      # ชื่อเครื่อง server ไม่ใช่ชื่อเครื่องตัวเอง''', 'bash', 'ตรวจว่าอยู่บน server แล้ว')}
{note('ถ้าได้รหัสผ่านเริ่มต้นจากอาจารย์ ควรเปลี่ยนด้วยคำสั่ง ' + c('passwd') + ' (พิมพ์รหัสเดิม แล้วรหัสใหม่ 2 ครั้ง ตอนพิมพ์จะไม่เห็นตัวอักษร เป็นเรื่องปกติ)', '')}
<p>ไม่ใช้ VS Code ก็ได้: เปิด Git Bash / Terminal บนเครื่องตัวเองแล้วพิมพ์ {c('ssh <username>@<IP ของ server>')} แต่จะต้องแก้ไฟล์บน server ด้วย {c('nano')} และทำ port forward เอง (ข้อ 7.8)</p>

<h2>7.2 ตรวจ server</h2>
{code('''uname -m                     # CPU: x86_64 (= amd64) หรือ aarch64 (= arm64)
cat /etc/os-release          # ระบบปฏิบัติการ เช่น Ubuntu 24.04
df -h /                      # พื้นที่ดิสก์ว่าง (ช่อง Avail) ควรเหลือมากกว่า 10 GB
free -h                      # RAM
sudo -v                      # ใส่รหัสผ่าน ถ้าไม่ error แปลว่าใช้ sudo ได้''', 'bash')}
{note('ตรวจ: จด CPU ไว้ ส่วนใหญ่ได้ ' + c('x86_64') + ' แปลว่า image ต้องเป็น ' + c('linux/amd64') + ' (ตรวจในข้อ 7.5) และระบบปฏิบัติการต้องเป็น Ubuntu (หรือ Debian ดูหมายเหตุในข้อ 7.3)', 'ok')}

<h2 class="pb">7.3 ติดตั้ง Docker</h2>
{code('docker --version && docker compose version', 'bash', 'ตรวจก่อนว่ามี Docker อยู่แล้วหรือยัง')}
<p>ถ้าแสดงเวอร์ชันทั้งสองบรรทัด ข้ามไปข้อ 7.4 ได้เลย ถ้าขึ้น {c('command not found')} ให้ติดตั้งจาก repository ทางการของ Docker (copy ไปวางทีละช่อง):</p>
{code(DOCKER_INSTALL, 'bash', 'ติดตั้ง Docker Engine บน Ubuntu')}
{note('ถ้า ' + c('/etc/os-release') + ' เป็น <b>Debian</b> ให้เปลี่ยนคำว่า ' + c('ubuntu') + ' ใน 2 บรรทัดของ URL เป็น ' + c('debian') + ' ห้ามติดตั้งด้วย ' + c('apt install docker.io') + ' หรือ snap เพราะได้เวอร์ชันเก่าและไม่มี ' + c('docker compose'), 'warn')}
{note('ตรวจ: ' + c('sudo docker run --rm hello-world') + ' แสดงข้อความ ' + c('Hello from Docker!') + ' และ ' + c('docker compose version') + ' แสดงเวอร์ชัน', 'ok')}

<h2>7.4 ใช้ docker โดยไม่ต้องพิมพ์ sudo</h2>
<p>ตอนนี้ต้องพิมพ์ {c('sudo')} นำหน้าทุกคำสั่ง ถ้าไม่ใส่จะขึ้น {c('permission denied while trying to connect to the docker API')} เพราะ Docker เปิดให้เฉพาะ root และสมาชิก group {c('docker')} ให้เพิ่ม user ตัวเองเข้า group:</p>
{code('''sudo usermod -aG docker $USER
getent group docker          # ต้องเห็นชื่อ user ตัวเองท้ายบรรทัด เช่น docker:x:986:se-cpe''', 'bash')}
{note('<b>สิทธิ์ใหม่ยังไม่มีผลจนกว่าจะเชื่อมต่อ server ใหม่</b> ' + c('groups') + ' และ ' + c('docker ps') + ' จะยังเหมือนเดิม และแค่ปิดเปิด Terminal ไม่พอ เพราะ VS Code ยังใช้การเชื่อมต่อเดิมอยู่เบื้องหลัง ให้กด ' + c('Ctrl+Shift+P') + ' → <b>Remote-SSH: Kill VS Code Server on Host...</b> → เลือก server แล้วเชื่อมต่อใหม่', 'warn')}
{code('''groups       # ต้องมีคำว่า docker
docker ps    # ต้องไม่ขึ้น permission denied (ได้ตารางว่างถือว่าผ่าน)''', 'bash', 'หลังเชื่อมต่อใหม่')}
{note('สมาชิก group ' + c('docker') + ' มีสิทธิ์เทียบเท่า root (สั่ง container ให้อ่านไฟล์ใดก็ได้ในเครื่อง) ให้เฉพาะ user ของทีมเท่านั้น')}

<h2 class="pb">7.5 login Docker Hub และตรวจ image</h2>
<p>repo ของทีมอยู่ใน <b>organization</b> บน Docker Hub และเป็น <b>private</b> server จึงต้อง login ก่อนถึงจะดึง image ได้ จากนั้นตรวจ 2 เรื่อง: image มีแบบที่ตรงกับ CPU ของ server และ frontend เรียก API แบบ path ลอย ๆ</p>
{table(['คำในคำสั่ง', 'ใส่อะไร', 'ตัวอย่าง'], [
    [c('<user>'), 'ชื่อ <b>organization</b> ที่เก็บ image ของทีม (ส่วนหน้าของชื่อ image)', c('se-team01') + ' ใน ' + c('se-team01/shop-backend:1.0.0')],
    [c('<dockerhub-username>'), 'username Docker Hub <b>ของตัวเอง</b> ที่เป็นสมาชิก organization (ใช้ตอน login เท่านั้น)', c('somchai99')],
], ['24%', '50%', '26%'])}
{note('login ด้วย <b>username ของตัวเอง</b> ไม่ใช่ชื่อ organization (organization login ไม่ได้) แต่ชื่อ image ขึ้นต้นด้วยชื่อ organization', 'warn')}
<h3>1) สร้าง access token แบบ Read-only (ทำบน browser ครั้งเดียว)</h3>
<p>token ใช้แทนรหัสผ่านตอน login แนะนำให้สร้าง token ใหม่แยกไว้ใช้บน server ไม่ใช้ token แบบ Read &amp; Write ตัวเดียวกับตอน push ในขั้นที่ 6</p>
{steps(['เข้า <b>hub.docker.com</b> แล้ว sign in ด้วยบัญชีของตัวเอง (บัญชีที่เป็นสมาชิก organization ของทีม)',
        'คลิกรูปโปรไฟล์มุมขวาบน → <b>Account settings</b> → <b>Personal access tokens</b> → <b>Generate new token</b>',
        'ช่อง <b>Access token description</b> ตั้งชื่อให้รู้ว่าใช้ที่ไหน เช่น ' + c('server-<ชื่อทีม>'),
        'ช่อง <b>Access permissions</b> เลือก <b>Read-only</b> แล้วกด <b>Generate</b>',
        '<b>copy token เก็บไว้ทันที</b> (ขึ้นต้นด้วย ' + c('dckr_pat_') + ') หน้านี้แสดงครั้งเดียว ถ้าปิดไปแล้วต้องสร้างใหม่'])}
{table(['ทำไมใช้ token แบบ Read-only แยก', ''], [
    ['token ถูกเก็บไว้บน server', c('docker login') + ' เก็บ token ไว้ในไฟล์ ' + c('~/.docker/config.json') + ' แบบไม่เข้ารหัส ใครเข้าถึง server ได้ก็นำไปใช้ได้'],
    ['สิทธิ์น้อยที่สุด', 'Read-only ทำได้แค่ pull ถ้าหลุดไปก็ push image ทับของทีมไม่ได้'],
    ['ยกเลิกได้เฉพาะตัว', 'ถ้ามีปัญหา ลบ token ของ server ในหน้า Personal access tokens ได้ทันที โดยไม่กระทบ token ที่ใช้ push บนเครื่องตัวเอง'],
], ['32%', '68%'])}
<h3>2) login บน server</h3>
{code('''docker login -u <dockerhub-username>
# Password: วาง token ที่ copy มา (ตอนวางจะไม่เห็นตัวอักษร เป็นเรื่องปกติ) แล้วกด Enter
# ต้องขึ้น Login Succeeded''', 'bash')}
{note('ตรวจ: ขึ้น ' + c('Login Succeeded') + ' ถ้าขึ้น ' + c('unauthorized: incorrect username or password') + ' แปลว่าใส่ชื่อ organization แทน username ของตัวเอง หรือ token ผิด (วางทั้งบรรทัด ไม่มีช่องว่างหัวท้าย) login ครั้งเดียวใช้ได้ตลอด ไม่ต้อง login ใหม่ทุกครั้งที่ pull', 'ok')}
<h3>3) CPU ของ image</h3>
<p>ตรวจ image ทั้ง 2 ตัว แล้วดูผลของ<b>แต่ละตัว</b>ตามตาราง</p>
{code('''U=<user>
P=<project>
docker buildx imagetools inspect $U/$P-backend:1.0.0  | grep Platform
docker buildx imagetools inspect $U/$P-frontend:1.0.0 | grep Platform''', 'bash')}
{table(['ผลที่ได้', 'ความหมาย', 'ทำอะไรต่อ'], [
    ['มี ' + c('linux/amd64') + ' (อาจมี ' + c('linux/arm64') + ' หรือ ' + c('unknown/unknown') + ' ด้วย)', 'ใช้กับ server ' + c('x86_64') + ' ได้ (' + c('unknown/unknown') + ' คือข้อมูลประกอบที่ Docker แนบมา ไม่ใช่ image)', '<b>ผ่าน ไม่ต้อง build ใหม่</b>'],
    ['มีแค่ ' + c('linux/arm64') + ' ไม่มี ' + c('linux/amd64'), 'build บน Mac ชิป Apple โดยไม่ได้ใส่ ' + c('--platform linux/amd64') + ' รันบน server ไม่ได้', 'build ใหม่<b>เฉพาะ image ตัวนั้น</b> ตามกล่องด้านล่าง'],
    [c('not found') + ' / ' + c('unauthorized') + ' / ' + c('access denied'), 'ชื่อ organization / image / tag ผิด ยังไม่ได้ push ยังไม่ได้ login (ข้อ 2) หรือบัญชียังไม่มีสิทธิ์อ่าน repo นี้', 'แก้ตามสาเหตุ แล้วตรวจใหม่'],
], ['30%', '44%', '26%'])}
{note('ถ้าทำขั้นที่ 6 ตามคู่มือ (มี ' + c('--platform linux/amd64') + ') image จะเป็น ' + c('linux/amd64') + ' อยู่แล้ว เมื่อเห็น ' + c('linux/amd64') + ' ครบทั้ง 2 ตัว <b>ข้ามไปข้อ 4 ได้เลย ไม่ต้องทำกล่องสีส้มด้านล่าง</b> การ build ซ้ำไม่ได้อะไรเพิ่ม และ build amd64 บน Mac ชิป Apple ใช้เวลาหลายนาที', 'ok', 'ส่วนใหญ่ผ่านแล้ว')}
{note('<b>บัญชีไม่มีสิทธิ์อ่าน repo ของ organization:</b> ให้คนที่เป็น owner ของ organization เปิด repository นั้นบน hub.docker.com → แท็บ <b>Settings</b> (หรือ <b>Permissions</b>) → เพิ่ม team ของสมาชิก แล้วให้สิทธิ์อย่างน้อย <b>Read-only</b> (ถ้าจะ push ด้วยต้องเป็น <b>Read &amp; Write</b>)')}
<div class="note warn"><b class="h">ทำเฉพาะเมื่อ image มีแค่ linux/arm64 (ถ้ามี linux/amd64 แล้ว ข้ามกล่องนี้)</b>
<p>build ใหม่บน<b>เครื่องตัวเอง</b> (ไม่ใช่บน server) เฉพาะ image ที่ไม่ผ่าน ให้ได้ทั้ง amd64 และ arm64 แล้ว push เป็น tag ใหม่ ตัวอย่างนี้เป็น backend ถ้าเป็น frontend ให้รันที่ root ของ frontend และเปลี่ยน <code>-backend</code> เป็น <code>-frontend</code></p>
{code('''# รันที่ root ของ backend บนเครื่องตัวเอง (เปิด Docker Desktop ไว้)
docker login -u <dockerhub-username>      # ใช้ token แบบ Read & Write จากขั้นที่ 6
docker buildx build --platform linux/amd64,linux/arm64 \\
  -t <user>/<project>-backend:1.0.1 -t <user>/<project>-backend:latest --push .''', 'bash')}
<p>จากนั้นกลับมาตรวจบน server ด้วยคำสั่งชุดแรก (เปลี่ยน <code>1.0.0</code> เป็น <code>1.0.1</code>) ต้องเห็น <code>linux/amd64</code> และตอนสร้าง <code>.env</code> ในข้อ 7.6 ให้ใช้ tag <code>1.0.1</code> ของ image ตัวนั้น</p>
<p>ถ้าขึ้น <code>Multi-platform build is not supported for the docker driver</code> ให้รัน <code>docker buildx create --use</code> แล้วสั่งใหม่ ถ้าขึ้น <code>Cannot connect to the Docker daemon</code> แปลว่ายังไม่ได้เปิด Docker Desktop</p>
</div>
<h3>4) URL ของ API ใน frontend (เฉพาะ Vue + Vite และ Next.js)</h3>
<p>Vue + Vite และ Next.js ฝัง URL ของ API ลงในไฟล์ JavaScript ตอน build ถ้าตอนขั้นที่ 6 ใส่ {c('--build-arg VITE_API_BASE_URL=...')} หรือ {c('NEXT_PUBLIC_API_URL=...')} เป็นค่าอื่น (เช่น {c('http://localhost:3000')}) หน้าเว็บบน server จะเรียก API ไม่ได้ ให้ build ใหม่<b>โดยไม่ใส่ build-arg นั้น</b> (ค่าว่าง = เรียก {c('/api')} ที่โดเมนเดียวกับหน้าเว็บ) แล้ว push เป็น tag ใหม่ เช่น {c('1.0.1')} Nuxt, Angular และ HTML ไม่ต้อง build ใหม่ เพราะตั้งค่าตอนรันในข้อ 7.6</p>
{note('ถ้าตอนขั้นที่ 6 <b>ไม่ได้ใส่</b> build-arg นี้ (ตามคู่มือฉบับปัจจุบัน) หรือ frontend เป็น Nuxt, Angular, HTML <b>ข้ามข้อนี้ได้เลย</b> ไม่ต้อง build ใหม่', 'ok')}

<h2 class="pb">7.6 สร้างไฟล์บน server</h2>
{code('mkdir -p ~/app && cd ~/app', 'bash')}
<p>ใน VS Code กด <b>File → Open Folder...</b> แล้วเลือก {c('/home/<username>/app')} จะสร้างและแก้ไฟล์ได้จากแถบ Explorer ด้านซ้าย (หรือใช้คำสั่ง {c('nano <ชื่อไฟล์>')} ใน Terminal)</p>
<h3>1) compose.yaml</h3>
<p>ตัวอย่างด้านล่างเป็น <b>Vue + Vite กับ NestJS</b> ส่วน {c('frontend')} และ {c('backend')} ให้แก้ตามตารางของ stack ตัวเองด้านล่าง ส่วน {c('proxy')} และ {c('postgres')} ใช้เหมือนกันทุก stack</p>
{code(ex_compose, 'yaml', '~/app/compose.yaml', long=True)}
<p><b>service frontend:</b> ใส่ environment ตามตาราง (ถ้าตารางเขียนว่าไม่มี ให้ลบส่วน {c('environment:')} ของ frontend ออก)</p>
{ftable}
<p><b>service backend:</b> แทนบรรทัดใต้ {c('environment:')} ของ backend ด้วยค่าของ stack ตัวเอง (เยื้อง 6 ช่องว่าง) ถ้าโปรเจกต์มี env อื่นเพิ่ม เช่น {c('JWT_SECRET')} ให้เพิ่มเป็น {c('JWT_SECRET: ${JWT_SECRET}')} แล้วใส่ค่าจริงใน {c('.env')}</p>
{btable}
{note('<b>ใช้ MySQL, MongoDB หรือ Supabase:</b> แทน service ' + c('postgres') + ' และ environment ของ backend ด้วยของภาคผนวก ก ในคู่มือ backend (เปลี่ยน ' + c('depends_on') + ' ให้ชี้ชื่อ service ฐานข้อมูลใหม่ และชื่อ volume ท้ายไฟล์) ถ้าเป็น <b>Supabase</b> ให้ลบ service ' + c('postgres') + ', ' + c('depends_on') + ' ของ backend และ ' + c('volumes:') + ' ท้ายไฟล์ออก แล้วเปลี่ยน ' + c('environment:') + ' ของ backend เป็น ' + c('env_file: .env') + ' และใส่ค่าจากภาคผนวก ก (' + c('DATABASE_URL') + ', ' + c('DB_SSL') + ') ลงใน ' + c('.env'), 'warn')}
<h3>2) nginx.conf</h3>
<p>แก้เลข port 2 จุดให้ตรงกับคอลัมน์ <b>port ใน container</b> ของตาราง (ตัวอย่าง: NestJS = 3000, Vue = 80)</p>
{code(nginx_conf(), 'nginx', '~/app/nginx.conf')}
{note('ใน ' + c('proxy_pass') + ' <b>ห้ามมี / ต่อท้าย</b> port (เช่น ' + c('http://backend:3000/') + ') ไม่งั้น nginx จะตัด ' + c('/api') + ' ออกก่อนส่งให้ backend แล้ว backend จะตอบ 404', 'warn')}
<h3>3) .env</h3>
<p>สร้างด้วยคำสั่งนี้ (รหัสผ่านฐานข้อมูลถูกสุ่มให้) แล้วเปิดไฟล์แก้ค่าในวงเล็บ {c('< >')} ให้ครบ</p>
{code(ENV_CMD, 'bash')}
{table(['ตัวแปร', 'ใส่อะไร'], [
    [c('DOCKERHUB_USER'), 'ชื่อ <b>organization</b> ที่เก็บ image (ส่วนหน้าของชื่อ image) ไม่ใช่ username ที่ใช้ login'],
    [c('PROJECT'), 'ชื่อโปรเจกต์ที่ใช้ตั้งชื่อ image (ส่วนหน้าของ ' + c('-frontend') + ' / ' + c('-backend') + ')'],
    [c('FRONTEND_TAG') + ', ' + c('BACKEND_TAG'), 'tag ที่ push ไว้ เช่น ' + c('1.0.0') + ' (แยกกันได้ เพราะสองฝั่งอาจออกเวอร์ชันไม่พร้อมกัน)'],
    [c('POSTGRES_PASSWORD'), 'สุ่มให้แล้ว ไม่ต้องแก้ (เปลี่ยนภายหลังไม่ได้ง่าย ๆ ดูภาคผนวก)'],
    [c('CORS_ORIGIN'), c('http://<IP ของ server>:8080') + ' (หน้าเว็บกับ API อยู่ที่เดียวกันจึงไม่ติด CORS อยู่แล้ว ใส่ไว้ให้ backend ที่บังคับต้องมีค่านี้)'],
], ['30%', '70%'])}
{code('''ls -la ~/app                  # ต้องเห็น compose.yaml, nginx.conf, .env
docker compose config -q      # ตรวจรูปแบบไฟล์ ไม่แสดงอะไร = ถูกต้อง''', 'bash')}
{note('ตรวจ: ' + c('docker compose config -q') + ' ไม่แสดงข้อความใด ๆ ถ้ามี error จะบอกบรรทัดที่ผิด ส่วนใหญ่คือย่อหน้า (ต้องใช้ช่องว่าง ห้ามใช้ Tab) ' + c('docker compose config') + ' แบบไม่ใส่ ' + c('-q') + ' จะแสดงไฟล์ที่แทนค่าจาก .env แล้ว ใช้ดูว่าชื่อ image ถูกต้อง', 'ok')}

<h2 class="pb">7.7 ดึง image แล้วรัน</h2>
{code('''cd ~/app
docker compose pull           # ดาวน์โหลด image ทั้งหมดจาก Docker Hub
docker compose up -d          # รันทุก service เบื้องหลัง
docker compose ps             # ดูสถานะ''', 'bash')}
{note('ตรวจ: ' + c('docker compose ps') + ' เห็น 4 service (' + c('proxy') + ', ' + c('frontend') + ', ' + c('backend') + ', ' + c('postgres') + ') สถานะ ' + c('Up') + ' และ postgres เป็น ' + c('(healthy)') + ' ถ้าตัวไหนเป็น ' + c('Restarting') + ' หรือ ' + c('Exited') + ' ให้ดู log ของตัวนั้น', 'ok')}
{code('''docker compose logs backend --tail 50      # log 50 บรรทัดล่าสุดของ backend
docker compose logs -f                     # ดู log ทุกตัวต่อเนื่อง (Ctrl+C เพื่อออก)''', 'bash', 'ดู log')}
{code('''curl http://localhost:8080/api/health      # ต้องได้คำตอบจาก backend (Spring Boot ใช้ /api/actuator/health)
curl -I http://localhost:8080/             # ต้องได้ HTTP/1.1 200 OK จาก frontend''', 'bash', 'ทดสอบผ่าน proxy บน server')}

<h2>7.8 เปิดเว็บ</h2>
<h3>ทางที่ 1: ผ่าน port forward ของ VS Code (สำหรับทีมทดสอบ)</h3>
<p>VS Code ที่เชื่อมต่อ server อยู่ จะส่งต่อ {c('localhost:8080')} บนเครื่องตัวเองไปถึง port 8080 บน server ผ่าน SSH เปิดแท็บ <b>Ports</b> ในแผงด้านล่าง ถ้ายังไม่มี 8080 ให้กด <b>Add Port</b> แล้วพิมพ์ {c('8080')} จากนั้นเปิด browser ที่ {c('http://localhost:8080')}</p>
<h3>ทางที่ 2: เปิดตรงด้วย IP (สำหรับคนอื่นในเครือข่ายมหาวิทยาลัย)</h3>
<p>เปิด {c('http://<IP ของ server>:8080')} จากเครื่องที่อยู่ในเครือข่ายมหาวิทยาลัย ถ้าเปิดไม่ได้ ตรวจ firewall ของ server:</p>
{code('''sudo ufw status                 # inactive = ไม่ได้เปิด firewall ไม่ต้องทำอะไร
# ถ้าเป็น active และไม่มี 8080 ในรายการ:
sudo ufw allow 8080/tcp''', 'bash')}
{note('ห้ามสั่ง ' + c('sudo ufw enable') + ' ถ้ายังไม่ได้ ' + c('sudo ufw allow OpenSSH') + ' ก่อน ไม่งั้นจะเชื่อมต่อ server ไม่ได้อีกเลย IP แบบ 10.x ใช้ได้เฉพาะในเครือข่ายมหาวิทยาลัย (หรือผ่าน VPN) คนนอกเข้าไม่ได้', 'warn')}
{note('ตรวจ: เปิดหน้าเว็บได้ทั้งสองทาง ข้อมูลจาก API แสดงในหน้าเว็บ และเปิด F12 → แท็บ Network ไม่มี request ที่ไปหา ' + c('localhost:3000') + ' หรือ port อื่นนอกจาก 8080', 'ok')}

<h2 class="pb">7.9 อัปเดตและย้อนกลับ</h2>
{steps(['<b>บนเครื่องตัวเอง:</b> แก้โค้ด ทดสอบ แล้ว build + push ด้วย tag ใหม่ เช่น ' + c('1.0.1') + ' (ขั้นที่ 6)',
        '<b>บน server:</b> สำรองข้อมูลก่อน (ข้อ 7.10) แล้วแก้ ' + c('FRONTEND_TAG') + ' หรือ ' + c('BACKEND_TAG') + ' ใน ' + c('.env') + ' เป็น tag ใหม่',
        'สั่ง 2 คำสั่งด้านล่าง compose จะสร้างเฉพาะ container ที่ image เปลี่ยน ข้อมูลในฐานข้อมูลยังอยู่'])}
{code('''cd ~/app
docker compose pull && docker compose up -d
docker compose ps
docker image prune -f        # ลบ image เก่าที่ไม่ได้ใช้ คืนพื้นที่ดิสก์''', 'bash')}
{note('<b>ย้อนกลับ:</b> ถ้าเวอร์ชันใหม่มีปัญหา แก้ tag ใน ' + c('.env') + ' กลับเป็นเวอร์ชันเดิม แล้วสั่ง 2 คำสั่งเดิม image เก่ายังอยู่บน Docker Hub ไม่ต้อง build ใหม่ นี่คือเหตุผลที่ต้องติด tag เวอร์ชันทุกครั้ง', 'ok')}
{note('ห้ามใช้ ' + c('docker compose down -v') + ' บน server เพราะ ' + c('-v') + ' ลบ volume ข้อมูลในฐานข้อมูลจะหายทั้งหมด ถ้าต้องการหยุดระบบใช้ ' + c('docker compose down') + ' (ไม่มี -v)', 'warn')}

<h2>7.10 ดูแลระบบ</h2>
<h3>สำรองและกู้คืนข้อมูล (PostgreSQL)</h3>
{code('''cd ~/app
# สำรอง: ได้ไฟล์ .sql ตามวันที่
docker compose exec -T postgres pg_dump -U app app_db > backup-$(date +%F).sql
ls -lh backup-*.sql

# กู้คืนจากไฟล์ (ใช้เมื่อข้อมูลเสียหาย)
docker compose exec -T postgres psql -U app app_db < backup-2026-01-15.sql''', 'bash')}
<p>MySQL และ MongoDB ดูคำสั่งสำรองข้อมูลใน {c('docs/database.pdf')} ควรคัดลอกไฟล์ backup ออกมาเก็บที่เครื่องตัวเองด้วย (คลิกขวาที่ไฟล์ใน Explorer ของ VS Code → Download)</p>
<h3>ทดสอบว่าระบบขึ้นเองหลัง server รีบูต</h3>
{code('''sudo reboot                  # VS Code จะหลุด รอ 1–2 นาทีแล้วเชื่อมต่อใหม่
cd ~/app && docker compose ps    # ทุก service ต้องกลับมา Up เอง''', 'bash')}
{note('ระบบขึ้นเองได้เพราะ ' + c('restart: unless-stopped') + ' ใน compose.yaml และ ' + c('systemctl enable docker') + ' ในข้อ 7.3', 'ok')}
{table(['คำสั่ง', 'ใช้ทำอะไร'], [
    [c('docker compose ps'), 'ดูสถานะทุก service'],
    [c('docker compose logs -f backend'), 'ดู log ของ backend ต่อเนื่อง'],
    [c('docker compose restart backend'), 'รีสตาร์ทเฉพาะ backend'],
    [c('docker compose down'), 'หยุดและลบ container (ข้อมูลใน volume ยังอยู่)'],
    [c('docker stats'), 'ดู CPU / RAM ของแต่ละ container'],
    [c('df -h /') + ' / ' + c('docker system df'), 'ดูพื้นที่ดิสก์ / พื้นที่ที่ Docker ใช้'],
], ['40%', '60%'])}

<h2 class="pb alt">ภาคผนวก: ปัญหาที่พบบ่อย และ checklist</h2>
{table(['อาการ', 'สาเหตุ / วิธีแก้'], TROUBLES, ['38%', '62%'])}
<h3>Checklist ก่อนส่งงาน</h3>
{ul(['เชื่อมต่อ server ด้วย VS Code ได้ และ ' + c('docker ps') + ' ไม่ต้องใช้ sudo', 'login Docker Hub บน server ด้วย token แบบ Read-only (ไม่ใช่ token ที่ใช้ push)',
     'image ทั้งสองตัวมี ' + c('linux/amd64') + ' และติด tag เวอร์ชัน',
     c('~/app') + ' มี ' + c('compose.yaml') + ', ' + c('nginx.conf') + ', ' + c('.env') + ' และ ' + c('.env') + ' ไม่ได้อยู่ใน git',
     c('docker compose ps') + ' ทุก service ' + c('Up') + ' และฐานข้อมูล ' + c('(healthy)'),
     'เปิด ' + c('http://localhost:8080') + ' (port forward) และ ' + c('http://<IP>:8080') + ' แล้วหน้าเว็บแสดงข้อมูลจาก API',
     'มีแค่ proxy ที่เปิด port (frontend, backend, ฐานข้อมูลไม่มี ' + c('ports:') + ')',
     'ลบ container แล้วสร้างใหม่ (' + c('docker compose down') + ' แล้ว ' + c('up -d') + ') ข้อมูลยังอยู่',
     'สำรองข้อมูลด้วย pg_dump ได้ และ server รีบูตแล้วระบบขึ้นเอง'], 'check')}
"""
    return page("Deploy บน Server", body)
