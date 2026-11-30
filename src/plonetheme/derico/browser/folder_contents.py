"""@@folder_contents rendered by mockup's pat-filemanager.

pat-filemanager reads everything else from plone.restapi, so the view only
hands it the folder, the portal root and the types that open at ``/view``.
The portal root is the top site of the URL, as pat-structure's
``urlStructure.base`` is: a multilingual language folder (``/de``) is a
navigation root, and breadcrumbs scoped to it would trap the user there.
"""

from plone import api
from plone.app.content.utils import json_dumps
from plone.base.utils import get_top_site_from_url
from Products.Five.browser import BrowserView


class FileManagerFolderContentsView(BrowserView):
    """Mount pat-filemanager on a folder."""

    def options(self):
        site = get_top_site_from_url(self.context, self.request)
        view_action_types = api.portal.get_registry_record(
            "plone.types_use_view_action_in_listings", default=[]
        )
        return json_dumps({
            "contextUrl": self.context.absolute_url(),
            "portalUrl": site.absolute_url(),
            "viewActionTypes": list(view_action_types),
        })
