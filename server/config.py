from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_bcrypt import Bcrypt
from flask_restful import Api

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "super-secret-key-change-this"

db = SQLAlchemy()
migrate = Migrate()
bcrypt = Bcrypt()

db.init_app(app)
migrate.init_app(app, db)
bcrypt.init_app(app)

api = Api(app)