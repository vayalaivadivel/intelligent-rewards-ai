from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from rag_service.services.llm_service import LLMService


@pytest.fixture
def llm_service():
    service = LLMService.__new__(LLMService)
    service.client = MagicMock()
    service.model = "gpt-4.1-mini"
    service.max_output_tokens = 1000
    return service


def test_generate_returns_llm_response(llm_service):
    llm_service.client.chat.completions.create.return_value = (
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content="Customer profile summary."
                    )
                )
            ],
            usage=SimpleNamespace(
                prompt_tokens=50,
                completion_tokens=20,
            ),
        )
    )

    result = llm_service.generate(
        system_prompt="You are a customer assistant.",
        user_prompt="Summarize the customer profile.",
    )

    assert result == "Customer profile summary."

    llm_service.client.chat.completions.create.assert_called_once()


@pytest.mark.parametrize(
    "system_prompt",
    ["", "   "],
)
def test_generate_rejects_empty_system_prompt(
    llm_service,
    system_prompt,
):
    with pytest.raises(
        ValueError,
        match="System prompt cannot be empty",
    ):
        llm_service.generate(
            system_prompt=system_prompt,
            user_prompt="Summarize customer profile.",
        )


@pytest.mark.parametrize(
    "user_prompt",
    ["", "   "],
)
def test_generate_rejects_empty_user_prompt(
    llm_service,
    user_prompt,
):
    with pytest.raises(
        ValueError,
        match="User prompt cannot be empty",
    ):
        llm_service.generate(
            system_prompt="You are a customer assistant.",
            user_prompt=user_prompt,
        )


def test_generate_rejects_empty_llm_response(llm_service):
    llm_service.client.chat.completions.create.return_value = (
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(content=None)
                )
            ],
            usage=None,
        )
    )

    with pytest.raises(
        RuntimeError,
        match="LLM returned an empty response",
    ):
        llm_service.generate(
            system_prompt="You are a customer assistant.",
            user_prompt="Summarize customer profile.",
        )
