import sys

from part1 import solve

OPTIMAL_ORDER = {c: i for i, c in enumerate("rvbgyo")}


def solve_part2(instructions: str) -> int:
    rearranged = "".join(sorted(instructions, key=OPTIMAL_ORDER.__getitem__)) # greedy strategy
    return solve(rearranged)


if __name__ == "__main__":
    with open(sys.argv[1], "r") as f:
        instructions = f.readline().strip()
    print(solve_part2(instructions))
