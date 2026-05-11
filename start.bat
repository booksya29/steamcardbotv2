@echo off
:: Переходимо на диск D
d:
:: Заходимо в папку проєкту
cd "D:\SteamCardBotv2"

echo Запуск SteamCardBotv2...

:: Запускаємо твій Python та файл main.py
"C:\Users\ublud\AppData\Local\Python\pythoncore-3.14-64\python.exe" main.py

:: Пауза потрібна, щоб консоль не закрилася миттєво, якщо вилетить помилка
pause