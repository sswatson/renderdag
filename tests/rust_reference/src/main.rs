use std::collections::BTreeMap;
use std::collections::BTreeSet;
use std::collections::HashMap;
use std::collections::HashSet;

use renderdag::Ancestor;
use renderdag::GraphRowRenderer;
use renderdag::Renderer;
use unicode_width::UnicodeWidthStr;

struct TestFixture {
    dag: &'static str,
    messages: &'static [(&'static str, &'static str)],
    heads: &'static [&'static str],
    reserve: &'static [&'static str],
    ancestors: &'static [(&'static str, &'static str)],
    missing: &'static [&'static str],
}

#[derive(Default)]
struct MiniDag {
    parents: BTreeMap<String, BTreeSet<String>>,
    name_to_rev: BTreeMap<String, usize>,
    rev_to_name: Vec<String>,
}

impl MiniDag {
    fn from_drawdag(ascii: &str) -> Self {
        Self {
            parents: drawdag::parse(ascii),
            ..Default::default()
        }
    }

    fn assign_rev(&mut self, name: &str) -> usize {
        if let Some(&rev) = self.name_to_rev.get(name) {
            rev
        } else {
            if let Some(parents) = self.parents.get(name).cloned() {
                for p in parents {
                    self.assign_rev(p.as_str());
                }
            }
            let rev = self.rev_to_name.len();
            self.rev_to_name.push(name.to_owned());
            self.name_to_rev.insert(name.to_owned(), rev);
            rev
        }
    }

    fn all(&self) -> Vec<String> {
        let mut all = self.rev_to_name.clone();
        all.reverse();
        all
    }

    fn parent_names(&self, name: &str) -> Vec<String> {
        match self.parents.get(name) {
            Some(names) => names.iter().cloned().collect(),
            None => Default::default(),
        }
    }
}

fn render_string_with_order(
    fixture: &TestFixture,
    renderer: &mut dyn Renderer<String, Output = String>,
    order: Option<&[&str]>,
) -> String {
    let mut dag = MiniDag::from_drawdag(fixture.dag);
    for head in fixture.heads.iter() {
        dag.assign_rev(head);
    }

    let ancestors: HashSet<(&str, &str)> = fixture.ancestors.iter().copied().collect();
    let missing: HashSet<&str> = fixture.missing.iter().copied().collect();

    fixture
        .reserve
        .iter()
        .for_each(|s| renderer.reserve(s.to_string()));

    let messages: HashMap<_, _> = fixture.messages.iter().cloned().collect();

    let iter: Vec<String> = match order {
        None => dag.all(),
        Some(order) => order.iter().map(|name| name.to_string()).collect(),
    };

    let mut out = String::new();
    for node in iter {
        if missing.contains(node.as_str()) {
            continue;
        }
        let parents = dag
            .parent_names(&node)
            .into_iter()
            .map(|parent| {
                if missing.contains(parent.as_str()) {
                    Ancestor::Anonymous
                } else if ancestors.contains(&(node.as_str(), parent.as_str())) {
                    Ancestor::Ancestor(parent)
                } else {
                    Ancestor::Parent(parent)
                }
            })
            .collect();
        let name = &node;
        let message = match messages.get(name.as_str()) {
            Some(message) => format!("{}\n{}", name, message),
            None => name.clone(),
        };
        let width = renderer.width(Some(&node), Some(&parents));
        let row = renderer.next_row(node.to_string(), parents, String::from("o"), message);
        let row_indent = row
            .lines()
            .filter_map(|line| line.find(name.as_str()).map(|offset| &line[..offset]))
            .next()
            .expect("name should be in the output");
        assert_eq!(
            row_indent.width() as u64,
            width,
            "indent '{}' for row for {} is the wrong width",
            row_indent,
            name
        );
        out.push_str(&row);
    }

    out.trim_end().to_string()
}

fn render_string(fixture: &TestFixture, renderer: &mut dyn Renderer<String, Output = String>) -> String {
    render_string_with_order(fixture, renderer, None)
}

const BASIC: TestFixture = TestFixture {
    dag: "A-B-C",
    messages: &[],
    heads: &["C"],
    reserve: &[],
    ancestors: &[],
    missing: &[],
};

const BRANCHES_AND_MERGES: TestFixture = TestFixture {
    dag: r#"
                      T /---------------N--O---\           T
                     / /                        \           \
               /----E-F-\    /-------L--M--------P--\     S--U---\
            A-B-C-D------G--H--I--J--K---------------Q--R---------V--W
                                   \--N
    "#,
    messages: &[],
    heads: &["W"],
    reserve: &[],
    ancestors: &[],
    missing: &[],
};

const OCTOPUS_BRANCH_AND_MERGE: TestFixture = TestFixture {
    dag: r#"
                        /-----\
                       /       \
                      D /--C--\ I
                     / /---D---\ \
                    A-B----E----H-J
                       \---F---/ /
                        \--G--/ F
    "#,
    messages: &[],
    heads: &["J"],
    reserve: &[],
    ancestors: &[],
    missing: &[],
};

const RESERVED_COLUMN: TestFixture = TestFixture {
    dag: r#"
                   A-B-C-F-G----\
                    D-E-/   \-W  \-X-Y-Z
    "#,
    messages: &[],
    heads: &["W", "Z"],
    reserve: &["G"],
    ancestors: &[],
    missing: &[],
};

const ANCESTORS: TestFixture = TestFixture {
    dag: r#"
                   A----B-D-----E----------F-\
                    \-C--/       \-W  \-X     \-Y-Z
    "#,
    messages: &[],
    heads: &["W", "X", "Z"],
    reserve: &["F"],
    ancestors: &[("C", "A"), ("D", "C"), ("E", "D"), ("F", "E")],
    missing: &[],
};

const SPLIT_PARENTS: TestFixture = TestFixture {
    dag: r#"
                    /-B-\     A-\
                   A     D-E  B--E
                    \-C-/     C-/
    "#,
    messages: &[],
    heads: &["E"],
    reserve: &["B", "D", "C"],
    ancestors: &[("E", "A"), ("E", "B")],
    missing: &[],
};

const TERMINATIONS: TestFixture = TestFixture {
    dag: r#"
                   A-B-C  D-E-\
                            F---I--J
                        X-D-H-/  \-K
    "#,
    messages: &[],
    heads: &["C", "J", "K"],
    reserve: &["E"],
    ancestors: &[("B", "A")],
    missing: &["A", "F", "X"],
};

const LONG_MESSAGE: &str = "long message 1\nlong message 2\nlong message 3\n\n";
const VERY_LONG_MESSAGE: &str = "very long message 1\nvery long message 2\nvery long message 3\n\nvery long message 4\nvery long message 5\nvery long message 6\n\n";

const LONG_MESSAGES: TestFixture = TestFixture {
    dag: r#"
                         Y-\
                  Z-A-B-D-E-F
                       \-C-/
    "#,
    messages: &[("A", LONG_MESSAGE), ("C", LONG_MESSAGE), ("F", VERY_LONG_MESSAGE)],
    heads: &["F"],
    reserve: &[],
    ancestors: &[],
    missing: &["Y", "Z"],
};

const ORDERS1: TestFixture = TestFixture {
    dag: r#"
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
    "#,
    messages: &[],
    heads: &["K"],
    reserve: &[],
    ancestors: &[],
    missing: &[],
};

const ORDERS2: TestFixture = TestFixture {
    dag: r#"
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
    "#,
    messages: &[],
    heads: &["K"],
    reserve: &[],
    ancestors: &[],
    missing: &[],
};

struct FixtureEntry {
    name: &'static str,
    fixture: &'static TestFixture,
    order: Option<&'static [&'static str]>,
}

fn main() {
    let fixtures = [
        FixtureEntry { name: "ascii:basic", fixture: &BASIC, order: None },
        FixtureEntry { name: "ascii:branches_and_merges", fixture: &BRANCHES_AND_MERGES, order: None },
        FixtureEntry { name: "ascii:octopus_branch_and_merge", fixture: &OCTOPUS_BRANCH_AND_MERGE, order: None },
        FixtureEntry { name: "ascii:reserved_column", fixture: &RESERVED_COLUMN, order: None },
        FixtureEntry { name: "ascii:ancestors", fixture: &ANCESTORS, order: None },
        FixtureEntry { name: "ascii:split_parents", fixture: &SPLIT_PARENTS, order: None },
        FixtureEntry { name: "ascii:terminations", fixture: &TERMINATIONS, order: None },
        FixtureEntry { name: "ascii:long_messages", fixture: &LONG_MESSAGES, order: None },
        FixtureEntry { name: "ascii_large:basic", fixture: &BASIC, order: None },
        FixtureEntry { name: "ascii_large:branches_and_merges", fixture: &BRANCHES_AND_MERGES, order: None },
        FixtureEntry { name: "ascii_large:octopus_branch_and_merge", fixture: &OCTOPUS_BRANCH_AND_MERGE, order: None },
        FixtureEntry { name: "ascii_large:reserved_column", fixture: &RESERVED_COLUMN, order: None },
        FixtureEntry { name: "ascii_large:ancestors", fixture: &ANCESTORS, order: None },
        FixtureEntry { name: "ascii_large:split_parents", fixture: &SPLIT_PARENTS, order: None },
        FixtureEntry { name: "ascii_large:terminations", fixture: &TERMINATIONS, order: None },
        FixtureEntry { name: "ascii_large:long_messages", fixture: &LONG_MESSAGES, order: None },
        FixtureEntry { name: "box_drawing:basic", fixture: &BASIC, order: None },
        FixtureEntry { name: "box_drawing:branches_and_merges", fixture: &BRANCHES_AND_MERGES, order: None },
        FixtureEntry { name: "box_drawing:octopus_branch_and_merge", fixture: &OCTOPUS_BRANCH_AND_MERGE, order: None },
        FixtureEntry { name: "box_drawing:reserved_column", fixture: &RESERVED_COLUMN, order: None },
        FixtureEntry { name: "box_drawing:ancestors", fixture: &ANCESTORS, order: None },
        FixtureEntry { name: "box_drawing:split_parents", fixture: &SPLIT_PARENTS, order: None },
        FixtureEntry { name: "box_drawing:terminations", fixture: &TERMINATIONS, order: None },
        FixtureEntry { name: "box_drawing:long_messages", fixture: &LONG_MESSAGES, order: None },
        FixtureEntry { name: "box_drawing:orders2", fixture: &ORDERS2, order: None },
    ];

    for entry in fixtures.iter() {
        let output = match entry.name.split(':').next().unwrap() {
            "ascii" => {
                let mut renderer = GraphRowRenderer::new().output().build_ascii();
                render_string_with_order(entry.fixture, &mut renderer, entry.order)
            }
            "ascii_large" => {
                let mut renderer = GraphRowRenderer::new().output().with_min_row_height(3).build_ascii_large();
                render_string_with_order(entry.fixture, &mut renderer, entry.order)
            }
            "box_drawing" => {
                let mut renderer = GraphRowRenderer::new().output().build_box_drawing();
                render_string_with_order(entry.fixture, &mut renderer, entry.order)
            }
            _ => unreachable!(),
        };
        println!("=== {} ===", entry.name);
        println!("{}", output);
        println!("=== END ===");
    }
}
