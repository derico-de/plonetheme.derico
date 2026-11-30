"""@@folder_contents mounts pat-filemanager instead of pat-structure.

The override is registered on the theme's browser layer, so a site without
derico keeps plone.app.content's pat-structure listing.
"""

import json

import pytest
from bs4 import BeautifulSoup
from plone import api
from plone.app.testing import login
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from plone.app.testing import TEST_USER_NAME
from zope.component import getMultiAdapter
from zope.interface import alsoProvides
from zope.interface import noLongerProvides

from plonetheme.derico.interfaces import IPlonethemeDericoLayer


class TestFolderContents:
    @pytest.fixture(autouse=True)
    def _setup(self, integration):
        self.portal = integration["portal"]
        self.request = integration["request"]
        setRoles(self.portal, TEST_USER_ID, ["Manager"])
        login(self.portal, TEST_USER_NAME)
        self.folder = api.content.create(
            container=self.portal, type="Folder", id="docs", title="Docs"
        )

    def render(self):
        view = getMultiAdapter((self.folder, self.request), name="folder_contents")
        return BeautifulSoup(view(), "html.parser")

    def test_derico_layer_mounts_filemanager(self):
        alsoProvides(self.request, IPlonethemeDericoLayer)
        soup = self.render()
        assert soup.select_one(".pat-structure") is None
        options = json.loads(soup.select_one(".pat-filemanager")["data-pat-filemanager"])
        assert options["contextUrl"] == self.folder.absolute_url()
        assert options["portalUrl"] == self.portal.absolute_url()

    def test_view_action_types_follow_the_registry(self):
        api.portal.set_registry_record(
            "plone.types_use_view_action_in_listings", ["Image", "File", "Video"]
        )
        alsoProvides(self.request, IPlonethemeDericoLayer)
        options = json.loads(self.render().select_one(".pat-filemanager")["data-pat-filemanager"])
        assert options["viewActionTypes"] == ["Image", "File", "Video"]

    def test_without_derico_layer_keeps_structure(self):
        # The installed profile marks the test request with the layer.
        noLongerProvides(self.request, IPlonethemeDericoLayer)
        soup = self.render()
        assert soup.select_one(".pat-filemanager") is None
        assert soup.select_one(".pat-structure") is not None
