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


class AsciiLargeRenderer:
    def __init__(self, inner: GraphRowRenderer, options: OutputRendererOptions) -> None:
        self._inner = inner
        self._options = options
        self._extra_pad_line: str | None = None

    def width(
        self,
        node: object | None = None,
        parents: list[AncestorType] | None = None,
    ) -> int:
        return self._inner.width(node, parents) * 3 - 1 + 1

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
        for i, entry in enumerate(line.node_line):
            if entry == NodeLine.NODE:
                if i > 0:
                    node_line_str += " "
                node_line_str += line.glyph + " "
            elif entry == NodeLine.PARENT:
                node_line_str += " | " if i > 0 else "| "
            elif entry == NodeLine.ANCESTOR:
                node_line_str += " . " if i > 0 else ". "
            else:
                node_line_str += "   " if i > 0 else "  "
        msg = next(message_iter, None)
        if msg is not None:
            node_line_str += " " + msg
        out.append(node_line_str.rstrip())
        out.append("\n")

        # Link line
        if line.link_line is not None:
            link_row = line.link_line
            top_link = ""
            bot_link = ""
            for i, cur in enumerate(link_row):
                # Top left
                if i > 0:
                    if cur.intersects(LinkLine.LEFT_MERGE_PARENT):
                        top_link += "/"
                    elif cur.intersects(LinkLine.LEFT_MERGE_ANCESTOR):
                        top_link += "."
                    elif cur.intersects(LinkLine.HORIZ_PARENT):
                        top_link += "_"
                    elif cur.intersects(LinkLine.HORIZ_ANCESTOR):
                        top_link += "."
                    else:
                        top_link += " "

                # Top center
                if cur.intersects(LinkLine.VERT_PARENT):
                    top_link += "|"
                elif cur.intersects(LinkLine.VERT_ANCESTOR):
                    top_link += "."
                elif cur.intersects(LinkLine.ANY_MERGE):
                    top_link += " "
                elif cur.intersects(LinkLine.HORIZ_PARENT):
                    top_link += "_"
                elif cur.intersects(LinkLine.HORIZ_ANCESTOR):
                    top_link += "."
                else:
                    top_link += " "

                # Top right
                if cur.intersects(LinkLine.RIGHT_MERGE_PARENT):
                    top_link += "\\"
                elif cur.intersects(LinkLine.RIGHT_MERGE_ANCESTOR):
                    top_link += "."
                elif cur.intersects(LinkLine.HORIZ_PARENT):
                    top_link += "_"
                elif cur.intersects(LinkLine.HORIZ_ANCESTOR):
                    top_link += "."
                else:
                    top_link += " "

                # Bottom left
                if i > 0:
                    if cur.intersects(LinkLine.LEFT_FORK_PARENT):
                        bot_link += "\\"
                    elif cur.intersects(LinkLine.LEFT_FORK_ANCESTOR):
                        bot_link += "."
                    else:
                        bot_link += " "

                # Bottom center
                if cur.intersects(LinkLine.VERT_PARENT):
                    bot_link += "|"
                elif cur.intersects(LinkLine.VERT_ANCESTOR):
                    bot_link += "."
                else:
                    bot_link += " "

                # Bottom right
                if cur.intersects(LinkLine.RIGHT_FORK_PARENT):
                    bot_link += "/"
                elif cur.intersects(LinkLine.RIGHT_FORK_ANCESTOR):
                    bot_link += "."
                else:
                    bot_link += " "

            msg = next(message_iter, None)
            if msg is not None:
                top_link += " " + msg
            msg = next(message_iter, None)
            if msg is not None:
                bot_link += " " + msg
            out.append(top_link.rstrip())
            out.append("\n")
            out.append(bot_link.rstrip())
            out.append("\n")

        # Term line
        if line.term_line is not None:
            term_row = line.term_line
            term_strs = ["| ", "~ "]
            for term_str in term_strs:
                term_line_str = ""
                for i, term in enumerate(term_row):
                    if i > 0:
                        term_line_str += " "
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
        for i, entry in enumerate(line.pad_lines):
            if entry == PadLine.PARENT:
                base_pad_line += " | " if i > 0 else "| "
            elif entry == PadLine.ANCESTOR:
                base_pad_line += " . " if i > 0 else ". "
            else:
                base_pad_line += "   " if i > 0 else "  "

        # Remaining message lines
        for msg in message_iter:
            pad_line = base_pad_line + " " + msg
            out.append(pad_line.rstrip())
            out.append("\n")
            need_extra_pad_line = False

        if need_extra_pad_line:
            self._extra_pad_line = base_pad_line

        return "".join(out)
