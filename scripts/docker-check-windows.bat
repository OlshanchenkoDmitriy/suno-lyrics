@echo off
echo 🐳 Проверка Docker на Windows 10
echo ================================
echo.

echo 📋 1. Проверка установки Docker...
docker --version >nul 2>&1
if %errorlevel% == 0 (
    echo ✅ Docker установлен:
    docker --version
    echo.
) else (
    echo ❌ Docker НЕ установлен!
    echo.
    echo 📥 Скачайте Docker Desktop:
    echo https://www.docker.com/products/docker-desktop/
    echo.
    goto :end
)

echo 📋 2. Проверка Docker Compose...
docker-compose --version >nul 2>&1
if %errorlevel% == 0 (
    echo ✅ Docker Compose установлен:
    docker-compose --version
    echo.
) else (
    echo ❌ Docker Compose НЕ установлен!
    echo.
)

echo 📋 3. Проверка Docker Engine...
docker info >nul 2>&1
if %errorlevel% == 0 (
    echo ✅ Docker Engine запущен
    echo.
) else (
    echo ❌ Docker Engine НЕ запущен!
    echo.
    echo 🔄 Запустите Docker Desktop из меню Пуск
    echo.
    goto :end
)

echo 📋 4. Проверка контейнеров...
echo Запущенные контейнеры:
docker ps

echo.
echo 📋 5. Тест запуска контейнера...
echo Тестируем hello-world...
docker run hello-world
if %errorlevel% == 0 (
    echo ✅ Тест прошел успешно!
    echo.
) else (
    echo ❌ Ошибка при запуске тестового контейнера
    echo.
)

echo 📋 6. Информация о системе...
docker system df

echo.
echo 🎉 Проверка завершена!
echo.
echo Docker готов к использованию для Suno Bot!

:end
pause
