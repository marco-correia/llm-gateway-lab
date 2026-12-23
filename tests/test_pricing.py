from decimal import Decimal

import pytest

from llm_gateway.errors import UnknownModelError
from llm_gateway.pricing import ModelPrice, calculate_cost, get_price

TEST_PRICE = ModelPrice(
    input_per_mtok=Decimal("2.00"), output_per_mtok=Decimal("10.00")
)


def test_get_price_raises_for_unknown_model() -> None:
    with pytest.raises(UnknownModelError) as exc_info:
        get_price("nope")

    assert exc_info.value.model == "nope"


@pytest.mark.parametrize(
    ("input_tokens", "output_tokens", "expected_cost"),
    [
        pytest.param(1_000_000, 0, Decimal("2.00"), id="input only"),
        pytest.param(0, 1_000_000, Decimal("10.00"), id="output only"),
        pytest.param(1, 1, Decimal("0.000012"), id="tiny counts"),
        pytest.param(0, 0, Decimal(0), id="zero tokens"),
    ],
)
def test_calculate_cost_returns_expected_usd(
    input_tokens: int, output_tokens: int, expected_cost: Decimal
) -> None:
    cost = calculate_cost(
        TEST_PRICE, input_tokens=input_tokens, output_tokens=output_tokens
    )

    assert cost == expected_cost
