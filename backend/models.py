"""
Database models
================
SQLAlchemy models jo Users, Problems, aur Categories ko
SQLite database mein permanently store karenge.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(20))
    mobile = db.Column(db.String(20))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)  # bcrypt hash
    city = db.Column(db.String(100), default="NA")
    occupation = db.Column(db.String(100), default="NA")
    status = db.Column(db.String(20), default="Active")
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    problems = db.relationship("Problem", backref="author", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "gender": self.gender,
            "mobile": self.mobile,
            "email": self.email,
            "city": self.city,
            "occupation": self.occupation,
            "status": self.status,
            "is_admin": self.is_admin,
        }


class Problem(db.Model):
    __tablename__ = "problems"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    desc = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    frequency = db.Column(db.String(20))
    severity = db.Column(db.String(20))
    sentiment = db.Column(db.String(20))
    time_waste = db.Column(db.String(50))
    money_waste = db.Column(db.String(50))
    city = db.Column(db.String(100), default="NA")
    date = db.Column(db.String(20))
    photo_path = db.Column(db.String(255))
    fake = db.Column(db.Boolean, default=False)

    user_id = db.Column(db.String(50), db.ForeignKey("users.id"), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "desc": self.desc,
            "category": self.category,
            "frequency": self.frequency,
            "severity": self.severity,
            "sentiment": self.sentiment,
            "time_waste": self.time_waste,
            "money_waste": self.money_waste,
            "user": self.author.name if self.author else self.user_id,
            "city": self.city,
            "date": self.date,
            "photo_path": self.photo_path,
            "fake": self.fake,
        }


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    icon = db.Column(db.String(50), default="fa-tag")

    def to_dict(self):
        return {"name": self.name, "icon": self.icon}


DEFAULT_CATEGORIES = [
    ("Transport", "fa-bus"), ("Health", "fa-heart-pulse"), ("Education", "fa-book"),
    ("Finance", "fa-money-bill"), ("Agriculture", "fa-tractor"), ("Business", "fa-shop"),
    ("Government", "fa-landmark"), ("Technology", "fa-laptop"), ("Environment", "fa-leaf"),
    ("Personal", "fa-user"),
]


def seed_categories():
    if Category.query.count() == 0:
        for name, icon in DEFAULT_CATEGORIES:
            db.session.add(Category(name=name, icon=icon))
        db.session.commit()
