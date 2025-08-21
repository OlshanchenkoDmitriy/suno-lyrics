#!/bin/bash
# Менеджер Docker для Suno Bot

BOT_NAME="suno-formatter-bot"

case "$1" in
    start)
        echo "🚀 Запускаем Suno Bot..."
        docker-compose up -d
        echo "✅ Бот запущен!"
        ;;
    stop)
        echo "🛑 Останавливаем Suno Bot..."
        docker-compose stop
        echo "✅ Бот остановлен!"
        ;;
    restart)
        echo "🔄 Перезапускаем Suno Bot..."
        docker-compose restart
        echo "✅ Бот перезапущен!"
        ;;
    status)
        echo "📊 Статус Suno Bot:"
        docker-compose ps
        echo ""
        echo "🏥 Health check:"
        docker inspect --format='{{.State.Health.Status}}' $BOT_NAME 2>/dev/null || echo "Health check недоступен"
        ;;
    logs)
        echo "📋 Логи Suno Bot (Ctrl+C для выхода):"
        docker-compose logs -f --tail=50
        ;;
    update)
        echo "🔄 Обновляем Suno Bot..."
        docker-compose down
        docker-compose build --no-cache
        docker-compose up -d
        echo "✅ Бот обновлен!"
        ;;
    clean)
        echo "🧹 Очищаем Docker..."
        docker-compose down --rmi all --volumes
        docker system prune -f
        echo "✅ Очистка завершена!"
        ;;
    backup)
        echo "💾 Создаем backup..."
        DATE=$(date +%Y%m%d_%H%M%S)
        mkdir -p backups
        tar -czf "backups/suno_bot_backup_$DATE.tar.gz" .env logs/ --exclude=logs/*.log
        echo "✅ Backup создан: backups/suno_bot_backup_$DATE.tar.gz"
        ;;
    *)
        echo "🤖 Suno Bot Docker Manager"
        echo ""
        echo "Использование: $0 {start|stop|restart|status|logs|update|clean|backup}"
        echo ""
        echo "Команды:"
        echo "  start    - Запустить бота"
        echo "  stop     - Остановить бота"  
        echo "  restart  - Перезапустить бота"
        echo "  status   - Показать статус"
        echo "  logs     - Показать логи в реальном времени"
        echo "  update   - Пересобрать и перезапустить"
        echo "  clean    - Полная очистка Docker"
        echo "  backup   - Создать резервную копию"
        echo ""
        echo "Примеры:"
        echo "  $0 start"
        echo "  $0 logs"
        exit 1
        ;;
esac
