from collections import defaultdict
from fractions import Fraction
import sys

from part1 import Point, format_point, parse_instructions, propagate


def solve_linear_system(eqs: list[tuple], target: str) -> Point:
    # Fast O(V + E) propagation eliminates all trivially determined locations first.
    known = propagate(eqs)
    if target in known:
        return known[target]

    # Convert remaining equations into sparse linear rows: (terms, rhs_x, rhs_y)
    # where sum(coeff * var) == (rhs_x, rhs_y).
    rows: list[list] = []
    for eq in eqs:
        if eq[0] == "at":
            continue
        elif eq[0] == "from":
            _, y, dx, dy, x = eq
            terms: dict[str, Fraction] = defaultdict(Fraction)
            terms[y] += 1
            terms[x] -= 1
            rx, ry = Fraction(dx), Fraction(dy)
        elif eq[0] == "between":
            _, z, x, y = eq
            terms = defaultdict(Fraction)
            terms[z] += 2
            terms[x] -= 1
            terms[y] -= 1
            rx, ry = Fraction(0), Fraction(0)
        else:
            continue

        rem: dict[str, Fraction] = {}
        for var, coeff in terms.items():
            if coeff == 0:
                continue
            if var in known:
                rx -= coeff * known[var][0]
                ry -= coeff * known[var][1]
            else:
                rem[var] = coeff
        if rem:
            rows.append([rem, rx, ry])
        else:
            assert rx == 0 and ry == 0, "Inconsistent equation after propagation"

    # Sparse Gauss-Jordan elimination (RREF) with target as column 0.
    # Because RREF is unique, target is uniquely determined iff its pivot row
    # reduces to {target: 1} with all free variables cancelled out.
    var_rows: dict[str, set[int]] = defaultdict(set)
    for ri, (rem, _, _) in enumerate(rows):
        for var in rem:
            var_rows[var].add(ri)

    ordered_vars = [target] + sorted(v for v in var_rows if v != target)
    used_rows: set[int] = set()
    pivots: dict[str, int] = {}

    for var in ordered_vars:
        candidates = [ri for ri in var_rows[var] if ri not in used_rows]
        if not candidates:
            continue
        # Shortest-row pivot minimizes fill-in.
        piv_ri = min(candidates, key=lambda ri: len(rows[ri][0]))
        used_rows.add(piv_ri)
        pivots[var] = piv_ri

        p_terms, p_rx, p_ry = rows[piv_ri]
        pv = p_terms[var]
        if pv != 1:
            p_terms = {k: val / pv for k, val in p_terms.items()}
            p_rx /= pv
            p_ry /= pv
            rows[piv_ri] = [p_terms, p_rx, p_ry]

        for ri in list(var_rows[var]):
            if ri == piv_ri:
                continue
            r_terms, r_rx, r_ry = rows[ri]
            factor = r_terms.pop(var)
            var_rows[var].discard(ri)
            for k, val in p_terms.items():
                if k == var:
                    continue
                nv = r_terms.get(k, Fraction(0)) - factor * val
                if nv == 0:
                    if k in r_terms:
                        del r_terms[k]
                        var_rows[k].discard(ri)
                else:
                    if k not in r_terms:
                        var_rows[k].add(ri)
                    r_terms[k] = nv
            rows[ri][1] = r_rx - factor * p_rx
            rows[ri][2] = r_ry - factor * p_ry

    for ri, (r_terms, r_rx, r_ry) in enumerate(rows):
        if not r_terms:
            assert r_rx == 0 and r_ry == 0, f"Inconsistent system at row {ri}"

    if target not in pivots:
        raise ValueError(f"Target {target!r} is not constrained by the instructions")

    t_terms, tx, ty = rows[pivots[target]]
    if t_terms != {target: Fraction(1)}:
        raise ValueError(f"Target {target!r} is underdetermined: {t_terms}")
    return (tx, ty)


def solve(lines: list[str], target: str = "X") -> str:
    eqs = parse_instructions(lines)
    return format_point(solve_linear_system(eqs, target))


if __name__ == "__main__":
    with open(sys.argv[1], "r") as f:
        print(solve(f.readlines()))
