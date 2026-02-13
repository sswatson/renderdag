"""Test utilities ported from sapling-renderdag test_utils.rs."""
from __future__ import annotations

import unicodedata

from renderdag import Ancestor, AncestorType, GraphRowRenderer

from ._drawdag import parse
from ._fixtures import TestFixture


class _MiniDag:
    def __init__(self, parents: dict[str, set[str]]) -> None:
        self.parents = parents
        self.name_to_rev: dict[str, int] = {}
        self.rev_to_name: list[str] = []

    @classmethod
    def from_drawdag(cls, ascii_text: str) -> _MiniDag:
        return cls(parse(ascii_text))

    def assign_rev(self, name: str) -> int:
        if name in self.name_to_rev:
            return self.name_to_rev[name]
        if name in self.parents:
            for p in sorted(self.parents[name]):
                self.assign_rev(p)
        rev = len(self.rev_to_name)
        self.rev_to_name.append(name)
        self.name_to_rev[name] = rev
        return rev

    def all_desc(self) -> list[str]:
        result = list(self.rev_to_name)
        result.reverse()
        return result

    def parent_names(self, name: str) -> list[str]:
        if name in self.parents:
            return sorted(self.parents[name])
        return []


def _str_width(s: str) -> int:
    """Calculate display width of a string, accounting for Unicode wide chars."""
    width = 0
    for ch in s:
        cat = unicodedata.east_asian_width(ch)
        if cat in ("W", "F"):
            width += 2
        else:
            width += 1
    return width


def render_string(fixture: TestFixture, renderer: object) -> str:
    return render_string_with_order(fixture, renderer, None)


def render_string_with_order(
    fixture: TestFixture,
    renderer: object,
    order: list[str] | None = None,
) -> str:
    dag = _MiniDag.from_drawdag(fixture.dag)
    for head in fixture.heads:
        dag.assign_rev(head)

    ancestors_set = set(fixture.ancestors)
    missing_set = set(fixture.missing)

    for s in fixture.reserve:
        renderer.reserve(s)  # type: ignore[union-attr]

    messages_map = dict(fixture.messages)

    if order is not None:
        node_iter = order
    else:
        node_iter = dag.all_desc()

    out = ""
    for node in node_iter:
        if node in missing_set:
            continue
        parent_names = dag.parent_names(node)
        parents: list[AncestorType] = []
        for parent in parent_names:
            if parent in missing_set:
                parents.append(Ancestor.anonymous())
            elif (node, parent) in ancestors_set:
                parents.append(Ancestor.ancestor(parent))
            else:
                parents.append(Ancestor.parent(parent))

        message = messages_map.get(node)
        if message is not None:
            full_message = f"{node}\n{message}"
        else:
            full_message = node

        width = renderer.width(node, parents)  # type: ignore[union-attr]
        row = renderer.next_row(node, parents, "o", full_message)  # type: ignore[union-attr]

        # Find the indent of the node name in the output
        row_indent = None
        for line in row.split("\n"):
            offset = line.find(node)
            if offset >= 0:
                row_indent = line[:offset]
                break
        assert row_indent is not None, f"name {node!r} should be in the output"
        assert (
            _str_width(row_indent) == width
        ), f"indent {row_indent!r} for row for {node} is the wrong width (got {_str_width(row_indent)}, expected {width})"

        out += row

    formatted = "\n" + "\n".join(
        ("            " + line).rstrip() for line in out.rstrip().split("\n")
    )
    return formatted
