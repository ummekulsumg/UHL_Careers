import csv
import io
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import db
from app.models import User, Job, Application, Category
from sqlalchemy import func

bp = Blueprint("admin", __name__)


@bp.before_request
@login_required
def protect():
    if current_user.role != "admin":
        abort(403)


@bp.route("/dashboard")
def dashboard():
    manageable_users = (
        User.query.filter(User.role.in_(["candidate", "recruiter"]))
        .order_by(User.created_at.desc())
        .all()
    )

    return render_template(
        "admin/dashboard.html",
        users=User.query.count(),
        manageable_users=manageable_users,
        candidates=User.query.filter_by(role="candidate").count(),
        employers=User.query.filter_by(role="recruiter").count(),
        jobs=Job.query.count(),
        applications=Application.query.count(),
        status_counts=db.session.query(
            Application.status, func.count(Application.id)
        ).group_by(Application.status).all(),
        categories=Category.query.order_by(Category.name).all(),
        recent_jobs=Job.query.order_by(Job.created_at.desc()).limit(8).all()
    )


@bp.route("/users")
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=all_users)


# Admin can create a single Candidate or Recruiter account
@bp.route("/users/create", methods=["GET", "POST"])
def create_user():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "").strip()

        if not name or not email or not password:
            flash("Please fill in all the fields.", "danger")

        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")

        elif role not in ["candidate", "recruiter"]:
            flash("Please select Candidate or Recruiter.", "danger")

        elif User.query.filter_by(email=email).first():
            flash("This email address is already registered.", "danger")

        else:
            new_user = User(
                name=name,
                email=email,
                role=role
            )
            new_user.set_password(password)

            db.session.add(new_user)
            db.session.commit()

            flash(
                role.capitalize() + " account created successfully!",
                "success"
            )
            return redirect(url_for("admin.users"))

    return render_template("admin/create_user.html")


# Admin can bulk create Candidates or Recruiters via CSV upload or pasted text
@bp.route("/users/bulk-create", methods=["GET", "POST"])
def bulk_create_users():
    if request.method == "POST":
        file = request.files.get("csv_file")
        pasted_text = (request.form.get("bulk_text") or "").strip()

        rows = []

        if file and file.filename:
            if not file.filename.endswith(".csv"):
                flash("Please upload a valid .csv file.", "danger")
                return redirect(url_for("admin.bulk_create_users"))
            stream = io.StringIO(file.stream.read().decode("utf-8-sig"), newline=None)
            rows = list(csv.DictReader(stream))

        elif pasted_text:
            lines = [line.strip() for line in pasted_text.splitlines() if line.strip()]
            for line in lines:
                parts = [p.strip() for p in line.split(",")]
                if len(parts) >= 4:
                    rows.append({
                        "name": parts[0],
                        "email": parts[1],
                        "password": parts[2],
                        "role": parts[3],
                    })
        else:
            flash("Please upload a CSV file or paste user details.", "danger")
            return redirect(url_for("admin.bulk_create_users"))

        created_count = 0
        skipped_count = 0

        for row in rows:
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()
            password = (row.get("password") or "").strip()
            role = (row.get("role") or "").strip().lower()

            if (
                not name
                or not email
                or len(password) < 8
                or role not in ["candidate", "recruiter"]
                or User.query.filter_by(email=email).first()
            ):
                skipped_count += 1
                continue

            new_user = User(name=name, email=email, role=role)
            new_user.set_password(password)
            db.session.add(new_user)
            created_count += 1

        db.session.commit()
        flash(
            f"Bulk add complete: {created_count} accounts created, {skipped_count} skipped.",
            "success" if created_count > 0 else "warning",
        )
        return redirect(url_for("admin.dashboard"))

    return render_template("admin/bulk_create_users.html")


# Admin can delete Candidate or Recruiter accounts
@bp.route("/users/<int:user_id>/delete", methods=["POST"])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)

    if user.id == current_user.id or user.role == "admin":
        flash("You cannot delete an administrator account.", "danger")
        return redirect(url_for("admin.dashboard"))

    try:
        db.session.delete(user)
        db.session.commit()
        flash(f"{user.role.capitalize()} '{user.name}' has been deleted.", "success")
    except Exception:
        db.session.rollback()
        flash("Cannot delete user because they have active jobs or applications linked to their account.", "danger")

    return redirect(url_for("admin.dashboard"))


@bp.route("/jobs/<int:job_id>/toggle", methods=["POST"])
def toggle_job(job_id):
    job = Job.query.get_or_404(job_id)
    job.is_active = not job.is_active
    db.session.commit()

    flash("Job moderation setting updated.", "success")
    return redirect(url_for("admin.dashboard"))


@bp.route("/categories", methods=["POST"])
def add_category():
    name = request.form.get("name", "").strip()

    if name and not Category.query.filter_by(name=name).first():
        db.session.add(Category(name=name))
        db.session.commit()
        flash("Category added.", "success")
    else:
        flash("Enter a new category name.", "danger")

    return redirect(url_for("admin.dashboard"))


@bp.route("/users/<int:user_id>/role", methods=["POST"])
def change_role(user_id):
    user = User.query.get_or_404(user_id)
    role = request.form.get("role")

    if user.id == current_user.id:
        flash("You cannot change your own role.", "danger")

    elif role in ["candidate", "recruiter", "admin"]:
        user.role = role
        db.session.commit()
        flash("User role updated.", "success")

    return redirect(url_for("admin.users"))


@bp.route("/jobs")
def all_jobs():
    jobs = Job.query.order_by(Job.created_at.desc()).all()
    return render_template("admin/jobs.html", jobs=jobs)


@bp.route("/applications")
def all_applications():
    applications = Application.query.order_by(
        Application.applied_at.desc()
    ).all()

    return render_template(
        "admin/applications.html",
        applications=applications
    )


@bp.route("/users/<int:user_id>")
def user_detail(user_id):
    user = User.query.get_or_404(user_id)
    return render_template("admin/user_detail.html", user=user)
