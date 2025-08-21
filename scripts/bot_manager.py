#!/usr/bin/env python3
"""
Менеджер Suno Bot - управление запуском/остановкой
"""

import os
import sys
import subprocess
import platform
import argparse
from pathlib import Path

class BotManager:
    def __init__(self):
        self.bot_dir = Path(__file__).parent.parent
        self.system = platform.system().lower()

    def start(self):
        """Запуск бота"""
        print("🚀 Запускаем Suno Bot...")

        if self.system == "windows":
            # Windows - запуск как служба или процесс
            try:
                result = subprocess.run(["sc", "start", "SunoBot"], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    print("✅ Служба запущена!")
                else:
                    print("⚠️ Служба не найдена, запускаем напрямую...")
                    self._start_direct()
            except:
                self._start_direct()

        elif self.system == "linux":
            # Linux - systemd служба
            try:
                subprocess.run(["sudo", "systemctl", "start", "suno-bot"], check=True)
                print("✅ Служба запущена!")
            except:
                print("⚠️ Служба не найдена, запускаем напрямую...")
                self._start_direct()

    def stop(self):
        """Остановка бота"""
        print("🛑 Останавливаем Suno Bot...")

        if self.system == "windows":
            subprocess.run(["sc", "stop", "SunoBot"])
        elif self.system == "linux":
            subprocess.run(["sudo", "systemctl", "stop", "suno-bot"])

        print("✅ Бот остановлен!")

    def status(self):
        """Статус бота"""
        print("📊 Статус Suno Bot:")

        if self.system == "windows":
            result = subprocess.run(["sc", "query", "SunoBot"], 
                                  capture_output=True, text=True)
            print(result.stdout)
        elif self.system == "linux":
            subprocess.run(["systemctl", "status", "suno-bot"])

    def logs(self):
        """Просмотр логов"""
        print("📋 Логи Suno Bot:")

        if self.system == "linux":
            subprocess.run(["journalctl", "-u", "suno-bot", "-f"])
        else:
            # Windows - показываем последние записи из файла лога
            log_file = self.bot_dir / "logs" / "bot.log"
            if log_file.exists():
                subprocess.run(["tail", "-f", str(log_file)])

    def _start_direct(self):
        """Прямой запуск бота"""
        bot_script = self.bot_dir / "bot.py"
        subprocess.Popen([sys.executable, str(bot_script)])
        print("✅ Бот запущен напрямую!")

def main():
    parser = argparse.ArgumentParser(description="Управление Suno Bot")
    parser.add_argument("action", choices=["start", "stop", "restart", "status", "logs"],
                       help="Действие для выполнения")

    args = parser.parse_args()
    manager = BotManager()

    if args.action == "start":
        manager.start()
    elif args.action == "stop":
        manager.stop()
    elif args.action == "restart":
        manager.stop()
        manager.start()
    elif args.action == "status":
        manager.status()
    elif args.action == "logs":
        manager.logs()

if __name__ == "__main__":
    main()
