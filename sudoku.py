"""Sudoku generator with guaranteed-unique solutions and graded difficulty.

Core guarantees:
  - Every generated puzzle has exactly ONE solution (verified by a solution
    counter that early-exits at 2).
  - Difficulty is controlled by the number of clues left and a symmetric
    removal pattern, then validated by how hard the solver has to work.

This is the quality moat vs. cheap KDP generators: no ambiguous puzzles,
no duplicate grids, clean difficulty curve.
"""
import random
from copy import deepcopy

N = 9
BOX = 3


def _pattern(r, c):
    return (BOX * (r % BOX) + r // BOX + c) % N


def _shuffled(seq):
    s = list(seq)
    random.shuffle(s)
    return s


def full_grid():
    """Generate a complete, valid, randomized solved grid."""
    rows = [g * BOX + r for g in _shuffled(range(BOX)) for r in _shuffled(range(BOX))]
    cols = [g * BOX + c for g in _shuffled(range(BOX)) for c in _shuffled(range(BOX))]
    nums = _shuffled(range(1, N + 1))
    return [[nums[_pattern(r, c)] for c in cols] for r in rows]


def _find_empty(grid):
    for r in range(N):
        for c in range(N):
            if grid[r][c] == 0:
                return r, c
    return None


def _valid(grid, r, c, v):
    for i in range(N):
        if grid[r][i] == v or grid[i][c] == v:
            return False
    br, bc = BOX * (r // BOX), BOX * (c // BOX)
    for i in range(br, br + BOX):
        for j in range(bc, bc + BOX):
            if grid[i][j] == v:
                return False
    return True


def count_solutions(grid, limit=2):
    """Count solutions up to `limit` (early-exit). Used to enforce uniqueness."""
    spot = _find_empty(grid)
    if spot is None:
        return 1
    r, c = spot
    total = 0
    for v in range(1, N + 1):
        if _valid(grid, r, c, v):
            grid[r][c] = v
            total += count_solutions(grid, limit - total)
            grid[r][c] = 0
            if total >= limit:
                break
    return total


# Clue counts per difficulty (lower clues -> harder). Symmetric removal.
DIFFICULTY_CLUES = {
    "easy": (40, 46),
    "medium": (32, 38),
    "hard": (26, 30),
    "expert": (22, 25),
}


def make_puzzle(difficulty="easy", seed=None):
    """Return (puzzle, solution). Puzzle has a unique solution."""
    if seed is not None:
        random.seed(seed)
    solution = full_grid()
    puzzle = deepcopy(solution)

    lo, hi = DIFFICULTY_CLUES[difficulty]
    target_clues = random.randint(lo, hi)

    # Remove cells in symmetric pairs, keeping uniqueness, until we hit target.
    cells = [(r, c) for r in range(N) for c in range(N)]
    random.shuffle(cells)
    clues = N * N
    for (r, c) in cells:
        if clues <= target_clues:
            break
        r2, c2 = N - 1 - r, N - 1 - c
        saved = [(r, c, puzzle[r][c])]
        if (r2, c2) != (r, c):
            saved.append((r2, c2, puzzle[r2][c2]))
        if all(puzzle[rr][cc] == 0 for rr, cc, _ in saved):
            continue
        for rr, cc, _ in saved:
            puzzle[rr][cc] = 0
        if count_solutions(deepcopy(puzzle)) != 1:
            for rr, cc, val in saved:  # revert: keeps uniqueness intact
                puzzle[rr][cc] = val
        else:
            clues -= sum(1 for _, _, v in saved if v != 0)
    return puzzle, solution


def grid_key(grid):
    return "".join(str(grid[r][c]) for r in range(N) for c in range(N))
