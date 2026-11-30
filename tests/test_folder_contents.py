"""@@folder_contents mounts pat-filemanager instead of pat-structure.

overrides.zcml replaces plone.app.content's view on every site of the
instance, also one without derico installed. On derico's layer the view is
registered again, to win over plone.pageletlayout's pat-structure pagelet.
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
from zope.interface import directlyProvides
from zope.publisher.interfaces.browser import IDefaultBrowserLayer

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

    def test_mounts_filemanager_with_folder_and_portal(self):
        soup = self.render()
        assert soup.select_one(".pat-structure") is None
        options = json.loads(soup.select_one(".pat-filemanager")["data-pat-filemanager"])
        assert options["contextUrl"] == self.folder.absolute_url()
        assert options["portalUrl"] == self.portal.absolute_url()

    def test_view_action_types_follow_the_registry(self):
        api.portal.set_registry_record(
            "plone.types_use_view_action_in_listings", ["Image", "File", "Video"]
        )
        options = json.loads(self.render().select_one(".pat-filemanager")["data-pat-filemanager"])
        assert options["viewActionTypes"] == ["Image", "File", "Video"]

    def test_derico_layer_wins_over_the_pagelet(self):
        assert IPlonethemeDericoLayer.providedBy(self.request)
        soup = self.render()
        assert soup.select_one(".pat-structure") is None
        assert soup.select_one(".pat-filemanager") is not None

    def test_site_without_addon_layers_mounts_filemanager(self):
        # A stock site: the request carries no add-on browser layer.
        directlyProvides(self.request, IDefaultBrowserLayer)
        soup = self.render()
        assert soup.select_one(".pat-structure") is None
        assert soup.select_one(".pat-filemanager") is not None
