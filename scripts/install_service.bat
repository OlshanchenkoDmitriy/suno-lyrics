@echo off
echo Установка Suno Bot как службы Windows...

:: Проверяем права администратора
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo ОШИБКА: Запустите как администратор!
    pause
    exit /b 1
)

:: Создаем службу
sc create SunoBot binPath= "python %~dp0..\bot.py" start= auto
sc description SunoBot "Telegram Suno Formatter Bot"

echo Служба создана! Запускаем...
sc start SunoBot

echo Готово! Бот теперь работает как служба Windows.
echo Для остановки: sc stop SunoBot
echo Для удаления: sc delete SunoBot
pause
