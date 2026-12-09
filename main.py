# 64-Maze Blitz solver: exact 4-directional shortest paths (BFS) for a batch of mazes.
#
# Grading contract (program/v1): read the single file /input/<id>.in, write
# answers (one integer per maze, -1 when unreachable) to /output/<id>.out.
# Standard input/output are NOT used by the grader.
# The MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR environment variables may override
# the directories (local testing only); the defaults are /input and /output.
#
# Method: for each maze, build a flat 1-D grid padded with a one-cell wall
# border, so neighbour lookups (+-1, +-W) never need bounds checks. Then run a
# level-by-level BFS from 'S', marking cells as walls the moment they are
# enqueued (the grid doubles as the visited set), and stop as soon as 'E' is
# reached. Python 3.13, standard library only.

import os
import sys

WALL = 35  # '#'
START = 83  # 'S'
END = 69  # 'E'


def solve_batch(data: bytes) -> list:
    """Return the list of shortest-path lengths (or -1) for one input file's bytes."""
    # Tokenising on whitespace is exact for this format: the tokens are
    # T, then per maze R, C, and the R row strings (rows contain no spaces).
    tokens = data.split()
    t = int(tokens[0])
    pos = 1
    answers = []
    append_answer = answers.append

    for _ in range(t):
        rows_n = int(tokens[pos])
        cols_n = int(tokens[pos + 1])
        pos += 2

        # Flat grid with a padded wall border: width W = cols + 2.
        # The start cell is located while copying the rows in, which saves
        # a separate full-grid scan for it afterwards.
        width = cols_n + 2
        grid = bytearray(b"#") * (width * (rows_n + 2))
        offset = width + 1  # first interior cell (row 0, col 0)
        start = -1
        for _r in range(rows_n):
            row = tokens[pos]
            pos += 1
            grid[offset:offset + cols_n] = row
            if start < 0:
                si = row.find(b"S")
                if si >= 0:
                    start = offset + si
            offset += width

        # Level-by-level BFS; grid cells are flipped to WALL when enqueued.
        grid[start] = WALL
        queue = [start]
        q_append = queue.append
        head = 0
        dist = 0
        found = -1
        while head < len(queue):
            level_end = len(queue)
            dist += 1
            for i in range(head, level_end):
                cell = queue[i]
                # Four neighbours; the padded border makes bounds checks needless.
                nb = cell - 1
                v = grid[nb]
                if v == END:
                    found = dist
                    break
                if v != WALL:
                    grid[nb] = WALL
                    q_append(nb)
                nb = cell + 1
                v = grid[nb]
                if v == END:
                    found = dist
                    break
                if v != WALL:
                    grid[nb] = WALL
                    q_append(nb)
                nb = cell - width
                v = grid[nb]
                if v == END:
                    found = dist
                    break
                if v != WALL:
                    grid[nb] = WALL
                    q_append(nb)
                nb = cell + width
                v = grid[nb]
                if v == END:
                    found = dist
                    break
                if v != WALL:
                    grid[nb] = WALL
                    q_append(nb)
            if found >= 0:
                break
            head = level_end

        append_answer(found)

    return answers


def main() -> None:
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        return

    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()

    answers = solve_batch(data)

    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "w", encoding="ascii", newline="\n") as fh:
        fh.write("\n".join(map(str, answers)))
        fh.write("\n")


if __name__ == "__main__":
    sys.exit(main())
