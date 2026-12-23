import sys, os
sys.path.insert(0, "/home/claude/gen")
from playwright.sync_api import sync_playwright
from sections import build_doc
from frontend import FRONTENDS
from backend import BACKENDS

OUT = "/home/claude/gen/out"
only = sys.argv[1:]
docs = []
for s in FRONTENDS + BACKENDS:
    if not only or s["id"] in only:
        docs.append((f"{s['kind']}-{s['id']}", s["title"], build_doc(s)))
if not only or "server" in only:
    from server import build as srvbuild
    docs.append(("server", "Deploy บน Server", srvbuild()))
if not only or "database" in only:
    from dbguide import build as dbbuild
    docs.append(("database", "ฐานข้อมูลใน Docker", dbbuild()))

FOOT = '<div style="font-size:7.5px;width:100%;padding:0 15mm;color:#888;font-family:Noto Sans Thai;display:flex;justify-content:space-between"><span>{t}</span><span>หน้า <span class="pageNumber"></span>/<span class="totalPages"></span></span></div>'
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    for name, title, html in docs:
        hp = f"{OUT}/{name}.html"; open(hp, "w", encoding="utf-8").write(html)
        pg.goto("file://" + hp); pg.wait_for_load_state("networkidle")
        pg.pdf(path=f"{OUT}/{name}.pdf", format="A4", print_background=True, display_header_footer=True,
               header_template="<div></div>", footer_template=FOOT.format(t=f"Deployment Setup: {title}"),
               margin={"top": "14mm", "bottom": "16mm", "left": "15mm", "right": "15mm"})
        print("ok", name)
    b.close()
