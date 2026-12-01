import hashlib
import secrets
import smtplib
import time

from email.message import EmailMessage
from flask import current_app, session
from werkzeug.security import generate_password_hash
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user, login_required
from app import db
from app.models import User

bp = Blueprint("auth", __name__)

@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name, email = request.form.get("name","").strip(), request.form.get("email","").strip().lower()
        password, role = request.form.get("password",""), request.form.get("role","candidate")
        if role not in ("candidate", "recruiter"): role = "candidate"
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email and a password of at least 8 characters.", "danger")
        elif User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "danger")
        else:
            user = User(name=name, email=email, role=role)
            user.set_password(password)
            db.session.add(user); db.session.commit()
            login_user(user)
            flash("Your account has been created.", "success")
            return redirect(url_for("auth.dashboard"))
    return render_template("auth/register.html")

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email","").strip().lower()
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(request.form.get("password","")):
            login_user(user)
            return redirect(url_for("auth.dashboard"))
        flash("Incorrect email or password.", "danger")
    return render_template("auth/login.html")

@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.home"))

@bp.route("/dashboard")
@login_required
def dashboard():
    if current_user.role == "candidate": return redirect(url_for("candidate.dashboard"))
    if current_user.role == "recruiter": return redirect(url_for("recruiter.dashboard"))
    return redirect(url_for("admin.dashboard"))

def send_reset_otp(email, otp):
    """Send a password reset OTP to the user's email."""

    message = EmailMessage()
    message["Subject"] = "UHL Careers - Password Reset OTP"
    message["From"] = current_app.config["MAIL_DEFAULT_SENDER"]
    message["To"] = email

    message.set_content(
        f"""
Hello,

Your UHL Careers password reset OTP is: {otp}

This OTP is valid for 10 minutes.

If you did not request a password reset, please ignore this email.

Regards,
UHL Careers Team
"""
    )

    with smtplib.SMTP_SSL(
        current_app.config["MAIL_SERVER"],
        current_app.config["MAIL_PORT"]
    ) as server:

        server.login(
            current_app.config["MAIL_USERNAME"],
            current_app.config["MAIL_PASSWORD"]
        )

        server.send_message(message)


@bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        user = User.query.filter_by(email=email).first()

        # Do not reveal whether an email is registered.
        if not user:
            flash(
                "If that email is registered, a reset OTP will be sent.",
                "info"
            )
            return redirect(url_for("auth.forgot_password"))

        otp = str(secrets.randbelow(900000) + 100000)

        # Store a hash of the OTP, not the actual OTP.
        session["reset_email"] = email
        session["reset_otp_hash"] = hashlib.sha256(
            otp.encode()
        ).hexdigest()
        session["reset_otp_expiry"] = time.time() + 600
        session["reset_verified"] = False

        try:
            send_reset_otp(email, otp)
            flash("A 6-digit OTP has been sent to your email.", "success")
            return redirect(url_for("auth.verify_reset_otp"))

        except Exception:
            session.pop("reset_email", None)
            session.pop("reset_otp_hash", None)
            session.pop("reset_otp_expiry", None)
            session.pop("reset_verified", None)

            current_app.logger.exception("Password reset email failed")
            flash(
                "Unable to send OTP. Check the email settings and try again.",
                "danger"
            )

    return render_template("auth/forgot_password.html")


@bp.route("/verify-reset-otp", methods=["GET", "POST"])
def verify_reset_otp():

    if not session.get("reset_email"):
        flash("Please request a password reset first.", "warning")
        return redirect(url_for("auth.forgot_password"))

    if request.method == "POST":

        entered_otp = request.form.get("otp", "").strip()

        if time.time() > session.get("reset_otp_expiry", 0):
            session.pop("reset_otp_hash", None)
            session.pop("reset_otp_expiry", None)
            session.pop("reset_verified", None)

            flash("OTP expired. Please request a new one.", "danger")
            return redirect(url_for("auth.forgot_password"))

        entered_hash = hashlib.sha256(
            entered_otp.encode()
        ).hexdigest()

        if secrets.compare_digest(
            entered_hash,
            session.get("reset_otp_hash", "")
        ):
            session["reset_verified"] = True
            session.pop("reset_otp_hash", None)

            flash("Email verified. Create your new password.", "success")
            return redirect(url_for("auth.reset_password"))

        flash("Incorrect OTP. Please try again.", "danger")

    return render_template("auth/verify_otp.html")


@bp.route("/reset-password", methods=["GET", "POST"])
def reset_password():

    if (
        not session.get("reset_verified")
        or time.time() > session.get("reset_otp_expiry", 0)
    ):
        session.pop("reset_email", None)
        session.pop("reset_otp_hash", None)
        session.pop("reset_otp_expiry", None)
        session.pop("reset_verified", None)

        flash("Your verification has expired. Please request a new OTP.", "warning")
        return redirect(url_for("auth.forgot_password"))

    if request.method == "POST":

        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")

        elif password != confirm_password:
            flash("Passwords do not match.", "danger")

        else:
            email = session.get("reset_email")
            user = User.query.filter_by(email=email).first()

            if not user:
                flash("Account not found.", "danger")
                return redirect(url_for("auth.forgot_password"))

            user.set_password(password)
            db.session.commit()

            session.pop("reset_email", None)
            session.pop("reset_otp_hash", None)
            session.pop("reset_otp_expiry", None)
            session.pop("reset_verified", None)

            flash("Password changed successfully. Please log in.", "success")
            return redirect(url_for("auth.login"))

    return render_template("auth/reset_password.html")
