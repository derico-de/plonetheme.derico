"""Upgrade step 1028 -> 1029: the stock templates, with Clara's upgrade run first."""

import pytest
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from plone.app.viewletmanager.interfaces import IViewletSettingsStorage
from zope.component import getUtility


PROFILE = "plonetheme.derico:default"
CLARA_PROFILE = "plonetheme.clara:default"
FOOTER = ("plone.portalfooter", "Plone Default")
OLD_ROWS = {
    "plone.pageletlayout.copyright",
    "plone.pageletlayout.colophon",
    "plone.pageletlayout.siteactions",
}


def test_missing_pagelet_package_stops_both_upgrades(integration):
    portal = integration["portal"]
    setRoles(portal, TEST_USER_ID, ["Manager"])
    setup = portal.portal_setup
    setup.setLastVersionForProfile("plone.pageletlayout:default", "1006")
    setup.setLastVersionForProfile(CLARA_PROFILE, "1009")
    setup.setLastVersionForProfile(PROFILE, "1028")
    storage = getUtility(IViewletSettingsStorage)
    storage.setHidden(*FOOTER, tuple(OLD_ROWS))

    with pytest.raises(RuntimeError, match="plone.pageletlayout"):
        setup.upgradeProfile(PROFILE, dest="1029")

    assert setup.getLastVersionForProfile(CLARA_PROFILE) == ("1009",)
    assert setup.getLastVersionForProfile(PROFILE) == ("1028",)
    assert set(storage.getHidden(*FOOTER)) == OLD_ROWS


class TestUpgrade1029:
    @pytest.fixture(autouse=True)
    def _setup(self, integration):
        portal = integration["portal"]
        setRoles(portal, TEST_USER_ID, ["Manager"])
        self.setup_tool = portal.portal_setup
        self.storage = getUtility(IViewletSettingsStorage)
        self.storage.setHidden(*FOOTER, tuple(OLD_ROWS))
        self.setup_tool.setLastVersionForProfile(CLARA_PROFILE, "1009")
        self.setup_tool.setLastVersionForProfile(PROFILE, "1028")
        self.setup_tool.upgradeProfile(PROFILE, dest="1029")

    def test_hides_the_stock_footer_in_place_of_the_old_rows(self):
        hidden = set(self.storage.getHidden(*FOOTER))
        assert "plone.footer" in hidden
        assert not OLD_ROWS & hidden

    def test_runs_clara_s_upgrade(self):
        (version,) = self.setup_tool.getLastVersionForProfile(CLARA_PROFILE)
        assert int(version) >= 1010
