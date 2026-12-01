"""Offer copper as the second block background."""

from .v1025 import import_legacy_backgrounds


def import_1026(context):
    import_legacy_backgrounds(context, "plonetheme.derico.upgrades:1026")
