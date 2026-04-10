from extensions import db
from datetime import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    bio = db.Column(db.Text, nullable=True)
    skills = db.Column(db.String(255), nullable=True) # comma separated
    role = db.Column(db.String(20), default='student') # student, mentor, faculty
    profile_picture = db.Column(db.String(255), nullable=True)
    
    posts = db.relationship('Post', backref='author', lazy=True)
    comments = db.relationship('Comment', backref='author', lazy=True)
