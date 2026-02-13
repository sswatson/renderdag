"""Test fixtures ported from sapling-renderdag test_fixtures.rs."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TestFixture:
    dag: str
    messages: list[tuple[str, str]] = field(default_factory=list)
    heads: list[str] = field(default_factory=list)
    reserve: list[str] = field(default_factory=list)
    ancestors: list[tuple[str, str]] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)


BASIC = TestFixture(
    dag="A-B-C",
    heads=["C"],
)

BRANCHES_AND_MERGES = TestFixture(
    dag=r"""
                      T /---------------N--O---\           T
                     / /                        \           \
               /----E-F-\    /-------L--M--------P--\     S--U---\
            A-B-C-D------G--H--I--J--K---------------Q--R---------V--W
                                   \--N
    """,
    heads=["W"],
)

OCTOPUS_BRANCH_AND_MERGE = TestFixture(
    dag=r"""
                        /-----\
                       /       \
                      D /--C--\ I
                     / /---D---\ \
                    A-B----E----H-J
                       \---F---/ /
                        \--G--/ F
    """,
    heads=["J"],
)

RESERVED_COLUMN = TestFixture(
    dag=r"""
                   A-B-C-F-G----\
                    D-E-/   \-W  \-X-Y-Z
    """,
    heads=["W", "Z"],
    reserve=["G"],
)

ANCESTORS = TestFixture(
    dag=r"""
                   A----B-D-----E----------F-\
                    \-C--/       \-W  \-X     \-Y-Z
    """,
    heads=["W", "X", "Z"],
    reserve=["F"],
    ancestors=[("C", "A"), ("D", "C"), ("E", "D"), ("F", "E")],
)

SPLIT_PARENTS = TestFixture(
    dag=r"""
                    /-B-\     A-\
                   A     D-E  B--E
                    \-C-/     C-/
    """,
    heads=["E"],
    reserve=["B", "D", "C"],
    ancestors=[("E", "A"), ("E", "B")],
)

TERMINATIONS = TestFixture(
    dag=r"""
                   A-B-C  D-E-\
                            F---I--J
                        X-D-H-/  \-K
    """,
    heads=["C", "J", "K"],
    reserve=["E"],
    ancestors=[("B", "A")],
    missing=["A", "F", "X"],
)

LONG_MESSAGE = "long message 1\nlong message 2\nlong message 3\n\n"
VERY_LONG_MESSAGE = (
    "very long message 1\nvery long message 2\nvery long message 3\n\n"
    "very long message 4\nvery long message 5\nvery long message 6\n\n"
)

LONG_MESSAGES = TestFixture(
    dag=r"""
                         Y-\
                  Z-A-B-D-E-F
                       \-C-/
    """,
    messages=[
        ("A", LONG_MESSAGE),
        ("C", LONG_MESSAGE),
        ("F", VERY_LONG_MESSAGE),
    ],
    heads=["F"],
    missing=["Y", "Z"],
)

ORDERS1 = TestFixture(
    dag=r"""
                    K
                   /|
                  F J
                 / /|
                | E I
                |/ /|
                | D H
                |/ /|
                | C G
                |/ /|
                | B Z
                |/
                A
    """,
    heads=["K"],
)

# Unlike ORDERS1, the first-parent branch (KFEDCBA) is the longest path.
ORDERS2 = TestFixture(
    dag=r"""
                    K
                   /|
                  J F
                 / /|
                | I E
                |/ /|
                | H D
                |/ /|
                | G C
                |/ /|
                | B Z
                |/
                A
    """,
    heads=["K"],
)
