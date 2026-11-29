import logging

from openai import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    OpenAI,
    RateLimitError,
)

from schemas import available_tools

logger = logging.getLogger(__name__)


def request_completion(client: OpenAI, messages: list[dict]):

    try:
        return client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=available_tools,
            tool_choice="auto",
        )

    except AuthenticationError:
        logger.error("API authentication failed.")

    except RateLimitError:
        logger.error("API rate limit exceeded.")

    except APITimeoutError:
        logger.error("API request timed out.")

    except APIConnectionError:
        logger.error("Could not connect to the API.")

    except BadRequestError:
        logger.error("Invalid API request.")

    except APIError:
        logger.error("An unexpected API error occurred.")

    return None
