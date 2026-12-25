"""Move to the stock templates with Clara."""

CLARA_PROFILE = "plonetheme.clara:default"


def upgrade(context):
    """Clara's upgrade 1010 brings the stock footer back; the next step hides it."""
    context.upgradeProfile(CLARA_PROFILE)
