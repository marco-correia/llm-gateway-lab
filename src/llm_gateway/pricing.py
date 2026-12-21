from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal


class UnknownModelError(Exception):
    def __init__(self, model: str) -> None:
        super().__init__(f"Unknown model: {model!r}")
        self.model = model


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

TOKENS_PER_MTOK = 1_000_000


def get_price(model: str) -> ModelPrice:
    """Raises UnknownModelError if model isn't priced."""

    try:
        return PRICES[model]
    except KeyError:
        raise UnknownModelError(model=model) from None


def calculate_cost(
    price: ModelPrice, *, input_tokens: int, output_tokens: int
) -> Decimal:
    input_cost = (input_tokens * price.input_per_mtok) / TOKENS_PER_MTOK
    output_cost = (output_tokens * price.output_per_mtok) / TOKENS_PER_MTOK

    return input_cost + output_cost
