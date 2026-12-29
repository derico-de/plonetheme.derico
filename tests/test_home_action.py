"""The Home tab, hidden because the logo links to the home page."""

import pytest
from plone import api
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID


PROFILE = "plonetheme.derico:default"
UNINSTALL = "plonetheme.derico:uninstall"


class TestHomeAction:
    @pytest.fixture(autouse=True)
    def _setup(self, integration):
        self.portal = integration["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        self.setup_tool = self.portal.portal_setup
        self.home = api.portal.get_tool("portal_actions").portal_tabs.index_html

    def test_a_fresh_install_hides_it(self):
        assert self.home.visible is False

    def test_uninstall_shows_it_again(self):
        self.setup_tool.runAllImportStepsFromProfile(f"profile-{UNINSTALL}")
        assert self.home.visible is True

    def test_upgrade_1030_hides_it_and_keeps_its_other_settings(self):
        self.home.visible = True
        before = dict(self.home.propertyItems())
        self.setup_tool.setLastVersionForProfile(PROFILE, "1029")
        self.setup_tool.upgradeProfile(PROFILE, dest="1030")
        assert dict(self.home.propertyItems()) == {**before, "visible": False}
