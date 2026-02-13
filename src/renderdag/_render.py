from __future__ import annotations

import enum
from dataclasses import dataclass, field
from typing import Optional

from ._column import (
    BLOCKED,
    EMPTY,
    Column,
    columns_find,
    columns_find_empty,
    columns_first_empty,
    columns_new_empty,
    columns_reset,
)
from ._column import Ancestor as ColumnAncestor
from ._column import Parent as ColumnParent


class AncestorType:
    __slots__ = ()

    def id(self) -> object | None:
        raise NotImplementedError

    def is_direct(self) -> bool:
        raise NotImplementedError

    def to_link_line(self, direct: LinkLine, indirect: LinkLine) -> LinkLine:
        return direct if self.is_direct() else indirect

    def to_column(self) -> Column:
        raise NotImplementedError


class AncestorAncestor(AncestorType):
    __slots__ = ("node",)

    def __init__(self, node: object) -> None:
        self.node = node

    def id(self) -> object | None:
        return self.node

    def is_direct(self) -> bool:
        return False

    def to_column(self) -> Column:
        return ColumnAncestor(self.node)

    def __repr__(self) -> str:
        return f"Ancestor.ancestor({self.node!r})"


class AncestorParent(AncestorType):
    __slots__ = ("node",)

    def __init__(self, node: object) -> None:
        self.node = node

    def id(self) -> object | None:
        return self.node

    def is_direct(self) -> bool:
        return True

    def to_column(self) -> Column:
        return ColumnParent(self.node)

    def __repr__(self) -> str:
        return f"Ancestor.parent({self.node!r})"


class AncestorAnonymous(AncestorType):
    __slots__ = ()

    def id(self) -> object | None:
        return None

    def is_direct(self) -> bool:
        return True

    def to_column(self) -> Column:
        return BLOCKED

    def __repr__(self) -> str:
        return "Ancestor.anonymous()"


class Ancestor:
    @staticmethod
    def ancestor(node: object) -> AncestorType:
        return AncestorAncestor(node)

    @staticmethod
    def parent(node: object) -> AncestorType:
        return AncestorParent(node)

    @staticmethod
    def anonymous() -> AncestorType:
        return AncestorAnonymous()


class NodeLine(enum.Enum):
    BLANK = 0
    ANCESTOR = 1
    PARENT = 2
    NODE = 3


class PadLine(enum.Enum):
    BLANK = 0
    ANCESTOR = 1
    PARENT = 2


class LinkLine(enum.IntFlag):
    HORIZ_PARENT = 0b0_0000_0000_0001
    HORIZ_ANCESTOR = 0b0_0000_0000_0010
    VERT_PARENT = 0b0_0000_0000_0100
    VERT_ANCESTOR = 0b0_0000_0000_1000
    LEFT_FORK_PARENT = 0b0_0000_0001_0000
    LEFT_FORK_ANCESTOR = 0b0_0000_0010_0000
    RIGHT_FORK_PARENT = 0b0_0000_0100_0000
    RIGHT_FORK_ANCESTOR = 0b0_0000_1000_0000
    LEFT_MERGE_PARENT = 0b0_0001_0000_0000
    LEFT_MERGE_ANCESTOR = 0b0_0010_0000_0000
    RIGHT_MERGE_PARENT = 0b0_0100_0000_0000
    RIGHT_MERGE_ANCESTOR = 0b0_1000_0000_0000
    CHILD = 0b1_0000_0000_0000

    HORIZONTAL = HORIZ_PARENT | HORIZ_ANCESTOR
    VERTICAL = VERT_PARENT | VERT_ANCESTOR
    LEFT_FORK = LEFT_FORK_PARENT | LEFT_FORK_ANCESTOR
    RIGHT_FORK = RIGHT_FORK_PARENT | RIGHT_FORK_ANCESTOR
    LEFT_MERGE = LEFT_MERGE_PARENT | LEFT_MERGE_ANCESTOR
    RIGHT_MERGE = RIGHT_MERGE_PARENT | RIGHT_MERGE_ANCESTOR
    ANY_MERGE = LEFT_MERGE | RIGHT_MERGE
    ANY_FORK = LEFT_FORK | RIGHT_FORK
    ANY_FORK_OR_MERGE = ANY_MERGE | ANY_FORK

    def intersects(self, other: LinkLine) -> bool:
        return bool(self & other)


def _empty_link_line() -> LinkLine:
    return LinkLine(0)


def _column_to_node_line(col: Column) -> NodeLine:
    if isinstance(col, ColumnAncestor):
        return NodeLine.ANCESTOR
    if isinstance(col, ColumnParent):
        return NodeLine.PARENT
    return NodeLine.BLANK


def _column_to_link_line(col: Column) -> LinkLine:
    if isinstance(col, ColumnAncestor):
        return LinkLine.VERT_ANCESTOR
    if isinstance(col, ColumnParent):
        return LinkLine.VERT_PARENT
    return _empty_link_line()


def _column_to_pad_line(col: Column) -> PadLine:
    if isinstance(col, ColumnAncestor):
        return PadLine.ANCESTOR
    if isinstance(col, ColumnParent):
        return PadLine.PARENT
    return PadLine.BLANK


@dataclass
class _AncestorColumnBounds:
    target: int
    min_ancestor: int
    min_parent: int
    max_parent: int
    max_ancestor: int

    @staticmethod
    def from_columns(
        columns: dict[int, AncestorType], target: int
    ) -> Optional[_AncestorColumnBounds]:
        if not columns:
            return None
        sorted_keys = sorted(columns.keys())
        min_ancestor = min(sorted_keys[0], target)
        max_ancestor = max(sorted_keys[-1], target)

        direct_keys = [k for k in sorted_keys if columns[k].is_direct()]
        min_parent = min(direct_keys[0], target) if direct_keys else target
        max_parent = max(direct_keys[-1], target) if direct_keys else target

        return _AncestorColumnBounds(
            target=target,
            min_ancestor=min_ancestor,
            min_parent=min_parent,
            max_parent=max_parent,
            max_ancestor=max_ancestor,
        )

    def range(self) -> range:
        if self.min_ancestor < self.max_ancestor:
            return range(self.min_ancestor + 1, self.max_ancestor)
        return range(0, 0)

    def horizontal_line(self, index: int) -> LinkLine:
        if index == self.target:
            return _empty_link_line()
        elif index > self.min_parent and index < self.max_parent:
            return LinkLine.HORIZ_PARENT
        elif index > self.min_ancestor and index < self.max_ancestor:
            return LinkLine.HORIZ_ANCESTOR
        else:
            return _empty_link_line()


@dataclass
class GraphRow:
    node: object
    glyph: str
    message: str
    merge: bool
    node_line: list[NodeLine]
    link_line: list[LinkLine] | None
    term_line: list[bool] | None
    pad_lines: list[PadLine]


class GraphRowRenderer:
    def __init__(self) -> None:
        self._columns: list[Column] = []

    def width(
        self,
        node: object | None = None,
        parents: list[AncestorType] | None = None,
    ) -> int:
        width = len(self._columns)
        empty_columns = sum(1 for c in self._columns if c == EMPTY)
        if node is not None:
            if columns_find(self._columns, node) is None:
                if empty_columns == 0:
                    width += 1
                else:
                    empty_columns = max(0, empty_columns - 1)
        if parents is not None:
            unallocated = 0
            for p in parents:
                pid = p.id()
                if pid is None or columns_find(self._columns, pid) is None:
                    unallocated += 1
            unallocated = max(0, unallocated - empty_columns)
            width += max(0, unallocated - 1)
        return width

    def reserve(self, node: object) -> None:
        from ._column import Reserved

        if columns_find(self._columns, node) is None:
            idx = columns_first_empty(self._columns)
            if idx is not None:
                self._columns[idx] = Reserved(node)
            else:
                self._columns.append(Reserved(node))

    def next_row(
        self,
        node: object,
        parents: list[AncestorType],
        glyph: str,
        message: str,
    ) -> GraphRow:
        column = columns_find(self._columns, node)
        if column is None:
            column = columns_first_empty(self._columns)
            if column is None:
                column = columns_new_empty(self._columns)
        self._columns[column] = EMPTY

        merge = len(parents) > 1

        node_line = [_column_to_node_line(c) for c in self._columns]
        node_line[column] = NodeLine.NODE

        link_line = [_column_to_link_line(c) for c in self._columns]
        need_link_line = False

        term_line = [False] * len(self._columns)
        need_term_line = False

        pad_lines_list = [_column_to_pad_line(c) for c in self._columns]

        parent_columns: dict[int, AncestorType] = {}
        for p in parents:
            pid = p.id()
            if pid is not None:
                idx = columns_find(self._columns, pid)
                if idx is not None:
                    self._columns[idx] = self._columns[idx].merge(p.to_column())
                    parent_columns[idx] = p
                    continue

            idx = columns_find_empty(self._columns, column)
            if idx is not None:
                self._columns[idx] = self._columns[idx].merge(p.to_column())
                parent_columns[idx] = p
                continue

            parent_columns[len(self._columns)] = p
            node_line.append(NodeLine.BLANK)
            pad_lines_list.append(PadLine.BLANK)
            link_line.append(_empty_link_line())
            term_line.append(False)
            self._columns.append(p.to_column())

        for i, p in parent_columns.items():
            if p.id() is None:
                term_line[i] = True
                need_term_line = True

        if len(parents) == 1:
            sorted_pc = sorted(parent_columns.items())
            if sorted_pc:
                parent_column, _ = sorted_pc[0]
                if parent_column > column:
                    self._columns[column], self._columns[parent_column] = (
                        self._columns[parent_column],
                        self._columns[column],
                    )
                    parent = parent_columns.pop(parent_column)
                    parent_columns[column] = parent

                    was_direct = bool(
                        link_line[parent_column] & LinkLine.VERT_PARENT
                    )
                    link_line[column] |= (
                        LinkLine.RIGHT_FORK_PARENT
                        if was_direct
                        else LinkLine.RIGHT_FORK_ANCESTOR
                    )
                    for i in range(column + 1, parent_column):
                        link_line[i] |= (
                            LinkLine.HORIZ_PARENT
                            if was_direct
                            else LinkLine.HORIZ_ANCESTOR
                        )
                    link_line[parent_column] = (
                        LinkLine.LEFT_MERGE_PARENT
                        if was_direct
                        else LinkLine.LEFT_MERGE_ANCESTOR
                    )
                    need_link_line = True
                    pad_lines_list[parent_column] = PadLine.BLANK

        bounds = _AncestorColumnBounds.from_columns(parent_columns, column)
        if bounds is not None:
            for i in bounds.range():
                link_line[i] |= bounds.horizontal_line(i)
                need_link_line = True

            if bounds.max_parent > column:
                link_line[column] |= LinkLine.RIGHT_MERGE_PARENT
                need_link_line = True
            elif bounds.max_ancestor > column:
                link_line[column] |= LinkLine.RIGHT_MERGE_ANCESTOR
                need_link_line = True

            if bounds.min_parent < column:
                link_line[column] |= LinkLine.LEFT_MERGE_PARENT
                need_link_line = True
            elif bounds.min_ancestor < column:
                link_line[column] |= LinkLine.LEFT_MERGE_ANCESTOR
                need_link_line = True

            for i in sorted(parent_columns.keys()):
                p = parent_columns[i]
                pad_lines_list[i] = _column_to_pad_line(self._columns[i])
                if i < column:
                    link_line[i] |= p.to_link_line(
                        LinkLine.RIGHT_FORK_PARENT, LinkLine.RIGHT_FORK_ANCESTOR
                    )
                elif i == column:
                    link_line[i] |= LinkLine.CHILD | p.to_link_line(
                        LinkLine.VERT_PARENT, LinkLine.VERT_ANCESTOR
                    )
                else:
                    link_line[i] |= p.to_link_line(
                        LinkLine.LEFT_FORK_PARENT, LinkLine.LEFT_FORK_ANCESTOR
                    )

        columns_reset(self._columns)

        return GraphRow(
            node=node,
            glyph=glyph,
            message=message,
            merge=merge,
            node_line=node_line,
            link_line=link_line if need_link_line else None,
            term_line=term_line if need_term_line else None,
            pad_lines=pad_lines_list,
        )

    def output(self) -> "OutputRendererBuilder":
        from ._output import OutputRendererBuilder

        return OutputRendererBuilder(self)
