Param(
  [string]$Python = ""
)

$ErrorActionPreference = "Stop"

# Поиск Python при необходимости
if (-not $Python) {
  try {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd) { $Python = $cmd.Source }
  } catch {}
  if (-not $Python) {
    try {
      $cmd = Get-Command python3 -ErrorAction SilentlyContinue
      if ($cmd) { $Python = $cmd.Source }
    } catch {}
  }
  if (-not $Python) {
    Write-Error "Python не найден в PATH. Установите Python 3.9+ и повторите."
    exit 1
  }
}

# Создание виртуального окружения
& $Python -m venv .venv

# Активация окружения
$activate = ".\.venv\Scripts\Activate.ps1"
if (Test-Path $activate) {
  . $activate
} else {
  Write-Error "Не удалось активировать виртуальное окружение ($activate не найден)."
  exit 1
}

# Установка зависимостей
python -m pip install -U pip
python -m pip install -r requirements.txt

# Копирование .env.example -> .env при отсутствии
if (-not (Test-Path ".env") -and (Test-Path ".env.example")) {
  Copy-Item ".env.example" ".env"
  Write-Host "Создан .env на основе .env.example — заполните TELEGRAM_TOKEN."
}

Write-Host ""
Write-Host "Установка завершена."
Write-Host "Запуск:"
Write-Host "  .\.venv\Scripts\Activate.ps1; python bot.py"
