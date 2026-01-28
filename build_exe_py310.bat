@echo off
chcp 65001 >nul
echo ========================================
echo 风格迁移Web应用 - EXE打包脚本 (Python 3.10)
echo ========================================
echo.

REM 强制使用虚拟环境中的Python 3.10
if exist "venv\Scripts\activate.bat" (
    echo [步骤0] 激活Python 3.10虚拟环境...
    call venv\Scripts\activate.bat
    echo ✓ 虚拟环境已激活
) else (
    echo [错误] 未找到虚拟环境 venv\Scripts\activate.bat
    echo.
    echo 请先创建Python 3.10虚拟环境：
    echo   python3.10 -m venv venv
    echo   或
    echo   py -3.10 -m venv venv
    pause
    exit /b 1
)

REM 检查Python版本
echo.
echo 检查Python版本...
venv\Scripts\python.exe --version
if errorlevel 1 (
    echo [错误] 无法获取Python版本
    pause
    exit /b 1
)

REM 验证Python版本是否为3.10
venv\Scripts\python.exe -c "import sys; v = sys.version_info; assert v.major == 3 and v.minor == 10, 'Python版本必须是3.10'; print('✓ Python版本正确: 3.10')" 2>nul
if errorlevel 1 (
    echo [警告] 当前虚拟环境可能不是Python 3.10
    echo 继续打包（如果遇到问题，请使用Python 3.10重新创建虚拟环境）
    timeout /t 2 >nul
)

echo.
echo [步骤1] 检查PyInstaller...
venv\Scripts\python.exe -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo PyInstaller未安装，正在安装...
    venv\Scripts\pip.exe install pyinstaller
    if errorlevel 1 (
        echo [错误] PyInstaller安装失败
        pause
        exit /b 1
    )
) else (
    echo ✓ PyInstaller已安装
)

echo.
echo [步骤2] 清理旧的构建文件...
if exist "build" rmdir /s /q "build"
if exist "dist\风格迁移Web应用.exe" del /q "dist\风格迁移Web应用.exe"
if exist "dist\风格迁移Web应用" rmdir /s /q "dist\风格迁移Web应用"
if exist "__pycache__" (
    for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"
)
echo ✓ 清理完成

echo.
echo [步骤3] 开始打包（这可能需要几分钟）...
echo 注意：打包过程可能需要5-15分钟，请耐心等待...
echo 使用Python: 
venv\Scripts\python.exe --version
echo.
venv\Scripts\pyinstaller.exe app.spec --clean --noconfirm

if errorlevel 1 (
    echo.
    echo [错误] 打包失败，请检查错误信息
    pause
    exit /b 1
)

echo.
echo ========================================
echo 打包完成！
echo ========================================
echo.
echo 可执行文件位置: dist\风格迁移Web应用.exe
echo.

REM 检查exe文件是否存在
if not exist "dist\风格迁移Web应用.exe" (
    echo [错误] 未找到打包后的exe文件
    pause
    exit /b 1
)

echo [步骤4] 复制必要的文件到dist目录...
echo.

REM 复制models目录（如果存在）
if exist "models" (
    echo 正在复制models目录（这可能需要一些时间，因为文件较大）...
    if not exist "dist\models" mkdir "dist\models"
    xcopy /E /I /Y /Q "models\*" "dist\models\"
    echo ✓ models目录复制完成
) else (
    echo [警告] models目录不存在，请手动复制到dist目录
)

REM 复制pretrained目录（可选，推理时不需要，仅训练时需要）
if exist "pretrained" (
    echo [提示] pretrained目录存在，但推理时不需要
    echo 跳过复制以减小打包体积（vgg_16.ckpt约528MB）
    echo 如果需要训练功能，请手动复制pretrained目录
) else (
    echo [提示] pretrained目录不存在，跳过（推理时不需要）
)

echo.
echo ========================================
echo 所有文件已准备就绪！
echo ========================================
echo.
echo 您现在可以：
echo   1. 进入 dist 目录
echo   2. 双击"风格迁移Web应用.exe"运行
echo   3. 浏览器会自动打开 http://localhost:5000
echo.
echo 注意：首次运行可能需要几秒钟来加载模型
echo.
pause

