import sys

from part1 import parse_graph, unfold_grid

# All 8 rigid grid symmetries (4 rotations × 2 reflections)
SYMMETRIES = [
    lambda r, c: (r, c),
    lambda r, c: (r, -c),
    lambda r, c: (-r, c),
    lambda r, c: (-r, -c),
    lambda r, c: (c, r),
    lambda r, c: (c, -r),
    lambda r, c: (-c, r),
    lambda r, c: (-c, -r),
]

INPUT_ANCHORS = [
    ("1", (47, 30)),
    ("2", (29, 59)),
    ("3", (56, 35)),
]


def locate_light(
    lines: list[str],
    anchors: list[tuple[str, tuple[int, int]]],
    target_id: str,
) -> tuple[int, int]:
    grid = unfold_grid(parse_graph(lines))
    pos = {light: (r, c) for r, row in enumerate(grid) for c, light in enumerate(row)}

    (id1, (x1, y1)), *rest = anchors
    r1, c1 = pos[id1]

    for transform in SYMMETRIES:
        tr1, tc1 = transform(r1, c1)
        dx, dy = x1 - tr1, y1 - tc1
        if all(
            (transform(*pos[lid])[0] + dx, transform(*pos[lid])[1] + dy) == target_xy
            for lid, target_xy in rest
        ):
            trt, tct = transform(*pos[target_id])
            return (trt + dx, tct + dy)

    raise ValueError("No rigid rotation/reflection matches the given anchor lights")


if __name__ == "__main__":
    with open(sys.argv[1], "r") as f:
        x, y = locate_light(f.readlines(), INPUT_ANCHORS, target_id="2026")
    print(f"{x},{y}")
