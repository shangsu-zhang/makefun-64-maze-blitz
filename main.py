# 64-Maze Blitz solver v2 (bitboard + bidirectional BFS): exact shortest paths.
#
# Grading contract (program/v1): read the single file /input/<id>.in, write
# answers (one integer per maze, -1 when unreachable) to /output/<id>.out.
# Standard input/output are NOT used by the grader.  MAKEFUN_INPUT_DIR /
# MAKEFUN_OUTPUT_DIR may override the directories (local testing only).
#
# Method, chosen per maze by size and open-cell fraction:
# - Open mazes (and small ones): bidirectional bitboard BFS.  The grid is
#   one big integer (one bit per cell, plus a wall column so horizontal
#   shifts cannot wrap); a whole BFS layer expands with a few big-int
#   shifts/ORs in C.  Sides alternate by distance (smaller frontier on
#   ties), so a walled-in pocket exhausts in a few layers.
# - Dense / corridor mazes: bidirectional per-cell BFS over a padded
#   flat grid, expanding the side with the smaller distance (smaller
#   frontier on ties); cells are marked 1 / 2 by side in the grid itself.
# - Safety valve: if a bitboard search runs past 256 layers with tiny
#   frontiers (a corridor the dispatch misjudged), it hands its visited
#   ball and frontier to the per-cell BFS and finishes from there.
# Python 3.13, standard library only.

import os
import sys

WALL = 35  # '#'
# translate table: '#' -> '0', everything else -> '1' (for int(..., 2))
_TO_BITS = bytes(48 if i == WALL else 49 for i in range(256))
_TO_01 = bytes(0 if i == WALL else 1 for i in range(256))
_EXPAND = [bytes((b >> i) & 1 for i in range(8)) for b in range(256)]


def _bidir_cells(rows, rows_n, cols_n):
    width = cols_n + 2
    grid = bytearray(b"#") * (width * (rows_n + 2))
    offset = width + 1
    start = -1
    end = -1
    for row in rows:
        grid[offset:offset + cols_n] = row
        if start < 0:
            si = row.find(b"S")
            if si >= 0:
                start = offset + si
        if end < 0:
            ei = row.find(b"E")
            if ei >= 0:
                end = offset + ei
        offset += width
    grid[start] = 1
    grid[end] = 2
    fa = [start]
    fb = [end]
    da = db = 0
    while fa and fb:
        if da < db or (da == db and len(fa) <= len(fb)):
            frontier, other, mark, other_mark = fa, db, 1, 2
            da += 1
            dist = da
            new = []
            append = new.append
            for cell in frontier:
                nb = cell - 1
                v = grid[nb]
                if v == other_mark:
                    return dist + other
                if v != WALL and v != mark:
                    grid[nb] = mark
                    append(nb)
                nb = cell + 1
                v = grid[nb]
                if v == other_mark:
                    return dist + other
                if v != WALL and v != mark:
                    grid[nb] = mark
                    append(nb)
                nb = cell - width
                v = grid[nb]
                if v == other_mark:
                    return dist + other
                if v != WALL and v != mark:
                    grid[nb] = mark
                    append(nb)
                nb = cell + width
                v = grid[nb]
                if v == other_mark:
                    return dist + other
                if v != WALL and v != mark:
                    grid[nb] = mark
                    append(nb)
            fa = new
        else:
            frontier, other, mark, other_mark = fb, da, 2, 1
            db += 1
            dist = db
            new = []
            append = new.append
            for cell in frontier:
                nb = cell - 1
                v = grid[nb]
                if v == other_mark:
                    return dist + other
                if v != WALL and v != mark:
                    grid[nb] = mark
                    append(nb)
                nb = cell + 1
                v = grid[nb]
                if v == other_mark:
                    return dist + other
                if v != WALL and v != mark:
                    grid[nb] = mark
                    append(nb)
                nb = cell - width
                v = grid[nb]
                if v == other_mark:
                    return dist + other
                if v != WALL and v != mark:
                    grid[nb] = mark
                    append(nb)
                nb = cell + width
                v = grid[nb]
                if v == other_mark:
                    return dist + other
                if v != WALL and v != mark:
                    grid[nb] = mark
                    append(nb)
            fb = new
    return -1


def _single_cells(rows, rows_n, cols_n):
    width = cols_n + 2
    grid = bytearray(b"#") * (width * (rows_n + 2))
    offset = width + 1
    start = -1
    for row in rows:
        grid[offset:offset + cols_n] = row
        if start < 0:
            si = row.find(b"S")
            if si >= 0:
                start = offset + si
        offset += width
    grid[start] = WALL
    queue = [start]
    qa = queue.append
    head = 0
    dist = 0
    while head < len(queue):
        level_end = len(queue)
        dist += 1
        for i in range(head, level_end):
            cell = queue[i]
            nb = cell - 1
            v = grid[nb]
            if v == 69:
                return dist
            if v != WALL:
                grid[nb] = WALL
                qa(nb)
            nb = cell + 1
            v = grid[nb]
            if v == 69:
                return dist
            if v != WALL:
                grid[nb] = WALL
                qa(nb)
            nb = cell - width
            v = grid[nb]
            if v == 69:
                return dist
            if v != WALL:
                grid[nb] = WALL
                qa(nb)
            nb = cell + width
            v = grid[nb]
            if v == 69:
                return dist
            if v != WALL:
                grid[nb] = WALL
                qa(nb)
        head = level_end
    return -1


def _continue_cells(joined, rows_n, cols_n, end_idx, visited, frontier, dist):
    """Finish a bitboard search per-cell from its A-side frontier.

    visited/frontier are bitmasks in padded width cols_n+1 coordinates;
    dist is the frontier's exact distance from S.
    """
    width = cols_n + 1
    padded = b"#".join(
        joined[r * cols_n:(r + 1) * cols_n] for r in range(rows_n)
    ) + b"#"
    grid = bytearray(width) + bytearray(padded.translate(_TO_01)) + bytearray(width)
    npad = rows_n * width
    vis = bytearray(width) + bytearray(
        b"".join(_EXPAND[b] for b in visited.to_bytes((npad + 7) // 8, "little"))[:npad]
    ) + bytearray(width)
    er, ec = divmod(end_idx, cols_n)
    target = (er + 1) * width + ec
    queue = []
    f = frontier
    while f:
        lsb = f & -f
        queue.append(lsb.bit_length() - 1 + width)
        f ^= lsb
    head = 0
    while head < len(queue):
        level_end = len(queue)
        dist += 1
        for i in range(head, level_end):
            cell = queue[i]
            nb = cell - 1
            if nb == target:
                return dist
            if grid[nb] and not vis[nb]:
                vis[nb] = 1
                queue.append(nb)
            nb = cell + 1
            if nb == target:
                return dist
            if grid[nb] and not vis[nb]:
                vis[nb] = 1
                queue.append(nb)
            nb = cell - width
            if nb == target:
                return dist
            if grid[nb] and not vis[nb]:
                vis[nb] = 1
                queue.append(nb)
            nb = cell + width
            if nb == target:
                return dist
            if grid[nb] and not vis[nb]:
                vis[nb] = 1
                queue.append(nb)
        head = level_end
    return -1


def _bitboard(rows, joined, rows_n, cols_n):
    width = cols_n + 1
    padded = b"#".join(rows) + b"#"
    start = padded.find(b"S")
    end = padded.find(b"E")
    open_mask = int(padded.translate(_TO_BITS)[::-1], 2)
    va = 1 << start
    vb = 1 << end
    fa = va
    fb = vb
    da = db = 0
    while fa and fb:
        if da + db >= 256 and fa.bit_count() < 16 and fb.bit_count() < 16:
            return _continue_cells(
                joined, rows_n, cols_n, joined.find(b"E"), va, fa, da
            )
        if da < db or (da == db and fa.bit_count() <= fb.bit_count()):
            f = fa
            nf = (((f << 1) | (f >> 1) | (f << width) | (f >> width)) & open_mask) & ~va
            da += 1
            fa = nf
            va |= nf
            if nf & vb:
                return da + db
        else:
            f = fb
            nf = (((f << 1) | (f >> 1) | (f << width) | (f >> width)) & open_mask) & ~vb
            db += 1
            fb = nf
            vb |= nf
            if nf & va:
                return da + db
    return -1


def solve_batch(data: bytes) -> list:
    tokens = data.split()
    t = int(tokens[0])
    pos = 1
    answers = []
    append_answer = answers.append
    for _ in range(t):
        rows_n = int(tokens[pos])
        cols_n = int(tokens[pos + 1])
        pos += 2
        rows = tokens[pos:pos + rows_n]
        pos += rows_n
        cells = rows_n * cols_n
        if cells > 2500:
            joined = b"".join(rows)
            open_cells = cells - joined.count(b"#")
            if open_cells < 0.55 * cells:
                append_answer(_single_cells(rows, rows_n, cols_n))
                continue
            if open_cells < 0.68 * cells:
                append_answer(_bidir_cells(rows, rows_n, cols_n))
                continue
        else:
            joined = b"".join(rows)
        append_answer(_bitboard(rows, joined, rows_n, cols_n))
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
