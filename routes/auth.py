from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from extensions import db, bcrypt
from models.user import User

auth = Blueprint("auth", __name__)


# =====================================
# SIGNUP
# =====================================

@auth.route("/signup", methods=["GET", "POST"])
def signup():

    # Already Logged In
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    # Form Submitted
    if request.method == "POST":

        full_name = request.form.get("name")
        email = request.form.get("email").strip().lower()
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        # Empty Fields
        if not full_name or not email or not password or not confirm_password:
            flash("Please fill all fields.", "warning")
            return redirect(url_for("auth.signup"))

        # Password Match
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("auth.signup"))

        # Existing Email
        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("Email already registered.", "warning")
            return redirect(url_for("auth.signup"))

        # Hash Password
        hashed_password = bcrypt.generate_password_hash(
            password
        ).decode("utf-8")

        # Create User
        new_user = User(
            full_name=full_name,
            email=email,
            password=hashed_password
        )

        db.session.add(new_user)
        db.session.commit()

        flash(
            "Account created successfully. Please login.",
            "success"
        )

        return redirect(url_for("auth.login"))

    return render_template("signup.html")


# =====================================
# LOGIN
# =====================================

@auth.route("/login", methods=["GET", "POST"])
def login():

    # Already Logged In
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":

        email = request.form.get("email").strip().lower()
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()

        if user and bcrypt.check_password_hash(
            user.password,
            password
        ):

            login_user(user)

            flash(
                f"Welcome, {user.full_name}!",
                "success"
            )

            return redirect(url_for("main.dashboard"))

        flash(
            "Invalid email or password.",
            "danger"
        )

        return redirect(url_for("auth.login"))

    return render_template("login.html")


# =====================================
# LOGOUT
# =====================================

@auth.route("/logout")
@login_required
def logout():

    logout_user()

    flash(
        "You have been logged out.",
        "success"
    )

    return redirect(url_for("auth.login"))