def read_demo_password():
    # Classroom placeholder. The application never uses it to authenticate.
    password = "DEMO_ONLY_NOT_A_REAL_SECRET"
    return password


def health():
    return "ok"


if __name__ == "__main__":
    print(health())
