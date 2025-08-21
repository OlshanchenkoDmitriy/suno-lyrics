@echo off
echo Настройка автозапуска Suno Bot...

:: Получаем путь к Python и боту
set PYTHON_PATH=python
set BOT_PATH=%~dp0..\bot.py

:: Создаем задачу в планировщике
schtasks /create /tn "SunoBot" /tr "%PYTHON_PATH% %BOT_PATH%" /sc onstart /ru SYSTEM

echo Задача создана!
echo Бот будет запускаться при старте Windows.
echo 
echo Управление:
echo schtasks /run /tn "SunoBot"     - запустить сейчас
echo schtasks /end /tn "SunoBot"     - остановить
echo schtasks /delete /tn "SunoBot"  - удалить задачу
pause
