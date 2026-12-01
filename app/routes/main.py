from flask import Blueprint, render_template, request
from app.models import Job, Category

bp = Blueprint("main", __name__)

@bp.route("/")
def home():
    q = request.args.get("q", "").strip()
    location = request.args.get("location", "").strip()
    category_id = request.args.get("category", type=int)
    jobs = Job.query.filter_by(is_active=True)
    if q:
        jobs = jobs.filter(Job.title.ilike(f"%{q}%") | Job.description.ilike(f"%{q}%") | Job.skills_required.ilike(f"%{q}%"))
    if location:
        jobs = jobs.filter(Job.location.ilike(f"%{location}%"))
    if category_id:
        jobs = jobs.filter_by(category_id=category_id)
    return render_template("home.html", jobs=jobs.order_by(Job.created_at.desc()).all(),
                           categories=Category.query.order_by(Category.name).all(),
                           q=q, location=location, selected_category=category_id)
