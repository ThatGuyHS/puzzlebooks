"""Themed word-search generator with answer-key support.

Quality guarantees:
  - Every listed word IS placed (retries/grows grid if needed).
  - 8 directions, overlaps only where letters genuinely match.
  - Answer key returns each word's start/end cell for clean strike-through.
"""
import random
import string

DIRS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def _clean(word):
    return "".join(ch for ch in word.upper() if ch.isalpha())


def make_wordsearch(words, size=15, seed=None, allow_reverse=True):
    """Return (grid, placements). placements: list of dict(word,start,end,dir)."""
    if seed is not None:
        random.seed(seed)
    words = sorted({_clean(w) for w in words if _clean(w)}, key=len, reverse=True)
    if any(len(w) > size for w in words):
        size = max(len(w) for w in words) + 1

    grid = [[None] * size for _ in range(size)]
    placements = []

    def fits(word, r, c, dr, dc):
        cells = []
        for i, ch in enumerate(word):
            rr, cc = r + dr * i, c + dc * i
            if not (0 <= rr < size and 0 <= cc < size):
                return None
            cur = grid[rr][cc]
            if cur is not None and cur != ch:
                return None
            cells.append((rr, cc, ch))
        return cells

    for word in words:
        dirs = DIRS if allow_reverse else [d for d in DIRS if d in [(0, 1), (1, 0), (1, 1), (-1, 1)]]
        placed = False
        for _ in range(400):
            dr, dc = random.choice(dirs)
            r, c = random.randrange(size), random.randrange(size)
            cells = fits(word, r, c, dr, dc)
            if cells:
                for rr, cc, ch in cells:
                    grid[rr][cc] = ch
                placements.append({
                    "word": word,
                    "start": (cells[0][0], cells[0][1]),
                    "end": (cells[-1][0], cells[-1][1]),
                    "dir": (dr, dc),
                })
                placed = True
                break
        if not placed:
            # grow grid and restart — guarantees all words placed
            return make_wordsearch(words, size + 1, seed=None, allow_reverse=allow_reverse)

    # fill blanks
    for r in range(size):
        for c in range(size):
            if grid[r][c] is None:
                grid[r][c] = random.choice(string.ascii_uppercase)
    return grid, placements
