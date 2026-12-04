import argparse
from getpass import getpass

from src.application.services.club_operations import ClubOperations
from src.infrastructure.database.connection import make_session_factory


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a PuckPulse administrator")
    parser.add_argument("username")
    args = parser.parse_args()
    password = getpass("Password: ")
    if password != getpass("Repeat password: "):
        parser.error("Passwords do not match")
    ClubOperations(make_session_factory()).register(args.username, password, "admin")
    print("Administrator created.")
