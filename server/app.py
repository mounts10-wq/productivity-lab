from flask import request, session, make_response
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError

from config import app, db, api
from models import User, Note


@app.before_request
def check_if_logged_in():
    public_routes = [
        "/",
        "/signup",
        "/login",
        "/favicon.ico"
    ]

    if request.path not in public_routes and "user_id" not in session:
        return {"error": "Unauthorized"}, 401


@app.route("/")
def index():
    return {"message": "Notes Productivity API is running."}, 200

@app.route("/favicon.ico")
def favicon():
    return "", 204

class Signup(Resource):
    def post(self):
        data = request.get_json()

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return {"error": "Username and password are required."}, 400

        try:
            user = User(username=username)
            user.password_hash = password

            db.session.add(user)
            db.session.commit()

            session["user_id"] = user.id

            return user.to_dict(), 201

        except ValueError as error:
            return {"error": str(error)}, 400

        except IntegrityError:
            db.session.rollback()
            return {"error": "Username already exists."}, 422


class Login(Resource):
    def post(self):
        data = request.get_json()

        username = data.get("username")
        password = data.get("password")

        user = User.query.filter_by(username=username).first()

        if user and user.authenticate(password):
            session["user_id"] = user.id
            return user.to_dict(), 200

        return {"error": "Invalid username or password."}, 401


class Logout(Resource):
    def delete(self):
        if "user_id" in session:
            session.pop("user_id")
            return {}, 204

        return {"error": "Unauthorized"}, 401


class CheckSession(Resource):
    def get(self):
        user = User.query.filter_by(id=session.get("user_id")).first()

        if user:
            return user.to_dict(), 200

        return {"error": "Unauthorized"}, 401


class Notes(Resource):
    def get(self):
        user_id = session.get("user_id")

        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 5, type=int)

        pagination = Note.query.filter_by(user_id=user_id).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )

        notes = [note.to_dict() for note in pagination.items]

        return {
            "notes": notes,
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total_pages": pagination.pages,
            "total_items": pagination.total,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev
        }, 200

    def post(self):
        data = request.get_json()
        user_id = session.get("user_id")

        try:
            note = Note(
                title=data.get("title"),
                content=data.get("content"),
                category=data.get("category", "general"),
                user_id=user_id
            )

            db.session.add(note)
            db.session.commit()

            return note.to_dict(), 201

        except ValueError as error:
            return {"error": str(error)}, 400


class NoteById(Resource):
    def get(self, id):
        note = Note.query.filter_by(
            id=id,
            user_id=session.get("user_id")
        ).first()

        if not note:
            return {"error": "Note not found."}, 404

        return note.to_dict(), 200

    def patch(self, id):
        note = Note.query.filter_by(
            id=id,
            user_id=session.get("user_id")
        ).first()

        if not note:
            return {"error": "Note not found."}, 404

        data = request.get_json()

        try:
            for attr in data:
                if attr in ["title", "content", "category"]:
                    setattr(note, attr, data[attr])

            db.session.commit()

            return note.to_dict(), 200

        except ValueError as error:
            return {"error": str(error)}, 400

    def delete(self, id):
        note = Note.query.filter_by(
            id=id,
            user_id=session.get("user_id")
        ).first()

        if not note:
            return {"error": "Note not found."}, 404

        db.session.delete(note)
        db.session.commit()

        return {}, 204


api.add_resource(Signup, "/signup", endpoint="signup")
api.add_resource(Login, "/login", endpoint="login")
api.add_resource(Logout, "/logout", endpoint="logout")
api.add_resource(CheckSession, "/check_session", endpoint="check_session")
api.add_resource(Notes, "/notes", endpoint="notes")
api.add_resource(NoteById, "/notes/<int:id>", endpoint="note_by_id")


if __name__ == "__main__":
    app.run(port=5555, debug=True)