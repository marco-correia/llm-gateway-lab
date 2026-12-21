from dataclasses import dataclass
from itertools import cycle, islice
from typing import Literal, Protocol


@dataclass(frozen=True)
class Usage:
    input_tokens: int
    output_tokens: int


FinishReason = Literal["stop", "length"]


@dataclass(frozen=True)
class ProviderResponse:
    text: str
    model: str
    usage: Usage
    finish_reason: FinishReason


class Provider(Protocol):
    """An LLM backend the gateway can call.

    Implementations adapt one vendor's API to this shape. They report
    usage as the vendor measured it and never estimate it themselves.
    """

    def complete(
        self, *, model: str, prompt: str, max_output_tokens: int
    ) -> ProviderResponse:
        """Generate a completion for `prompt` using `model`.

        Returns the generated text, the token usage reported by the
        provider, and why generation stopped: "stop" if the model
        finished on its own, "length" if it hit `max_output_tokens`.
        """
        ...


FAKE_WORDS: tuple[str, ...] = ("lorem", "ipsum", "dolor", "sit", "amet")


class FakeProvider:
    """Deterministic provider for development and tests."""

    def complete(
        self, *, model: str, prompt: str, max_output_tokens: int
    ) -> ProviderResponse:
        input_tokens = len(prompt.split())
        desired_length = max(5, 2 * input_tokens)
        output_tokens = min(desired_length, max_output_tokens)

        text = " ".join(islice(cycle(FAKE_WORDS), output_tokens))
        usage = Usage(input_tokens=input_tokens, output_tokens=output_tokens)
        finish_reason: FinishReason = (
            "length" if desired_length > max_output_tokens else "stop"
        )

        return ProviderResponse(
            text=text, model=model, usage=usage, finish_reason=finish_reason
        )
