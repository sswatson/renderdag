"""Demo script showing renderdag output for all three renderers."""
from renderdag import Ancestor, GraphRowRenderer


def render_demo(name: str, build_fn, min_row_height: int = 2):
    renderer = build_fn(GraphRowRenderer().output().with_min_row_height(min_row_height))

    # A simple linear chain
    for node, parents, msg in [
        ("E", [Ancestor.parent("D"), Ancestor.parent("C")], "E  merge commit"),
        ("D", [Ancestor.parent("B")], "D"),
        ("C", [Ancestor.parent("B")], "C  branch"),
        ("B", [Ancestor.parent("A")], "B"),
        ("A", [], "A  root"),
    ]:
        print(renderer.next_row(node, parents, "o", msg), end="")

    print()


def render_complex(name: str, build_fn, min_row_height: int = 2):
    renderer = build_fn(GraphRowRenderer().output().with_min_row_height(min_row_height))

    renderer.reserve("G")

    rows = [
        ("J", [Ancestor.parent("I"), Ancestor.parent("H")], "J  octopus merge"),
        ("I", [Ancestor.parent("G")], "I"),
        ("H", [Ancestor.parent("G"), Ancestor.parent("F")], "H  merge"),
        ("G", [Ancestor.parent("E")], "G"),
        ("F", [Ancestor.parent("E"), Ancestor.parent("D")], "F  merge"),
        ("E", [Ancestor.parent("C")], "E"),
        ("D", [Ancestor.parent("C")], "D  branch"),
        ("C", [Ancestor.parent("B")], "C"),
        ("B", [Ancestor.parent("A")], "B"),
        ("A", [Ancestor.anonymous()], "A  root (ancestor unknown)"),
    ]

    for node, parents, msg in rows:
        print(renderer.next_row(node, parents, "o", msg), end="")

    print()


if __name__ == "__main__":
    builders = [
        ("ASCII", lambda out: out.build_ascii()),
        ("ASCII Large", lambda out: out.build_ascii_large()),
        ("Box Drawing", lambda out: out.build_box_drawing()),
    ]

    for name, build_fn in builders:
        print(f"{'=' * 50}")
        print(f"  {name} — simple branch & merge")
        print(f"{'=' * 50}")
        render_demo(name, build_fn)

    for name, build_fn in builders:
        print(f"{'=' * 50}")
        print(f"  {name} — complex DAG")
        print(f"{'=' * 50}")
        render_complex(name, build_fn)
