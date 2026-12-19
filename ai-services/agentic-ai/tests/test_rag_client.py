import httpx
import pytest
import respx

from agentic_ai.tools.rag_client import RAGClient


@pytest.mark.asyncio
@respx.mock
async def test_ask_returns_rag_response():
    client = RAGClient()

    expected_response = {
        "question": "When do reward points expire?",
        "answer": "Reward points expire according to the policy.",
        "sources": [
            {
                "document_id": "test-document",
                "chunk_id": "test-chunk",
                "chunk_index": 0,
                "similarity_score": 0.85,
            }
        ],
    }

    route = respx.post(
        "http://localhost:8003/api/v1/rag/ask"
    ).mock(
        return_value=httpx.Response(
            200,
            json=expected_response,
        )
    )

    result = await client.ask(
        question="When do reward points expire?",
        top_k=5,
    )

    assert route.called
    assert result == expected_response

    request_payload = route.calls.last.request.read()

    assert request_payload == (
        b'{"question":"When do reward points expire?","top_k":5}'
    )

from agentic_ai.tools.rag_client import RAGClientError


@pytest.mark.asyncio
@respx.mock
async def test_ask_handles_http_error():
    respx.post(
        "http://localhost:8003/api/v1/rag/ask"
    ).mock(
        return_value=httpx.Response(500)
    )

    client = RAGClient()

    with pytest.raises(RAGClientError, match="HTTP 500"):
        await client.ask("When do reward points expire?")


@pytest.mark.asyncio
@respx.mock
async def test_ask_handles_connection_error():
    respx.post(
        "http://localhost:8003/api/v1/rag/ask"
    ).mock(
        side_effect=httpx.ConnectError(
            "Connection refused"
        )
    )

    client = RAGClient()

    with pytest.raises(
        RAGClientError,
        match="Unable to connect to RAG service",
    ):
        await client.ask("When do reward points expire?")


@pytest.mark.asyncio
@respx.mock
async def test_ask_handles_timeout():
    respx.post(
        "http://localhost:8003/api/v1/rag/ask"
    ).mock(
        side_effect=httpx.ReadTimeout(
            "Request timed out"
        )
    )

    client = RAGClient()

    with pytest.raises(
        RAGClientError,
        match="RAG service request timed out",
    ):
        await client.ask("When do reward points expire?")


CUSTOMER_PROFILE_URL = (
    "http://localhost:8003/api/v1/llm/customer-profile/summary"
)


@pytest.mark.asyncio
@respx.mock
async def test_summarize_customer_profile_returns_summary():
    profile = {
        "customer_reference": "CUST-1001",
        "first_name": "John",
        "last_name": "Smith",
        "status": "ACTIVE",
    }

    expected_response = {
        "summary": "John Smith is an active customer."
    }

    route = respx.post(CUSTOMER_PROFILE_URL).mock(
        return_value=httpx.Response(
            200,
            json=expected_response,
        )
    )

    client = RAGClient()

    result = await client.summarize_customer_profile(profile)

    assert route.called
    assert result == expected_response


@pytest.mark.asyncio
@respx.mock
async def test_summarize_customer_profile_handles_http_error():
    respx.post(CUSTOMER_PROFILE_URL).mock(
        return_value=httpx.Response(500)
    )

    client = RAGClient()

    with pytest.raises(RAGClientError, match="HTTP 500"):
        await client.summarize_customer_profile({})


@pytest.mark.asyncio
@respx.mock
async def test_summarize_customer_profile_handles_connection_error():
    respx.post(CUSTOMER_PROFILE_URL).mock(
        side_effect=httpx.ConnectError("Connection refused")
    )

    client = RAGClient()

    with pytest.raises(
        RAGClientError,
        match="Unable to connect to RAG service",
    ):
        await client.summarize_customer_profile({})


@pytest.mark.asyncio
@respx.mock
async def test_summarize_customer_profile_handles_timeout():
    respx.post(CUSTOMER_PROFILE_URL).mock(
        side_effect=httpx.ReadTimeout("Request timed out")
    )

    client = RAGClient()

    with pytest.raises(
        RAGClientError,
        match="Customer profile summarization timed out",
    ):
        await client.summarize_customer_profile({})
