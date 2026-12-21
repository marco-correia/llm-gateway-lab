from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class ModelPrice:
    """Price in USD per million tokens."""

    input_per_mtok: Decimal
    output_per_mtok: Decimal


PRICES: Mapping[str, ModelPrice] = {
    "fake-small": ModelPrice(
        input_per_mtok=Decimal("0.25"), output_per_mtok=Decimal("1.25")
    ),
    "fake-large": ModelPrice(
        input_per_mtok=Decimal("3.00"), output_per_mtok=Decimal("15.00")
    ),
}
