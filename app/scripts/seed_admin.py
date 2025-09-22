import sys
import os
import argparse

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.db.db import init_db
from app.models.user import User
from app.core.security import hash_password

ADMIN_EMAIL = "mscoe@optiva.com"
ADMIN_ROLE = "admin"

def main():
    parser = argparse.ArgumentParser(description="Seed or update the MS COE admin user")
    parser.add_argument(
        "-p", "--password",
        help="Admin password (if omitted, only create if not exists; if set, will update/reset password)",
        default=None,
        required=False
    )
    args = parser.parse_args()

    from app.config.loader import load_config
    config = load_config("config.yaml")
    db = init_db(config.database)
    SessionLocal = db["sessionmaker"]
    session = SessionLocal()
    try:
        existing = session.query(User).filter_by(email=ADMIN_EMAIL).first()
        if not existing:
            password = args.password or "Secret1.0"
            user = User(
                email=ADMIN_EMAIL,
                full_name="MS COE Admin",
                phone=None,
                hashed_password=hash_password(password),
                role=ADMIN_ROLE,
                is_active=True,
            )
            session.add(user)
            session.commit()
            print(f"Admin user '{ADMIN_EMAIL}' created with password: {password!r}")
        else:
            if args.password:
                existing.hashed_password = hash_password(args.password)
                session.commit()
                print(f"Admin user '{ADMIN_EMAIL}' password updated!")
            else:
                print(f"Admin user '{ADMIN_EMAIL}' already exists (no password change).")
    finally:
        session.close()

if __name__ == "__main__":
    main()
