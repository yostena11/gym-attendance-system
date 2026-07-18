import os

from app import create_app
from app.extensions import db
from app.models import User, UserRole

app = create_app()


def seed_admin():
    with app.app_context():
        username = os.getenv("DEFAULT_ADMIN_USERNAME", "admin")
        password = os.getenv("DEFAULT_ADMIN_PASSWORD", "Admin@123")

        admin = User.query.filter_by(username=username).first()

        if admin:
            print(f"Administrator '{username}' already exists.")
            return

        admin = User(
            username=username,
            full_name="System Administrator",
            role=UserRole.ADMIN,
            is_active=True,
            branch_id=None,
        )

        admin.set_password(password)

        db.session.add(admin)
        db.session.commit()

        print("========================================")
        print("Administrator created successfully!")
        print(f"Username : {username}")
        print(f"Password : {password}")
        print("Please change the password after first login.")
        print("========================================")


if __name__ == "__main__":
    seed_admin()