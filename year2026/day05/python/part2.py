import sys

from part1 import Operation, parse

MAX_VALUE = 9999


def reachable_all(ops: list[Operation], max_value: int = MAX_VALUE) -> set[int]:
    seen = {0}
    frontier = [0]
    while frontier:
        nxt = []
        for val in frontier:
            for op in ops:
                v = op(val)
                if v <= max_value and v not in seen:
                    seen.add(v)
                    nxt.append(v)
        frontier = nxt
    return seen


if __name__ == "__main__":
    with open(sys.argv[1], "r") as f:
        data = f.readline().split()
    ops = [parse(s) for s in data]
    result = reachable_all(ops)
    print(sum(result))
