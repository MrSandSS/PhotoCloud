import os
import requests
from datetime import datetime
from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from models import db, User, Photo
from forms import LoginForm, RegisterForm, UploadForm

# Конфигурация приложения
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///photocloud.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5 MB максимум
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'static', 'uploads')

# Создать папку uploads если её нет
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Инициализация БД
db.init_app(app)

# Инициализация Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Пожалуйста, войдите в аккаунт'


@login_manager.user_loader
def load_user(user_id):
    """Загрузить пользователя по ID"""
    return User.query.get(int(user_id))


def get_random_quote():
    """Получить случайный совет из API"""
    try:
        # Используем стабильное API с советами
        response = requests.get('https://api.adviceslip.com/advice', timeout=5)
        if response.status_code == 200:
            return response.json().get('slip', {}).get('advice', '')
    except:
        pass
    return ''


@app.route('/')
def index():
    """Главная страница с галереей"""
    if current_user.is_authenticated:
        photos = Photo.query.filter_by(user_id=current_user.id).order_by(Photo.upload_date.desc()).all()
    else:
        photos = []
    return render_template('index.html', photos=photos)


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Страница входа"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        
        if user and user.check_password(form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Неверное имя пользователя или пароль', 'error')
    
    return render_template('login.html', form=form)


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Страница регистрации"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Аккаунт успешно создан! Теперь можете войти.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)


@app.route('/logout')
@login_required
def logout():
    """Выход из аккаунта"""
    logout_user()
    flash('Вы вышли из аккаунта', 'success')
    return redirect(url_for('index'))


@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    """Страница загрузки фото"""
    form = UploadForm()
    
    if form.validate_on_submit():
        file = form.photo.data
        if file:
            # Безопасное имя файла с временной меткой
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S_')
            filename = secure_filename(timestamp + file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            
            # Сохранить файл
            file.save(filepath)

            # Берем текст, который написан в форме
            user_text = form.description.data if form.description.data else ""

            # Получаем совет с API
            api_quote = get_random_quote()

            # Склеиваем описание и цитату
            final_description = user_text
            if api_quote:
                final_description += f"\n\n(Случайный совет дня: {api_quote})"

            # Сохраняем в БД
            photo = Photo(
                filename=filename,
                description=final_description,
                user_id=current_user.id
            )
            db.session.add(photo)
            db.session.commit()
            
            flash('Фото успешно загружено!', 'success')
            return redirect(url_for('index'))
    
    return render_template('upload.html', form=form)


@app.route('/debug/create-db')
def create_db():
    """Вспомогательный маршрут для создания БД"""
    with app.app_context():
        db.create_all()
    return 'База данных создана!'


@app.route('/delete/<int:photo_id>', methods=['POST'])
@login_required
def delete_photo(photo_id):
    photo = Photo.query.get_or_404(photo_id)
    if photo.user_id != current_user.id:
        flash('У вас нет прав', 'error')
        return redirect(url_for('index'))

    # Удаляем файл
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], photo.filename)
    if os.path.exists(filepath):
        os.remove(filepath)

    # Удаляем из БД
    db.session.delete(photo)
    db.session.commit()

    flash('Фото удалено!', 'success')
    return redirect(url_for('index'))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

