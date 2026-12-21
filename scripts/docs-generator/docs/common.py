"""Shared building blocks for the Deployment Setup PDF guides (HTML → PDF via Chromium)."""
import html
import os

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

ROOT = "/home/claude/DS/after setup"

ORANGE = "#F26522"; BROWN = "#A67436"; GRAY = "#6D6E70"; CARD = "#F0F0F1"; PEACH = "#FDEDE4"; TAN = "#F3ECE3"

CSS = f"""
@page {{ size: A4; }}
* {{ box-sizing: border-box; }}
body {{ font-family: 'Noto Sans Thai', sans-serif; font-size: 10.2pt; line-height: 1.8; color: #1d1d1f; margin: 0; }}
h1 {{ font-size: 25pt; line-height: 1.25; margin: 4px 0 2px; }}
h2 {{ font-size: 16pt; margin: 22px 0 6px; padding: 6px 12px; background: {ORANGE}; color: #fff; border-radius: 6px; break-after: avoid; }}
h2.alt {{ background: #3a3b3d; }}
h3 {{ font-size: 12pt; margin: 14px 0 4px; color: #1d1d1f; break-after: avoid; }}
h3 .tag {{ display: inline-block; background: {ORANGE}; color: #fff; border-radius: 4px; padding: 0 7px; font-size: 9.5pt; margin-right: 6px; }}
h3 .tag.b {{ background: {BROWN}; }}
h3 .tag.g {{ background: #3a3b3d; }}
p {{ margin: 6px 0 8px; }}
ul, ol {{ margin: 4px 0 8px; padding-left: 22px; }}
li {{ margin: 4px 0; }}
code {{ font-family: 'DejaVu Sans Mono', monospace; font-size: 8.6pt; background: {CARD}; padding: 0 4px; border-radius: 3px; }}
.kicker {{ color: {ORANGE}; font-weight: 700; font-size: 10.5pt; }}
.sub {{ color: {GRAY}; font-size: 11pt; margin-bottom: 10px; }}
.meta {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 12px 0; }}
.meta div {{ background: {CARD}; border-radius: 6px; padding: 7px 10px; }}
.meta b {{ display: block; font-size: 8.5pt; color: {GRAY}; font-weight: 400; }}
.meta span {{ font-weight: 700; font-size: 10.5pt; }}
table {{ width: 100%; border-collapse: collapse; margin: 8px 0 12px; font-size: 9.3pt; line-height: 1.7; break-inside: auto; }}
tr {{ break-inside: avoid; }}
th {{ background: #3a3b3d; color: #fff; text-align: left; padding: 7px 9px; font-weight: 700; }}
td {{ padding: 7px 9px; border-bottom: 1px solid #e2e2e4; vertical-align: top; }}
tr:nth-child(even) td {{ background: #fafafa; }}
td.c, th.c {{ text-align: center; }}
.note {{ border-radius: 6px; padding: 10px 14px; margin: 10px 0; line-height: 1.8; background: {CARD}; break-inside: avoid; }}
.note.warn {{ background: {PEACH}; }}
.note.ok {{ background: #e9f5ec; }}
.note.win {{ background: #e8f0fb; }}
.note b.h {{ display: block; margin-bottom: 2px; }}
.code {{ margin: 6px 0 10px; border-radius: 6px; background: #f6f6f7; border: 1px solid #e4e4e6; break-inside: avoid; }}
.code.long {{ break-inside: auto; }}
.code .t {{ font-size: 8.6pt; color: {GRAY}; padding: 4px 10px 0; font-weight: 700; }}
.code pre {{ margin: 0; padding: 6px 10px 8px; font-family: 'DejaVu Sans Mono', monospace; font-size: 8.4pt; line-height: 1.65; white-space: pre-wrap; word-break: break-word; }}
.ba {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin: 6px 0 10px; break-inside: avoid; }}
.ba .lbl {{ font-size: 8.8pt; font-weight: 700; margin-bottom: 2px; }}
.ba .bad .lbl {{ color: {GRAY}; }}
.ba .good .lbl {{ color: {ORANGE}; }}
.ba .good .code {{ background: {PEACH}; border-color: #f6d2bd; }}
.ba .code {{ margin: 0; }}
.flow {{ display: flex; gap: 6px; margin: 8px 0 10px; align-items: stretch; }}
.flow div {{ flex: 1; background: {ORANGE}; color: #fff; border-radius: 6px; padding: 6px 8px; font-size: 8.8pt; font-weight: 700; text-align: center; display: flex; align-items: center; justify-content: center; }}
.flow div:nth-child(even) {{ background: {BROWN}; }}
.toc {{ columns: 2; background: {CARD}; border-radius: 6px; padding: 8px 14px; list-style: none; margin: 8px 0; }}
.toc li {{ margin: 4px 0; }}
.check li {{ list-style: none; margin-left: -18px; }}
.check li::before {{ content: '\\2610  '; color: {ORANGE}; font-weight: 700; }}
.steps {{ counter-reset: s; list-style: none; padding-left: 0; }}
.steps > li {{ counter-increment: s; position: relative; padding-left: 30px; margin: 8px 0; }}
.steps > li::before {{ content: counter(s); position: absolute; left: 0; top: 1px; width: 21px; height: 21px; border-radius: 50%; background: {ORANGE}; color: #fff; font-weight: 700; font-size: 9pt; text-align: center; line-height: 21px; }}
.pb {{ break-before: page; }}
.small {{ font-size: 8.8pt; color: {GRAY}; }}
"""
FMT = HtmlFormatter(nowrap=True, style="friendly")
CSS += FMT.get_style_defs(".code pre") + "\n.code pre { background: transparent !important; }"

LANG_BY_EXT = {".ts": "typescript", ".js": "javascript", ".mjs": "javascript", ".go": "go", ".java": "java",
               ".json": "json", ".yaml": "yaml", ".yml": "yaml", ".conf": "nginx", ".sh": "bash", ".prisma": "text",
               ".xml": "xml", ".properties": "properties", ".html": "html", ".vue": "html", ".sql": "sql", ".tsx": "tsx"}


def esc(s):
    return html.escape(s, quote=False)


def c(s):
    return f"<code>{esc(s)}</code>"


def code(src, lang="bash", title=None, long=False):
    src = src.strip("\n")
    try:
        lexer = get_lexer_by_name(lang)
        body = highlight(src, lexer, FMT)
    except Exception:
        body = esc(src)
    t = f'<div class="t">{esc(title)}</div>' if title else ""
    return f'<div class="code{" long" if long else ""}">{t}<pre>{body}</pre></div>'


def lang_for(name):
    base = os.path.basename(name)
    if base == "Dockerfile":
        return "docker"
    if base.startswith(".env") or base in (".dockerignore", ".gitignore", ".gitattributes"):
        return "bash"
    return LANG_BY_EXT.get(os.path.splitext(base)[1], "text")


def read(folder, rel):
    with open(os.path.join(ROOT, folder, rel), encoding="utf-8") as f:
        return f.read()


def file_block(folder, rel, title=None):
    txt = read(folder, rel)
    return code(txt, lang_for(rel), title or rel, long=txt.count("\n") > 45)


def ba(before, after, lang, lb="เดิม", la="แก้เป็น"):
    return (f'<div class="ba"><div class="bad"><div class="lbl">{lb}</div>{code(before, lang)}</div>'
            f'<div class="good"><div class="lbl">{la}</div>{code(after, lang)}</div></div>')


def note(body, kind="", head=None):
    h = f'<b class="h">{head}</b>' if head else ""
    return f'<div class="note {kind}">{h}{body}</div>'


def table(head, rows, widths=None, cls=""):
    cols = ""
    if widths:
        cols = "<colgroup>" + "".join(f'<col style="width:{w}">' for w in widths) + "</colgroup>"
    th = "".join(f"<th>{h}</th>" for h in head)
    trs = "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows)
    return f'<table class="{cls}">{cols}<thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'


def flow(*items):
    return '<div class="flow">' + "".join(f"<div>{i}</div>" for i in items) + "</div>"


def ul(items, cls=""):
    return f'<ul class="{cls}">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def steps(items):
    return '<ol class="steps">' + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


def h3(tag, title, kind=""):
    t = f'<span class="tag {kind}">{tag}</span>' if tag else ""
    return f"<h3>{t}{title}</h3>"


def page(title, body):
    return (f'<!doctype html><html lang="th"><head><meta charset="utf-8"><title>{esc(title)}</title>'
            f"<style>{CSS}</style></head><body>{body}</body></html>")
