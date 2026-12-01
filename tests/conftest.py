import os
os.environ['DATABASE_URL'] = 'sqlite://'
os.environ['SEED_DEMO_DATA'] = '0'
os.environ['SECRET_KEY'] = 'test-secret-key-not-for-production'
import pytest
from app import create_app, db
from app.models import User, Category, Job

@pytest.fixture()
def app():
    app = create_app()
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=False, SERVER_NAME='localhost')
    with app.app_context():
        db.drop_all(); db.create_all()
        category = Category(name='Software Development'); db.session.add(category)
        employer = User(name='Employer', email='employer@test.local', role='recruiter'); employer.set_password('EmployerPass123!')
        candidate = User(name='Candidate', email='candidate@test.local', role='candidate'); candidate.set_password('CandidatePass123!')
        admin = User(name='Admin', email='admin@test.local', role='admin'); admin.set_password('AdminPass123!')
        db.session.add_all([employer,candidate,admin]); db.session.flush()
        db.session.add(Job(employer_id=employer.id, category_id=category.id, title='Python Developer', description='Build Flask applications', location='Bengaluru', skills_required='Python, Flask'))
        db.session.commit()
        yield app
        db.session.remove(); db.drop_all()

@pytest.fixture()
def client(app):
    return app.test_client()
