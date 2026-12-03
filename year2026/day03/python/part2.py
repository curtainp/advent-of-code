import sys


def solve(lines: list[str]) -> int:
    grid = [line.strip() for line in lines if line.strip()]
    if len(grid) < 2 or len(grid[0]) < 2:
        return 0

    rows, cols = len(grid), len(grid[0])
    trees = [
        (r, c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch == "#"
    ]

    # Every square (axis-aligned or rotated) is uniquely identified by its
    # topmost (tie-broken leftmost) corner A=(r1, c1) and clockwise neighbor
    # B=(r2, c2) with dr = r2 - r1 >= 0 and dc = c2 - c1 > 0.
    # The remaining two corners are D=(r1 + dc, c1 - dr) and C=(r2 + dc, c2 - dr).
    total = 0
    n = len(trees)
    for i in range(n):
        r1, c1 = trees[i]
        max_r2 = min(r1 + c1, rows - 2)
        for j in range(i + 1, n):
            r2, c2 = trees[j]
            if r2 > max_r2:
                break
            if c2 <= c1:
                continue
            dr = r2 - r1
            dc = c2 - c1
            r4 = r2 + dc
            if r4 < rows and grid[r1 + dc][c1 - dr] == "#" and grid[r4][c2 - dr] == "#":
                total += 1
    return total


if __name__ == "__main__":
    with open(sys.argv[1], "r") as f:
        print(solve(f.readlines()))
