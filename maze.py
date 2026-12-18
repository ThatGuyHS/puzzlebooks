"""Perfect-maze generator (recursive backtracker) with unique solution path.

A 'perfect' maze has exactly one path between any two cells -> the solution
from entrance to exit is unique and always exists. Solution path via BFS.
"""
import random
from collections import deque

# Wall bits per cell: N=1, S=2, E=4, W=8 (bit set = wall present)
N, S, E, W = 1, 2, 4, 8
DX = {E: 1, W: -1, N: 0, S: 0}
DY = {N: -1, S: 1, E: 0, W: 0}
OPP = {N: S, S: N, E: W, W: E}


def make_maze(cols, rows, seed=None):
    """Return (cells, entrance, exit). cells[y][x] = wall bitmask."""
    if seed is not None:
        random.seed(seed)
    cells = [[N | S | E | W for _ in range(cols)] for _ in range(rows)]
    visited = [[False] * cols for _ in range(rows)]
    stack = [(0, 0)]
    visited[0][0] = True
    while stack:
        x, y = stack[-1]
        nbrs = []
        for d in (N, S, E, W):
            nx, ny = x + DX[d], y + DY[d]
            if 0 <= nx < cols and 0 <= ny < rows and not visited[ny][nx]:
                nbrs.append((d, nx, ny))
        if not nbrs:
            stack.pop()
            continue
        d, nx, ny = random.choice(nbrs)
        cells[y][x] &= ~d
        cells[ny][nx] &= ~OPP[d]
        visited[ny][nx] = True
        stack.append((nx, ny))
    entrance, exit_ = (0, 0), (cols - 1, rows - 1)
    return cells, entrance, exit_


def solve_maze(cells, entrance, exit_):
    """BFS the unique path from entrance to exit. Returns list of (x,y)."""
    rows, cols = len(cells), len(cells[0])
    prev = {entrance: None}
    q = deque([entrance])
    while q:
        x, y = q.popleft()
        if (x, y) == exit_:
            break
        for d in (N, S, E, W):
            if not (cells[y][x] & d):  # no wall -> passage
                nx, ny = x + DX[d], y + DY[d]
                if 0 <= nx < cols and 0 <= ny < rows and (nx, ny) not in prev:
                    prev[(nx, ny)] = (x, y)
                    q.append((nx, ny))
    path, node = [], exit_
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()
    return path
