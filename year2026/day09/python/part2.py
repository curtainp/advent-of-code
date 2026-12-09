from collections import deque
from pathlib import Path
import sys

from part1 import DIRS, MASK_TO_SHAPE, SHAPE_TO_MASK, print_time


def solve_board(lines: list[str]) -> list[str]:
    grid_lines = [line.strip() for line in lines if line.strip()]
    rows, cols = len(grid_lines), len(grid_lines[0])
    total_cells = rows * cols
    is_obs = [grid_lines[r][c] == "#" for r in range(rows) for c in range(cols)]
    total_traces = sum(not obs for obs in is_obs)

    # Edge states per cell: -1 = unknown, 0 = blocked, 1 = connected.
    state = [[-1] * 4 for _ in range(total_cells)]
    ones = [0] * total_cells
    zeros = [0] * total_cells

    # Path-endpoint tracking in O(1) per merge:
    # For any endpoint `u` of an open path of `plen[u]` vertices, `other[u]` is
    # the opposite endpoint. Whenever a merge creates an open path of length
    # 3 <= L < total_traces whose two ends are orthogonally adjacent, the edge
    # between those ends MUST be blocked (0) to avoid closing a premature loop.
    other = list(range(total_cells))
    plen = [1] * total_cells
    closed_loops = [0]

    queue: deque[int] = deque()
    undo_log: list[tuple] = []

    def set_edge(u: int, d: int, val: int) -> bool:
        cur = state[u][d]
        if cur != -1:
            return cur == val

        r, c = divmod(u, cols)
        dr, dc = DIRS[d]
        nr, nc = r + dr, c + dc
        v = nr * cols + nc if 0 <= nr < rows and 0 <= nc < cols else -1

        state[u][d] = val
        if val == 1:
            ones[u] += 1
        else:
            zeros[u] += 1
        undo_log.append(("e", u, d, val))
        if not is_obs[u]:
            if ones[u] > 2 or zeros[u] > 2:
                return False
            queue.append(u)

        if v != -1:
            od = d ^ 2
            if state[v][od] != -1:
                return state[v][od] == val
            state[v][od] = val
            if val == 1:
                ones[v] += 1
            else:
                zeros[v] += 1
            undo_log.append(("e", v, od, val))
            if not is_obs[v]:
                if ones[v] > 2 or zeros[v] > 2:
                    return False
                queue.append(v)

            if val == 1:
                if other[u] == v:
                    if plen[u] != total_traces:
                        return False
                    undo_log.append(("loop", closed_loops[0]))
                    closed_loops[0] += 1
                else:
                    a, b = other[u], other[v]
                    new_len = plen[u] + plen[v]
                    undo_log.append(("p", a, other[a], plen[a], b, other[b], plen[b]))
                    other[a] = b
                    other[b] = a
                    plen[a] = new_len
                    plen[b] = new_len

                    if 3 <= new_len < total_traces:
                        ar, ac = divmod(a, cols)
                        br, bc = divmod(b, cols)
                        if abs(ar - br) + abs(ac - bc) == 1:
                            for dd, (ddr, ddc) in enumerate(DIRS):
                                if ar + ddr == br and ac + ddc == bc:
                                    if state[a][dd] == 1:
                                        return False
                                    if state[a][dd] == -1 and not set_edge(a, dd, 0):
                                        return False
                                    break
        return True

    def rollback(mark: int) -> None:
        while len(undo_log) > mark:
            entry = undo_log.pop()
            kind = entry[0]
            if kind == "e":
                _, u, d, val = entry
                state[u][d] = -1
                if val == 1:
                    ones[u] -= 1
                else:
                    zeros[u] -= 1
            elif kind == "p":
                _, a, oa, la, b, ob, lb = entry
                other[a], plen[a] = oa, la
                other[b], plen[b] = ob, lb
            elif kind == "loop":
                closed_loops[0] = entry[1]

    def propagate() -> bool:
        while queue:
            u = queue.popleft()
            if is_obs[u]:
                continue
            if ones[u] > 2 or zeros[u] > 2:
                queue.clear()
                return False
            if ones[u] == 2 and zeros[u] < 2:
                for d in range(4):
                    if state[u][d] == -1 and not set_edge(u, d, 0):
                        queue.clear()
                        return False
            elif zeros[u] == 2 and ones[u] < 2:
                for d in range(4):
                    if state[u][d] == -1 and not set_edge(u, d, 1):
                        queue.clear()
                        return False
        return True

    # Seed boundaries, obstructions, and undamaged traces.
    for r in range(rows):
        for c in range(cols):
            u = r * cols + c
            ch = grid_lines[r][c]
            if ch == "#":
                for d in range(4):
                    assert set_edge(u, d, 0)
            else:
                if r == 0:
                    assert set_edge(u, 0, 0)
                if c == cols - 1:
                    assert set_edge(u, 1, 0)
                if r == rows - 1:
                    assert set_edge(u, 2, 0)
                if c == 0:
                    assert set_edge(u, 3, 0)
                if ch in SHAPE_TO_MASK:
                    mask = SHAPE_TO_MASK[ch]
                    for d in range(4):
                        assert set_edge(u, d, (mask >> d) & 1)

    assert propagate(), "Contradiction during initial propagation"

    # General backtracking fallback (0 branches needed on examples & puzzle input).
    def search() -> bool:
        best: tuple[int, int] | None = None
        best_priority = -1
        for u in range(total_cells):
            if is_obs[u] or ones[u] + zeros[u] == 4:
                continue
            priority = (ones[u] + zeros[u]) * total_cells + plen[u]
            if priority > best_priority:
                for d in range(4):
                    if state[u][d] == -1:
                        best_priority = priority
                        best = (u, d)
                        break
        if best is None:
            return closed_loops[0] == 1

        u, d = best
        for val in (1, 0):
            mark = len(undo_log)
            queue.clear()
            if set_edge(u, d, val) and propagate() and search():
                return True
            rollback(mark)
        return False

    assert search(), "No single-loop solution exists"

    result = []
    for r in range(rows):
        row = []
        for c in range(cols):
            u = r * cols + c
            if is_obs[u]:
                row.append("#")
            else:
                mask = sum((state[u][d] << d) for d in range(4))
                row.append(MASK_TO_SHAPE[mask])
        result.append("".join(row))
    return result


def verify_single_loop(original: list[str], repaired: list[str]) -> None:
    orig = [line.strip() for line in original if line.strip()]
    rows, cols = len(orig), len(orig[0])
    total_traces = 0
    start = None
    for r in range(rows):
        for c in range(cols):
            o, ch = orig[r][c], repaired[r][c]
            if o != ".":
                assert ch == o, f"Clue mismatch at ({r}, {c}): {o} vs {ch}"
            if ch != "#":
                assert ch in SHAPE_TO_MASK
                total_traces += 1
                if start is None:
                    start = (r, c)

    # Walk the circuit and confirm every trace lies on ONE single closed loop.
    assert start is not None
    r, c = start
    prev_dir = -1
    visited = 0
    while True:
        mask = SHAPE_TO_MASK[repaired[r][c]]
        next_dir = None
        for d in range(4):
            if (mask >> d) & 1:
                nr, nc = r + DIRS[d][0], c + DIRS[d][1]
                assert 0 <= nr < rows and 0 <= nc < cols
                nmask = SHAPE_TO_MASK[repaired[nr][nc]]
                assert (nmask >> (d ^ 2)) & 1, f"Broken edge at ({r},{c})->{d}"
                if d != prev_dir:
                    next_dir = d
        assert next_dir is not None
        r += DIRS[next_dir][0]
        c += DIRS[next_dir][1]
        prev_dir = next_dir ^ 2
        visited += 1
        if (r, c) == start:
            break
    assert visited == total_traces, f"Loop visited {visited}/{total_traces} traces"


def solve(lines: list[str]) -> int:
    repaired = solve_board(lines)
    verify_single_loop(lines, repaired)
    return print_time(repaired)


if __name__ == "__main__":
    lines = Path(sys.argv[1]).read_text().splitlines()
    print(solve(lines))
