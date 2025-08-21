# Проверка Docker на Windows 10 (PowerShell)

Write-Host "🐳 Проверка Docker на Windows 10" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# 1. Проверка установки Docker
Write-Host "📋 1. Проверка установки Docker..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version 2>$null
    Write-Host "✅ Docker установлен:" -ForegroundColor Green
    Write-Host $dockerVersion -ForegroundColor White
    Write-Host ""
} catch {
    Write-Host "❌ Docker НЕ установлен!" -ForegroundColor Red
    Write-Host ""
    Write-Host "📥 Скачайте Docker Desktop:" -ForegroundColor Yellow
    Write-Host "https://www.docker.com/products/docker-desktop/" -ForegroundColor Blue
    Write-Host ""
    exit 1
}

# 2. Проверка Docker Compose
Write-Host "📋 2. Проверка Docker Compose..." -ForegroundColor Yellow
try {
    $composeVersion = docker-compose --version 2>$null
    Write-Host "✅ Docker Compose установлен:" -ForegroundColor Green
    Write-Host $composeVersion -ForegroundColor White
    Write-Host ""
} catch {
    Write-Host "❌ Docker Compose НЕ установлен!" -ForegroundColor Red
    Write-Host ""
}

# 3. Проверка Docker Engine
Write-Host "📋 3. Проверка Docker Engine..." -ForegroundColor Yellow
try {
    docker info >$null 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Docker Engine запущен" -ForegroundColor Green
        Write-Host ""
    } else {
        throw "Docker Engine не отвечает"
    }
} catch {
    Write-Host "❌ Docker Engine НЕ запущен!" -ForegroundColor Red
    Write-Host ""
    Write-Host "🔄 Запустите Docker Desktop из меню Пуск" -ForegroundColor Yellow
    Write-Host ""
    exit 1
}

# 4. Проверка контейнеров
Write-Host "📋 4. Запущенные контейнеры:" -ForegroundColor Yellow
docker ps

Write-Host ""

# 5. Тест запуска контейнера
Write-Host "📋 5. Тест запуска контейнера..." -ForegroundColor Yellow
Write-Host "Тестируем hello-world..." -ForegroundColor Gray
try {
    docker run hello-world
    Write-Host "✅ Тест прошел успешно!" -ForegroundColor Green
    Write-Host ""
} catch {
    Write-Host "❌ Ошибка при запуске тестового контейнера" -ForegroundColor Red
    Write-Host ""
}

# 6. Информация о дисковом пространстве
Write-Host "📋 6. Информация о системе..." -ForegroundColor Yellow
docker system df

Write-Host ""
Write-Host "🎉 Проверка завершена!" -ForegroundColor Green
Write-Host ""
Write-Host "Docker готов к использованию для Suno Bot!" -ForegroundColor Cyan

# Пауза для чтения результата
Read-Host "Нажмите Enter для выхода"
