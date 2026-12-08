import argparse
from getpass import getpass

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.services.institution_setup import (
    INSTITUTION_ADMIN_PERMISSIONS,
    provision_institution_admin_role,
)
from app.services.platform_bootstrap import (
    PLATFORM_PERMISSIONS,
    bootstrap_platform_admin,
)

BOOTSTRAP_LOCK_NAME = "pacucoa_platform_admin_bootstrap"
INSTITUTION_ROLE_LOCK_NAME = "pacucoa_institution_admin_provision"


def bootstrap_admin() -> int:
    print("PACUCOA Platform Administrator Bootstrap")
    print("This operation is intended for initial platform setup only.\n")

    email = input("Administrator email: ").strip().lower()
    full_name = input("Administrator full name: ").strip()

    password = getpass("Administrator password (minimum 12 characters): ")
    confirmation = getpass("Confirm administrator password: ")

    if password != confirmation:
        print("Passwords do not match.")
        return 1

    initial_session = SessionLocal()
    connection = None
    db = None
    lock_acquired = False

    try:
        engine = initial_session.get_bind()

        if engine.dialect.name != "mysql":
            print("Bootstrap requires the configured MySQL database.")
            return 1

        initial_session.close()
        connection = engine.connect()
        db = Session(bind=connection, join_transaction_mode="control_fully")

        lock_result = connection.scalar(
            text("SELECT GET_LOCK(:lock_name, 0)"),
            {"lock_name": BOOTSTRAP_LOCK_NAME},
        )

        if lock_result != 1:
            print("Another bootstrap process is running, or the lock could not be acquired.")
            return 1

        lock_acquired = True

        try:
            user = bootstrap_platform_admin(
                db=db,
                email=email,
                full_name=full_name,
                password=password,
            )
        except ValueError as exc:
            print(f"Bootstrap not completed: {exc}")
            return 1

        print("\nInitial platform administrator created successfully.")
        print(f"Administrator: {user.email}")
        print("Global permissions assigned:")
        for code in PLATFORM_PERMISSIONS:
            print(f" - {code}")
        print("No password was displayed or stored in plaintext.")
        return 0

    finally:
        password = ""
        confirmation = ""

        if db is not None:
            db.rollback()

        if lock_acquired and connection is not None:
            try:
                connection.execute(
                    text("SELECT RELEASE_LOCK(:lock_name)"),
                    {"lock_name": BOOTSTRAP_LOCK_NAME},
                )
                connection.commit()
            except SQLAlchemyError:
                connection.rollback()
                print("Warning: Could not explicitly release the bootstrap lock.")

        if db is not None:
            db.close()

        if connection is not None:
            connection.close()


def provision_institution_admin() -> int:
    print("PACUCOA Institution Administrator Role Provisioning")

    initial_session = SessionLocal()
    connection = None
    db = None
    lock_acquired = False

    try:
        engine = initial_session.get_bind()

        if engine.dialect.name != "mysql":
            print("Role provisioning requires the configured MySQL database.")
            return 1

        initial_session.close()
        connection = engine.connect()
        db = Session(bind=connection, join_transaction_mode="control_fully")

        lock_result = connection.scalar(
            text("SELECT GET_LOCK(:lock_name, 0)"),
            {"lock_name": INSTITUTION_ROLE_LOCK_NAME},
        )

        if lock_result != 1:
            print("Another role provisioning process is running, or the lock could not be acquired.")
            return 1

        lock_acquired = True

        role = provision_institution_admin_role(db)

        print("\nInstitution Administrator role is ready.")
        print(f"Role: {role.name}")
        print("Permissions linked:")
        for code in INSTITUTION_ADMIN_PERMISSIONS:
            print(f" - {code}")
        print("No users were assigned this role.")
        return 0

    except SQLAlchemyError as exc:
        print(f"Role provisioning failed: {exc}")
        return 1

    finally:
        if db is not None:
            db.rollback()

        if lock_acquired and connection is not None:
            try:
                connection.execute(
                    text("SELECT RELEASE_LOCK(:lock_name)"),
                    {"lock_name": INSTITUTION_ROLE_LOCK_NAME},
                )
                connection.commit()
            except SQLAlchemyError:
                connection.rollback()
                print("Warning: Could not explicitly release the provisioning lock.")

        if db is not None:
            db.close()

        if connection is not None:
            connection.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="PACUCOA platform administration CLI"
    )
    parser.add_argument(
        "command",
        choices=["bootstrap-admin", "provision-institution-admin"],
        help="Administrative setup command",
    )
    args = parser.parse_args()

    if args.command == "bootstrap-admin":
        raise SystemExit(bootstrap_admin())

    if args.command == "provision-institution-admin":
        raise SystemExit(provision_institution_admin())


if __name__ == "__main__":
    main()
