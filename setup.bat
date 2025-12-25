@echo off
REM 项目安装脚本 (Windows)
REM 用于快速设置项目环境

echo ============================================================
echo 风格迁移系统 - 环境安装脚本
echo ============================================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python！
    echo 请先安装Python 3.6-3.10
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [信息] 检测到Python版本:
python --version
echo.

REM 创建虚拟环境
if not exist "venv" (
    echo [信息] 创建虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo [错误] 虚拟环境创建失败！
        pause
        exit /b 1
    )
    echo [成功] 虚拟环境创建完成
) else (
    echo [信息] 虚拟环境已存在，跳过创建
)
echo.

REM 激活虚拟环境并安装依赖
echo [信息] 安装依赖包...
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt

if errorlevel 1 (
    echo [错误] 依赖安装失败！
    echo.
    echo 如果使用TensorFlow 2.x，请运行:
    echo   pip install tf-slim
    pause
    exit /b 1
)

echo.
echo [成功] 依赖安装完成
echo.

REM 检查必要的目录
echo [信息] 检查项目目录结构...
if not exist "generated" mkdir generated
if not exist "uploads" mkdir uploads
if not exist "models" mkdir models
if not exist "pretrained" mkdir pretrained
if not exist "conf" (
    echo [警告] conf目录不存在！
)

echo.
echo ============================================================
echo 安装完成！
echo ============================================================
echo.
echo 下一步:
echo 1. 下载VGG16预训练模型到 pretrained/vgg_16.ckpt
echo 2. 下载风格模型到 models/ 或 dist/models/ 目录
echo 3. 运行 start_web_gpu.bat 启动Web应用
echo.
echo 详细说明请查看 README.md
echo.
pause



