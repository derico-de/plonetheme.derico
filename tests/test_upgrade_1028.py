"""Upgrade step 1027 -> 1028: copper's entry is renamed from `backgroundColor` to `theme`."""

import pytest
from plone import api
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID


PROFILE = "plonetheme.derico:default"
BLICCA_PROFILE = "plone.blicca.auroraeditor:default"
RECORD = "plone.blicca.auroraeditor.block_style_fields"
COPPER_STYLE = {"--block-background": "var(--derico-copper)"}


def themes():
    """The `theme` definitions by name, in picker order."""
    return {d["name"]: d for d in api.portal.get_registry_record(RECORD)["theme"]}


def palette(copper_style=None):
    """Grey, copper, accent and dark, with copper's style when one is given."""
    copper = {"name": "copper", "label": "Copper"}
    if copper_style:
        copper["style"] = copper_style
    return [
        {"name": "grey", "label": "Grey"},
        copper,
        {"name": "accent", "label": "Accent"},
        {"name": "dark", "label": "Dark"},
    ]


class TestUpgrade1028:
    @pytest.fixture(autouse=True)
    def _setup(self, integration):
        self.portal = integration["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        self.setup_tool = self.portal.portal_setup
        self.setup_tool.setLastVersionForProfile(PROFILE, "1027")

    def _store(self, **entries):
        """Write the record as an older site has it: no `theme` unless given."""
        fields = {k: v for k, v in api.portal.get_registry_record(RECORD).items() if k != "theme"}
        api.portal.set_registry_record(RECORD, {**fields, **entries})

    def _as_a_1027_site(self):
        """The state 1027 leaves before Blicca's 1014: copper in `backgroundColor`."""
        self._store(backgroundColor=palette(COPPER_STYLE))
        self.setup_tool.setLastVersionForProfile(BLICCA_PROFILE, "1013")

    def test_copper_moves_into_the_theme_entry(self):
        self._as_a_1027_site()
        self.setup_tool.upgradeProfile(PROFILE, dest="1028")
        assert list(themes()) == ["grey", "copper", "accent", "dark"]
        assert "--block-background" in themes()["copper"]["style"]
        assert "backgroundColor" not in api.portal.get_registry_record(RECORD)

    def test_runs_blicca_s_1014_first(self):
        self._as_a_1027_site()
        self.setup_tool.upgradeProfile(PROFILE, dest="1028")
        (blicca_version,) = self.setup_tool.getLastVersionForProfile(BLICCA_PROFILE)
        assert int(blicca_version) >= 1014

    def test_drops_the_entry_1027_writes_after_blicca_s_1014(self):
        """On a site coming from 1026, 1027 writes `backgroundColor` once Blicca has `theme`."""
        self._store(theme=palette(), backgroundColor=palette(COPPER_STYLE))
        self.setup_tool.upgradeProfile(PROFILE, dest="1028")
        assert "backgroundColor" not in api.portal.get_registry_record(RECORD)
        assert "--copper-inset" in themes()["copper"]["style"]

    def test_leaves_the_other_style_fields_alone(self):
        self._as_a_1027_site()
        before = api.portal.get_registry_record(RECORD)
        self.setup_tool.upgradeProfile(PROFILE, dest="1028")
        after = api.portal.get_registry_record(RECORD)
        kept = {k: v for k, v in before.items() if k != "backgroundColor"}
        assert {k: v for k, v in after.items() if k != "theme"} == kept

    def test_reaches_the_profile_version(self):
        self._as_a_1027_site()
        self.setup_tool.upgradeProfile(PROFILE, dest="1028")
        assert self.setup_tool.getLastVersionForProfile(PROFILE) == ("1028",)
