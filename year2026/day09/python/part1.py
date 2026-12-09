from collections import deque
from pathlib import Path
import sys

# Directions: 0=N, 1=E, 2=S, 3=W (opposite direction is `d ^ 2`)
DIRS = ((-1, 0), (0, 1), (1, 0), (0, -1))

SHAPE_TO_MASK = {
    "|": 0b0101,  # N, S
    "-": 0b1010,  # E, W
    "F": 0b0110,  # E, S
    "7": 0b1100,  # S, W
    "L": 0b0011,  # N, E
    "J": 0b1001,  # N, W
}
MASK_TO_SHAPE = {mask: shape for shape, mask in SHAPE_TO_MASK.items()}

BASE_TIME = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def deduce_local(lines: list[str]) -> list[str]:
    grid = [list(line.strip()) for line in lines if line.strip()]
    rows, cols = len(grid), len(grid[0])

    # 4-bit masks per cell: directions that MUST connect vs CANNOT connect.
    must = [[0] * cols for _ in range(rows)]
    cant = [[0] * cols for _ in range(rows)]
    queue: deque[tuple[int, int]] = deque()

    def try_deduce(r: int, c: int) -> None:
        if grid[r][c] != ".":
            return
        m, x = must[r][c], cant[r][c]
        assert (m & x) == 0, f"Contradiction at ({r}, {c})"
        if m.bit_count() == 2:
            grid[r][c] = MASK_TO_SHAPE[m]
            queue.append((r, c))
        elif x.bit_count() == 2:
            grid[r][c] = MASK_TO_SHAPE[0b1111 ^ x]
            queue.append((r, c))

    # Seed board edges, obstructions (#), and already-known traces.
    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == "#":
                for d, (dr, dc) in enumerate(DIRS):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols:
                        cant[nr][nc] |= 1 << (d ^ 2)
            else:
                if r == 0:
                    cant[r][c] |= 1 << 0
                if c == cols - 1:
                    cant[r][c] |= 1 << 1
                if r == rows - 1:
                    cant[r][c] |= 1 << 2
                if c == 0:
                    cant[r][c] |= 1 << 3
                if ch in SHAPE_TO_MASK:
                    queue.append((r, c))

    # Any `.` tile already forced by boundaries / obstructions enters the queue.
    for r in range(rows):
        for c in range(cols):
            try_deduce(r, c)

    # Propagate each known trace's 4 edges to its orthogonal neighbors.
    while queue:
        r, c = queue.popleft()
        mask = SHAPE_TO_MASK[grid[r][c]]
        for d, (dr, dc) in enumerate(DIRS):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == ".":
                opp_bit = 1 << (d ^ 2)
                if (mask >> d) & 1:
                    must[nr][nc] |= opp_bit
                else:
                    cant[nr][nc] |= opp_bit
                try_deduce(nr, nc)

    return ["".join(row) for row in grid]


def print_time(grid: list[str]) -> int:
    total = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in BASE_TIME:
                total += BASE_TIME[ch] * (1 + r + 1000 * c)
    return total


def solve(lines: list[str]) -> int:
    return print_time(deduce_local(lines))


if __name__ == "__main__":
    lines = Path(sys.argv[1]).read_text().splitlines()
    print(solve(lines))
