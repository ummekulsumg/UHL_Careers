
from getpass import getpass

from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():

    print("===== UHL CAREERS ADMIN CREATION =====")

    name = input("Enter Admin Name: ").strip()
    email = input("Enter Admin Email: ").strip().lower()
    password = getpass("Enter Admin Password: ")

    if not name or not email or len(password) < 8:
        print("Please enter all details. Password must be at least 8 characters.")

    elif User.query.filter_by(email=email).first():
        print("This email already exists. Please use another email.")

    else:
        admin = User(
            name=name,
            email=email,
            role="admin"
        )

        admin.set_password(password)

        db.session.add(admin)
        db.session.commit()

        print("Admin account created successfully!")
        print("You can now log in as Admin.")
