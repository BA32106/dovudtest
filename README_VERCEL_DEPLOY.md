# Развертывание проекта на Vercel

## 📋 Подготовка к развертыванию

Проект полностью готов к развертыванию на Vercel. Все необходимые файлы конфигурации созданы.

## 🚀 Шаги развертывания

### Вариант 1: Через веб-интерфейс Vercel

1. **Создайте аккаунт на Vercel**
   - Перейдите на https://vercel.com
   - Войдите через GitHub, GitLab или Bitbucket

2. **Загрузите проект на GitHub**
   ```bash
   cd '/home/yokutah/Рабочий стол/dovud'
   git init
   git add .
   git commit -m "Initial commit - готов к Vercel deployment"
   git branch -M main
   git remote add origin YOUR_GITHUB_REPO_URL
   git push -u origin main
   ```

3. **Импортируйте проект в Vercel**
   - Нажмите "Import Project" на Vercel
   - Выберите ваш GitHub репозиторий
   - Vercel автоматически обнаружит настройки из `vercel.json`
   - Нажмите "Deploy"

### Вариант 2: Через Vercel CLI

1. **Установите Vercel CLI**
   ```bash
   npm i -g vercel
   ```

2. **Войдите в аккаунт**
   ```bash
   vercel login
   ```

3. **Разверните проект**
   ```bash
   cd '/home/yokutah/Рабочий стол/dovud'
   vercel
   ```

4. **Для продакшн развертывания**
   ```bash
   vercel --prod
   ```

## 📁 Структура проекта

```
dovud/
├── api/
│   └── index.py          # Основной файл приложения для Vercel
├── static/               # Статические файлы (CSS, JS)
├── templates/            # HTML шаблоны
├── partners.db          # База данных SQLite
├── vercel.json          # Конфигурация Vercel
├── requirements.txt     # Python зависимости
├── .vercelignore       # Файлы для игнорирования
└── .gitignore          # Git ignore файл
```

## ⚙️ Созданные конфигурационные файлы

### 1. `vercel.json`
Настраивает маршрутизацию и сборку для Vercel:
- Обрабатывает статические файлы
- Направляет все запросы на Flask приложение
- Использует Python runtime

### 2. `requirements.txt`
Список Python зависимостей:
- Flask==3.0.0
- Werkzeug==3.0.1

### 3. `api/index.py`
Адаптированное Flask приложение с:
- Правильными путями к базе данных для serverless
- Экспортом app для Vercel WSGI handler

### 4. `.vercelignore`
Исключает из развертывания:
- Виртуальное окружение (venv/)
- Python кэш файлы
- Исходный main_flask.py

## ⚠️ Важные замечания

### База данных SQLite
**ВАЖНО:** SQLite на Vercel работает в режиме только для чтения из-за serverless архитектуры.

Для полноценной работы с базой данных рекомендуется:

1. **Vercel Postgres** (рекомендуется)
   ```bash
   vercel postgres create
   ```

2. **Другие облачные БД:**
   - Supabase (PostgreSQL)
   - PlanetScale (MySQL)
   - MongoDB Atlas
   - Neon (PostgreSQL)

### Переменные окружения
Добавьте секретный ключ через Vercel Dashboard:
```
Settings → Environment Variables → Add
```
Переменная: `SECRET_KEY`
Значение: ваш секретный ключ

Затем обновите `api/index.py`:
```python
import os
app.secret_key = os.environ.get('SECRET_KEY', 'fallback-secret-key')
```

## 🔧 Миграция на PostgreSQL (рекомендуется)

Для продакшн используйте PostgreSQL:

1. **Установите psycopg2**
   ```bash
   pip install psycopg2-binary
   ```

2. **Обновите requirements.txt**
   ```
   Flask==3.0.0
   Werkzeug==3.0.1
   psycopg2-binary==2.9.9
   ```

3. **Измените подключение к БД в api/index.py**
   ```python
   import psycopg2
   import os
   
   def get_db_connection():
       conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
       return conn
   ```

4. **Добавьте DATABASE_URL в Vercel Environment Variables**

## 🧪 Локальное тестирование

Запустите проект локально:
```bash
cd '/home/yokutah/Рабочий стол/dovud'
python main_flask.py
# Откройте http://localhost:5057
```

Или используйте Vercel Dev для локального тестирования serverless окружения:
```bash
vercel dev
```

## 📊 Мониторинг

После развертывания:
- Логи доступны в Vercel Dashboard → Deployments → Functions
- Метрики производительности в разделе Analytics
- Ошибки отображаются в Runtime Logs

## 🔗 Полезные ссылки

- [Vercel Documentation](https://vercel.com/docs)
- [Vercel Python Runtime](https://vercel.com/docs/functions/serverless-functions/runtimes/python)
- [Flask на Vercel](https://vercel.com/guides/deploying-flask-with-vercel)

## ✅ Готово к развертыванию!

Проект настроен и готов. Просто выполните команду `vercel` или импортируйте в Vercel через веб-интерфейс.
