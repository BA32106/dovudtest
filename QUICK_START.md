# 🚀 Быстрый старт - Развертывание на Vercel

## Метод 1: Через Vercel CLI (самый быстрый)

```bash
# Установите Vercel CLI
npm i -g vercel

# Перейдите в директорию проекта
cd '/home/yokutah/Рабочий стол/dovud'

# Войдите в аккаунт Vercel
vercel login

# Разверните проект (тестовое развертывание)
vercel

# Разверните на продакшн
vercel --prod
```

## Метод 2: Через GitHub + Vercel Dashboard

### Шаг 1: Загрузите на GitHub

```bash
cd '/home/yokutah/Рабочий стол/dovud'

# Инициализируйте Git
git init

# Добавьте все файлы
git add .

# Сделайте коммит
git commit -m "Готово к развертыванию на Vercel"

# Создайте репозиторий на GitHub, затем:
git remote add origin https://github.com/ВАШ_USERNAME/dovud.git
git branch -M main
git push -u origin main
```

### Шаг 2: Подключите к Vercel

1. Перейдите на https://vercel.com
2. Нажмите **"Add New Project"**
3. Выберите **"Import Git Repository"**
4. Выберите ваш репозиторий `dovud`
5. Нажмите **"Deploy"**

Готово! ✅

## ⚠️ Важно: База данных

SQLite на Vercel работает **только для чтения**. 

Для полноценной работы с записью данных:

1. **Vercel Postgres** (рекомендуется):
   ```bash
   vercel postgres create
   ```

2. Или используйте:
   - Supabase (PostgreSQL)
   - PlanetScale (MySQL)  
   - Neon (PostgreSQL)
   - MongoDB Atlas

## 📝 Что уже сделано

✅ Создан `vercel.json` - конфигурация  
✅ Создан `requirements.txt` - зависимости  
✅ Создан `api/index.py` - Flask приложение  
✅ Настроены пути для serverless окружения  
✅ Создан `.gitignore` и `.vercelignore`

## 🔗 Полезные ссылки

- [Vercel Dashboard](https://vercel.com/dashboard)
- [Документация Vercel](https://vercel.com/docs)
- [Vercel CLI Docs](https://vercel.com/docs/cli)

---

**Готово к развертыванию!** 🎉
