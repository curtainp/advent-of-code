import sys

COLORS = {c: i for i, c in enumerate("roygbv")}


def solve(instructions: str) -> int:
    cur = COLORS["r"]
    total = 0
    for color in instructions:
        nxt = COLORS[color]
        total += (nxt - cur) % 6 or 6 # NOTE: python % is floored, which take sign of divisor
        cur = nxt
    return total


if __name__ == "__main__":
    with open(sys.argv[1], "r") as f:
        instructions = f.readline().strip()
    print(solve(instructions))

