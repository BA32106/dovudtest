#!/bin/bash
# Скрипт проверки готовности проекта к развертыванию на Vercel

echo "╔════════════════════════════════════════════════════════╗"
echo "║  ПРОВЕРКА ГОТОВНОСТИ К РАЗВЕРТЫВАНИЮ НА VERCEL         ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""

# Проверка обязательных файлов
echo "📋 Проверка обязательных файлов:"
files=("vercel.json" "requirements.txt" "api/index.py" ".vercelignore" ".gitignore")
all_files_ok=true

for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✅ $file"
    else
        echo "  ❌ $file - ОТСУТСТВУЕТ!"
        all_files_ok=false
    fi
done
echo ""

# Проверка директорий
echo "📁 Проверка структуры директорий:"
dirs=("api" "static" "templates")
all_dirs_ok=true

for dir in "${dirs[@]}"; do
    if [ -d "$dir" ]; then
        echo "  ✅ $dir/"
    else
        echo "  ❌ $dir/ - ОТСУТСТВУЕТ!"
        all_dirs_ok=false
    fi
done
echo ""

# Проверка синтаксиса Python
echo "🐍 Проверка синтаксиса Python:"
if python3 -m py_compile api/index.py 2>/dev/null; then
    echo "  ✅ api/index.py синтаксис корректен"
else
    echo "  ❌ api/index.py содержит ошибки синтаксиса!"
    all_files_ok=false
fi
echo ""

# Проверка содержимого vercel.json
echo "⚙️  Проверка конфигурации Vercel:"
if grep -q "api/index.py" vercel.json && grep -q "@vercel/python" vercel.json; then
    echo "  ✅ vercel.json настроен корректно"
else
    echo "  ⚠️  vercel.json может содержать ошибки"
fi
echo ""

# Проверка requirements.txt
echo "📦 Проверка зависимостей:"
if grep -q "Flask" requirements.txt; then
    echo "  ✅ Flask указан в requirements.txt"
else
    echo "  ❌ Flask не найден в requirements.txt!"
    all_files_ok=false
fi
echo ""

# Финальный статус
echo "════════════════════════════════════════════════════════"
if [ "$all_files_ok" = true ] && [ "$all_dirs_ok" = true ]; then
    echo "✅ ПРОЕКТ ГОТОВ К РАЗВЕРТЫВАНИЮ!"
    echo ""
    echo "🚀 Следующие шаги:"
    echo "   1. npm i -g vercel"
    echo "   2. vercel login"
    echo "   3. vercel"
    echo ""
    echo "📚 Документация:"
    echo "   • QUICK_START.md - быстрый старт"
    echo "   • README_VERCEL_DEPLOY.md - подробная инструкция"
    exit 0
else
    echo "❌ ПРОЕКТ НЕ ГОТОВ!"
    echo "   Исправьте ошибки выше и запустите проверку снова."
    exit 1
fi
