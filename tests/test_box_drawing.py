from renderdag import GraphRowRenderer

from . import _fixtures as fixtures
from ._utils import render_string, render_string_with_order


def _render(fixture: fixtures.TestFixture) -> str:
    renderer = GraphRowRenderer().output().build_box_drawing()
    return render_string(fixture, renderer)


def test_basic():
    assert (
        _render(fixtures.BASIC)
        == "\n"
        "            o  C\n"
        "            \u2502\n"
        "            o  B\n"
        "            \u2502\n"
        "            o  A"
    )


def test_branches_and_merges():
    assert (
        _render(fixtures.BRANCHES_AND_MERGES)
        == "\n"
        "            o  W\n"
        "            \u2502\n"
        "            o    V\n"
        "            \u251c\u2500\u256e\n"
        "            \u2502 o    U\n"
        "            \u2502 \u251c\u2500\u256e\n"
        "            \u2502 \u2502 o  T\n"
        "            \u2502 \u2502 \u2502\n"
        "            \u2502 o \u2502  S\n"
        "            \u2502   \u2502\n"
        "            o   \u2502  R\n"
        "            \u2502   \u2502\n"
        "            o   \u2502  Q\n"
        "            \u251c\u2500\u256e \u2502\n"
        "            \u2502 o \u2502    P\n"
        "            \u2502 \u251c\u2500\u2500\u2500\u256e\n"
        "            \u2502 \u2502 \u2502 o  O\n"
        "            \u2502 \u2502 \u2502 \u2502\n"
        "            \u2502 \u2502 \u2502 o    N\n"
        "            \u2502 \u2502 \u2502 \u251c\u2500\u256e\n"
        "            \u2502 o \u2502 \u2502 \u2502  M\n"
        "            \u2502 \u2502 \u2502 \u2502 \u2502\n"
        "            \u2502 o \u2502 \u2502 \u2502  L\n"
        "            \u2502 \u2502 \u2502 \u2502 \u2502\n"
        "            o \u2502 \u2502 \u2502 \u2502  K\n"
        "            \u251c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u256f\n"
        "            o \u2502 \u2502 \u2502  J\n"
        "            \u2502 \u2502 \u2502 \u2502\n"
        "            o \u2502 \u2502 \u2502  I\n"
        "            \u251c\u2500\u256f \u2502 \u2502\n"
        "            o   \u2502 \u2502  H\n"
        "            \u2502   \u2502 \u2502\n"
        "            o   \u2502 \u2502  G\n"
        "            \u251c\u2500\u2500\u2500\u2500\u2500\u256e\n"
        "            \u2502   \u2502 o  F\n"
        "            \u2502   \u251c\u2500\u256f\n"
        "            \u2502   o  E\n"
        "            \u2502   \u2502\n"
        "            o   \u2502  D\n"
        "            \u2502   \u2502\n"
        "            o   \u2502  C\n"
        "            \u251c\u2500\u2500\u2500\u256f\n"
        "            o  B\n"
        "            \u2502\n"
        "            o  A"
    )


def test_octopus_branch_and_merge():
    assert (
        _render(fixtures.OCTOPUS_BRANCH_AND_MERGE)
        == "\n"
        "            o      J\n"
        "            \u251c\u2500\u252c\u2500\u256e\n"
        "            \u2502 \u2502 o  I\n"
        "            \u2502 \u2502 \u2502\n"
        "            \u2502 o \u2502      H\n"
        "            \u256d\u2500\u253c\u2500\u252c\u2500\u252c\u2500\u256e\n"
        "            \u2502 \u2502 \u2502 \u2502 o  G\n"
        "            \u2502 \u2502 \u2502 \u2502 \u2502\n"
        "            \u2502 \u2502 \u2502 o \u2502  E\n"
        "            \u2502 \u2502 \u2502 \u251c\u2500\u256f\n"
        "            \u2502 \u2502 o \u2502  D\n"
        "            \u2502 \u2502 \u251c\u2500\u256e\n"
        "            \u2502 o \u2502 \u2502  C\n"
        "            \u2502 \u251c\u2500\u2500\u2500\u256f\n"
        "            o \u2502 \u2502  F\n"
        "            \u251c\u2500\u256f \u2502\n"
        "            o   \u2502  B\n"
        "            \u251c\u2500\u2500\u2500\u256f\n"
        "            o  A"
    )


def test_reserved_column():
    assert (
        _render(fixtures.RESERVED_COLUMN)
        == "\n"
        "              o  Z\n"
        "              \u2502\n"
        "              o  Y\n"
        "              \u2502\n"
        "              o  X\n"
        "            \u256d\u2500\u256f\n"
        "            \u2502 o  W\n"
        "            \u251c\u2500\u256f\n"
        "            o  G\n"
        "            \u2502\n"
        "            o    F\n"
        "            \u251c\u2500\u256e\n"
        "            \u2502 o  E\n"
        "            \u2502 \u2502\n"
        "            \u2502 o  D\n"
        "            \u2502\n"
        "            o  C\n"
        "            \u2502\n"
        "            o  B\n"
        "            \u2502\n"
        "            o  A"
    )


def test_ancestors():
    assert (
        _render(fixtures.ANCESTORS)
        == "\n"
        "              o  Z\n"
        "              \u2502\n"
        "              o  Y\n"
        "            \u256d\u2500\u256f\n"
        "            o  F\n"
        "            \u2577\n"
        "            \u2577 o  X\n"
        "            \u256d\u2500\u256f\n"
        "            \u2502 o  W\n"
        "            \u251c\u2500\u256f\n"
        "            o  E\n"
        "            \u2577\n"
        "            o    D\n"
        "            \u251c\u2500\u256e\n"
        "            \u2502 o  C\n"
        "            \u2502 \u2577\n"
        "            o \u2577  B\n"
        "            \u251c\u2500\u256f\n"
        "            o  A"
    )


def test_split_parents():
    assert (
        _render(fixtures.SPLIT_PARENTS)
        == "\n"
        "                  o  E\n"
        "            \u256d\u2500\u252c\u2500\u252c\u2500\u2524\n"
        "            \u2577 o \u2502 \u2577  D\n"
        "            \u256d\u2500\u2534\u2500\u256e \u2577\n"
        "            \u2502   o \u2577  C\n"
        "            \u2502   \u251c\u2500\u256f\n"
        "            o   \u2502  B\n"
        "            \u251c\u2500\u2500\u2500\u256f\n"
        "            o  A"
    )


def test_terminations():
    assert (
        _render(fixtures.TERMINATIONS)
        == "\n"
        "              o  K\n"
        "              \u2502\n"
        "              \u2502 o  J\n"
        "              \u251c\u2500\u256f\n"
        "              o    I\n"
        "            \u256d\u2500\u253c\u2500\u256e\n"
        "            \u2502 \u2502 \u2502\n"
        "            \u2502 ~ \u2502\n"
        "            \u2502   \u2502\n"
        "            \u2502   o  H\n"
        "            \u2502   \u2502\n"
        "            o   \u2502  E\n"
        "            \u251c\u2500\u2500\u2500\u256f\n"
        "            o  D\n"
        "            \u2502\n"
        "            ~\n"
        "\n"
        "            o  C\n"
        "            \u2502\n"
        "            o  B\n"
        "            \u2502\n"
        "            ~"
    )


def test_long_messages():
    assert (
        _render(fixtures.LONG_MESSAGES)
        == "\n"
        "            o      F\n"
        "            \u251c\u2500\u252c\u2500\u256e  very long message 1\n"
        "            \u2502 \u2502 \u2502  very long message 2\n"
        "            \u2502 \u2502 ~  very long message 3\n"
        "            \u2502 \u2502\n"
        "            \u2502 \u2502    very long message 4\n"
        "            \u2502 \u2502    very long message 5\n"
        "            \u2502 \u2502    very long message 6\n"
        "            \u2502 \u2502\n"
        "            \u2502 o  E\n"
        "            \u2502 \u2502\n"
        "            \u2502 o  D\n"
        "            \u2502 \u2502\n"
        "            o \u2502  C\n"
        "            \u251c\u2500\u256f  long message 1\n"
        "            \u2502    long message 2\n"
        "            \u2502    long message 3\n"
        "            \u2502\n"
        "            o  B\n"
        "            \u2502\n"
        "            o  A\n"
        "            \u2502  long message 1\n"
        "            ~  long message 2\n"
        "               long message 3"
    )


def test_different_orders_1():
    order = list("KJIHGFEDCBZA")
    renderer = GraphRowRenderer().output().build_box_drawing()
    assert (
        render_string_with_order(fixtures.ORDERS1, renderer, order)
        == "\n"
        "            o    K\n"
        "            \u251c\u2500\u256e\n"
        "            \u2502 o    J\n"
        "            \u2502 \u251c\u2500\u256e\n"
        "            \u2502 \u2502 o    I\n"
        "            \u2502 \u2502 \u251c\u2500\u256e\n"
        "            \u2502 \u2502 \u2502 o    H\n"
        "            \u2502 \u2502 \u2502 \u251c\u2500\u256e\n"
        "            \u2502 \u2502 \u2502 \u2502 o    G\n"
        "            \u2502 \u2502 \u2502 \u2502 \u251c\u2500\u256e\n"
        "            o \u2502 \u2502 \u2502 \u2502 \u2502  F\n"
        "            \u2502 \u2502 \u2502 \u2502 \u2502 \u2502\n"
        "            \u2502 o \u2502 \u2502 \u2502 \u2502  E\n"
        "            \u251c\u2500\u256f \u2502 \u2502 \u2502 \u2502\n"
        "            \u2502   o \u2502 \u2502 \u2502  D\n"
        "            \u251c\u2500\u2500\u2500\u256f \u2502 \u2502 \u2502\n"
        "            \u2502     o \u2502 \u2502  C\n"
        "            \u251c\u2500\u2500\u2500\u2500\u2500\u256f \u2502 \u2502\n"
        "            \u2502       o \u2502  B\n"
        "            \u251c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u256f \u2502\n"
        "            \u2502         o  Z\n"
        "            \u2502\n"
        "            o  A"
    )


def test_different_orders_2():
    order = list("KJIHGZBCDEFA")
    renderer = GraphRowRenderer().output().build_box_drawing()
    assert (
        render_string_with_order(fixtures.ORDERS1, renderer, order)
        == "\n"
        "            o    K\n"
        "            \u251c\u2500\u256e\n"
        "            \u2502 o    J\n"
        "            \u2502 \u251c\u2500\u256e\n"
        "            \u2502 \u2502 o    I\n"
        "            \u2502 \u2502 \u251c\u2500\u256e\n"
        "            \u2502 \u2502 \u2502 o    H\n"
        "            \u2502 \u2502 \u2502 \u251c\u2500\u256e\n"
        "            \u2502 \u2502 \u2502 \u2502 o    G\n"
        "            \u2502 \u2502 \u2502 \u2502 \u251c\u2500\u256e\n"
        "            \u2502 \u2502 \u2502 \u2502 \u2502 o  Z\n"
        "            \u2502 \u2502 \u2502 \u2502 \u2502\n"
        "            \u2502 \u2502 \u2502 \u2502 o  B\n"
        "            \u2502 \u2502 \u2502 \u2502 \u2502\n"
        "            \u2502 \u2502 \u2502 o \u2502  C\n"
        "            \u2502 \u2502 \u2502 \u251c\u2500\u256f\n"
        "            \u2502 \u2502 o \u2502  D\n"
        "            \u2502 \u2502 \u251c\u2500\u256f\n"
        "            \u2502 o \u2502  E\n"
        "            \u2502 \u251c\u2500\u256f\n"
        "            o \u2502  F\n"
        "            \u251c\u2500\u256f\n"
        "            o  A"
    )


def test_different_orders_orders2():
    assert (
        _render(fixtures.ORDERS2)
        == "\n"
        "            o    K\n"
        "            \u251c\u2500\u256e\n"
        "            \u2502 o  J\n"
        "            \u2502 \u2502\n"
        "            o \u2502    F\n"
        "            \u251c\u2500\u2500\u2500\u256e\n"
        "            \u2502 \u2502 o  I\n"
        "            \u2502 \u251c\u2500\u256f\n"
        "            o \u2502    E\n"
        "            \u251c\u2500\u2500\u2500\u256e\n"
        "            \u2502 \u2502 o  H\n"
        "            \u2502 \u251c\u2500\u256f\n"
        "            o \u2502    D\n"
        "            \u251c\u2500\u2500\u2500\u256e\n"
        "            \u2502 \u2502 o  G\n"
        "            \u2502 \u251c\u2500\u256f\n"
        "            o \u2502    C\n"
        "            \u251c\u2500\u2500\u2500\u256e\n"
        "            \u2502 \u2502 o  Z\n"
        "            \u2502 \u2502\n"
        "            o \u2502  B\n"
        "            \u251c\u2500\u256f\n"
        "            o  A"
    )


def test_different_orders_mapped():
    order = list("KFJEIDHCGZBA")
    renderer = GraphRowRenderer().output().build_box_drawing()
    assert (
        render_string_with_order(fixtures.ORDERS1, renderer, order)
        == "\n"
        "            o    K\n"
        "            \u251c\u2500\u256e\n"
        "            o \u2502  F\n"
        "            \u2502 \u2502\n"
        "            \u2502 o    J\n"
        "            \u2502 \u251c\u2500\u256e\n"
        "            \u2502 o \u2502  E\n"
        "            \u251c\u2500\u256f \u2502\n"
        "            \u2502   o  I\n"
        "            \u2502 \u256d\u2500\u2524\n"
        "            \u2502 \u2502 o  D\n"
        "            \u251c\u2500\u2500\u2500\u256f\n"
        "            \u2502 o    H\n"
        "            \u2502 \u251c\u2500\u256e\n"
        "            \u2502 o \u2502  C\n"
        "            \u251c\u2500\u256f \u2502\n"
        "            \u2502   o  G\n"
        "            \u2502 \u256d\u2500\u2524\n"
        "            \u2502 o \u2502  Z\n"
        "            \u2502   \u2502\n"
        "            \u2502   o  B\n"
        "            \u251c\u2500\u2500\u2500\u256f\n"
        "            o  A"
    )
