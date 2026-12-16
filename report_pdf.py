"""Student-friendly PDF of the AURA results (A4)."""
import io, os
from datetime import datetime
from xml.sax.saxutils import escape
from reportlab.graphics.shapes import Circle, Drawing, Group, Line, Path, String
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import KeepTogether, CondPageBreak, Paragraph, SimpleDocTemplate, Spacer, Table

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
for _name, _file in (("AU", "Carlito-Regular"), ("AUB", "Carlito-Bold"), ("AUI", "Carlito-Italic"),
                    ("HEAD", "Poppins-Bold")):
    pdfmetrics.registerFont(TTFont(_name, os.path.join(_DIR, f"{_file}.ttf")))
pdfmetrics.registerFontFamily("AU", normal="AU", bold="AUB", italic="AUI", boldItalic="AUB")

NAVY, ORANGE, DARK = HexColor("#111A2E"), HexColor("#FF6B00"), HexColor("#18181B")
GREY, PEACH, LINE = HexColor("#5B667A"), HexColor("#FFF1E6"), HexColor("#E4E8F0")
COLORS = [HexColor(c) for c in ("#FF6B00", "#2563EB", "#7C3AED", "#059669", "#DB2777",
                                "#0891B2", "#D97706", "#4F46E5")]
W = A4[0] - 80


def _p(text, size=11.5, color=NAVY, font="AU", **kw):
    return Paragraph(text, ParagraphStyle("x", fontName=font, fontSize=size, leading=size * 1.3,
                                          textColor=color, **kw))


def _logo(size=60):
    """The AURA Core mark, using the same shapes and colours as the one in the app."""
    d, k = Drawing(size, size), 0.5523
    blob = Path(fillColor=ORANGE, strokeColor=white, strokeWidth=2.5)
    # same uneven corners as the app's blob: (x-radius, y-radius) per corner, in percent
    (a, e), (b, f), (c, g), (h, i) = (58, 48), (42, 56), (55, 44), (45, 52)
    pt = lambda x, y: (x * size / 100, (100 - y) * size / 100)
    blob.moveTo(*pt(a, 0))
    blob.lineTo(*pt(100 - b, 0))
    blob.curveTo(*pt(100 - b + b * k, 0), *pt(100, f - f * k), *pt(100, f))
    blob.lineTo(*pt(100, 100 - g))
    blob.curveTo(*pt(100, 100 - g + g * k), *pt(100 - c + c * k, 100), *pt(100 - c, 100))
    blob.lineTo(*pt(h, 100))
    blob.curveTo(*pt(h - h * k, 100), *pt(0, 100 - i + i * k), *pt(0, 100 - i))
    blob.lineTo(*pt(0, e))
    blob.curveTo(*pt(0, e - e * k), *pt(a - a * k, 0), *pt(a, 0))
    blob.closePath()
    d.add(blob)
    art = Group()
    art.add(Circle(50, 50, 42, fillColor=None, strokeColor=HexColor("#8A4A1E"), strokeWidth=2.4,
                   strokeDashArray=[4, 6]))
    for x, y in ((22, 22), (78, 22), (22, 78), (78, 78)):
        art.add(Line(50, 50, x, y, strokeColor=DARK, strokeWidth=4, strokeLineCap=1))
    for x, y, fill in ((22, 78, "#FEF08A"), (78, 78, "#FFFFFF"), (22, 22, "#FFFFFF"), (78, 22, "#FEF08A")):
        art.add(Circle(x, y, 8, fillColor=HexColor(fill), strokeColor=DARK, strokeWidth=3.4))
    art.add(Circle(50, 50, 15, fillColor=white, strokeColor=DARK, strokeWidth=4.4))
    art.add(Circle(50, 50, 6, fillColor=DARK, strokeColor=None))
    art.scale(size * .0068, size * .0068)
    art.translate(.16 / .0068, .16 / .0068)
    d.add(art)
    return d


def _box(rows, widths, bg, pad=12, extra=()):
    return Table(rows, colWidths=widths, style=[
        ("BACKGROUND", (0, 0), (-1, -1), bg), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), pad), ("RIGHTPADDING", (0, 0), (-1, -1), pad),
        ("ROUNDEDCORNERS", [10, 10, 10, 10]), *extra])


def _heading(text):
    return Table([["", _p(text, 13, NAVY, "HEAD")]], colWidths=[5, W - 5], spaceBefore=13, spaceAfter=8,
                 style=[("BACKGROUND", (0, 0), (0, 0), ORANGE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")])


def _bar(pct, width, color):
    d = Drawing(width, 8)
    for length, fill in ((width, LINE), (max(8, width * min(100, pct) / 100), color)):
        bar = Path(fillColor=fill, strokeColor=fill, strokeWidth=8, strokeLineCap=1)
        bar.moveTo(4, 4)
        bar.lineTo(length - 4, 4)
        d.add(bar)
    return d


def _footer(canvas, doc):
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, A4[0], 30, stroke=0, fill=1)
    canvas.setFillColor(ORANGE)
    canvas.rect(0, 30, A4[0], 3, stroke=0, fill=1)
    canvas.setFillColor(white)
    canvas.setFont("AU", 9.5)
    canvas.drawString(40, 11, "AURA · Adaptive University & Role Advisor")
    canvas.drawRightString(A4[0] - 40, 11, f"Page {doc.page}")


def build_pdf_report(profile, results, dimensions):
    out = io.BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=40, rightMargin=40, topMargin=30,
                            bottomMargin=46, title="AURA Course Recommendation Report", author="AURA")
    header = _box([[_logo(62), [_p("AURA", 28, white, "HEAD"),
                                _p("Course Recommendation Report", 13, HexColor("#FFB27A"))],
                    _p(f"Date issued<br/><b>{datetime.now():%B %d, %Y}</b>", 10.5, white, alignment=2)]],
                  [84, W - 214, 130], NAVY, 14,
                  [("TOPPADDING", (0, 0), (-1, -1), 15), ("BOTTOMPADDING", (0, 0), (-1, -1), 17)])
    top = results[0]
    get_top = lambda key: top["frame"].get_slot(key)[0]
    best = _box([[[_p("YOUR BEST MATCH", 10, ORANGE, "HEAD"), _p(escape(top["frame"].name), 19, NAVY, "HEAD"),
                   _p(escape(str(get_top("tagline"))), 11.5, GREY)],
                  [_p(f"{top['match']:.1f}%", 26, ORANGE, "HEAD", alignment=2),
                   _p("match", 11, GREY, alignment=2)]]],
                [W - 135, 135], PEACH, 16,
                [("TOPPADDING", (0, 0), (-1, -1), 11), ("BOTTOMPADDING", (0, 0), (-1, -1), 13)])
    skills = Table([[_p(escape(d["label"]), 11), _bar(profile[d["key"]], W - 225, COLORS[n % 8]),
                     _p(f"<b>{profile[d['key']]:.0f}%</b>", 11, alignment=2)]
                    for n, d in enumerate(dimensions)],
                   colWidths=[175, W - 225, 50], style=[("VALIGN", (0, 0), (-1, -1), "MIDDLE")])
    ranking = Table([[_p(str(n + 1), 12, white, "HEAD", alignment=1), _p(escape(r["frame"].name), 12.5),
                      _p(f"<b>{r['match']:.1f}%</b>", 12, COLORS[n], alignment=2)]
                     for n, r in enumerate(results[:5])], colWidths=[30, W - 100, 70],
                    style=[("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (1, 0), (-1, -1), .6, LINE),
                           *[("BACKGROUND", (0, n), (0, n), COLORS[n]) for n in range(len(results[:5]))],
                           *[("LINEBELOW", (0, n), (0, n), 2, white) for n in range(5)]])
    story = [header, Spacer(1, 12), best, _heading("Your skills and interests"), skills,
             _heading("Your top 5 courses"), ranking, CondPageBreak(250), _heading("Get to know your courses")]
    for n, r in enumerate(results[:5]):
        get = lambda key: r["frame"].get_slot(key)[0]
        rows = [[_p(f"{n + 1}. {escape(r['frame'].name)}", 12, COLORS[n], "HEAD"), ""]]
        for label, value in (("Field", get("cluster")), ("Board exam", get("licensure_board")),
                             ("Starting pay", get("salary_bracket_php")),
                             ("Career paths", ", ".join(get("career_roles")))):
            rows.append([_p(f"<b>{label}</b>", 10.5, GREY), _p(escape(str(value)), 11)])
        card = Table(rows, colWidths=[82, W - 82], style=[
            ("SPAN", (0, 0), (1, 0)), ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BACKGROUND", (0, 0), (-1, -1), HexColor("#F7F8FB")), ("LINEBEFORE", (0, 0), (0, -1), 4, COLORS[n]),
            ("LEFTPADDING", (0, 0), (-1, -1), 13), ("TOPPADDING", (0, 0), (-1, -1), 1),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2), ("TOPPADDING", (0, 0), (-1, 0), 7),
            ("BOTTOMPADDING", (0, -1), (-1, -1), 7)])
        story.append(KeepTogether([card, Spacer(1, 7)]))
    quote = _box([[_logo(44), [_p("Dream it. Study it. Become it.", 14, white, "HEAD"),
                               _p("Your course is where you begin, not where your story ends. Study with "
                                  "purpose, stay curious, and keep going one step at a time.", 11.5, white)]]],
                 [66, W - 66], ORANGE, 14,
                 [("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 12)])
    story.append(KeepTogether([quote, Spacer(1, 6), _p(
        "This report is a guide, not a final decision. Please discuss it with your guidance counselor "
        "and family. Salary figures are estimates.", 9.5, GREY, alignment=1)]))
    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return out.getvalue()
