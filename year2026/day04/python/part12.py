import sys

with open(sys.argv[1], 'r') as f:
    data = list(map(str.strip, f.readlines()))

'''
if and only if the period p is valid when:
the different index of j and i, they i % p (with j % p) have the same color!
'''
def min_period_sparse(s: str) -> int:
    n = len(s)
    known = [(i, c) for i, c in enumerate(s) if c != "?"]
    if len(known) <= 1:
        return 1

    for p in range(1, n):
        slot = [None] * p
        for i, c in known:
            r = i % p
            if slot[r] is None:
                slot[r] = c
            elif slot[r] != c:  # if there is a different color within two different index, break early
                break
        else:
            return p
    return n

part1 = sum(min_period_sparse(line) for line in data)
print(part1)

part2 = min_period_sparse("".join(line for line in data))
print(part2)
