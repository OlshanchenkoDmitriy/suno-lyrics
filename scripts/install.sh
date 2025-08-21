#!/usr/bin/env bash
set -euo pipefail

# Определение интерпретатора Python
PYTHON="${PYTHON:-}"
if [ -z "${PYTHON}" ]; then
  if command -v python3 >/dev/null 2>&1; then
    PYTHON=python3
  elif command -v python >/dev/null 2>&1; then
    PYTHON=python
  else
    echo "Python не найден в PATH. Установите Python 3.9+ и повторите." >&2
    exit 1
  fi
fi

# Создание виртуального окружения
"$PYTHON" -m venv .venv

# Активация окружения
if [ -f ".venv/bin/activate" ]; then
  # shellcheck disable=SC1091
  . ".venv/bin/activate"
else
  echo "Не удалось активировать виртуальное окружение (.venv/bin/activate не найден)." >&2
  exit 1
fi

# Установка зависимостей
python -m pip install -U pip
python -m pip install -r requirements.txt

# Копирование .env.example -> .env при отсутствии
if [ ! -f ".env" ] && [ -f ".env.example" ]; then
  cp ".env.example" ".env"
  echo "Создан .env на основе .env.example — заполните TELEGRAM_TOKEN."
fi

echo
echo "Установка завершена."
echo "Запуск:"
echo "  source .venv/bin/activate && python bot.py"
