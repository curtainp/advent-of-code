import math
from pathlib import Path
import sys


def parse_input(text: str) -> tuple[str, int, int]:
    fields = {
        key.strip(): value.strip()
        for line in text.splitlines()
        if ":" in line
        for key, value in [line.split(":", 1)]
    }
    return (
        fields["Seed"],
        int(fields["Password start"]),
        int(fields["Password length"]),
    )


def char_at(seed: str, idx: int) -> str:
    """
    Since no new letters are ever invented, so instead of building whole string forward,
    this function does: where does this character copied from?

    in step(n): the characters are copied from: (n-1..2n-2) and write to (prev_len..prev_len+n-1)

    Every step(n) append n characters to seed, 1 + 2 + 3 + ... + k(where k = n-1) = k(k+1)/2 total length

    so prev_len = base_len + k(k+1)/2
    """
    base_len = len(seed)
    while idx >= base_len:
        t = idx - base_len
        k = (math.isqrt(8 * t + 1) - 1) // 2  # k = N - 1
        n = k + 1
        prev_len = base_len + k * (k + 1) // 2
        idx = (2 * n - 2) - (idx - prev_len)
    return seed[idx]


def solve(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, start - 1 + offset) for offset in range(length))


if __name__ == "__main__":
    seed, start, length = parse_input(Path(sys.argv[1]).read_text())
    print(solve(seed, start, length))
