# UHL Careers — MCA Full-Stack Job Portal

UHL Careers is a Flask recruitment portal for candidates, employers and administrators. It uses SQLAlchemy with MySQL, browser camera preview and an OpenCV face-presence check for an interview preparation session.

## Included modules
- Candidate: account registration/login, profile editing, job search and filters, resume upload, applications, application status and notifications.
- Employer: company profile and logo upload, vacancy create/edit/pause, applicant review, resume download, status updates and interview scheduling.
- Administrator: protected dashboard, seeker/employer/job/application counts, user role management, job moderation, category management and global job/application views.
- Interview preparation: browser webcam preview, start/stop controls and server-side OpenCV Haar-cascade face-presence detection on a single captured frame.
- Team section: three original illustrated profile avatars.

## Important scope and privacy notes
The interview page is a local camera preparation feature, not a remote video-conferencing product. The OpenCV operation checks only whether a face-like region is present in the submitted frame. It does not identify people or infer emotion, personality, intelligence, honesty or employment suitability. The submitted frame is processed for the response and is not stored by this application. Camera access requires browser permission and normally HTTPS or localhost.

The included employer/job catalogue is labelled demonstration data. Do not use its fictional organizations as real vacancies. Public registration cannot create administrator accounts. Create an administrator manually in MySQL after registering a normal account.

## Requirements
- Windows 10/11, VS Code
- Python 3.12+ (Python 3.14 is the target; install the newest compatible wheels if pip reports an unavailable package)
- MySQL Server 8.x and MySQL Workbench
- A webcam for the camera check

## Windows installation
1. Extract this ZIP and open the `UHL_Careers` folder in VS Code.
2. In MySQL Workbench, connect to your local MySQL Server. Open `database/uhl_careers.sql` and execute the full script. It creates the `uhl_careers` database, tables, indexes and clearly labelled sample catalogue records.
3. Create a virtual environment: `py -3.14 -m venv .venv` (or use `py -3.12 -m venv .venv` if a dependency wheel is unavailable for 3.14).
4. Activate it in PowerShell: `.\.venv\Scripts\Activate.ps1`.
5. Install packages: `python -m pip install --upgrade pip` then `pip install -r requirements.txt`.
6. Copy `.env.example` to `.env`. Set `DATABASE_URL` to your MySQL user/password, host, port and database. Set a long random `SECRET_KEY`. Do not commit `.env`.
7. Start the site: `python run.py`. Browse to `http://127.0.0.1:5000`.

Example connection string (replace credentials):
```text
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@127.0.0.1:3306/uhl_careers?charset=utf8mb4
```

The Flask app calls SQLAlchemy `create_all()` at startup as a convenience for an empty local database. The SQL file is the authoritative setup for a fresh database. `create_all()` does not migrate existing tables; back up and recreate the database or write a migration before applying schema changes to an existing installation.

## Create an administrator
Register an account through the website, then run in Workbench (substitute the email you registered):
```sql
USE uhl_careers;
UPDATE users SET role = 'admin' WHERE email = 'your-admin-email@example.com';
```
Log out and log back in. Do not share the administrator password.

## Demonstration workflow
1. Register a recruiter and save a company profile.
2. Post a vacancy.
3. Register a separate candidate, update the profile and apply with a test PDF/DOC/DOCX file.
4. As recruiter, review the applicant, download the submitted resume and update status.
5. Schedule an interview. As candidate, open the interview room and test the camera.
6. Promote a separate account to admin and review users, jobs and applications.

## Database contents
`database/uhl_careers.sql` includes `users`, `categories`, `job_listings`, `applications`, `interviews`, and `notifications`, with primary keys, foreign keys, unique email and candidate/job application constraints, indexes and sample catalogue data.

## Testing
Run `python -m pytest -q`. The included automated tests use an isolated SQLite test database to validate app startup, public routes, authentication, role protection, duplicate applications and employer ownership boundaries. Real MySQL connectivity, webcam hardware, camera permissions and browser-specific behavior must be checked on the target Windows computer; these cannot be confirmed by an isolated automated test run.

## Security notes
Passwords are stored using Werkzeug password hashes. User input is handled through SQLAlchemy ORM. Resume and logo filenames are generated server-side and file size is limited to 8 MB. Resumes and company logos are stored in separate upload directories. Role-specific routes enforce access checks. Use HTTPS, CSRF protection, rate limiting, malware scanning, backups, production secret management and a production WSGI server before public deployment. This is an academic/local demonstration build, not a security-audited production service.
