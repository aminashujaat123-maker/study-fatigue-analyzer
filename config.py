import os
from dotenv import load_dotenv

load_dotenv()

# ==========================
# Base Directory
# ==========================
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:

    # ==========================
    # Security
    # ==========================
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "study_fatigue_secret_key"
    )

    # ==========================
    # Database
    # ==========================
    SQLALCHEMY_DATABASE_URI = (
        "sqlite:///" +
        os.path.join(BASE_DIR, "database", "study_fatigue.db")
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ==========================
    # Upload Folder
    # (Future AI Reports / Images)
    # ==========================
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

    # ==========================
    # Maximum Upload Size
    # ==========================
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024