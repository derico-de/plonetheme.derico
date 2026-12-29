"""The header: the design's bar on Clara's header elements.

The search is Clara's on-demand toggle (plonetheme.clara.search_on_demand,
set by derico's profile); header.css only places and dresses it. Looks are
not asserted here; test_override_minimality.py holds the token contract.
"""

import re

import pytest
from bs4 import BeautifulSoup
from plone import api
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from plone.testing.zope import Browser
from zope.component import getMultiAdapter
from zope.contentprovider.interfaces import IContentProvider
from zope.interface import alsoProvides

from plonetheme.derico.interfaces import IPlonethemeDericoLayer

from . import clara_css as css_tools


PROVIDER = "plone.mainnavigation"

HEADER_CSS = css_tools.STATIC / "header.css"
RECORD = "plonetheme.clara.search_on_demand"


class TestOnDemandSearch:
    """Clara's searchbox, switched to its on-demand toggle."""

    @pytest.fixture(autouse=True)
    def _setup(self, integration):
        self.portal = integration["portal"]
        self.request = integration["request"]

    def _render(self):
        alsoProvides(self.request, IPlonethemeDericoLayer)
        view = self.portal.restrictedTraverse("@@plone")
        provider = getMultiAdapter(
            (self.portal, self.request, view), IContentProvider, name=PROVIDER
        )
        provider.update()
        return BeautifulSoup(provider.render(), "html.parser")

    def test_the_record_is_on(self):
        assert api.portal.get_registry_record(RECORD) is True

    def test_the_header_renders_the_toggle(self):
        soup = self._render()
        box = soup.select_one("#portal-searchbox")
        assert "searchbox-on-demand" in box["class"]
        assert box.select_one(":scope > input.opener#portal-searchbox-opener")
        assert box.select_one(":scope > label.searchbox-toggle[for=portal-searchbox-opener]")

    def test_the_form_keeps_livesearch(self):
        form = self._render().select_one("form#searchGadget_form")
        assert "pat-livesearch" in form["class"]
        assert form["action"] == f"{self.portal.absolute_url()}/@@search"


def test_the_page_header_is_on_demand(functional):
    browser = Browser(functional["app"])
    browser.open(functional["portal"].absolute_url())
    soup = BeautifulSoup(browser.contents, "html.parser")
    assert soup.select_one("#portal-top .searchbox-on-demand .searchbox-toggle")
    assert "header.js" not in browser.contents


class TestNavigation:
    """Clara's mega menu, also next to the Aurora editor's own navigation viewlet."""

    @pytest.fixture(autouse=True)
    def _setup(self, integration):
        self.portal = integration["portal"]
        self.request = integration["request"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        section = api.content.create(self.portal, "Folder", id="services", title="Services")
        api.content.create(section, "Folder", id="plone", title="Plone")

    def _soup(self):
        alsoProvides(self.request, IPlonethemeDericoLayer)
        view = self.portal.restrictedTraverse("@@plone")
        provider = getMultiAdapter(
            (self.portal, self.request, view), IContentProvider, name=PROVIDER
        )
        provider.update()
        return BeautifulSoup(provider.render(), "html.parser")

    def test_there_is_no_home_tab(self):
        tabs = self._soup().select("#portal-globalnav > li")
        assert [tab["class"][0] for tab in tabs] == ["services"]

    def test_a_section_opens_claras_panel(self):
        soup = self._soup()
        assert len(soup.select("#portal-globalnav")) == 1
        assert soup.select_one("#portal-globalnav > li.services > .megamenu-panel")


class TestHeaderSheet:
    """The sheet's own claims — what test_override_minimality.py does not
    already hold every theme sheet to."""

    def test_no_layer_no_important(self):
        """Unlayered by design (it has to beat Clara's layered component
        rules), and never by force."""
        text = css_tools.strip_comments(HEADER_CSS.read_text())
        assert "@layer" not in text
        assert "!important" not in text

    def test_addresses_only_the_header(self):
        """Every selector names a header element, the header landmark (its
        knobs and the hairline pseudo item) or a descendant of one — the
        sheet reaches nothing beyond the bar."""
        roots = (
            "#portal-top",
            "#portal-logo",
            "#portal-anontools",
            ".element-globalnav",
            "#portal-globalnav",
            ".globalnav-toggle",
            "#portal-searchbox",
            ".searchbox-toggle",
            ".element-language",
            ".shop-mini-cart",
        )
        for selector, _ in css_tools.rules(HEADER_CSS.read_text()):
            for part in selector.split(","):
                part = css_tools.normalise_selector(part)
                assert part.startswith(roots), f"{part!r} reaches outside the header"

    def test_the_cart_knob_is_zero_unless_the_viewlet_renders(self):
        text = css_tools.strip_comments(HEADER_CSS.read_text())
        assert re.search(r"--derico-header-cart:\s*0rem;", text)
        assert "#portal-top:has(.shop-mini-cart)" in text

    def test_the_closed_form_stays_hidden(self):
        """Unlayered, any `display` here beats Clara's closed state; only the
        open state may set one."""
        for selector, body in css_tools.rules(HEADER_CSS.read_text()):
            for part in selector.split(","):
                part = css_tools.normalise_selector(part)
                if part.endswith(("form", ".livesearch-results")) and "display" in body:
                    assert ":checked" in part, f"{part!r} would show a closed search"

    def test_reduced_motion_covers_every_animation(self):
        """Every animation and transition is declared under
        `prefers-reduced-motion: no-preference`; outside it there is none."""
        text = css_tools.strip_comments(HEADER_CSS.read_text())
        outside = re.sub(
            r"@media \(prefers-reduced-motion: no-preference\) \{.*?\n\}\n", "", text, flags=re.S
        )
        assert "transition" not in outside
        assert "animation:" not in outside


class TestLivesearchPanel:
    """The results panel is this sheet's in full.

    Clara positions the panel too, but sizes it for its own search field. Its
    rule is in a cascade layer, so each property this unlayered sheet declares
    wins, and each one it leaves out would come from Clara.
    """

    def _bodies(self, selector):
        return [
            body
            for sel, body in css_tools.rules(HEADER_CSS.read_text())
            if css_tools.normalise_selector(sel) == selector
        ]

    def _properties(self, css, selector):
        """The properties of the first rule for `selector`, the one outside container queries."""
        body = next(
            (b for sel, b in css_tools.rules(css) if css_tools.normalise_selector(sel) == selector),
            "",
        )
        return {line.split(":")[0].strip() for line in body.split(";") if ":" in line}

    @pytest.mark.skipif(
        css_tools.clara_bundle_path() is None,
        reason="plonetheme.clara's compiled bundle is not available",
    )
    def test_the_sheet_restates_every_property_of_claras_panel(self):
        clara = self._properties(
            css_tools.clara_bundle_path().read_text(),
            "[id=portal-searchbox] .livesearch-results",
        )
        assert clara, "Clara no longer styles the results panel under this selector"
        ours = self._properties(HEADER_CSS.read_text(), "#portal-searchbox .livesearch-results")
        if "inset-inline" in ours:
            ours |= {"inset-inline-start", "inset-inline-end"}
        assert clara - ours == set()

    def test_the_panel_hangs_from_the_searchbox(self):
        bodies = self._bodies("#portal-searchbox .livesearch-results")
        assert bodies, "the sheet no longer dresses the results list"
        assert "position: absolute" in bodies[0], (
            "the panel must be positioned here; unpositioned it lands in the "
            "flow and pushes the page down"
        )
        assert "z-index" in bodies[0], "a dropdown that the page paints over"

    def test_the_narrow_layout_puts_it_back_in_the_flow(self):
        """`display: contents` on the box leaves nothing to hang from."""
        assert any(
            "position: static" in body
            for body in self._bodies("#portal-searchbox .livesearch-results")
        ), "the narrow header must place the panel as a row of its own"

    @pytest.mark.skipif(
        css_tools.clara_bundle_path() is None,
        reason="plonetheme.clara's compiled bundle is not available",
    )
    def test_closing_the_search_takes_the_panel_with_it(self):
        """Clara hides everything after the closed toggle, results included."""
        css = css_tools.clara_bundle_path().read_text()
        assert re.search(
            r"\.searchbox-on-demand>\.opener:not\(:checked\)~:not\(\.searchbox-toggle\)\{display:none",
            css,
        )


class TestLanguageSwitch:
    """The design's `DE / EN`, on Clara's language element.

    The element itself is Clara's (plonetheme.clara.languageselector). What is
    derico's is where it
    stands in the bar and what it costs the row it stands in — and both are
    arithmetic, so both are pinned here.
    """

    def _bodies(self, selector):
        return [
            body
            for sel, body in css_tools.rules(HEADER_CSS.read_text())
            if css_tools.normalise_selector(sel) == selector
        ]

    def test_the_sheet_dresses_the_element(self):
        assert self._bodies(".element-language"), (
            "the header sheet no longer dresses the language switch"
        )

    def test_the_slash_is_drawn_not_written(self):
        """The mockup ships `<li aria-hidden="true">/</li>`; Clara's markup
        does not, and should not — a separator that can be selected, read
        aloud or sent to a translator is a word pretending to be a rule.

        Generated between items rather than after each: a third language gets
        two slashes and a single one gets none, with nothing to configure."""
        bodies = self._bodies(".element-language li + li::before")
        assert bodies, "the switch has lost its separator"
        assert 'content: "/"' in bodies[0]

    def test_the_current_language_is_marked_twice(self):
        """Ink AND an underline, so the marker survives a greyscale print."""
        bodies = self._bodies(".element-language .currentLanguage a")
        assert bodies, "the current language is no longer marked"
        assert "color:" in bodies[0] and "text-decoration: underline" in bodies[0]

    def test_the_end_lane_counts_the_switch(self):
        """`--derico-header-lane-end` is what the navigation keeps clear, and
        the switch stands in it. Stated as a sum of the three widths rather
        than as one measured number, so the lane and the margins that place
        the three elements cannot drift apart."""
        lane = css_tools.declarations(HEADER_CSS.read_text(), ["#portal-top"])[
            "--derico-header-lane-end"
        ]
        for knob in (
            "--derico-header-toggle",
            "--derico-header-cart",
            "--derico-header-lang",
            "--derico-header-login",
        ):
            assert knob in lane, f"the end lane no longer counts {knob}"

    def test_the_lane_is_free_again_without_a_switch(self):
        """A monolingual site renders no switch at all (the viewlet
        renders nothing), and a lane reserved for an absent element would
        move the login link for nothing."""
        text = css_tools.strip_comments(HEADER_CSS.read_text())
        base = css_tools.declarations(HEADER_CSS.read_text(), ["#portal-top"])
        assert base["--derico-header-lang"] == "0rem"
        assert "#portal-top:has(.element-language)" in text, (
            "nothing asks whether the switch is actually there"
        )

    def test_the_narrow_bar_folds_the_switch_into_the_menu(self):
        """Below 64rem the switch stands in the opened menu with the login
        link, and the menu pill clears the cart instead of the switch."""
        pill = self._bodies(".globalnav-toggle")
        assert pill, "the narrow header has lost its menu pill"
        assert any("--derico-header-cart" in body for body in pill)
        assert not any("--derico-header-lang" in body for body in pill), (
            "the pill still clears a switch that is no longer on the narrow bar"
        )
        text = css_tools.strip_comments(HEADER_CSS.read_text())
        assert ":is(#portal-anontools, .element-language)" in text, (
            "the folded switch is not hidden while the menu is closed"
        )
