"""Register the copper block background."""

from plone.registry.interfaces import IRegistry
from zope.component import getUtility


BLICCA_PROFILE = "plone.blicca.auroraeditor:default"
BACKGROUNDS_RECORD = "plone.blicca.auroraeditor.block_backgrounds"


def upgrade(context):
    """The record arrives with Blicca's upgrade 1006, which may still be pending."""
    context.upgradeProfile(BLICCA_PROFILE)


def import_legacy_backgrounds(context, profile_id):
    """Write the old record, unless Blicca's upgrade 1012 already removed it.

    A site that reaches here through Blicca 1012 gets copper from upgrade 1027.
    """
    if BACKGROUNDS_RECORD in getUtility(IRegistry).records:
        context.runImportStepFromProfile(f"profile-{profile_id}", "plone.app.registry")


def import_1025(context):
    import_legacy_backgrounds(context, "plonetheme.derico.upgrades:1025")
