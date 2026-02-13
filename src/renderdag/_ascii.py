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


class AsciiRenderer:
    def __init__(self, inner: GraphRowRenderer, options: OutputRendererOptions) -> None:
        self._inner = inner
        self._options = options
        self._extra_pad_line: str | None = None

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
                node_line_str += "| "
            elif entry == NodeLine.ANCESTOR:
                node_line_str += ". "
            else:
                node_line_str += "  "
        msg = next(message_iter, None)
        if msg is not None:
            node_line_str += " " + msg
        out.append(node_line_str.rstrip())
        out.append("\n")

        # Link line
        if line.link_line is not None:
            link_row = line.link_line
            any_horizontal = any(
                cur.intersects(LinkLine.HORIZONTAL) for cur in link_row
            )
            link_line_str = ""
            extended = list(link_row) + [LinkLine(0)]
            for idx in range(len(link_row)):
                cur = extended[idx]
                nxt = extended[idx + 1]

                # Column character
                if cur.intersects(LinkLine.HORIZONTAL):
                    if cur.intersects(LinkLine.CHILD | LinkLine.ANY_FORK_OR_MERGE):
                        link_line_str += "+"
                    else:
                        link_line_str += "-"
                elif cur.intersects(LinkLine.VERTICAL):
                    if cur.intersects(LinkLine.ANY_FORK_OR_MERGE) and any_horizontal:
                        link_line_str += "+"
                    elif cur.intersects(LinkLine.VERT_PARENT):
                        link_line_str += "|"
                    else:
                        link_line_str += "."
                elif cur.intersects(LinkLine.ANY_MERGE) and any_horizontal:
                    link_line_str += "'"
                elif cur.intersects(LinkLine.ANY_FORK) and any_horizontal:
                    link_line_str += "."
                else:
                    link_line_str += " "

                # Connecting character
                if cur.intersects(LinkLine.HORIZONTAL):
                    link_line_str += "-"
                elif cur.intersects(LinkLine.RIGHT_MERGE):
                    if nxt.intersects(LinkLine.LEFT_FORK) and not any_horizontal:
                        link_line_str += "\\"
                    else:
                        link_line_str += "-"
                elif cur.intersects(LinkLine.RIGHT_FORK):
                    if nxt.intersects(LinkLine.LEFT_MERGE) and not any_horizontal:
                        link_line_str += "/"
                    else:
                        link_line_str += "-"
                else:
                    link_line_str += " "

            msg = next(message_iter, None)
            if msg is not None:
                link_line_str += " " + msg
            out.append(link_line_str.rstrip())
            out.append("\n")

        # Term line
        if line.term_line is not None:
            term_row = line.term_line
            term_strs = ["| ", "~ "]
            for term_str in term_strs:
                term_line_str = ""
                for i, term in enumerate(term_row):
                    if term:
                        term_line_str += term_str
                    else:
                        if line.pad_lines[i] == PadLine.PARENT:
                            term_line_str += "| "
                        elif line.pad_lines[i] == PadLine.ANCESTOR:
                            term_line_str += ". "
                        else:
                            term_line_str += "  "
                msg = next(message_iter, None)
                if msg is not None:
                    term_line_str += " " + msg
                out.append(term_line_str.rstrip())
                out.append("\n")
            need_extra_pad_line = True

        # Base pad line
        base_pad_line = ""
        for entry in line.pad_lines:
            if entry == PadLine.PARENT:
                base_pad_line += "| "
            elif entry == PadLine.ANCESTOR:
                base_pad_line += ". "
            else:
                base_pad_line += "  "

        # Remaining message lines
        for msg in message_iter:
            pad_line = base_pad_line + " " + msg
            out.append(pad_line.rstrip())
            out.append("\n")
            need_extra_pad_line = False

        if need_extra_pad_line:
            self._extra_pad_line = base_pad_line

        return "".join(out)
