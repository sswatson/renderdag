"""Port of Meta's drawdag ASCII DAG parser.

Parses ASCII art DAG diagrams into parent-child relationships.
"""
from __future__ import annotations

import enum
from collections import defaultdict


class Direction(enum.Enum):
    BOTTOM_TOP = 0
    LEFT_RIGHT = 1


def _is_name(ch: str, direction: Direction) -> bool:
    if ch == "." and direction == Direction.BOTTOM_TOP:
        return True
    return ch.isalnum() or ch in ",()_'\""


def _str_succ(s: str) -> str:
    """String successor by incrementing characters.

    Similar to Ruby's String#succ, except if all characters are
    non-alphanumeric, this function appends '1' to the end.
    """
    chars = list(s)

    # Find the rightmost alphanumeric character
    index = None
    for i in range(len(chars) - 1, -1, -1):
        if _char_range(chars[i]) is not None:
            index = i
            break

    if index is None:
        return s + "1"

    carry = "1"
    for i in range(index, -1, -1):
        ch = chars[i]
        cr = _char_range(ch)
        if cr is None:
            chars.insert(i + 1, carry)
            break
        carry = _carry_char(cr)
        start, end = _range_bounds(cr)
        if ch == end:
            chars[i] = start
            if i == 0:
                chars.insert(0, _carry_char(cr))
        else:
            chars[i] = chr(ord(ch) + 1)
            break

    return "".join(chars)


def _char_range(ch: str) -> str | None:
    """Return 'd' for digit, 'l' for lower, 'u' for upper, or None."""
    if "0" <= ch <= "9":
        return "d"
    if "a" <= ch <= "z":
        return "l"
    if "A" <= ch <= "Z":
        return "u"
    return None


def _range_bounds(cr: str) -> tuple[str, str]:
    if cr == "d":
        return ("0", "9")
    if cr == "l":
        return ("a", "z")
    return ("A", "Z")


def _carry_char(cr: str) -> str:
    if cr == "d":
        return "1"
    if cr == "l":
        return "a"
    return "A"


def parse(text: str) -> dict[str, set[str]]:
    """Parse an ASCII DAG. Return a map from names to their parent sets.

    Direction is auto-detected: if '|' or ':' is present, BottomTop;
    otherwise LeftRight.
    """
    # Detect direction
    if any(c in text for c in "|:"):
        direction = Direction.BOTTOM_TOP
    else:
        direction = Direction.LEFT_RIGHT

    lines = [list(line) for line in text.split("\n")]

    def get(y: int, x: int) -> str:
        if y < 0 or x < 0:
            return " "
        if y >= len(lines):
            return " "
        if x >= len(lines[y]):
            return " "
        return lines[y][x]

    def get_name(y: int, x: int) -> str:
        left_part: list[str] = []
        for xi in range(x - 1, -1, -1):
            ch = get(y, xi)
            if _is_name(ch, direction):
                left_part.append(ch)
            else:
                break
        left_part.reverse()
        right_part: list[str] = []
        for xi in range(x, 10000):
            ch = get(y, xi)
            if _is_name(ch, direction):
                right_part.append(ch)
            else:
                break
        return "".join(left_part) + "".join(right_part)

    def get_parents(y: int, x: int) -> list[tuple[str, bool]]:
        parents: list[tuple[str, bool]] = []
        visited: set[tuple[int, int, str, bool]] = set()
        to_visit: list[tuple[int, int, str, bool]] = []

        def make_state(sy: int, sx: int, expected: str, is_range: bool) -> tuple[int, int, str, bool]:
            return (sy, sx, expected, is_range)

        def visit(state: tuple[int, int, str, bool]) -> None:
            if state in visited:
                return
            visited.add(state)
            sy, sx, expected, is_range = state
            ch = get(sy, sx)
            if _is_name(ch, direction) and "t" in expected:
                parents.append((get_name(sy, sx), is_range))
                return
            if ch not in expected:
                return

            is_range_new = is_range or ch == ":" or ch == "."

            if direction == Direction.BOTTOM_TOP:
                if ch in "|:":
                    to_visit.append(make_state(sy + 1, sx - 1, "/", is_range_new))
                    to_visit.append(make_state(sy + 1, sx, ":|/\\t", is_range_new))
                    to_visit.append(make_state(sy + 1, sx + 1, "\\", is_range_new))
                elif ch == "\\":
                    to_visit.append(make_state(sy + 1, sx + 1, ":|\\t", is_range_new))
                    to_visit.append(make_state(sy + 1, sx, ":|t", is_range_new))
                elif ch == "/":
                    to_visit.append(make_state(sy + 1, sx - 1, ":|/t", is_range_new))
                    to_visit.append(make_state(sy + 1, sx, ":|t", is_range_new))
            else:
                if ch in "-.":
                    to_visit.append(make_state(sy - 1, sx - 1, "\\", is_range_new))
                    to_visit.append(make_state(sy, sx - 1, ".-/\\t", is_range_new))
                    to_visit.append(make_state(sy + 1, sx - 1, "/", is_range_new))
                elif ch == "\\":
                    to_visit.append(make_state(sy - 1, sx - 1, ".-\\t", is_range_new))
                    to_visit.append(make_state(sy, sx - 1, ".-t", is_range_new))
                elif ch == "/":
                    to_visit.append(make_state(sy + 1, sx - 1, ".-/t", is_range_new))
                    to_visit.append(make_state(sy, sx - 1, ".-t", is_range_new))

        # Initial states
        if direction == Direction.BOTTOM_TOP:
            initial = [
                make_state(y + 1, x - 1, "/", False),
                make_state(y + 1, x, "|:", False),
                make_state(y + 1, x + 1, "\\", False),
            ]
        else:
            initial = [
                make_state(y - 1, x - 1, "\\", False),
                make_state(y, x - 1, "-.", False),
                make_state(y + 1, x - 1, "/", False),
            ]

        for st in initial:
            sy, sx, expected, _ = st
            if get(sy, sx) in expected:
                to_visit.append(st)

        while to_visit:
            state = to_visit.pop()
            visit(state)

        return parents

    edges: dict[str, set[str]] = defaultdict(set)
    for y in range(len(lines)):
        for x in range(len(lines[y])):
            ch = get(y, x)
            if _is_name(ch, direction):
                name = get_name(y, x)
                if name not in edges:
                    edges[name] = set()
                for parent, is_range in get_parents(y, x):
                    if not is_range:
                        edges[name].add(parent)
                    else:
                        # Insert chain: name -> ... -> parent
                        assert (
                            len(parent) < len(name)
                            or (len(parent) == len(name) and parent < name)
                        ), f"empty range: {parent!r} to {name!r}"

                        current = parent
                        while True:
                            nxt = _str_succ(current)
                            if nxt not in edges:
                                edges[nxt] = set()
                            edges[nxt].add(current)
                            if nxt == name:
                                break
                            assert (
                                len(nxt) < len(name)
                                or (len(nxt) == len(name) and nxt < name)
                            ), f"mismatched range endpoints: {parent!r} to {name!r}"
                            current = nxt

    return dict(edges)
