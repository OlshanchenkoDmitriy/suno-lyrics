#!/bin/bash

echo "🐳 Запуск Suno Bot в Docker..."

# Проверяем .env файл
if [ ! -f .env ]; then
    echo "❌ Файл .env не найден!"
    echo "Создайте .env с TELEGRAM_TOKEN"
    exit 1
fi

# Собираем и запускаем
docker-compose up -d

echo "✅ Бот запущен в Docker!"
echo ""
echo "📋 Управление:"
echo "docker-compose logs -f     - логи в реальном времени"
echo "docker-compose stop        - остановить"
echo "docker-compose restart     - перезапустить"
echo "docker-compose down        - полностью остановить"
