from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import validates

db = SQLAlchemy()

class Camper(db.Model):
    __tablename__ = 'campers'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)

    # Relationships
    signups = db.relationship('Signup', backref='camper', lazy=True, cascade='all, delete-orphan')

    @validates('name')
    def validate_name(self, key, name):
        if not name:
            raise ValueError("Name is required")
        return name

    @validates('age')
    def validate_age(self, key, age):
        if not isinstance(age, int) or not (8 <= age <= 18):
            raise ValueError("Age must be an integer between 8 and 18")
        return age

    def to_dict(self, include_signups=False):
        camper_dict = {
            'id': self.id,
            'name': self.name,
            'age': self.age
        }
        if include_signups:
            camper_dict['signups'] = [signup.to_dict() for signup in self.signups]
        return camper_dict

class Activity(db.Model):
    __tablename__ = 'activities'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    difficulty = db.Column(db.Integer, nullable=False)

    # Relationships
    signups = db.relationship('Signup', backref='activity', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'difficulty': self.difficulty
        }

class Signup(db.Model):
    __tablename__ = 'signups'

    id = db.Column(db.Integer, primary_key=True)
    camper_id = db.Column(db.Integer, db.ForeignKey('campers.id'), nullable=False)
    activity_id = db.Column(db.Integer, db.ForeignKey('activities.id'), nullable=False)
    time = db.Column(db.Integer, nullable=False)

    @validates('time')
    def validate_time(self, key, time):
        if not isinstance(time, int) or not (0 <= time <= 23):
            raise ValueError("Time must be an integer between 0 and 23")
        return time

    def to_dict(self):
        return {
            'id': self.id,
            'camper_id': self.camper_id,
            'activity_id': self.activity_id,
            'time': self.time,
            'activity': self.activity.to_dict(),
            'camper': self.camper.to_dict()
        }
