"""Render a print-ready KDP sudoku interior PDF.

KDP compliance for 8.5x11 no-bleed paperback:
  - Page 8.5 x 11 in (612 x 792 pt).
  - Mirrored margins: inside/gutter 0.5", outside/top/bottom 0.5".
  - Embedded standard fonts (Helvetica is built into PDF).
  - One large-print puzzle per page; answer key compact at the back.
"""
import fonts  # noqa: F401  -- registers embedded fonts under Helvetica names
from reportlab.lib.pagesizes import inch
from reportlab.pdfgen import canvas

PAGE_W, PAGE_H = 8.5 * inch, 11 * inch
GUTTER = 0.5 * inch      # inside margin (binding side)
OUTER = 0.5 * inch       # outside/top/bottom

N, BOX = 9, 3


def _grid_origin_and_size(page_index, cell):
    """Return (x0, y0) bottom-left of grid, centered in the live text area.
    page_index is 0-based; odd pages (page_index even -> page 1,3..) bind left."""
    size = cell * N
    # Right-hand pages (page number odd: index 0,2,4 -> printed pages 1,3,5) bind on the LEFT.
    binds_left = (page_index % 2 == 0)
    left_margin = GUTTER if binds_left else OUTER
    right_margin = OUTER if binds_left else GUTTER
    live_w = PAGE_W - left_margin - right_margin
    live_h = PAGE_H - 2 * OUTER
    x0 = left_margin + (live_w - size) / 2
    y0 = OUTER + (live_h - size) / 2 - 0.3 * inch  # nudge down to leave header room
    return x0, y0, size


def _draw_grid(c, x0, y0, cell, puzzle, font_size):
    size = cell * N
    # thin lines
    c.setLineWidth(0.7)
    for i in range(N + 1):
        c.line(x0, y0 + i * cell, x0 + size, y0 + i * cell)
        c.line(x0 + i * cell, y0, x0 + i * cell, y0 + size)
    # thick box lines
    c.setLineWidth(2.2)
    for i in range(0, N + 1, BOX):
        c.line(x0, y0 + i * cell, x0 + size, y0 + i * cell)
        c.line(x0 + i * cell, y0, x0 + i * cell, y0 + size)
    # numbers
    c.setFont("Helvetica", font_size)
    for r in range(N):
        for col in range(N):
            v = puzzle[r][col]
            if v:
                cx = x0 + col * cell + cell / 2
                cy = y0 + (N - 1 - r) * cell + cell / 2 - font_size * 0.35
                c.drawCentredString(cx, cy, str(v))


def _header(c, page_index, title, subtitle):
    binds_left = (page_index % 2 == 0)
    left_margin = GUTTER if binds_left else OUTER
    right_margin = OUTER if binds_left else GUTTER
    cx = (left_margin + (PAGE_W - right_margin)) / 2
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(cx, PAGE_H - OUTER - 22, title)
    if subtitle:
        c.setFont("Helvetica", 13)
        c.drawCentredString(cx, PAGE_H - OUTER - 42, subtitle)


def _footer(c, page_index, text):
    binds_left = (page_index % 2 == 0)
    left_margin = GUTTER if binds_left else OUTER
    right_margin = OUTER if binds_left else GUTTER
    cx = (left_margin + (PAGE_W - right_margin)) / 2
    c.setFont("Helvetica", 9)
    c.drawCentredString(cx, OUTER - 4, text)


def build_book(puzzles, solutions, path, title, difficulty_label):
    """puzzles/solutions: lists of 9x9 grids. Writes a print-ready PDF."""
    c = canvas.Canvas(path, pagesize=(PAGE_W, PAGE_H))
    page_index = 0

    # --- Title page ---
    c.setFont("Helvetica-Bold", 40)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 3.2 * inch, title)
    c.setFont("Helvetica", 18)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 4.0 * inch, f"{len(puzzles)} {difficulty_label} Puzzles")
    c.setFont("Helvetica", 14)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 4.6 * inch, "Large Print  |  One Puzzle Per Page")
    c.showPage()
    page_index += 1

    # --- Puzzle pages (large print: big cells) ---
    cell = 0.72 * inch
    for i, p in enumerate(puzzles, 1):
        x0, y0, _ = _grid_origin_and_size(page_index, cell)
        _header(c, page_index, f"Puzzle {i}", difficulty_label)
        _draw_grid(c, x0, y0, cell, p, font_size=28)
        _footer(c, page_index, title)
        c.showPage()
        page_index += 1

    # --- Answer key (6 per page, compact) ---
    c.setFont("Helvetica-Bold", 26)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 1.4 * inch, "Answer Key")
    c.showPage()
    page_index += 1

    small = 0.22 * inch
    per_row, per_col = 2, 3
    gap_x = 0.5 * inch
    block_w = small * N
    total_w = per_row * block_w + (per_row - 1) * gap_x
    start_x = (PAGE_W - total_w) / 2
    top_y = PAGE_H - 1.6 * inch
    row_h = small * N + 0.55 * inch

    idx = 0
    while idx < len(solutions):
        for rr in range(per_col):
            for cc in range(per_row):
                if idx >= len(solutions):
                    break
                x0 = start_x + cc * (block_w + gap_x)
                y0 = top_y - rr * row_h - block_w
                c.setFont("Helvetica-Bold", 10)
                c.drawString(x0, y0 + block_w + 6, f"Puzzle {idx + 1}")
                _draw_grid(c, x0, y0, small, solutions[idx], font_size=9)
                idx += 1
        c.showPage()
        page_index += 1

    c.save()
    return page_index


def _live_box(page_index):
    binds_left = (page_index % 2 == 0)
    left_margin = GUTTER if binds_left else OUTER
    right_margin = OUTER if binds_left else GUTTER
    return left_margin, OUTER, PAGE_W - left_margin - right_margin, PAGE_H - 2 * OUTER


# ---------------- Word Search ----------------

def _draw_letter_grid(c, x0, y0, cell, grid, font_size, draw_letters=True):
    size_n = len(grid)
    c.setLineWidth(0.6)
    c.setStrokeColorRGB(0.6, 0.6, 0.6)
    total = cell * size_n
    for i in range(size_n + 1):
        c.line(x0, y0 + i * cell, x0 + total, y0 + i * cell)
        c.line(x0 + i * cell, y0, x0 + i * cell, y0 + total)
    c.setStrokeColorRGB(0, 0, 0)
    if draw_letters:
        c.setFont("Helvetica", font_size)
        for r in range(size_n):
            for col in range(size_n):
                cx = x0 + col * cell + cell / 2
                cy = y0 + (size_n - 1 - r) * cell + cell / 2 - font_size * 0.35
                c.drawCentredString(cx, cy, grid[r][col])


def build_wordsearch_book(puzzles, path, title, theme_label):
    """puzzles: list of dict(grid, words, placements, theme)."""
    c = canvas.Canvas(path, pagesize=(PAGE_W, PAGE_H))
    c.setFont("Helvetica-Bold", 38)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 3.2 * inch, title)
    c.setFont("Helvetica", 18)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 4.0 * inch, f"{len(puzzles)} Large Print Word Search Puzzles")
    c.showPage()
    page_index = 1

    for i, pz in enumerate(puzzles, 1):
        grid = pz["grid"]
        n = len(grid)
        lx, ly, lw, lh = _live_box(page_index)
        _header(c, page_index, f"Puzzle {i}", pz.get("theme", theme_label))
        cell = min(0.33 * inch, (lw) / n)
        total = cell * n
        x0 = lx + (lw - total) / 2
        y0 = ly + lh - total - 0.7 * inch
        _draw_letter_grid(c, x0, y0, cell, grid, font_size=13)
        # word list in 3 columns below grid
        words = sorted(p["word"] for p in pz["placements"])
        c.setFont("Helvetica", 12)
        cols = 3
        col_w = lw / cols
        per_col = (len(words) + cols - 1) // cols
        wy_top = y0 - 0.35 * inch
        for idx, w in enumerate(words):
            col = idx // per_col
            row = idx % per_col
            wx = lx + col * col_w + 0.1 * inch
            wy = wy_top - row * 16
            c.drawString(wx, wy, w)
        _footer(c, page_index, title)
        c.showPage()
        page_index += 1

    # answer key: grid + strike-through lines
    c.setFont("Helvetica-Bold", 26)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 1.4 * inch, "Answer Key")
    c.showPage()
    page_index += 1
    for i, pz in enumerate(puzzles, 1):
        grid = pz["grid"]
        n = len(grid)
        lx, ly, lw, lh = _live_box(page_index)
        _header(c, page_index, f"Puzzle {i} — Solution", "")
        cell = min(0.33 * inch, lw / n)
        total = cell * n
        x0 = lx + (lw - total) / 2
        y0 = ly + lh - total - 0.7 * inch
        _draw_letter_grid(c, x0, y0, cell, grid, font_size=13)
        c.setStrokeColorRGB(0.85, 0.1, 0.1)
        c.setLineWidth(2.5)
        for p in pz["placements"]:
            (sr, sc), (er, ec) = p["start"], p["end"]
            sx = x0 + sc * cell + cell / 2
            sy = y0 + (n - 1 - sr) * cell + cell / 2
            ex = x0 + ec * cell + cell / 2
            ey = y0 + (n - 1 - er) * cell + cell / 2
            c.line(sx, sy, ex, ey)
        c.setStrokeColorRGB(0, 0, 0)
        _footer(c, page_index, title)
        c.showPage()
        page_index += 1
    c.save()
    return page_index


# ---------------- Mazes ----------------

def _draw_maze(c, x0, y0, cell, cells, entrance, exit_, path=None):
    rows, cols = len(cells), len(cells[0])
    c.setLineWidth(1.6)
    c.setStrokeColorRGB(0, 0, 0)
    # y grows downward in maze; flip to PDF coords
    def px(cx): return x0 + cx * cell
    def py(cy): return y0 + (rows - cy) * cell
    N_, S_, E_, W_ = 1, 2, 4, 8
    for y in range(rows):
        for x in range(cols):
            w = cells[y][x]
            tlx, tly = px(x), py(y)
            if w & N_: c.line(tlx, tly, tlx + cell, tly)
            if w & S_: c.line(tlx, tly - cell, tlx + cell, tly - cell)
            if w & W_: c.line(tlx, tly, tlx, tly - cell)
            if w & E_: c.line(tlx + cell, tly, tlx + cell, tly - cell)
    if path:
        c.setStrokeColorRGB(0.85, 0.1, 0.1)
        c.setLineWidth(2.2)
        pts = [(px(x) + cell / 2, py(y) - cell / 2) for (x, y) in path]
        for a, b in zip(pts, pts[1:]):
            c.line(a[0], a[1], b[0], b[1])
        c.setStrokeColorRGB(0, 0, 0)


def build_maze_book(mazes, path, title, label):
    """mazes: list of dict(cells, entrance, exit, path)."""
    c = canvas.Canvas(path, pagesize=(PAGE_W, PAGE_H))
    c.setFont("Helvetica-Bold", 40)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 3.2 * inch, title)
    c.setFont("Helvetica", 18)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 4.0 * inch, f"{len(mazes)} Mazes")
    c.showPage()
    page_index = 1

    for i, mz in enumerate(mazes, 1):
        cells = mz["cells"]
        rows, cols = len(cells), len(cells[0])
        lx, ly, lw, lh = _live_box(page_index)
        _header(c, page_index, f"Maze {i}", label)
        cell = min((lw) / cols, (lh - 1.2 * inch) / rows)
        total_w, total_h = cell * cols, cell * rows
        x0 = lx + (lw - total_w) / 2
        y0 = ly + (lh - total_h) / 2 - 0.3 * inch
        _draw_maze(c, x0, y0, cell, cells, mz["entrance"], mz["exit"])
        c.setFont("Helvetica-Bold", 11)
        c.drawString(x0, y0 + total_h + 6, "START")
        c.drawRightString(x0 + total_w, y0 - 14, "END")
        _footer(c, page_index, title)
        c.showPage()
        page_index += 1

    c.setFont("Helvetica-Bold", 26)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 1.4 * inch, "Solutions")
    c.showPage()
    page_index += 1
    # 2 solutions per page
    for i, mz in enumerate(mazes, 1):
        cells = mz["cells"]
        rows, cols = len(cells), len(cells[0])
        lx, ly, lw, lh = _live_box(page_index)
        _header(c, page_index, f"Maze {i} — Solution", "")
        cell = min(lw / cols, (lh - 1.2 * inch) / rows)
        total_w, total_h = cell * cols, cell * rows
        x0 = lx + (lw - total_w) / 2
        y0 = ly + (lh - total_h) / 2 - 0.3 * inch
        _draw_maze(c, x0, y0, cell, cells, mz["entrance"], mz["exit"], path=mz["path"])
        _footer(c, page_index, title)
        c.showPage()
        page_index += 1
    c.save()
    return page_index
