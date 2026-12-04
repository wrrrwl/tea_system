@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ==========================================
echo    VICE TEA — Запуск приложения...
echo ==========================================

if not exist "my_env\Scripts\python.exe" (
    echo Виртуальное окружение не найдено. Создаю my_env...
    python -m venv my_env
    if errorlevel 1 (
        echo Ошибка: Python не найден. Установите Python 3.10+.
        pause
        exit /b 1
    )
    echo Устанавливаю библиотеки из requirements.txt...
    "my_env\Scripts\python.exe" -m pip install -r requirements.txt
)

echo Запускаю сервер Streamlit...
"my_env\Scripts\python.exe" -m streamlit run app.py

if errorlevel 1 (
    echo Произошла ошибка при запуске.
    pause
)
