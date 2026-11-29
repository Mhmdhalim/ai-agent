def request_approval(function_name: str, args: dict) -> bool:

    print("\nApproval required")
    print(f"Function: {function_name}")

    for key, value in args.items():
        print(f"{key}: {value}")

    answer = input("Allow this operation? (y/n): ")

    return answer.strip().lower() == "y"


if __name__ == "__main__":
    result = request_approval(
        "write_file", {"file_path": "hello.txt", "content": "Hello World"}
    )

    print(result)
