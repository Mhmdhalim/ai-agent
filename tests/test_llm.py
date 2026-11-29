import logging
from unittest.mock import MagicMock

import httpx
import pytest
from openai import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    RateLimitError,
)

from llm import request_completion

# ========================================
# Fixtures
# ========================================


@pytest.fixture
def client():
    return MagicMock()


@pytest.fixture
def messages():
    return [{"role": "user", "content": "Hello"}]


# ========================================
# Helper Function
# ========================================


def create_http_response(status_code):
    return httpx.Response(
        status_code=status_code,
        request=httpx.Request("POST", "https://openrouter.ai/api/v1/chat/completions"),
    )


# ========================================
# Test 1: Successful Response
# ========================================


def test_successful_response(client, messages):

    response = MagicMock()

    client.chat.completions.create.return_value = response

    result = request_completion(client, messages)

    assert result is response

    client.chat.completions.create.assert_called_once()


# ========================================
# Tests 2-7: API Errors
# ========================================


@pytest.mark.parametrize(
    "error, expected",
    [
        (
            AuthenticationError(
                "Invalid API key", response=create_http_response(401), body=None
            ),
            "API authentication failed.",
        ),
        (
            RateLimitError(
                "Rate limit exceeded", response=create_http_response(429), body=None
            ),
            "API rate limit exceeded.",
        ),
        (
            APITimeoutError(request=httpx.Request("POST", "https://example.com")),
            "API request timed out.",
        ),
        (
            APIConnectionError(request=httpx.Request("POST", "https://example.com")),
            "Could not connect to the API.",
        ),
        (
            BadRequestError(
                "Invalid request", response=create_http_response(400), body=None
            ),
            "Invalid API request.",
        ),
        (
            APIError(
                "Unexpected error",
                request=httpx.Request("POST", "https://example.com"),
                body=None,
            ),
            "An unexpected API error occurred.",
        ),
    ],
)
def test_api_errors(client, messages, caplog, error, expected):

    client.chat.completions.create.side_effect = error

    with caplog.at_level(logging.ERROR):
        result = request_completion(client, messages)

    assert result is None

    assert expected in caplog.text

    client.chat.completions.create.assert_called_once()
