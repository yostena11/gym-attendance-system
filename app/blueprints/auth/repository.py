from app.models import User


def get_user_by_username(username: str) -> User | None:
    return User.query.filter_by(username=username).first()