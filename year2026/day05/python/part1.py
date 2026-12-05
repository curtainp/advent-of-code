import sys
from dataclasses import dataclass
from typing import Protocol, runtime_checkable

@runtime_checkable
class Operation(Protocol):
    @property
    def label(self) -> str: ...
    def __call__(self, n: int) -> int: ...


@dataclass(frozen=True)
class Append:
    A: int
    @property
    def label(self) -> str: return f"[{self.A}]"
    def __call__(self, n: int) -> int:
        return self.A if n == 0 else int(f"{n}{self.A}")


@dataclass(frozen=True)
class Multiply:
    A: int
    @property
    def label(self) -> str: return f"[*{self.A}]"
    def __call__(self, n: int) -> int:
        return n * self.A


@dataclass(frozen=True)
class Divide:
    A: int
    @property
    def label(self) -> str: return f"[/{self.A}]"
    def __call__(self, n: int) -> int:
        return n // self.A


@dataclass(frozen=True)
class Replace:
    A: int
    B: int
    @property
    def label(self) -> str: return f"[{self.A}->{self.B}]"
    def __call__(self, n: int) -> int:
        return int(str(n).replace(str(self.A), str(self.B)))


@dataclass(frozen=True)
class Octal:
    label: str = "[oct]"
    def __call__(self, n: int) -> int:
        return int(oct(n)[2:])


@dataclass(frozen=True)
class Backspace:
    label: str = "[bksp]"
    def __call__(self, n: int) -> int:
        return n // 10 if n >= 10 else 0


def parse(token: str) -> Operation:
    t = token.strip("[]")
    if t == "oct":
        return Octal()
    if t == "bksp":
        return Backspace()
    if t.startswith("*"):
        return Multiply(int(t[1:]))
    if t.startswith("/"):
        return Divide(int(t[1:]))
    if "->" in t:
        a, b = t.split("->", 1)
        return Replace(int(a), int(b))
    return Append(int(t))


def reachable(ops: list[Operation], max_presses: int) -> set[int]:
    seen = {0}
    frontier = {0}              # BFS
    for _ in range(max_presses):
        nxt = []
        for val in frontier:
            for op in ops:
                v = op(val)
                if v not in seen:
                    seen.add(v)
                    nxt.append(v)
        frontier = nxt
        if not frontier:
            break
    return seen


if __name__ == "__main__":
    with open(sys.argv[1], "r") as f:
        data = f.readline().split()
    ops = [parse(s) for s in data]
    result = reachable(ops, max_presses=3)
    print(sum(result))
