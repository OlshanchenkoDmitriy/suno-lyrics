#!/bin/bash

echo "🚀 Установка Suno Bot на Linux..."

# Проверяем права
if [ "$EUID" -ne 0 ]; then
    echo "❌ Запустите с sudo!"
    exit 1
fi

# Получаем текущий путь и пользователя
BOT_PATH=$(pwd)
BOT_USER=$(logname)

echo "📂 Путь к боту: $BOT_PATH"
echo "👤 Пользователь: $BOT_USER"

# Создаем файл службы
cat > /etc/systemd/system/suno-bot.service << EOF
[Unit]
Description=Suno Formatter Telegram Bot
After=network.target

[Service]
Type=simple
User=$BOT_USER
WorkingDirectory=$BOT_PATH
ExecStart=/usr/bin/python3 $BOT_PATH/bot.py
Restart=always
RestartSec=10
Environment=PYTHONPATH=$BOT_PATH
EnvironmentFile=$BOT_PATH/.env

[Install]
WantedBy=multi-user.target
EOF

# Запускаем службу
systemctl daemon-reload
systemctl enable suno-bot.service
systemctl start suno-bot.service

echo "✅ Служба установлена и запущена!"
echo ""
echo "📋 Управление:"
echo "systemctl status suno-bot   - статус"
echo "systemctl stop suno-bot     - остановить" 
echo "systemctl restart suno-bot  - перезапустить"
echo "journalctl -u suno-bot -f   - логи в реальном времени"
