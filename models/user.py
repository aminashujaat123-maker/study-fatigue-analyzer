from datetime import datetime, UTC

from flask_login import UserMixin

from extensions import db, login_manager


# ==========================
# User Loader
# ==========================
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ==========================
# User Model
# ==========================
class User(UserMixin, db.Model):

    __tablename__ = "users"

    # Primary Key
    id = db.Column(db.Integer, primary_key=True)

    # User Information
    full_name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(120), unique=True, nullable=False)

    password = db.Column(db.String(255), nullable=False)

    # Account Status
    is_active = db.Column(db.Boolean, default=True)

    # Created Time
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(UTC)
    )

    def __repr__(self):
        return f"<User {self.email}>"