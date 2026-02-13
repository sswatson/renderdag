from __future__ import annotations

from ._output import OutputRendererOptions
from ._pad import pad_lines
from ._render import (
    AncestorType,
    GraphRow,
    GraphRowRenderer,
    LinkLine,
    NodeLine,
    PadLine,
)

SPACE = 0
HORIZONTAL = 1
PARENT = 2
ANCESTOR = 3
MERGE_LEFT = 4
MERGE_RIGHT = 5
MERGE_BOTH = 6
FORK_LEFT = 7
FORK_RIGHT = 8
FORK_BOTH = 9
JOIN_LEFT = 10
JOIN_RIGHT = 11
JOIN_BOTH = 12
TERMINATION = 13

SQUARE_GLYPHS = [
    "  ", "──", "│ ", "· ", "┘ ", "└─", "┴─", "┐ ", "┌─", "┬─", "┤ ", "├─", "┼─", "~ ",
]

CURVED_GLYPHS = [
    "  ", "──", "│ ", "╷ ", "╯ ", "╰─", "┴─", "╮ ", "╭─", "┬─", "┤ ", "├─", "┼─", "~ ",
]

DEC_GLYPHS = [
    "  ",
    "\x1b(0qq\x1b(B",
    "\x1b(0x \x1b(B",
    "\x1b(0~ \x1b(B",
    "\x1b(0j \x1b(B",
    "\x1b(0mq\x1b(B",
    "\x1b(0vq\x1b(B",
    "\x1b(0k \x1b(B",
    "\x1b(0lq\x1b(B",
    "\x1b(0wq\x1b(B",
    "\x1b(0u \x1b(B",
    "\x1b(0tq\x1b(B",
    "\x1b(0nq\x1b(B",
    "~ ",
]


def _pad_line_to_glyph(pl: PadLine) -> int:
    if pl == PadLine.PARENT:
        return PARENT
    elif pl == PadLine.ANCESTOR:
        return ANCESTOR
    else:
        return SPACE


class BoxDrawingRenderer:
    def __init__(self, inner: GraphRowRenderer, options: OutputRendererOptions) -> None:
        self._inner = inner
        self._options = options
        self._extra_pad_line: str | None = None
        self._glyphs: list[str] = CURVED_GLYPHS

    def with_square_glyphs(self) -> BoxDrawingRenderer:
        self._glyphs = SQUARE_GLYPHS
        return self

    def with_dec_graphics_glyphs(self) -> BoxDrawingRenderer:
        self._glyphs = DEC_GLYPHS
        return self

    def width(
        self,
        node: object | None = None,
        parents: list[AncestorType] | None = None,
    ) -> int:
        return self._inner.width(node, parents) * 2 + 1

    def reserve(self, node: object) -> None:
        self._inner.reserve(node)

    def next_row(
        self,
        node: object,
        parents: list[AncestorType],
        glyph: str,
        message: str,
    ) -> str:
        glyphs = self._glyphs
        line = self._inner.next_row(node, parents, glyph, message)
        out: list[str] = []
        message_lines = pad_lines(
            line.message.splitlines(), self._options.min_row_height
        )
        message_iter = iter(message_lines)
        need_extra_pad_line = False

        if self._extra_pad_line is not None:
            out.append(self._extra_pad_line.rstrip())
            out.append("\n")
            self._extra_pad_line = None

        # Node line
        node_line_str = ""
        for entry in line.node_line:
            if entry == NodeLine.NODE:
                node_line_str += line.glyph + " "
            elif entry == NodeLine.PARENT:
                node_line_str += glyphs[PARENT]
            elif entry == NodeLine.ANCESTOR:
                node_line_str += glyphs[ANCESTOR]
            else:
                node_line_str += glyphs[SPACE]
        msg = next(message_iter, None)
        if msg is not None:
            node_line_str += " " + msg
        out.append(node_line_str.rstrip())
        out.append("\n")

        # Link line
        if line.link_line is not None:
            link_row = line.link_line
            link_line_str = ""
            for cur in link_row:
                if cur.intersects(LinkLine.HORIZONTAL):
                    if cur.intersects(LinkLine.CHILD):
                        link_line_str += glyphs[JOIN_BOTH]
                    elif cur.intersects(LinkLine.ANY_FORK) and cur.intersects(
                        LinkLine.ANY_MERGE
                    ):
                        link_line_str += glyphs[JOIN_BOTH]
                    elif (
                        cur.intersects(LinkLine.ANY_FORK)
                        and cur.intersects(LinkLine.VERT_PARENT)
                        and not line.merge
                    ):
                        link_line_str += glyphs[JOIN_BOTH]
                    elif cur.intersects(LinkLine.ANY_FORK):
                        link_line_str += glyphs[FORK_BOTH]
                    elif cur.intersects(LinkLine.ANY_MERGE):
                        link_line_str += glyphs[MERGE_BOTH]
                    else:
                        link_line_str += glyphs[HORIZONTAL]
                elif cur.intersects(LinkLine.VERT_PARENT) and not line.merge:
                    left = cur.intersects(LinkLine.LEFT_MERGE | LinkLine.LEFT_FORK)
                    right = cur.intersects(
                        LinkLine.RIGHT_MERGE | LinkLine.RIGHT_FORK
                    )
                    if left and right:
                        link_line_str += glyphs[JOIN_BOTH]
                    elif left:
                        link_line_str += glyphs[JOIN_LEFT]
                    elif right:
                        link_line_str += glyphs[JOIN_RIGHT]
                    else:
                        link_line_str += glyphs[PARENT]
                elif cur.intersects(
                    LinkLine.VERT_PARENT | LinkLine.VERT_ANCESTOR
                ) and not cur.intersects(LinkLine.LEFT_FORK | LinkLine.RIGHT_FORK):
                    left = cur.intersects(LinkLine.LEFT_MERGE)
                    right = cur.intersects(LinkLine.RIGHT_MERGE)
                    if left and right:
                        link_line_str += glyphs[JOIN_BOTH]
                    elif left:
                        link_line_str += glyphs[JOIN_LEFT]
                    elif right:
                        link_line_str += glyphs[JOIN_RIGHT]
                    else:
                        if cur.intersects(LinkLine.VERT_ANCESTOR):
                            link_line_str += glyphs[ANCESTOR]
                        else:
                            link_line_str += glyphs[PARENT]
                elif cur.intersects(LinkLine.LEFT_FORK) and cur.intersects(
                    LinkLine.LEFT_MERGE | LinkLine.CHILD
                ):
                    link_line_str += glyphs[JOIN_LEFT]
                elif cur.intersects(LinkLine.RIGHT_FORK) and cur.intersects(
                    LinkLine.RIGHT_MERGE | LinkLine.CHILD
                ):
                    link_line_str += glyphs[JOIN_RIGHT]
                elif cur.intersects(LinkLine.LEFT_MERGE) and cur.intersects(
                    LinkLine.RIGHT_MERGE
                ):
                    link_line_str += glyphs[MERGE_BOTH]
                elif cur.intersects(LinkLine.LEFT_FORK) and cur.intersects(
                    LinkLine.RIGHT_FORK
                ):
                    link_line_str += glyphs[FORK_BOTH]
                elif cur.intersects(LinkLine.LEFT_FORK):
                    link_line_str += glyphs[FORK_LEFT]
                elif cur.intersects(LinkLine.LEFT_MERGE):
                    link_line_str += glyphs[MERGE_LEFT]
                elif cur.intersects(LinkLine.RIGHT_FORK):
                    link_line_str += glyphs[FORK_RIGHT]
                elif cur.intersects(LinkLine.RIGHT_MERGE):
                    link_line_str += glyphs[MERGE_RIGHT]
                else:
                    link_line_str += glyphs[SPACE]

            msg = next(message_iter, None)
            if msg is not None:
                link_line_str += " " + msg
            out.append(link_line_str.rstrip())
            out.append("\n")

        # Term line
        if line.term_line is not None:
            term_row = line.term_line
            term_strs = [glyphs[PARENT], glyphs[TERMINATION]]
            for term_str in term_strs:
                term_line_str = ""
                for i, term in enumerate(term_row):
                    if term:
                        term_line_str += term_str
                    else:
                        term_line_str += glyphs[_pad_line_to_glyph(line.pad_lines[i])]
                msg = next(message_iter, None)
                if msg is not None:
                    term_line_str += " " + msg
                out.append(term_line_str.rstrip())
                out.append("\n")
            need_extra_pad_line = True

        # Base pad line
        base_pad_line = ""
        for entry in line.pad_lines:
            base_pad_line += glyphs[_pad_line_to_glyph(entry)]

        # Remaining message lines
        for msg in message_iter:
            pad_line = base_pad_line + " " + msg
            out.append(pad_line.rstrip())
            out.append("\n")
            need_extra_pad_line = False

        if need_extra_pad_line:
            self._extra_pad_line = base_pad_line

        return "".join(out)
