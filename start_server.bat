@echo off
echo Starting Personal KB Agent...
echo.

:: 检查是否在虚拟环境中，如果没有则尝试激活
if exist ".venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call .venv\Scripts\activate.bat
) else (
    echo No .venv found, assuming Python is in PATH or using global environment.
)

:: 检查 .env 文件
if not exist ".env" (
    echo [WARNING] .env file not found! 
    echo Please copy .env.example to .env and configure your API keys.
    pause
    exit /b
)

:: 启动服务
echo Starting Uvicorn Server on port 8000...
echo Dashboard: http://localhost:8000/dashboard
echo API Docs: http://localhost:8000/docs
echo.
python -m uvicorn app.main:app --reload --port 8000 --host 0.0.0.0

if %errorlevel% neq 0 (
    echo.
    echo Server crashed or stopped with error code %errorlevel%.
    pause
)
