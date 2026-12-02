"""Rename the backgroundColor entry of block_style_fields to theme."""

from plone import api


BLICCA_PROFILE = "plone.blicca.auroraeditor:default"
RECORD = "plone.blicca.auroraeditor.block_style_fields"
# The theme's name until Blicca's upgrade step 1014.
LEGACY_THEME = "backgroundColor"


def upgrade(context):
    """Run Blicca's 1014 if it is pending, then drop the old entry.

    On a site coming from 1026, step 1027 writes ``backgroundColor`` after
    Blicca's 1014 has already moved it, so the entry comes back. The next
    import step writes the ``theme`` entry this one leaves out.
    """
    context.upgradeProfile(BLICCA_PROFILE)
    fields = dict(api.portal.get_registry_record(RECORD))
    if fields.pop(LEGACY_THEME, None) is not None:
        api.portal.set_registry_record(RECORD, fields)
