#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Скрипт для проверки готовности PhotoCloud к запуску
"""

import os
import sys
from pathlib import Path

def check_photocloud_setup():
    """Проверить все части проекта"""
    
    print("\n" + "="*70)
    print("🔍 ПРОВЕРКА ГОТОВНОСТИ PHOTOCLOUD".center(70))
    print("="*70 + "\n")
    
    checks_passed = 0
    checks_failed = 0
    
    # Проверка Python версии
    print("1️⃣  Python версия: ", end="")
    if sys.version_info >= (3, 8):
        print(f"✅ {sys.version.split()[0]}")
        checks_passed += 1
    else:
        print(f"❌ {sys.version.split()[0]} (требуется 3.8+)")
        checks_failed += 1
    
    # Проверка обязательных файлов
    print("\n2️⃣  Проверка файлов:")
    required_files = [
        "cloud_photo/app.py",
        "cloud_photo/models.py", 
        "cloud_photo/forms.py",
        "cloud_photo/__init__.py",
        "cloud_photo/templates/base.html",
        "cloud_photo/templates/index.html",
        "cloud_photo/templates/login.html",
        "cloud_photo/templates/register.html",
        "cloud_photo/templates/upload.html",
    ]
    
    for file in required_files:
        if os.path.exists(file):
            print(f"   ✅ {file}")
            checks_passed += 1
        else:
            print(f"   ❌ {file}")
            checks_failed += 1
    
    # Проверка папок
    print("\n3️⃣  Проверка папок:")
    required_dirs = [
        "cloud_photo/static",
        "cloud_photo/static/css",
        "cloud_photo/static/uploads",
        "cloud_photo/templates",
    ]
    
    for directory in required_dirs:
        if os.path.isdir(directory):
            print(f"   ✅ {directory}/")
            checks_passed += 1
        else:
            print(f"   ❌ {directory}/")
            checks_failed += 1
    
    # Проверка зависимостей
    print("\n4️⃣  Проверка зависимостей:")
    dependencies = [
        'flask',
        'flask_sqlalchemy',
        'flask_login',
        'flask_wtf',
        'wtforms',
        'werkzeug',
        'requests',
        'email_validator',
    ]
    
    for dep in dependencies:
        try:
            __import__(dep.replace('_', '-'))
            print(f"   ✅ {dep}")
            checks_passed += 1
        except ImportError:
            print(f"   ❌ {dep} (установите: pip install {dep.replace('_', '-')})")
            checks_failed += 1
    
    # Проверка БД
    print("\n5️⃣  Проверка БД:")
    try:
        from cloud_photo.app import app, db
        with app.app_context():
            db.create_all()
        print(f"   ✅ БД инициализирована")
        checks_passed += 1
    except Exception as e:
        print(f"   ❌ Ошибка БД: {str(e)[:50]}")
        checks_failed += 1
    
    # Итоговый отчет
    print("\n" + "="*70)
    print(f"\n📊 РЕЗУЛЬТАТЫ:")
    print(f"   ✅ Пройдено: {checks_passed}")
    print(f"   ❌ Не пройдено: {checks_failed}")
    print(f"   📈 Успешность: {int(checks_passed/(checks_passed+checks_failed)*100)}%")
    
    if checks_failed == 0:
        print("\n✨ ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ УСПЕШНО!")
        print("\n🚀 Вы готовы к запуску приложения!")
        print("\n   Команда: python cloud_photo/app.py")
        print("   Затем откройте: http://localhost:5000\n")
        return True
    else:
        print(f"\n⚠️  НАЙДЕНО {checks_failed} ПРОБЛЕМ")
        print("\n   Установите недостающие зависимости:")
        print("   pip install -r cloud_photo/requirements.txt\n")
        return False
    
    print("="*70 + "\n")

if __name__ == "__main__":
    success = check_photocloud_setup()
    sys.exit(0 if success else 1)

