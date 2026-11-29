import logging
import os

from dotenv import load_dotenv
from openai import OpenAI

from call_function import call_function
from cli import parse_arguments
from config import MAX_ITERATIONS, MAX_TOOL_CALLS
from logger import setup_logging
from prompts import SYSTEM_PROMPT
from schemas import available_tools

load_dotenv()

logger = logging.getLogger(__name__)


def get_client(api_key: str) -> OpenAI:
    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    return client


def generate_response(
    client: OpenAI, messages: list[dict], max_iterations: int = MAX_ITERATIONS
) -> str:

    total_prompt_tokens = 0
    total_completion_tokens = 0
    total_tool_calls = 0

    for iteration in range(max_iterations):
        logger.debug(f"Iteration: {iteration + 1}")

        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=available_tools,
            tool_choice="auto",
        )

        if response.usage is not None:
            total_prompt_tokens += response.usage.prompt_tokens
            total_completion_tokens += response.usage.completion_tokens

        message = response.choices[0].message

        if not message.tool_calls:
            logger.info(f"Total iterations: {iteration + 1}")
            logger.info(f"Prompt tokens: {total_prompt_tokens}")
            logger.info(f"Completion tokens: {total_completion_tokens}")
            logger.info(
                f"Total tokens: {total_prompt_tokens + total_completion_tokens}"
            )
            logger.info(f"Total tool calls: {total_tool_calls}")

            return message.content or ""

        messages.append(message.model_dump(exclude_none=True))

        limit_reached = False

        for tool_call in message.tool_calls:
            function_name = tool_call.function.name
            arguments = tool_call.function.arguments

            if total_tool_calls >= MAX_TOOL_CALLS:
                result = "Error: Maximum tool calls reached."
                limit_reached = True

            else:
                total_tool_calls += 1

                logger.info(f"Calling function: {function_name}")

                result = call_function(function_name, arguments)

                logger.debug(f"Tool returned: {function_name}")

            messages.append(
                {"role": "tool", "tool_call_id": tool_call.id, "content": result}
            )

        if limit_reached:
            logger.warning("Maximum tool calls reached.")

            return "Error: Maximum tool calls reached."

    logger.warning("Maximum iterations reached.")

    return "Error: Maximum iterations reached."


def main():

    args = parse_arguments()

    setup_logging(args.verbose)

    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        raise ValueError("OPENROUTER_API_KEY is missing")

    client = get_client(api_key)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if args.prompt is not None:
        messages.append({"role": "user", "content": args.prompt})

        answer = generate_response(client, messages, max_iterations=args.max_iterations)

        print(f"AI: {answer}")

        return

    while True:
        input_ = input("You: ")

        if input_.strip().lower() == "exit":
            print("Goodbye")
            break

        messages.append({"role": "user", "content": input_})

        answer = generate_response(client, messages, max_iterations=args.max_iterations)

        messages.append({"role": "assistant", "content": answer})

        print(f"AI: {answer}")


if __name__ == "__main__":
    main()
