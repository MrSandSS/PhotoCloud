from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from models import User


class LoginForm(FlaskForm):
    """Форма входа"""
    username = StringField('Логин', validators=[
        DataRequired(message='Логин обязателен'),
        Length(min=3, max=80, message='Логин должен быть от 3 до 80 символов')
    ], render_kw={"placeholder": "Введите логин"})
    
    password = PasswordField('Пароль', validators=[
        DataRequired(message='Пароль обязателен')
    ], render_kw={"placeholder": "Введите пароль"})
    
    submit = SubmitField('Войти')


class RegisterForm(FlaskForm):
    """Форма регистрации"""
    username = StringField('Логин', validators=[
        DataRequired(message='Логин обязателен'),
        Length(min=3, max=80, message='Логин должен быть от 3 до 80 символов')
    ], render_kw={"placeholder": "Выберите логин"})
    
    email = StringField('Email', validators=[
        DataRequired(message='Email обязателен'),
        Email(message='Неверный формат email')
    ], render_kw={"placeholder": "your@email.com"})
    
    password = PasswordField('Пароль', validators=[
        DataRequired(message='Пароль обязателен'),
        Length(min=6, message='Пароль должен быть не менее 6 символов')
    ], render_kw={"placeholder": "Не менее 6 символов"})
    
    password_confirm = PasswordField('Подтверждение пароля', validators=[
        DataRequired(message='Подтверждение обязательно'),
        EqualTo('password', message='Пароли должны совпадать')
    ], render_kw={"placeholder": "Повторите пароль"})
    
    submit = SubmitField('Зарегистрироваться')

    def validate_username(self, username):
        """Проверить, не существует ли уже такой пользователь"""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Это имя пользователя уже занято.')

    def validate_email(self, email):
        """Проверить, не существует ли уже такой email"""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Этот email уже зарегистрирован.')


class UploadForm(FlaskForm):
    """Форма загрузки фотографии"""
    photo = FileField('Фото', validators=[
        DataRequired(message='Пожалуйста, выберите фото'),
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], message='Только изображения!')
    ])
    
    description = TextAreaField('Описание', validators=[
        Length(max=500, message='Описание не должно превышать 500 символов')
    ])
    
    submit = SubmitField('Отправить в облако')

