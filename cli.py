import argparse


def parse_arguments():

    parser = argparse.ArgumentParser(
        prog="ai-agent", description="An AI-powered Python coding assistant."
    )

    parser.add_argument(
        "--prompt", type=str, help="Send a single prompt to the AI agent."
    )

    parser.add_argument(
        "--verbose", action="store_true", help="Display detailed execution information."
    )

    parser.add_argument(
        "--interactive", action="store_true", help="Start an interactive conversation."
    )
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=20,
        help="Maximum number of agent iterations.",
    )

    return parser.parse_args()


if __name__ == "__main__":
    args = parse_arguments()

    print(args)
