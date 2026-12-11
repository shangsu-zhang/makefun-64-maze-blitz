# makefun-64-maze-blitz

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/shangsu-zhang/makefun-64-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/shangsu-zhang/makefun-64-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast exact shortest-path solver for batches of grid mazes, written in Python
(standard library only). For each maze it prints the minimum number of
4-directional steps from 'S' to 'E', or -1 when 'E' is unreachable. It reads
the batch from `/input/<id>.in` and writes one answer per line to
`/output/<id>.out`. Per maze it picks by size and open-cell fraction:
bidirectional bitboard BFS (one big integer per grid, a whole layer per
few C-level shifts) for open mazes, bidirectional per-cell BFS over a
padded flat grid for dense ones, and single-source level BFS for
corridors, with a hand-off from bitboard to per-cell search if a
corridor runs long.

## Run it

```sh
# In the grading sandbox the program is run once per test case and uses
# /input and /output. Locally, point it at any input/output directories:
mkdir -p /tmp/in /tmp/out && cp case.in /tmp/in/
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
cat /tmp/out/case.out
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=golden-badger-86-9577&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
