import os


def read_demo_password():
    password = os.getenv("DEMO_PASSWORD")
    if not password:
        raise RuntimeError("DEMO_PASSWORD environment variable is required.")
    return password


def health():
    return "ok"


if __name__ == "__main__":
    print(health())