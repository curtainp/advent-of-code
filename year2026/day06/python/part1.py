from collections import defaultdict, deque
import sys


def parse_graph(lines: list[str]) -> dict[str, set[str]]:
    adj: dict[str, set[str]] = defaultdict(set)
    for line in lines:
        line = line.strip()
        if not line:
            continue
        u, rest = line.split("-", 1)
        for v in rest.split(","):
            adj[u].add(v)
            adj[v].add(u)
    return adj


def bfs_distances(adj: dict[str, set[str]], start: str) -> dict[str, int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        d = dist[u] + 1
        for v in adj[u]:
            if v not in dist:
                dist[v] = d
                queue.append(v)
    return dist


def unfold_grid(adj: dict[str, set[str]]) -> list[list[str]]:
    corners = [u for u, nb in adj.items() if len(nb) == 2]
    assert len(corners) == 4, f"Expected 4 corners, found {len(corners)}"

    # Pick one corner c0=(0,0) and an adjacent (non-opposite) corner c1=(0, C-1).
    # In any RxC grid (R,C >= 2), the opposite corner is strictly farthest from c0.
    c0 = corners[0]
    d0 = bfs_distances(adj, c0)
    c1 = min(corners[1:], key=d0.__getitem__)
    d1 = bfs_distances(adj, c1)

    width_span = d0[c1]  # C - 1
    coords = {
        u: ((d0[u] + d1[u] - width_span) // 2, (d0[u] - d1[u] + width_span) // 2)
        for u in adj
    }
    rows = max(r for r, _ in coords.values()) + 1
    cols = width_span + 1

    grid = [[""] * cols for _ in range(rows)]
    for u, (r, c) in coords.items():
        grid[r][c] = u
    return grid


def solve(lines: list[str]) -> str:
    adj = parse_graph(lines)
    grid = unfold_grid(adj)
    return grid[len(grid) // 2][len(grid[0]) // 2]


if __name__ == "__main__":
    with open(sys.argv[1], "r") as f:
        print(solve(f.readlines()))
