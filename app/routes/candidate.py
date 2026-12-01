import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, current_app, send_from_directory
from flask_login import login_required, current_user
from app import db
from app.models import Job, Application, Category, Notification, Interview
from app.helpers import save_resume, notify, skill_match

bp = Blueprint("candidate", __name__)

def candidate_only():
    return current_user.is_authenticated and current_user.role == "candidate"

@bp.before_request
@login_required
def protect():
    if not candidate_only():
        abort(403)

@bp.route("/dashboard")
def dashboard():
    apps = Application.query.filter_by(candidate_id=current_user.id).order_by(Application.applied_at.desc()).all()
    return render_template("candidate/dashboard.html", applications=apps)

@bp.route("/profile", methods=["GET", "POST"])
def profile():
    if request.method == "POST":
        for field in ["phone","location","skills","experience","education"]:
            setattr(current_user, field, request.form.get(field,"").strip())
        db.session.commit(); flash("Profile updated.", "success")
        return redirect(url_for("candidate.profile"))
    return render_template("candidate/profile.html")

@bp.route("/jobs")
def jobs():
    q = request.args.get("q","").strip()
    location = request.args.get("location","").strip()
    category_id = request.args.get("category", type=int)
    query = Job.query.filter_by(is_active=True)
    if q: query = query.filter(Job.title.ilike(f"%{q}%") | Job.description.ilike(f"%{q}%") | Job.skills_required.ilike(f"%{q}%"))
    if location: query = query.filter(Job.location.ilike(f"%{location}%"))
    if category_id: query = query.filter_by(category_id=category_id)
    return render_template("candidate/jobs.html", jobs=query.order_by(Job.created_at.desc()).all(),
                           categories=Category.query.all(), q=q, location=location, selected_category=category_id)

@bp.route("/apply/<int:job_id>", methods=["GET","POST"])
def apply(job_id):
    job = Job.query.filter_by(id=job_id, is_active=True).first_or_404()
    if Application.query.filter_by(candidate_id=current_user.id, job_id=job.id).first():
        flash("You have already applied for this job.", "info")
        return redirect(url_for("candidate.dashboard"))
    if request.method == "POST":
        try:
            filename = save_resume(request.files.get("resume"))
            app = Application(candidate_id=current_user.id, job_id=job.id,
                              resume_filename=filename, cover_note=request.form.get("cover_note","").strip())
            db.session.add(app); db.session.commit()
            notify(job.employer_id, f"New application received for {job.title}.")
            flash("Application submitted successfully.", "success")
            return redirect(url_for("candidate.dashboard"))
        except ValueError as e: flash(str(e), "danger")
    return render_template("candidate/apply.html", job=job)

@bp.route("/applications/<int:application_id>")
def application_detail(application_id):
    application = Application.query.filter_by(id=application_id, candidate_id=current_user.id).first_or_404()
    return render_template("candidate/application_detail.html", application=application)

@bp.route("/notifications")
def notifications():
    items = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).all()
    for item in items: item.is_read = True
    db.session.commit()
    return render_template("candidate/notifications.html", items=items)

@bp.route("/resume/<int:application_id>")
def resume(application_id):
    app = Application.query.filter_by(id=application_id, candidate_id=current_user.id).first_or_404()
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], app.resume_filename, as_attachment=True)
