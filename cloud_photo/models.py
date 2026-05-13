from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """Модель пользователя"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    
    # Отношение к фотографиям
    photos = db.relationship('Photo', backref='user', lazy=True, cascade='all, delete-orphan')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        """Установить пароль"""
        self.password_hash = password

    def check_password(self, password):
        """Проверить пароль"""
        return self.password_hash == password

    def __repr__(self):
        return f'<User {self.username}>'


class Photo(db.Model):
    """Модель фотографии"""
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, default='')  # Здесь хранится цитата из API
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Внешний ключ на пользователя
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def __repr__(self):
        return f'<Photo {self.filename}>'

