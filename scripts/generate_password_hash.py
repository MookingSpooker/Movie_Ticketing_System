from getpass import getpass

from src.passwords import hash_password


def main() -> None:
    password = getpass("Demo password: ")
    if not password:
        raise SystemExit("Enter a non-empty password.")

    confirmation = getpass("Confirm demo password: ")
    if password != confirmation:
        raise SystemExit("Passwords do not match. Run the script again.")

    print(hash_password(password))


if __name__ == "__main__":
    main()