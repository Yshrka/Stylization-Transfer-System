@echo off
REM 风格迁移Web应用启动脚本 (GPU加速版)
REM 使用虚拟环境中的TensorFlow GPU版本

echo ============================================================
echo 风格迁移Web应用启动中...
echo ============================================================
echo.

REM 检查虚拟环境
if not exist "venv\Scripts\python.exe" (
    echo [错误] 虚拟环境不存在！
    echo 请先运行: python -m venv venv
    echo 然后安装依赖: venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

echo [信息] 使用虚拟环境GPU版本
echo [信息] 启动Web服务器...
echo.
echo 访问 http://localhost:5000 使用应用
echo 按 Ctrl+C 停止服务器
echo.

REM 使用虚拟环境中的Python启动应用
venv\Scripts\python.exe app.py

pause
