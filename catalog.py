"""Produce a multi-niche launch catalog: interiors + covers + KDP metadata."""
import os, json, random, time
from copy import deepcopy
from sudoku import make_puzzle, count_solutions, grid_key
from wordsearch import make_wordsearch
from maze import make_maze, solve_maze
from book import build_book, build_wordsearch_book, build_maze_book
from cover import build_cover

OUT = "catalog"
os.makedirs(OUT, exist_ok=True)

WORD_BANKS = {
    "Animals": """elephant giraffe dolphin penguin kangaroo cheetah leopard gorilla
        squirrel hedgehog flamingo octopus tortoise butterfly raccoon panther
        antelope buffalo crocodile hamster ostrich peacock walrus beaver otter
        badger panda zebra rhino koala lemur moose bison camel cobra falcon
        hyena iguana jaguar lobster meerkat narwhal""".split(),
    "Garden": """rose tulip daisy orchid lavender sunflower marigold petunia begonia
        jasmine lily violet poppy daffodil hydrangea geranium foxglove peony
        clover fern ivy hedge trellis compost mulch sprout blossom petal nectar
        bumblebee butterfly trowel watering greenhouse seedling harvest pruning""".split(),
    "Kitchen": """spatula whisk skillet colander ladle grater toaster blender kettle
        cutlery saucepan oven mixer peeler strainer rolling apron measuring
        cutting platter pitcher coaster napkin recipe simmer roast bake saute
        garnish marinate seasoning teaspoon tablespoon casserole""".split(),
    "Ocean": """coral dolphin starfish seaweed lobster jellyfish seahorse anemone
        plankton barnacle stingray octopus mussel urchin lagoon tide current
        reef kelp shrimp mackerel haddock harbor anchor lighthouse seashell
        pelican walrus narwhal mariner voyage""".split(),
}


def gen_sudoku(n, difficulty, base_seed):
    puzzles, solutions, seen, seed = [], [], set(), base_seed
    while len(puzzles) < n:
        p, s = make_puzzle(difficulty, seed=seed); seed += 1
        k = grid_key(s)
        if k in seen or count_solutions(deepcopy(p)) != 1:
            continue
        seen.add(k); puzzles.append(p); solutions.append(s)
    return puzzles, solutions


def gen_wordsearch(n, theme, base_seed):
    bank = WORD_BANKS[theme]
    out, rng = [], random.Random(base_seed)
    for i in range(n):
        words = rng.sample(bank, min(16, len(bank)))
        grid, placements = make_wordsearch(words, size=15, seed=base_seed + i)
        out.append({"grid": grid, "placements": placements, "theme": theme})
    return out


def gen_mazes(n, base_seed):
    out = []
    for i in range(n):
        size = 11 + (i // 8) * 3  # ramp difficulty
        cells, ent, ex = make_maze(size, size, seed=base_seed + i)
        path = solve_maze(cells, ent, ex)
        out.append({"cells": cells, "entrance": ent, "exit": ex, "path": path})
    return out


def write_meta(slug, meta):
    with open(f"{OUT}/{slug}.metadata.json", "w") as f:
        json.dump(meta, f, indent=2)
    lines = [
        f"TITLE:    {meta['title']}",
        f"SUBTITLE: {meta['subtitle']}",
        f"AUTHOR:   {meta['author']}",
        f"PRICE:    ${meta['price']}",
        "",
        "DESCRIPTION:",
        meta["description"],
        "",
        "7 KEYWORDS:",
    ] + [f"  - {k}" for k in meta["keywords"]] + [
        "",
        "CATEGORIES:",
    ] + [f"  - {c}" for c in meta["categories"]]
    with open(f"{OUT}/{slug}.metadata.txt", "w") as f:
        f.write("\n".join(lines))


AUTHOR = os.environ.get("PUZZLEBOOKS_AUTHOR", "Your Pen Name")

BOOKS = [
    dict(slug="sudoku-easy", kind="sudoku", n=80, difficulty="easy", seed=1000,
         title="Large Print Sudoku", subtitle="80 Easy Puzzles for Adults & Seniors",
         price="7.99", accent=(0.16, 0.32, 0.55), motif="sudoku",
         keywords=["large print sudoku","sudoku for seniors","easy sudoku puzzle book",
                   "sudoku for adults","large print puzzle book","brain games seniors",
                   "easy sudoku large print"],
         categories=["Crafts, Hobbies & Home > Games & Activities > Logic & Brain Teasers",
                     "Health, Fitness & Dieting > Aging"],
         description=("Relax with 80 easy large-print Sudoku puzzles, one per page for "
                      "comfortable solving. Every puzzle is guaranteed to have exactly one "
                      "solution, with a complete answer key at the back. Big, clear numbers "
                      "make these perfect for seniors and anyone who prefers easy-on-the-eyes "
                      "puzzles. Hours of relaxing brain exercise.")),
    dict(slug="sudoku-medium", kind="sudoku", n=80, difficulty="medium", seed=5000,
         title="Large Print Sudoku", subtitle="80 Medium Puzzles to Sharpen Your Mind",
         price="7.99", accent=(0.36, 0.20, 0.42), motif="sudoku",
         keywords=["large print sudoku medium","sudoku puzzle book adults","medium sudoku",
                   "brain games adults","large print logic puzzles","sudoku gift",
                   "sudoku book medium difficulty"],
         categories=["Crafts, Hobbies & Home > Games & Activities > Logic & Brain Teasers",
                     "Humor & Entertainment > Puzzles & Games > Sudoku"],
         description=("80 medium large-print Sudoku puzzles, one per page, each with a unique "
                      "guaranteed solution and full answer key. A satisfying step up for solvers "
                      "who want more of a challenge while keeping the comfort of large, clear "
                      "print. Great daily brain exercise and a thoughtful gift.")),
    dict(slug="wordsearch-animals", kind="wordsearch", n=40, theme="Animals", seed=2000,
         title="Animal Word Search", subtitle="40 Large Print Puzzles for Animal Lovers",
         price="6.99", accent=(0.18, 0.45, 0.34), motif="wordsearch",
         keywords=["large print word search","animal word search","word search for adults",
                   "word search puzzle book","word search seniors","animal puzzle book",
                   "large print word search adults"],
         categories=["Crafts, Hobbies & Home > Games & Activities > Word Games",
                     "Humor & Entertainment > Puzzles & Games > Word Search"],
         description=("40 large-print animal-themed word search puzzles with a full answer key. "
                      "Find dozens of your favorite creatures hidden in every grid. Big letters "
                      "make solving easy on the eyes — perfect for adults, seniors, and animal "
                      "lovers of all ages. A relaxing way to pass the time.")),
    dict(slug="wordsearch-garden", kind="wordsearch", n=40, theme="Garden", seed=3000,
         title="Garden Word Search", subtitle="40 Large Print Puzzles for Garden Lovers",
         price="6.99", accent=(0.30, 0.42, 0.16), motif="wordsearch",
         keywords=["garden word search","large print word search","word search adults",
                   "flower puzzle book","word search for seniors","gardening gift",
                   "large print puzzle book"],
         categories=["Crafts, Hobbies & Home > Games & Activities > Word Games",
                     "Crafts, Hobbies & Home > Gardening & Horticulture"],
         description=("40 large-print garden-themed word search puzzles, complete with answer "
                      "key. Hunt for flowers, tools, and everything that makes a garden grow. "
                      "Clear, big letters make this a comfortable, relaxing puzzle book for "
                      "adults and seniors — and a lovely gift for the gardener in your life.")),
    dict(slug="mazes-kids", kind="maze", n=40, seed=4000,
         title="Amazing Mazes", subtitle="40 Fun Mazes for Kids Ages 6-10",
         price="6.99", accent=(0.62, 0.30, 0.12), motif="maze",
         keywords=["maze book for kids","mazes for kids ages 6-8","kids activity book",
                   "maze puzzle book","mazes for kids ages 8-10","activity book children",
                   "fun mazes kids"],
         categories=["Children's Books > Activities, Crafts & Games > Activity Books",
                     "Children's Books > Games & Activities > Mazes"],
         description=("40 fun mazes that get trickier as you go, made just for kids ages 6 to 10. "
                      "Each maze has one clear path from START to END, with all the solutions in "
                      "the back. A screen-free activity book that builds focus and problem-solving "
                      "while having fun. Sharpen those pencils and start exploring!")),
]


def main():
    summary = []
    for b in BOOKS:
        t0 = time.time()
        interior = f"{OUT}/{b['slug']}.interior.pdf"
        cover_pdf = f"{OUT}/{b['slug']}.cover.pdf"
        if b["kind"] == "sudoku":
            pz, sol = gen_sudoku(b["n"], b["difficulty"], b["seed"])
            pages = build_book(pz, sol, interior, b["title"], b["difficulty"].capitalize())
        elif b["kind"] == "wordsearch":
            pz = gen_wordsearch(b["n"], b["theme"], b["seed"])
            pages = build_wordsearch_book(pz, interior, b["title"], b["theme"])
        else:
            mz = gen_mazes(b["n"], b["seed"])
            pages = build_maze_book(mz, interior, b["title"], "Maze")

        cov = build_cover(cover_pdf, b["title"], b["subtitle"], pages,
                          blurb=b["description"][:180] + "...",
                          bullets=["One puzzle per page", "Large print", "Full answer key",
                                   "Guaranteed unique solutions"],
                          accent=b["accent"], motif=b["motif"])
        meta = dict(title=b["title"], subtitle=b["subtitle"], author=AUTHOR,
                    price=b["price"], description=b["description"],
                    keywords=b["keywords"], categories=b["categories"],
                    pages=pages, cover_spec=cov, interior=interior, cover=cover_pdf)
        write_meta(b["slug"], meta)
        dt = time.time() - t0
        summary.append((b["slug"], pages, cov["spine_in"], round(dt, 1)))
        print(f"  {b['slug']:22s} pages={pages:4d} spine={cov['spine_in']}in  ({dt:.1f}s)")
    print("\nCatalog complete:", len(summary), "books in", OUT + "/")
    return summary


if __name__ == "__main__":
    main()
