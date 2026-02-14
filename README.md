# 🎓 Dovud - Система управления канцелярией

Flask приложение для управления канцелярскими товарами, поставщиками и заказами к началу учебного года.

## ✅ Готов к развертыванию на Vercel

Проект полностью настроен и готов к развертыванию на Vercel без дополнительной конфигурации.

## 🚀 Быстрое развертывание

```bash
# Установите Vercel CLI
npm i -g vercel

# Войдите в аккаунт
vercel login

# Разверните проект
cd '/home/yokutah/Рабочий стол/dovud'
vercel

# Для продакшн
vercel --prod
```

## 📋 Возможности

- ✅ Управление каталогом товаров
- ✅ Управление поставщиками
- ✅ Создание и редактирование заказов
- ✅ Калькулятор стоимости заказа к началу учебного года
- ✅ История заказов
- ✅ Типы товаров и категории

## 📁 Структура проекта

```
dovud/
├── api/
│   └── index.py          # Flask приложение для Vercel
├── static/
│   ├── css/style.css     # Стили
│   └── js/script.js      # JavaScript
├── templates/            # HTML шаблоны (20 файлов)
├── partners.db          # SQLite база данных
├── vercel.json          # Конфигурация Vercel
└── requirements.txt     # Python зависимости
```

## 🛠️ Технологии

- **Backend:** Flask 3.0.0
- **Database:** SQLite (для Vercel рекомендуется PostgreSQL)
- **Frontend:** HTML, CSS, JavaScript
- **Deployment:** Vercel (serverless)

## 📚 Документация

- **[QUICK_START.md](QUICK_START.md)** - быстрый старт развертывания
- **[README_VERCEL_DEPLOY.md](README_VERCEL_DEPLOY.md)** - подробная инструкция по развертыванию
- **[VERCEL_CHECKLIST.md](VERCEL_CHECKLIST.md)** - чек-лист готовности
- **[DEPLOYMENT_STATUS.md](DEPLOYMENT_STATUS.md)** - статус подготовки
- **[EDIT_ORDERS_GUIDE.md](EDIT_ORDERS_GUIDE.md)** - руководство по редактированию заказов
- **[ORDERS_GUIDE.md](ORDERS_GUIDE.md)** - руководство по работе с заказами

## ⚡ Локальный запуск

```bash
# Активируйте виртуальное окружение (опционально)
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt

# Запустите приложение
python3 main_flask.py

# Откройте в браузере
# http://localhost:5057
```

## ⚠️ Важно для Vercel

### База данных
SQLite на Vercel работает **только для чтения** в serverless окружении.

Для полноценной работы с записью данных используйте:
- **Vercel Postgres** (рекомендуется)
- Supabase PostgreSQL
- PlanetScale MySQL
- Neon PostgreSQL

### Переменные окружения
Добавьте в Vercel Dashboard → Settings → Environment Variables:
- `SECRET_KEY` - секретный ключ для Flask сессий
- `DATABASE_URL` - URL базы данных (при миграции на PostgreSQL)

## 🔍 Проверка готовности

Запустите скрипт проверки:
```bash
./check_deployment_ready.sh
```

## 📊 Статистика

- **Python файлов:** 2
- **HTML шаблонов:** 20
- **Строк кода:** 693
- **База данных:** 56KB
- **Статические файлы:** 2

## 🌐 Маршруты

- `/` - главная страница (каталог товаров)
- `/suppliers` - список поставщиков
- `/product_types` - типы товаров
- `/orders` - список заказов
- `/calculate_order` - калькулятор заказа
- `/add_product` - добавить товар
- `/add_supplier` - добавить поставщика
- И другие...

## 📝 Лицензия

Проект создан в образовательных целях.

## 🤝 Поддержка

При возникновении вопросов обратитесь к документации в файлах:
- `README_VERCEL_DEPLOY.md` - детальная инструкция
- `QUICK_START.md` - быстрый старт

---

**Статус:** ✅ Ready to Deploy  
**Последнее обновление:** 2026-02-15
