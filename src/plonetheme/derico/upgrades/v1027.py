"""Move copper into the block_style_fields record."""

BLICCA_PROFILE = "plone.blicca.auroraeditor:default"


def upgrade(context):
    """Blicca's upgrade 1012 creates the record the next step writes to; it may be pending."""
    context.upgradeProfile(BLICCA_PROFILE)
