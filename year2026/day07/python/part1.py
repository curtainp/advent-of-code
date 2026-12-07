from collections import defaultdict, deque
from fractions import Fraction
import re
import sys

Point = tuple[Fraction, Fraction]

AT_RE = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
FROM_RE = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
BETWEEN_RE = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse_instructions(lines: list[str]) -> list[tuple]:
    eqs = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if m := AT_RE.match(line):
            eqs.append(("at", m[1], int(m[2]), int(m[3])))
        elif m := FROM_RE.match(line):
            eqs.append(("from", m[1], int(m[2]), int(m[3]), m[4]))
        elif m := BETWEEN_RE.match(line):
            eqs.append(("between", m[1], m[2], m[3]))
        else:
            raise ValueError(f"Unrecognized instruction: {line}")
    return eqs


def propagate(eqs: list[tuple]) -> dict[str, Point]:
    known: dict[str, Point] = {}
    queue: deque[str] = deque()
    watchers: dict[str, list[tuple]] = defaultdict(list)

    def assign(name: str, pt: Point) -> None:
        if name in known:
            assert known[name] == pt, f"Conflicting coordinates for {name}: {known[name]} vs {pt}"
            return
        known[name] = pt
        queue.append(name)

    for eq in eqs:
        if eq[0] == "at":
            _, x, px, py = eq
            assign(x, (Fraction(px), Fraction(py)))
        elif eq[0] == "from":
            _, y, _, _, x = eq
            watchers[x].append(eq)
            watchers[y].append(eq)
        elif eq[0] == "between":
            _, z, x, y = eq
            watchers[x].append(eq)
            watchers[y].append(eq)
            watchers[z].append(eq)

    while queue:
        var = queue.popleft()
        for eq in watchers[var]:
            if eq[0] == "from":
                _, y, dx, dy, x = eq
                if x in known and y not in known:
                    assign(y, (known[x][0] + dx, known[x][1] + dy))
                elif y in known and x not in known:
                    assign(x, (known[y][0] - dx, known[y][1] - dy))
            elif eq[0] == "between":
                _, z, x, y = eq
                if x in known and y in known and z not in known:
                    assign(z, ((known[x][0] + known[y][0]) / 2, (known[x][1] + known[y][1]) / 2))
                elif z in known and x in known and y not in known:
                    assign(y, (2 * known[z][0] - known[x][0], 2 * known[z][1] - known[x][1]))
                elif z in known and y in known and x not in known:
                    assign(x, (2 * known[z][0] - known[y][0], 2 * known[z][1] - known[y][1]))

    return known


def format_point(pt: Point) -> str:
    x, y = pt
    assert x.denominator == 1 and y.denominator == 1, f"Non-integer coordinate: {pt}"
    return f"{int(x)},{int(y)}"


def solve(lines: list[str], target: str = "SHOVEL") -> str:
    known = propagate(parse_instructions(lines))
    return format_point(known[target])


if __name__ == "__main__":
    with open(sys.argv[1], "r") as f:
        print(solve(f.readlines()))
