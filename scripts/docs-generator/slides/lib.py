"""Helpers to build slides on top of the SE course template (python-pptx)."""
import copy
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

ORANGE = "F26522"; BROWN = "A67436"; GRAY = "6D6E70"; CARD = "F0F0F1"
PEACH = "FDEDE4"; TAN = "F3ECE3"; BLACK = "000000"; WHITE = "FFFFFF"; DARK = "3A3B3D"
SCALE = 1.15
FONT = "Noto Sans Thai"; FONT_B = "Noto Sans Thai"; MONO = "Consolas"

R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def rgb(h):
    return RGBColor.from_string(h)


class Deck:
    def __init__(self, path):
        self.prs = Presentation(path)
        self.blank = self.prs.slide_layouts[6]
        s = self.prs.slides
        self.decor = {
            "content": (s[1], ["Freeform 2", "Group 3", "AutoShape 5", "Group 6"]),
            "section": (s[2], ["Freeform 2", "Group 3", "AutoShape 5", "Group 6"]),
        }
        self.n_template = len(s)
        self.count = 1  # cover stays slide 1

    # ---------- slide creation ----------
    def _copy_decor(self, slide, kind):
        src, names = self.decor[kind]
        rmap = {}
        for rel in src.part.rels.values():
            if "image" in rel.reltype:
                rmap[rel.rId] = slide.part.relate_to(rel.target_part, rel.reltype)
        tree = slide.shapes._spTree
        for sh in src.shapes:
            if sh.name in names:
                el = copy.deepcopy(sh._element)
                for node in el.iter():
                    for attr in (f"{{{R_NS}}}embed", f"{{{R_NS}}}link", f"{{{R_NS}}}id"):
                        v = node.get(attr)
                        if v in rmap:
                            node.set(attr, rmap[v])
                tree.append(el)

    def new(self, kind="content", title=None, notes=None):
        slide = self.prs.slides.add_slide(self.blank)
        for ph in list(slide.placeholders):
            ph._element.getparent().remove(ph._element)
        self._copy_decor(slide, kind)
        self.count += 1
        text(slide, 19.0, 0.82, 0.7, 0.3, str(self.count), size=14.66, bold=True, color=GRAY, align="c")
        if title:
            text(slide, 1.1, 0.95, 16.6, 0.9, title, size=40, bold=True)
        if notes:
            slide.notes_slide.notes_text_frame.text = notes
        return slide

    def section(self, num, kicker, title, notes=None):
        s = self.new("section", notes=notes)
        text(s, 1.1, 2.7, 4.6, 3.0, num, size=150, bold=True, color=ORANGE, anchor="m")
        text(s, 5.95, 3.55, 12.9, 0.7, kicker, size=28, bold=True, color=ORANGE)
        text(s, 5.95, 4.3, 13.0, 2.2, title, size=60, bold=True)
        return s

    def drop_template_slides(self, keep_first=True):
        sldIdLst = self.prs.slides._sldIdLst
        ids = list(sldIdLst)[1 if keep_first else 0:self.n_template]
        for sid in ids:
            self.prs.part.drop_rel(sid.get(qn("r:id")))
            sldIdLst.remove(sid)

    def save(self, path):
        self.prs.save(path)


# ---------- primitives ----------
def _font(run, size, bold, color, font=None, italic=False):
    if size < 26:
        size = size * SCALE
    rPr = run._r.get_or_add_rPr()
    rPr.set("lang", "th-TH")
    rPr.set("sz", str(int(round(size * 100))))
    rPr.set("b", "1" if bold else "0")
    if italic:
        rPr.set("i", "1")
    for tag in ("a:solidFill", "a:latin", "a:ea", "a:cs", "a:sym"):
        for e in rPr.findall(qn(tag)):
            rPr.remove(e)
    fill = etree.SubElement(rPr, qn("a:solidFill"))
    c = etree.SubElement(fill, qn("a:srgbClr")); c.set("val", color)
    face = font or (FONT_B if bold else FONT)
    for tag in ("a:latin", "a:ea", "a:cs", "a:sym"):
        e = etree.SubElement(rPr, qn(tag)); e.set("typeface", face)


def _para(p, runs, size, bold, color, font, align, spacing, after):
    p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
    p.line_spacing = spacing
    if after:
        p.space_after = Pt(after)
    if isinstance(runs, str):
        runs = [runs]
    for r in runs:
        if isinstance(r, str):
            r = {"t": r}
        run = p.add_run()
        run.text = r["t"]
        _font(run, r.get("size", size), r.get("b", bold), r.get("c", color), r.get("font", font), r.get("i", False))


def fill_tf(tf, paras, size=20, bold=False, color=BLACK, font=None, align="l", spacing=1.1, after=0, bullets=False):
    """paras: str | list of paragraphs; each paragraph = str | list of runs (str or dict t/b/c/size/font)."""
    if isinstance(paras, str):
        paras = paras.split("\n")
    tf.clear()
    first = True
    for para in paras:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        if isinstance(para, dict) and "p" in para:  # paragraph-level options
            opts = para
            _para(p, opts["p"], opts.get("size", size), opts.get("b", bold), opts.get("c", color),
                  opts.get("font", font), opts.get("align", align), spacing, opts.get("after", after))
            if opts.get("bullet", bullets):
                _bullet(p, opts.get("bc", ORANGE))
        else:
            _para(p, para, size, bold, color, font, align, spacing, after)
            if bullets:
                _bullet(p, ORANGE)


def _bullet(p, color):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(Inches(0.32))); pPr.set("indent", str(-Inches(0.32)))
    bc = etree.SubElement(pPr, qn("a:buClr")); c = etree.SubElement(bc, qn("a:srgbClr")); c.set("val", color)
    bf = etree.SubElement(pPr, qn("a:buFont")); bf.set("typeface", "Arial")
    bu = etree.SubElement(pPr, qn("a:buChar")); bu.set("char", "•")


def text(slide, x, y, w, h, paras, size=20, bold=False, color=BLACK, font=None, align="l", anchor="t",
         spacing=1.1, after=0, bullets=False, margin=0, name=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    fill_tf(tf, paras, size, bold, color, font, align, spacing, after, bullets)
    if name:
        tb.name = name
    return tb


def box(slide, x, y, w, h, fill=CARD, radius=0.18, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, name=None):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = min(0.5, radius / min(w, h))
    if fill:
        sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = rgb(line); sh.line.width = Pt(1.5)
    else:
        sh.line.fill.background()
    st = sh._element.find(qn("p:style"))
    if st is not None:
        sh._element.remove(st)
    if name:
        sh.name = name
    sh.text_frame.text = ""
    return sh


def card(slide, x, y, w, h, title=None, body=None, fill=CARD, tcolor=ORANGE, tsize=21, bsize=18, pad=0.3,
         body_color=BLACK, gap=0.12):
    box(slide, x, y, w, h, fill)
    cy = y + pad
    if title:
        text(slide, x + pad, cy, w - 2 * pad, 0.55, title, size=tsize, bold=True, color=tcolor)
        cy += 0.55 + gap
    if body:
        text(slide, x + pad, cy, w - 2 * pad, h - (cy - y) - pad * 0.6, body, size=bsize, color=body_color)


def circle_num(slide, x, y, d, n, fill=ORANGE, color=WHITE, size=None):
    c = box(slide, x, y, d, d, fill, shape=MSO_SHAPE.OVAL)
    text(slide, x, y, d, d, str(n), size=size or d * 26, bold=True, color=color, align="c", anchor="m")
    return c


def code(slide, x, y, w, h, src, size=16, fill=CARD, title=None, hl=()):
    """Code block. Lines starting with # or // are gray; lines containing any hl string are orange-bold."""
    box(slide, x, y, w, h, fill)
    top = y + 0.22
    if title:
        text(slide, x + 0.3, y + 0.15, w - 0.6, 0.45, title, size=15, bold=True, color=GRAY)
        top = y + 0.62
    paras = []
    for line in src.split("\n"):
        st = line.strip()
        if st.startswith("#") or st.startswith("//") or st.startswith("<!--"):
            paras.append([{"t": line or " ", "c": GRAY}])
        elif any(k in line for k in hl):
            paras.append([{"t": line, "c": ORANGE, "b": True}])
        else:
            paras.append([{"t": line or " "}])
    text(slide, x + 0.3, top, w - 0.6, h - (top - y) - 0.15, paras, size=size, font=MONO, spacing=1.0)


def label(slide, x, y, w, h, t, fill=ORANGE, color=WHITE, size=16):
    box(slide, x, y, w, h, fill, radius=h / 2)
    text(slide, x, y, w, h, t, size=size, bold=True, color=color, align="c", anchor="m")


def arrow(slide, x1, y1, x2, y2, color=GRAY, width=2.25):
    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    ln.line.color.rgb = rgb(color); ln.line.width = Pt(width)
    lnxml = ln.line._get_or_add_ln()
    t = etree.SubElement(lnxml, qn("a:tailEnd")); t.set("type", "triangle"); t.set("w", "med"); t.set("len", "med")
    return ln


def table(slide, x, y, colw, rows, head_fills=None, size=17, head_size=17, row_h=0.62, head_h=0.62,
          body_fill=CARD, first_col_bold=True, first_col_color=None, fonts=None, fills=None):
    """rows[0] = header. colw in inches. fonts: per-column font override (e.g. MONO).
    fills: optional dict {(r,c): hex}. Cells may be str or list of runs."""
    nrows, ncols = len(rows), len(colw)
    gf = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(sum(colw)),
                                Inches(head_h + row_h * (nrows - 1)))
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    for a in ("firstRow", "bandRow"):
        tblPr.set(a, "0")
    for i, w in enumerate(colw):
        tbl.columns[i].width = Inches(w)
    tbl.rows[0].height = Inches(head_h)
    for r in range(1, nrows):
        tbl.rows[r].height = Inches(row_h)
    head_fills = head_fills or [DARK] * ncols
    for r, row in enumerate(rows):
        for c in range(ncols):
            cell = tbl.cell(r, c)
            val = row[c] if c < len(row) else ""
            cell.margin_left = cell.margin_right = Inches(0.16)
            cell.margin_top = cell.margin_bottom = Inches(0.06)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            f = (fills or {}).get((r, c))
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = rgb(head_fills[c])
                fill_tf(cell.text_frame, [val] if isinstance(val, (str, list)) else val, size=head_size, bold=True, color=WHITE)
            else:
                cell.fill.fore_color.rgb = rgb(f or body_fill)
                bold = first_col_bold and c == 0
                col = (first_col_color if (c == 0 and first_col_color) else BLACK)
                font = (fonts or {}).get(c)
                paras = val if (isinstance(val, list) and val and isinstance(val[0], list)) else [val]
                fill_tf(cell.text_frame, paras, size=size, bold=bold, color=col, font=font, spacing=1.0)
            cell.text_frame.word_wrap = True
    return gf
