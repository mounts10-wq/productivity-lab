# Notes Productivity API

## Description

Notes Productivity API is a Flask backend application for managing user-owned notes. Users can sign up, log in, stay authenticated through session-based authentication, and create, read, update, and delete their own notes.

The API protects all note routes so users can only access notes that belong to their own account. The notes index route includes pagination.

## Technologies Used

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- Flask-RESTful
- Flask-Bcrypt
- SQLite
- Faker
- Pipenv

## Installation

Clone the repository:

```bash
git clone YOUR_REPO_URL_HERE
cd productivity_lab/server