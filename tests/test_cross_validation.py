"""Cross-validation tests comparing Python output against the Rust reference binary."""
from __future__ import annotations

import os
import subprocess
import shutil

import pytest

from renderdag import GraphRowRenderer

from . import _fixtures as fixtures
from ._utils import render_string, render_string_with_order

RUST_BINARY = os.path.join(
    os.path.dirname(__file__),
    "rust_reference",
    "target",
    "release",
    "renderdag-reference",
)

CARGO_AVAILABLE = shutil.which("cargo") is not None


def _get_rust_outputs() -> dict[str, str]:
    """Run the Rust reference binary and parse its output into a dict."""
    if not os.path.exists(RUST_BINARY):
        # Try to build it
        rust_dir = os.path.join(os.path.dirname(__file__), "rust_reference")
        result = subprocess.run(
            ["cargo", "build", "--release"],
            cwd=rust_dir,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if result.returncode != 0:
            pytest.skip(f"Failed to build Rust reference: {result.stderr}")

    result = subprocess.run(
        [RUST_BINARY],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, f"Rust binary failed: {result.stderr}"

    outputs: dict[str, str] = {}
    current_name = None
    current_lines: list[str] = []

    for line in result.stdout.split("\n"):
        if line.startswith("=== ") and line.endswith(" ===") and not line.startswith("=== END"):
            current_name = line[4:-4]
            current_lines = []
        elif line == "=== END ===":
            if current_name is not None:
                outputs[current_name] = "\n".join(current_lines)
                current_name = None
        else:
            if current_name is not None:
                current_lines.append(line)

    return outputs


def _render_python(renderer_type: str, fixture: fixtures.TestFixture, order: list[str] | None = None) -> str:
    if renderer_type == "ascii":
        renderer = GraphRowRenderer().output().build_ascii()
    elif renderer_type == "ascii_large":
        renderer = GraphRowRenderer().output().with_min_row_height(3).build_ascii_large()
    elif renderer_type == "box_drawing":
        renderer = GraphRowRenderer().output().build_box_drawing()
    else:
        raise ValueError(f"Unknown renderer type: {renderer_type}")

    if order is not None:
        return render_string_with_order(fixture, renderer, order)
    return render_string(fixture, renderer)


def _get_raw_python_output(renderer_type: str, fixture: fixtures.TestFixture) -> str:
    """Get the raw (non-indented) output from the Python renderer."""
    if renderer_type == "ascii":
        renderer = GraphRowRenderer().output().build_ascii()
    elif renderer_type == "ascii_large":
        renderer = GraphRowRenderer().output().with_min_row_height(3).build_ascii_large()
    elif renderer_type == "box_drawing":
        renderer = GraphRowRenderer().output().build_box_drawing()
    else:
        raise ValueError(f"Unknown renderer type: {renderer_type}")

    from ._drawdag import parse as drawdag_parse

    class _MiniDag:
        def __init__(self, parents: dict[str, set[str]]) -> None:
            self.parents = parents
            self.name_to_rev: dict[str, int] = {}
            self.rev_to_name: list[str] = []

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

    from renderdag import Ancestor

    dag = _MiniDag(drawdag_parse(fixture.dag))
    for head in fixture.heads:
        dag.assign_rev(head)

    ancestors_set = set(fixture.ancestors)
    missing_set = set(fixture.missing)

    for s in fixture.reserve:
        renderer.reserve(s)

    messages_map = dict(fixture.messages)

    out = ""
    for node in dag.all_desc():
        if node in missing_set:
            continue
        parent_names = dag.parent_names(node)
        parents = []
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

        row = renderer.next_row(node, parents, "o", full_message)
        out += row

    return out.rstrip()


@pytest.mark.skipif(not CARGO_AVAILABLE, reason="cargo not available")
class TestCrossValidation:
    """Compare Python output character-for-character against Rust reference."""

    @pytest.fixture(scope="class")
    def rust_outputs(self) -> dict[str, str]:
        return _get_rust_outputs()

    _FIXTURES = [
        ("basic", fixtures.BASIC),
        ("branches_and_merges", fixtures.BRANCHES_AND_MERGES),
        ("octopus_branch_and_merge", fixtures.OCTOPUS_BRANCH_AND_MERGE),
        ("reserved_column", fixtures.RESERVED_COLUMN),
        ("ancestors", fixtures.ANCESTORS),
        ("split_parents", fixtures.SPLIT_PARENTS),
        ("terminations", fixtures.TERMINATIONS),
        ("long_messages", fixtures.LONG_MESSAGES),
    ]

    @pytest.mark.parametrize("fixture_name,fixture", _FIXTURES, ids=[f[0] for f in _FIXTURES])
    def test_ascii(self, rust_outputs: dict[str, str], fixture_name: str, fixture: fixtures.TestFixture) -> None:
        key = f"ascii:{fixture_name}"
        assert key in rust_outputs, f"Missing Rust output for {key}"
        python_output = _get_raw_python_output("ascii", fixture)
        assert python_output == rust_outputs[key], f"Mismatch for {key}"

    @pytest.mark.parametrize("fixture_name,fixture", _FIXTURES, ids=[f[0] for f in _FIXTURES])
    def test_ascii_large(self, rust_outputs: dict[str, str], fixture_name: str, fixture: fixtures.TestFixture) -> None:
        key = f"ascii_large:{fixture_name}"
        assert key in rust_outputs, f"Missing Rust output for {key}"
        python_output = _get_raw_python_output("ascii_large", fixture)
        assert python_output == rust_outputs[key], f"Mismatch for {key}"

    @pytest.mark.parametrize("fixture_name,fixture", _FIXTURES, ids=[f[0] for f in _FIXTURES])
    def test_box_drawing(self, rust_outputs: dict[str, str], fixture_name: str, fixture: fixtures.TestFixture) -> None:
        key = f"box_drawing:{fixture_name}"
        assert key in rust_outputs, f"Missing Rust output for {key}"
        python_output = _get_raw_python_output("box_drawing", fixture)
        assert python_output == rust_outputs[key], f"Mismatch for {key}"

    def test_box_drawing_orders2(self, rust_outputs: dict[str, str]) -> None:
        key = "box_drawing:orders2"
        assert key in rust_outputs, f"Missing Rust output for {key}"
        python_output = _get_raw_python_output("box_drawing", fixtures.ORDERS2)
        assert python_output == rust_outputs[key], f"Mismatch for {key}"
