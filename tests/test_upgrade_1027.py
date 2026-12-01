"""Upgrade step 1026 -> 1027: copper moves into the `block_style_fields` record."""

import pytest
from plone import api
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID


PROFILE = "plonetheme.derico:default"
BLICCA_PROFILE = "plone.blicca.auroraeditor:default"
RECORD = "plone.blicca.auroraeditor.block_style_fields"
BLICCA_BACKGROUNDS = ["grey", "accent", "dark"]


def definitions():
    """The `backgroundColor` definitions by name."""
    return {d["name"]: d for d in api.portal.get_registry_record(RECORD)["backgroundColor"]}


class TestUpgrade1027:
    @pytest.fixture(autouse=True)
    def _setup(self, integration):
        """The state Blicca's 1012 leaves: copper has its label and no style."""
        self.portal = integration["portal"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        fields = dict(api.portal.get_registry_record(RECORD))
        fields["backgroundColor"] = [
            {"name": "grey", "label": "Grey"},
            {"name": "copper", "label": "Copper"},
            {"name": "accent", "label": "Accent"},
            {"name": "dark", "label": "Dark"},
        ]
        api.portal.set_registry_record(RECORD, fields)
        self.setup_tool = self.portal.portal_setup
        self.setup_tool.setLastVersionForProfile(PROFILE, "1026")

    def test_gives_copper_its_style(self):
        self.setup_tool.upgradeProfile(PROFILE, dest="1027")
        definitions = {
            d["name"]: d for d in api.portal.get_registry_record(RECORD)["backgroundColor"]
        }
        assert definitions["copper"]["label"] == "Copper"
        assert "--block-background" in definitions["copper"]["style"]

    def test_keeps_the_order_and_blicca_s_slots(self):
        self.setup_tool.upgradeProfile(PROFILE, dest="1027")
        assert list(definitions()) == ["grey", "copper", "accent", "dark"]
        assert all("style" in definitions()[name] for name in BLICCA_BACKGROUNDS)

    def test_leaves_the_other_style_fields_alone(self):
        before = api.portal.get_registry_record(RECORD)
        self.setup_tool.upgradeProfile(PROFILE, dest="1027")
        after = api.portal.get_registry_record(RECORD)
        assert {k: v for k, v in after.items() if k != "backgroundColor"} == {
            k: v for k, v in before.items() if k != "backgroundColor"
        }

    def test_runs_after_blicca_1012(self):
        """On a site Blicca has not upgraded, its 1012 runs first and creates the record."""
        self.setup_tool.setLastVersionForProfile(BLICCA_PROFILE, "1011")
        self.setup_tool.upgradeProfile(PROFILE, dest="1027")
        (blicca_version,) = self.setup_tool.getLastVersionForProfile(BLICCA_PROFILE)
        assert int(blicca_version) >= 1012
        assert (
            "style"
            in {d["name"]: d for d in api.portal.get_registry_record(RECORD)["backgroundColor"]}[
                "copper"
            ]
        )

    def test_leaves_the_other_registry_records_alone(self):
        api.portal.set_registry_record("plone.navigation_depth", 5)
        self.setup_tool.upgradeProfile(PROFILE, dest="1027")
        assert api.portal.get_registry_record("plone.navigation_depth") == 5

    def test_reaches_the_profile_version(self):
        self.setup_tool.upgradeProfile(PROFILE, dest="1027")
        assert self.setup_tool.getLastVersionForProfile(PROFILE) == ("1027",)
