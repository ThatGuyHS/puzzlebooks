"""Build a sample large-print sudoku book and self-verify quality."""
import os, sys, time
from copy import deepcopy
from sudoku import make_puzzle, count_solutions, grid_key
from book import build_book

def generate(n, difficulty, base_seed=1000):
    puzzles, solutions, seen = [], [], set()
    seed = base_seed
    while len(puzzles) < n:
        p, s = make_puzzle(difficulty, seed=seed)
        seed += 1
        k = grid_key(s)
        if k in seen:            # dedupe by unique solution grid
            continue
        # hard verification: exactly one solution
        if count_solutions(deepcopy(p)) != 1:
            continue
        seen.add(k)
        puzzles.append(p)
        solutions.append(s)
    return puzzles, solutions

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    difficulty = sys.argv[2] if len(sys.argv) > 2 else "easy"
    t0 = time.time()
    puzzles, solutions = generate(n, difficulty)
    # verification report
    clue_counts = [sum(1 for r in p for v in r if v) for p in puzzles]
    uniq = len({grid_key(s) for s in solutions})
    all_unique_sol = all(count_solutions(deepcopy(p)) == 1 for p in puzzles)
    os.makedirs("output", exist_ok=True)
    out = f"output/sample_{difficulty}_{n}.pdf"
    pages = build_book(puzzles, solutions, out,
                       title="Large Print Sudoku", difficulty_label=difficulty.capitalize())
    print(f"Generated {n} {difficulty} puzzles in {time.time()-t0:.1f}s")
    print(f"  unique solution grids : {uniq}/{n}")
    print(f"  all puzzles unique-sol: {all_unique_sol}")
    print(f"  clue counts (min/max) : {min(clue_counts)}/{max(clue_counts)}")
    print(f"  PDF pages             : {pages}")
    print(f"  wrote                 : {out}")
