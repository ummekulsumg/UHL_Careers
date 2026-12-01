from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, current_app, send_from_directory
from flask_login import login_required, current_user
from app import db
from app.models import Job, Application, Category, Interview
from app.helpers import notify, skill_match, save_company_logo
from datetime import datetime

bp = Blueprint("recruiter", __name__)

@bp.before_request
@login_required
def protect():
    if current_user.role != "recruiter":
        abort(403)

@bp.route("/dashboard")
def dashboard():
    jobs = Job.query.filter_by(employer_id=current_user.id).order_by(Job.created_at.desc()).all()
    apps = Application.query.join(Job).filter(Job.employer_id==current_user.id).order_by(Application.applied_at.desc()).all()
    return render_template("recruiter/dashboard.html", jobs=jobs, applications=apps)

@bp.route("/company", methods=["GET","POST"])
def company():
    if request.method == "POST":
        current_user.company = request.form.get("company","").strip()
        current_user.location = request.form.get("location","").strip()
        current_user.phone = request.form.get("phone","").strip()
        logo = request.files.get("company_logo")
        if logo and logo.filename:
            try: current_user.company_logo = save_company_logo(logo)
            except ValueError as exc:
                flash(str(exc), "danger")
                return redirect(url_for("recruiter.company"))
        db.session.commit(); flash("Company profile saved.", "success")
    return render_template("recruiter/company.html")

@bp.route("/company/logo")
def company_logo():
    if not current_user.company_logo:
        return "", 404
    return send_from_directory(current_app.config["COMPANY_LOGO_FOLDER"], current_user.company_logo)

@bp.route("/jobs/new", methods=["GET","POST"])
def new_job():
    if request.method == "POST":
        title=request.form.get("title","").strip(); description=request.form.get("description","").strip()
        if not title or not description:
            flash("Job title and description are required.", "danger")
        else:
            job=Job(employer_id=current_user.id, title=title, description=description,
                    category_id=request.form.get("category_id", type=int) or None,
                    skills_required=request.form.get("skills_required","").strip(),
                    location=request.form.get("location","").strip(),
                    job_type=request.form.get("job_type","Full-time"),
                    salary=request.form.get("salary","").strip())
            db.session.add(job); db.session.commit(); flash("Job posted.", "success")
            return redirect(url_for("recruiter.dashboard"))
    return render_template("recruiter/job_form.html", categories=Category.query.all())

@bp.route("/jobs/<int:job_id>/edit", methods=["GET","POST"])
def edit_job(job_id):
    job=Job.query.filter_by(id=job_id, employer_id=current_user.id).first_or_404()
    if request.method=="POST":
        for field in ["title","description","skills_required","location","job_type","salary"]:
            setattr(job,field,request.form.get(field,"").strip())
        job.category_id=request.form.get("category_id",type=int) or None
        db.session.commit(); flash("Job updated.","success")
        return redirect(url_for("recruiter.dashboard"))
    return render_template("recruiter/job_form.html", job=job, categories=Category.query.all())

@bp.route("/jobs/<int:job_id>/toggle", methods=["POST"])
def toggle_job(job_id):
    job=Job.query.filter_by(id=job_id, employer_id=current_user.id).first_or_404()
    job.is_active=not job.is_active; db.session.commit()
    flash("Job visibility updated.","success")
    return redirect(url_for("recruiter.dashboard"))

@bp.route("/jobs/<int:job_id>/delete", methods=["POST"])
def delete_job(job_id):
    job=Job.query.filter_by(id=job_id, employer_id=current_user.id).first_or_404()
    if Application.query.filter_by(job_id=job.id).first():
        job.is_active=False
        flash("This vacancy has applications, so it was archived instead of deleted.", "info")
    else:
        db.session.delete(job)
        flash("Job posting deleted.", "success")
    db.session.commit()
    return redirect(url_for("recruiter.dashboard"))

@bp.route("/applications")
def applications():
    apps=Application.query.join(Job).filter(Job.employer_id==current_user.id).order_by(Application.applied_at.desc()).all()
    matches={a.id:skill_match(a.candidate.skills, a.job.skills_required) for a in apps}
    return render_template("recruiter/applications.html", applications=apps, matches=matches)

@bp.route("/applications/<int:application_id>/status", methods=["POST"])
def update_status(application_id):
    app=Application.query.join(Job).filter(Application.id==application_id, Job.employer_id==current_user.id).first_or_404()
    status=request.form.get("status")
    if status not in ["Applied","Under Review","Shortlisted","Rejected","Hired"]:
        flash("Invalid application status.","danger")
    else:
        app.status=status; db.session.commit()
        notify(app.candidate_id, f"Your application for {app.job.title} is now: {status}.")
        flash("Application status updated.","success")
    return redirect(url_for("recruiter.applications"))

@bp.route("/candidates/<int:candidate_id>")
def candidate_profile(candidate_id):
    from app.models import User
    candidate = User.query.filter_by(id=candidate_id, role="candidate").first_or_404()
    related = Application.query.join(Job).filter(Job.employer_id==current_user.id, Application.candidate_id==candidate.id).first()
    if not related:
        from flask import abort
        abort(404)
    return render_template("recruiter/candidate_profile.html", candidate=candidate, application=related)

@bp.route("/resume/<int:application_id>")
def download_resume(application_id):
    app=Application.query.join(Job).filter(Application.id==application_id, Job.employer_id==current_user.id).first_or_404()
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], app.resume_filename, as_attachment=True)

@bp.route("/interviews/<int:application_id>", methods=["GET","POST"])
def schedule_interview(application_id):
    app=Application.query.join(Job).filter(Application.id==application_id, Job.employer_id==current_user.id).first_or_404()
    if request.method=="POST":
        try:
            when=datetime.strptime(request.form.get("scheduled_at",""), "%Y-%m-%dT%H:%M")
            interview=Interview(application_id=app.id, scheduled_at=when, meeting_note=request.form.get("meeting_note",""))
            db.session.add(interview); app.status="Shortlisted"; db.session.commit()
            notify(app.candidate_id, f"Interview scheduled for {app.job.title} on {when.strftime('%d %b %Y, %I:%M %p')}.")
            flash("Interview scheduled and candidate notified.","success")
            return redirect(url_for("recruiter.applications"))
        except ValueError: flash("Please select a valid date and time.","danger")
    return render_template("recruiter/schedule.html", application=app)
