#!/usr/bin/env python3
"""
Модуль для проверки версии Docker Compose
"""

import subprocess
import sys


def check_docker_compose_version():
    """
    Проверяет версию Docker Compose и выводит результат
    """
    try:
        result = subprocess.run(
            ['docker-compose', '--version'],
            capture_output=True,
            text=True,
            check=True
        )
        print("Docker Compose версия:")
        print(result.stdout.strip())
        return True
    except subprocess.CalledProcessError as e:
        print(f"Ошибка при выполнении команды: {e}")
        return False
    except FileNotFoundError:
        print("Docker Compose не найден. Убедитесь, что он установлен.")
        return False


def main():
    """
    Главная функция программы
    """
    print("Проверка версии Docker Compose...")
    if not check_docker_compose_version():
        sys.exit(1)


if __name__ == "__main__":
    main()
