"""Typographic full-wrap KDP paperback cover (100% vector, no external art).

KDP spec (white paper, B&W interior):
  - bleed 0.125" all outer edges
  - spine width = page_count * 0.002252"
  - full width  = bleed + 8.5 + spine + 8.5 + bleed
  - full height = 11 + 2*bleed
Spine text is safe for >=100 pages.
"""
import fonts  # noqa: F401  -- registers embedded fonts under Helvetica names
from reportlab.lib.pagesizes import inch
from reportlab.pdfgen import canvas

TRIM_W, TRIM_H = 8.5, 11.0
BLEED = 0.125
PAPER = 0.002252  # white paper per-page thickness (inches)
SAFE = 0.25       # keep text this far inside trim


def _wrap(c, text, x, y, max_w, font, size, leading, color=(1, 1, 1), align="center"):
    c.setFillColorRGB(*color)
    c.setFont(font, size)
    words, line, lines = text.split(), "", []
    for w in words:
        t = (line + " " + w).strip()
        if c.stringWidth(t, font, size) <= max_w:
            line = t
        else:
            lines.append(line); line = w
    if line:
        lines.append(line)
    for i, ln in enumerate(lines):
        yy = y - i * leading
        if align == "center":
            c.drawCentredString(x, yy, ln)
        else:
            c.drawString(x - max_w / 2, yy, ln)
    return len(lines)


def _motif(c, kind, cx, cy, size, color):
    """Small vector emblem per niche."""
    c.setStrokeColorRGB(*color)
    c.setLineWidth(2)
    half = size / 2
    if kind == "sudoku":
        step = size / 3
        for i in range(4):
            c.line(cx - half + i * step, cy - half, cx - half + i * step, cy + half)
            c.line(cx - half, cy - half + i * step, cx + half, cy - half + i * step)
    elif kind == "wordsearch":
        c.setFont("Helvetica-Bold", size / 3)
        c.setFillColorRGB(*color)
        for i, ch in enumerate("ABC"):
            c.drawCentredString(cx - step_x(size) + i * step_x(size), cy, ch)
    elif kind == "maze":
        s = size / 4
        c.line(cx - half, cy + half, cx + half, cy + half)
        c.line(cx + half, cy + half, cx + half, cy - half)
        c.line(cx + half, cy - half, cx - half + s, cy - half)
        c.line(cx - half + s, cy - half, cx - half + s, cy + half - s)
        c.line(cx - half, cy - half, cx - half, cy + half)


def step_x(size):
    return size / 3


def build_cover(path, title, subtitle, page_count, blurb, bullets, accent, motif="sudoku"):
    spine = page_count * PAPER
    full_w = (BLEED + TRIM_W + spine + TRIM_W + BLEED) * inch
    full_h = (TRIM_H + 2 * BLEED) * inch
    c = canvas.Canvas(path, pagesize=(full_w, full_h))

    back_x0 = BLEED * inch
    front_x0 = (BLEED + TRIM_W + spine) * inch
    spine_x0 = (BLEED + TRIM_W) * inch

    # background fill (whole wrap)
    c.setFillColorRGB(*accent)
    c.rect(0, 0, full_w, full_h, fill=1, stroke=0)
    # cream panels for front/back center for contrast
    cream = (0.98, 0.96, 0.90)

    # ----- FRONT -----
    fcx = front_x0 + TRIM_W / 2 * inch
    top = full_h - (BLEED + SAFE) * inch
    # accent header band already there; title
    n = _wrap(c, title, fcx, top - 0.5 * inch, (TRIM_W - 2 * SAFE) * inch,
              "Helvetica-Bold", 54, 58, color=cream)
    _wrap(c, subtitle, fcx, top - 0.5 * inch - n * 58 - 18,
          (TRIM_W - 2 * SAFE) * inch, "Helvetica", 24, 28, color=cream)
    _motif(c, motif, fcx, full_h / 2 - 0.6 * inch, 2.4 * inch, cream)
    c.setFillColorRGB(*cream)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(fcx, (BLEED + SAFE) * inch + 0.2 * inch, "LARGE PRINT")

    # ----- SPINE ----- (only if room)
    if page_count >= 100:
        c.saveState()
        c.translate(spine_x0 + spine * inch / 2, full_h / 2)
        c.rotate(90)
        c.setFillColorRGB(*cream)
        c.setFont("Helvetica-Bold", min(14, spine * inch * 0.5))
        c.drawCentredString(0, -4, title)
        c.restoreState()

    # ----- BACK -----
    bcx = back_x0 + TRIM_W / 2 * inch
    by = full_h - (BLEED + SAFE) * inch - 0.4 * inch
    _wrap(c, blurb, bcx, by, (TRIM_W - 2 * SAFE) * inch, "Helvetica", 16, 21, color=cream)
    c.setFillColorRGB(*cream)
    c.setFont("Helvetica", 15)
    yb = full_h / 2 + 0.5 * inch
    for b in bullets:
        c.drawString(back_x0 + SAFE * inch + 0.1 * inch, yb, f"•  {b}")
        yb -= 24

    c.showPage()
    c.save()
    return {"spine_in": round(spine, 3), "full_w_in": round(full_w / inch, 3),
            "full_h_in": round(full_h / inch, 3)}
