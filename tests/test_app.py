from app import db
from app.models import User, Job, Application

def login(client, email, password):
    return client.post('/auth/login', data={'email':email,'password':password}, follow_redirects=True)

def test_home_and_job_search(client):
    assert client.get('/').status_code == 200
    assert b'Python Developer' in client.get('/?q=Python').data

def test_login_and_role_redirect(client):
    response=login(client,'candidate@test.local','CandidatePass123!')
    assert response.status_code == 200
    assert b'Dashboard' in response.data

def test_candidate_cannot_open_admin(client):
    login(client,'candidate@test.local','CandidatePass123!')
    assert client.get('/admin/dashboard').status_code == 403

def test_recruiter_cannot_edit_another_employers_job(client, app):
    with app.app_context():
        other=User(name='Other',email='other@test.local',role='recruiter'); other.set_password('OtherPass123!'); db.session.add(other); db.session.commit()
        job_id=Job.query.first().id
    login(client,'other@test.local','OtherPass123!')
    assert client.get(f'/recruiter/jobs/{job_id}/edit').status_code == 404

def test_duplicate_application_constraint(client, app):
    login(client,'candidate@test.local','CandidatePass123!')
    response=client.get('/candidate/jobs')
    assert response.status_code == 200
    with app.app_context():
        candidate=User.query.filter_by(email='candidate@test.local').first()
        job=Job.query.first()
        db.session.add(Application(candidate_id=candidate.id,job_id=job.id,resume_filename='test.pdf'))
        db.session.commit()
    assert client.get(f'/candidate/apply/{job.id}').status_code == 302

def test_registration_does_not_allow_admin_role(client):
    client.post('/auth/register', data={'name':'New','email':'new@test.local','password':'Password123!','role':'admin'}, follow_redirects=True)
    with client.application.app_context():
        assert User.query.filter_by(email='new@test.local').first().role == 'candidate'
