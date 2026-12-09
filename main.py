#!/usr/bin/env python3
"""Fast maze solver for make.fun 64-Maze Blitz.

Bidirectional bitset BFS over the whole grid as one Python int
(bit i*C + (C-1-j) for cell (i, j)): one frontier layer is a few
C-level big-int ops, however wide the grid is.  That beats a
per-row / per-cell Python loop, especially on long serpentine
mazes where the reference BFS spends most of its time.

Grading mode (the real mode): the input dir holds the single
<id>.in file; answers go to <id>.out in the output dir.  The dirs
are MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR when the grader sets
them (the process driver points them at host directories), else
/input and /output (the docker mounts).  If the input dir has no
.in file, fall back to stdin -> stdout (the listing's sample check).
Stdlib only.
"""
import os
import sys

# bytes.translate table: '.' 'S' 'E' -> '1', everything else ('#') -> '0'
_TABLE = bytes(49 if c in (46, 69, 83) else 48 for c in range(256))


def solve_one(rows, r, c, s_pos, e_pos):
    """Shortest steps S->E in one maze, or -1. rows are bytes objects.

    s_pos / e_pos are whole-grid bit positions i*C + (C-1-j).
    """
    open_mask = 0
    for i in range(r):
        # int(b'101..', 2): bit C-1-j set iff column j is open.
        open_mask |= int(rows[i].translate(_TABLE), 2) << (i * c)
    # Wrap masks, repeated per row: <<1 lands on bit% C == 0 only by
    # wrapping from the previous row, >>1 lands on bit% C == C-1 only
    # by wrapping from the next row; both are excluded.
    row_l = (1 << c) - 2  # bits with %C != 0
    row_r = (1 << (c - 1)) - 1  # bits with %C != C-1
    mask_l = mask_r = 0
    for i in range(r):
        mask_l |= row_l << (i * c)
        mask_r |= row_r << (i * c)

    s_bit = 1 << s_pos
    e_bit = 1 << e_pos
    vis_f = s_bit
    vis_b = e_bit
    fr_f = s_bit
    fr_b = e_bit
    df = db = 0

    while True:
        # --- expand the S side one layer ---
        new = (((fr_f << 1) & mask_l) | ((fr_f >> 1) & mask_r)
               | (fr_f << c) | (fr_f >> c)) & open_mask & ~vis_f
        if not new:
            return -1
        df += 1
        if new & fr_b:
            return df + db
        vis_f |= new
        fr_f = new

        # --- expand the E side one layer ---
        new = (((fr_b << 1) & mask_l) | ((fr_b >> 1) & mask_r)
               | (fr_b << c) | (fr_b >> c)) & open_mask & ~vis_b
        if not new:
            return -1
        db += 1
        if new & fr_f:
            return df + db
        vis_b |= new
        fr_b = new


def solve_all(data):
    toks = data.split()
    if not toks:
        return []
    t = int(toks[0])
    idx = 1
    out = []
    for _ in range(t):
        r = int(toks[idx])
        c = int(toks[idx + 1])
        idx += 2
        rows = toks[idx:idx + r]
        idx += r
        s_row = s_col = e_row = e_col = -1
        for i, row in enumerate(rows):
            j = row.find(b'S')
            if j >= 0:
                s_row, s_col = i, j
            j = row.find(b'E')
            if j >= 0:
                e_row, e_col = i, j
        s_pos = s_row * c + (c - 1 - s_col)
        e_pos = e_row * c + (c - 1 - e_col)
        out.append(str(solve_one(rows, r, c, s_pos, e_pos)))
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    ins = [n for n in names if n.endswith(".in")]
    if ins:
        os.makedirs(out_dir, exist_ok=True)
        for name in ins:
            with open(os.path.join(in_dir, name), "rb") as f:
                data = f.read()
            answers = solve_all(data)
            out_name = name[:-3] + ".out"
            with open(os.path.join(out_dir, out_name), "w") as f:
                f.write("\n".join(answers))
                if answers:
                    f.write("\n")
        return
    # stdin/stdout fallback (sample check)
    data = sys.stdin.buffer.read()
    answers = solve_all(data)
    sys.stdout.write("\n".join(answers))
    if answers:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
