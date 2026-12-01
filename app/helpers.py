import os, re
from uuid import uuid4
from werkzeug.utils import secure_filename
from flask import current_app
from app import db
from app.models import Notification

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in current_app.config["ALLOWED_EXTENSIONS"]

def save_resume(file):
    if not file or not file.filename or not allowed_file(file.filename):
        raise ValueError("Upload a PDF, DOC, or DOCX resume.")
    ext = file.filename.rsplit(".", 1)[1].lower()
    if ext not in {"pdf", "doc", "docx"}:
        raise ValueError("Resume files must be PDF, DOC, or DOCX.")
    filename = f"{uuid4().hex}.{ext}"
    os.makedirs(current_app.config["UPLOAD_FOLDER"], exist_ok=True)
    file.save(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))
    return filename

def save_company_logo(file):
    if not file or not file.filename or not allowed_file(file.filename):
        raise ValueError("Upload a PNG, JPG, JPEG, or WEBP company logo.")
    ext = file.filename.rsplit(".", 1)[1].lower()
    if ext not in {"png", "jpg", "jpeg", "webp"}:
        raise ValueError("Company logos must be PNG, JPG, JPEG, or WEBP images.")
    filename = f"logo-{uuid4().hex}.{ext}"
    os.makedirs(current_app.config["COMPANY_LOGO_FOLDER"], exist_ok=True)
    file.save(os.path.join(current_app.config["COMPANY_LOGO_FOLDER"], filename))
    return filename

def notify(user_id, message):
    db.session.add(Notification(user_id=user_id, message=message))
    db.session.commit()

def skill_match(candidate_skills, required_skills):
    candidate = {x.strip().lower() for x in re.split(r"[,;\n]", candidate_skills or "") if x.strip()}
    required = {x.strip().lower() for x in re.split(r"[,;\n]", required_skills or "") if x.strip()}
    if not required:
        return 0
    return round(100 * len(candidate & required) / len(required))
