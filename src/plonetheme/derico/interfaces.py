"""Module where all interfaces, events and exceptions live."""

from plonetheme.clara.interfaces import IPlonethemeClaraLayer


class IPlonethemeDericoLayer(IPlonethemeClaraLayer):
    """Marker interface that defines a browser layer.

    Extends Clara's layer, so Clara's viewlets and template patches apply and
    a registration on this layer wins over Clara's.
    """
