import base64
from flask import Blueprint, render_template, request, jsonify, abort
from flask_login import login_required, current_user
from app.models import Interview, Application
from app import db

bp=Blueprint("interview",__name__)

@bp.before_request
@login_required
def protect():
    pass

@bp.route("/room/<int:interview_id>")
def room(interview_id):
    interview=Interview.query.get_or_404(interview_id)
    app=interview.application
    allowed = current_user.id == app.candidate_id or current_user.id == app.job.employer_id or current_user.role=="admin"
    if not allowed: abort(403)
    return render_template("interview/room.html", interview=interview, application=app)

@bp.route("/camera-check", methods=["POST"])
def camera_check():
    # Technical camera test only: detects whether a face is visible in the camera frame.
    # It does not identify a person or infer emotion, personality, honesty, or suitability.
    data=request.json.get("image","") if request.is_json else ""
    if not data.startswith("data:image/"): return jsonify(ok=False, message="No camera frame received."), 400
    try:
        import cv2, numpy as np
        raw=base64.b64decode(data.split(",",1)[1])
        arr=np.frombuffer(raw,dtype=np.uint8)
        frame=cv2.imdecode(arr,cv2.IMREAD_COLOR)
        if frame is None: raise ValueError("Invalid frame")
        cascade=cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_frontalface_default.xml")
        gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
        faces=cascade.detectMultiScale(gray,scaleFactor=1.1,minNeighbors=5,minSize=(50,50))
        return jsonify(ok=True, face_detected=len(faces)>0,
                       message="Face detected in camera frame." if len(faces)>0 else "No face detected. Adjust the camera and lighting.")
    except ImportError:
        return jsonify(ok=False, message="OpenCV is not installed. Install requirements.txt and restart."), 503
    except Exception:
        return jsonify(ok=False, message="Camera frame could not be processed."), 400
