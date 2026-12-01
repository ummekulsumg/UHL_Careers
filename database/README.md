# Database setup

1. Start MySQL Server and connect with MySQL Workbench.
2. Open `uhl_careers.sql` and execute the complete script. It creates the database, six tables, keys, indexes and clearly marked fictional catalogue rows.
3. Configure `DATABASE_URL` in the project `.env` file.
4. Start Flask. SQLAlchemy checks/creates missing tables on startup; it is not a schema migration system.

The script drops and recreates the six application tables. Use only on a fresh/demo database. Back up any existing data first. Demo catalogue employer accounts are intentionally disabled because their password hashes are not usable credentials. Register separate accounts through the UI.
