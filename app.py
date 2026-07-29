from flask import Flask, render_template

from flask_login import login_required, current_user

from config import Config

from extensions import db, bcrypt, login_manager
from datetime import timezone

from routes.auth import auth
from routes.main import main
from models.user import User
from models.monitoring import MonitoringSession


# =====================================
# Create Flask App
# =====================================

app = Flask(__name__)


# =====================================
# Load Configuration
# =====================================

app.config.from_object(Config)

app.secret_key = Config.SECRET_KEY


# =====================================
# Initialize Extensions
# =====================================

db.init_app(app)

bcrypt.init_app(app)

login_manager.init_app(app)


# =====================================
# Register Blueprints
# =====================================

app.register_blueprint(auth)
app.register_blueprint(main)


# =====================================
# Create Database Tables
# =====================================

with app.app_context():
    db.create_all()

# =====================================
# Template Filter: UTC -> Local Time
# =====================================

@app.template_filter("local_time")
def local_time_filter(dt):
    if dt is None:
        return "-"

    # Batao ke ye time UTC hai
    utc_dt = dt.replace(tzinfo=timezone.utc)

    # System ke actual local timezone mein convert karo (auto-detect)
    local_dt = utc_dt.astimezone()

    return local_dt.strftime("%d-%m-%Y %I:%M %p")

# =====================================
# Home Page
# =====================================

@app.route("/")
def home():
    return render_template("index.html")



# =====================================
# Run Server
# =====================================

if __name__ == "__main__":
    app.run(debug=True)