from __future__ import annotations

from dataclasses import dataclass
from typing import Hashable, TypeVar

N = TypeVar("N", bound=Hashable)


class Column:
    __slots__ = ()

    def matches(self, n: object) -> bool:
        return False

    def variant(self) -> int:
        raise NotImplementedError

    def merge(self, other: Column) -> Column:
        if other.variant() > self.variant():
            return other
        return self

    def reset(self) -> Column:
        return self

    def clone(self) -> Column:
        return self


class _Empty(Column):
    __slots__ = ()

    def variant(self) -> int:
        return 0

    def __eq__(self, other: object) -> bool:
        return isinstance(other, _Empty)

    def __repr__(self) -> str:
        return "EMPTY"


class _Blocked(Column):
    __slots__ = ()

    def variant(self) -> int:
        return 1

    def reset(self) -> Column:
        return EMPTY

    def __eq__(self, other: object) -> bool:
        return isinstance(other, _Blocked)

    def __repr__(self) -> str:
        return "BLOCKED"


EMPTY = _Empty()
BLOCKED = _Blocked()


@dataclass(slots=True)
class Reserved(Column):
    node: object

    def matches(self, n: object) -> bool:
        return self.node == n

    def variant(self) -> int:
        return 2

    def clone(self) -> Column:
        return Reserved(self.node)


@dataclass(slots=True)
class Ancestor(Column):
    node: object

    def matches(self, n: object) -> bool:
        return self.node == n

    def variant(self) -> int:
        return 3

    def clone(self) -> Column:
        return Ancestor(self.node)


@dataclass(slots=True)
class Parent(Column):
    node: object

    def matches(self, n: object) -> bool:
        return self.node == n

    def variant(self) -> int:
        return 4

    def clone(self) -> Column:
        return Parent(self.node)


def columns_find(columns: list[Column], node: object) -> int | None:
    for i, col in enumerate(columns):
        if col.matches(node):
            return i
    return None


def columns_find_empty(columns: list[Column], index: int) -> int | None:
    if index < len(columns) and columns[index] == EMPTY:
        return index
    return columns_first_empty(columns)


def columns_first_empty(columns: list[Column]) -> int | None:
    for i, col in enumerate(columns):
        if col == EMPTY:
            return i
    return None


def columns_new_empty(columns: list[Column]) -> int:
    columns.append(EMPTY)
    return len(columns) - 1


def columns_reset(columns: list[Column]) -> None:
    for i in range(len(columns)):
        columns[i] = columns[i].reset()
    while columns and columns[-1] == EMPTY:
        columns.pop()
