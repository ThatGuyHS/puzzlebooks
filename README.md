# puzzlebooks

Python scripts that generate print-ready puzzle books: sudoku, word search and mazes. Each book comes out as an interior PDF, a full-wrap cover PDF sized to the page count, and a metadata file for listing it on a print-on-demand store such as Amazon KDP.

<p>
  <img src="docs/sudoku.png" width="23%" alt="A medium sudoku page">
  <img src="docs/wordsearch.png" width="23%" alt="An animal word search page">
  <img src="docs/maze-solution.png" width="23%" alt="A maze answer page with the solution path in red">
</p>
<img src="docs/cover.png" width="70%" alt="Full-wrap cover for a large print sudoku book">

## What it checks

- Every sudoku has exactly one solution. A backtracking solver counts solutions and the generator drops any puzzle that has more than one. Duplicate solution grids are skipped too.
- Difficulty comes from the clue count: easy 40–46, medium 32–38, hard 26–30, expert 22–25. Clues are removed in symmetric pairs.
- Word search answer keys strike through every listed word, and every listed word is placed in the grid. Words can run in eight directions, backwards included.
- Mazes are perfect mazes (recursive backtracker), so there is exactly one path. The answer page draws it in red.
- Covers are 8.5 × 11 in with bleed, and the spine width is calculated from the page count (0.002252 in per page on white paper).
- Fonts are embedded in the PDFs, because KDP rejects files that use non-embedded fonts.

## Usage

```sh
pip install -r requirements.txt

# a quick sudoku sample with a verification report
python3 build.py 10 easy        # writes output/sample_easy_10.pdf

# the full catalog: interiors, covers and metadata for every book in BOOKS
PUZZLEBOOKS_AUTHOR="Your Pen Name" python3 catalog.py   # writes catalog/
```

To add a book, add an entry to the `BOOKS` list in `catalog.py`. Word search themes are in `WORD_BANKS` in the same file.

## Files

| File | What it does |
|------|--------------|
| `sudoku.py` | Grid generator, solution counter, difficulty table |
| `wordsearch.py` | Word placement on a square grid |
| `maze.py` | Maze generator and solver |
| `book.py` | Interior page layout for each puzzle type, answer keys included |
| `cover.py` | Full-wrap cover: back, spine, front |
| `fonts.py` | Registers embedded TrueType fonts |
| `catalog.py` | Builds the whole catalog |
| `build.py` | Builds a single sudoku sample and prints a check report |

## Requirements

Python 3 and reportlab. `fonts.py` loads Arial from its macOS location. On other systems, change the two paths at the top of that file to a TTF font you have, or the PDFs will fall back to non-embedded Helvetica.

## License

MIT
