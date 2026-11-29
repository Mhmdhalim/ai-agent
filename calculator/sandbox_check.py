import os
import socket

print("API key exists:", "OPENROUTER_API_KEY" in os.environ)

try:
    socket.create_connection(("1.1.1.1", 443), timeout=3)
    print("Network accessible")
except OSError:
    print("Network blocked")

try:
    with open("/workspace/check.txt", "w") as file:
        file.write("Hello")

    print("Writing allowed")

except OSError:
    print("Writing blocked")