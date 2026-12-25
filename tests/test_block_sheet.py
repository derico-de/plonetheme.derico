"""The blocks view links `static-blocks/blocks.css` outside Plone's resource
registry, so it ships minified."""

import re
from pathlib import Path

from . import clara_css as css_tools


STALE = "blocks.css is not minified: run `pnpm build`"


@css_tools.needs_block_sheets
def test_the_block_sheets_ship_without_comments():
    for path in css_tools.BLOCK_SHEETS:
        assert "/*" not in path.read_text(), STALE


@css_tools.needs_block_sheets
def test_the_block_sheets_ship_without_indentation():
    for path in css_tools.BLOCK_SHEETS:
        assert not re.search(r"^\s", path.read_text(), re.MULTILINE), STALE


@css_tools.needs_block_sheets
def test_every_block_rule_sits_in_the_scope_the_editor_asks_for():
    """The sheets write the wrap by hand; a rule after its closing brace would escape it."""
    scope = (
        "@scope(.aurora-editor,.aurora-editor-portal,.aurora-blocks-view)to(.aurora-pattern-island)"
    )
    for path in css_tools.BLOCK_SHEETS:
        preludes, depth, start = [], 0, 0
        css = path.read_text()
        for position, character in enumerate(css):
            if character == "{":
                if depth == 0:
                    preludes.append(re.sub(r"\s", "", css[start:position]))
                depth += 1
            elif character == "}":
                depth -= 1
                start = position + 1
        escaped = [p for p in preludes if p != scope and not p.startswith("@keyframes")]
        assert scope in preludes
        assert not escaped, f"{path.name} has rules outside its @scope: {escaped}"


def test_a_long_word_widens_the_page_title_instead_of_breaking():
    """German compounds such as "Anwendungsentwicklung" are longer than 15ch."""
    source = Path(__file__).parent.parent / "bundle-src/src/pageheader/pageheader.css"
    assert "grid-template-columns: minmax(min-content, 0.9fr)" in source.read_text()
    title = re.search(r"\.derico-page-header h1 \{([^}]*font-size[^}]*)\}", source.read_text())[1]
    assert "width: min-content;" in title
    assert "min-width: min(15ch, 100%);" in title
    assert "max-width: 100%;" in title
