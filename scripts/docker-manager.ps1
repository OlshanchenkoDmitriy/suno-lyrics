# Менеджер Docker для Suno Bot (Windows)

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("start", "stop", "restart", "status", "logs", "update", "clean", "backup")]
    [string]$Action
)

$BOT_NAME = "suno-formatter-bot"

switch ($Action) {
    "start" {
        Write-Host "🚀 Запускаем Suno Bot..." -ForegroundColor Green
        docker-compose up -d
        Write-Host "✅ Бот запущен!" -ForegroundColor Green
    }
    "stop" {
        Write-Host "🛑 Останавливаем Suno Bot..." -ForegroundColor Yellow
        docker-compose stop
        Write-Host "✅ Бот остановлен!" -ForegroundColor Green
    }
    "restart" {
        Write-Host "🔄 Перезапускаем Suno Bot..." -ForegroundColor Blue
        docker-compose restart
        Write-Host "✅ Бот перезапущен!" -ForegroundColor Green
    }
    "status" {
        Write-Host "📊 Статус Suno Bot:" -ForegroundColor Cyan
        docker-compose ps
        Write-Host ""
        Write-Host "🏥 Health check:" -ForegroundColor Cyan
        try {
            $health = docker inspect --format='{{.State.Health.Status}}' $BOT_NAME 2>$null
            Write-Host "Статус: $health" -ForegroundColor Green
        } catch {
            Write-Host "Health check недоступен" -ForegroundColor Yellow
        }
    }
    "logs" {
        Write-Host "📋 Логи Suno Bot (Ctrl+C для выхода):" -ForegroundColor Cyan
        docker-compose logs -f --tail=50
    }
    "update" {
        Write-Host "🔄 Обновляем Suno Bot..." -ForegroundColor Blue
        docker-compose down
        docker-compose build --no-cache
        docker-compose up -d
        Write-Host "✅ Бот обновлен!" -ForegroundColor Green
    }
    "clean" {
        Write-Host "🧹 Очищаем Docker..." -ForegroundColor Red
        docker-compose down --rmi all --volumes
        docker system prune -f
        Write-Host "✅ Очистка завершена!" -ForegroundColor Green
    }
    "backup" {
        Write-Host "💾 Создаем backup..." -ForegroundColor Blue
        $DATE = Get-Date -Format "yyyyMMdd_HHmmss"
        if (!(Test-Path "backups")) { New-Item -ItemType Directory -Path "backups" }
        $backupName = "backups/suno_bot_backup_$DATE.zip"
        Compress-Archive -Path ".env", "logs/" -DestinationPath $backupName -Force
        Write-Host "✅ Backup создан: $backupName" -ForegroundColor Green
    }
}
