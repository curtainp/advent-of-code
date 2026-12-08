from pathlib import Path
import sys

from part1 import parse_input, solve

PART2_OFFSET = 100_000_000_000_000


if __name__ == "__main__":
    seed, start, length = parse_input(Path(sys.argv[1]).read_text())
    print(solve(seed, start + PART2_OFFSET, length))
