import sys

TRANS = str.maketrans(".#", "01")


def solve(lines: list[str]) -> int:
    grid = [line.strip() for line in lines if line.strip()]
    if not grid:
        return 0

    rows_count, cols_count = len(grid), len(grid[0])
    # keep smaller row at first, which is used at external loop
    if rows_count > cols_count:
        grid = ["".join(col) for col in zip(*grid)]
        rows_count, cols_count = cols_count, rows_count

    # [row1, row2, ...]
    row_masks = [int(row.translate(TRANS), 2) for row in grid]

    total = 0
    for r1 in range(rows_count):
        m1 = row_masks[r1]
        if not m1:              # this row hasn't tree
            continue
        limit = min(rows_count, r1 + cols_count)
        for r2 in range(r1 + 1, limit):
            both = m1 & row_masks[r2]
            if both:            # both row have trees
                '''
                vertical gap(rows) can fix the required side length (r2 - r1), we only need
                to verify col(current + (r2-r1)) also has tree!
                '''
                total += (both & (both >> (r2 - r1))).bit_count()
    return total


if __name__ == "__main__":
    with open(sys.argv[1], "r") as f:
        print(solve(f.readlines()))
