from __future__ import annotations

from typing import Iterator


def pad_lines(lines: list[str], min_count: int) -> Iterator[str]:
    index = 0
    for line in lines:
        index += 1
        yield line
    while index < min_count:
        index += 1
        yield ""
