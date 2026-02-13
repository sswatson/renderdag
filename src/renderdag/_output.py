from __future__ import annotations

from dataclasses import dataclass

from ._render import GraphRowRenderer


@dataclass
class OutputRendererOptions:
    min_row_height: int = 2


class OutputRendererBuilder:
    def __init__(self, inner: GraphRowRenderer) -> None:
        self._inner = inner
        self._options = OutputRendererOptions()

    def with_min_row_height(self, min_row_height: int) -> OutputRendererBuilder:
        self._options.min_row_height = min_row_height
        return self

    def build_ascii(self) -> "AsciiRenderer":
        from ._ascii import AsciiRenderer

        return AsciiRenderer(self._inner, self._options)

    def build_ascii_large(self) -> "AsciiLargeRenderer":
        from ._ascii_large import AsciiLargeRenderer

        return AsciiLargeRenderer(self._inner, self._options)

    def build_box_drawing(self) -> "BoxDrawingRenderer":
        from ._box_drawing import BoxDrawingRenderer

        return BoxDrawingRenderer(self._inner, self._options)
