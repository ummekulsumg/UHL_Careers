from app import db
from app.models import User, Category, Job
from werkzeug.security import generate_password_hash

# Demo catalogue is inserted automatically on first app launch. Safe to run repeatedly.
COMPANIES = [
('Northstar Labs','Bengaluru','Software Development'),('Mosaic Finance','Mumbai','Data Science'),('GreenGrid Energy','Hyderabad','Web Development'),('Pixel & Co','Pune','UI/UX Design'),('CloudHarbor','Remote','Database'),('BluePeak Technologies','Bengaluru','Software Development'),('Aster HealthTech','Chennai','Web Development'),('BrightPath Learning','Mysuru','Web Development'),('Nova Retail Systems','Mumbai','Data Science'),('Orbit Mobility','Pune','Software Development'),('Silverline Consulting','Hyderabad','Cybersecurity'),('DataNest Analytics','Remote','Data Science'),('Crafted Digital','Bengaluru','UI/UX Design'),('SecureStack Systems','Noida','Cybersecurity'),('AgriNext Solutions','Coimbatore','AI & Machine Learning')]
ROLES = [
('Python Developer Intern','Internship','Python, Flask, Git','₹1.2–2.4 LPA','Fresher'),('Full Stack Developer','Full-time','Python, Flask, JavaScript, MySQL','₹5–9 LPA','1–3 years'),('Data Analyst','Full-time','SQL, Python, Power BI, Excel','₹4–8 LPA','0–2 years'),('Machine Learning Intern','Internship','Python, Pandas, Scikit-learn','₹1.5–2.6 LPA','Fresher'),('Frontend Developer','Full-time','HTML, CSS, JavaScript, React','₹4–8 LPA','1–3 years'),('Java Developer','Full-time','Java, Spring Boot, SQL','₹5–10 LPA','1–3 years'),('UI UX Design Intern','Internship','Figma, Wireframing, UX Research','₹1–2 LPA','Fresher'),('Cybersecurity Analyst','Full-time','Networking, Linux, Security Basics','₹4–8 LPA','0–2 years'),('Cloud Engineering Intern','Internship','Linux, AWS, Python','₹1.5–2.5 LPA','Fresher'),('Business Analyst','Full-time','Excel, SQL, Documentation','₹4–7 LPA','1–2 years'),('QA Automation Engineer','Full-time','Python, Selenium, API Testing','₹4–8 LPA','1–3 years'),('Content Strategist','Part-time','Writing, SEO, Research','₹2–4 LPA','0–2 years')]
def seed_catalogue():
    for name, loc, category_name in COMPANIES:
        employer = User.query.filter_by(email=('demo+'+name.lower().replace(' ','').replace('&','')+'@ummehire.local')).first()
        if not employer:
            employer = User(name=name+' Hiring Team', email='demo+'+name.lower().replace(' ','').replace('&','')+'@ummehire.local', password_hash=generate_password_hash('DemoOnly!234'), role='recruiter', location=loc, company=name)
            db.session.add(employer); db.session.flush()
        category = Category.query.filter_by(name=category_name).first()
        if not category:
            category = Category(name=category_name); db.session.add(category); db.session.flush()
        for idx, role in enumerate(ROLES[:4] if loc=='Remote' else ROLES):
            title, kind, skills, salary, exp = role
            if not Job.query.filter_by(employer_id=employer.id, title=title).first():
                db.session.add(Job(employer_id=employer.id, category_id=category.id, title=title, description=f'{name} is looking for a motivated {title.lower()} to contribute to real product work, collaborate with a supportive team and build practical skills. Responsibilities include project tasks, documentation, testing and continuous learning.', skills_required=skills, location=loc, job_type=kind, salary=salary, is_active=True))
    db.session.commit()
