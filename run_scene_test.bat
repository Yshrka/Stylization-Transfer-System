@echo off
chcp 65001 >nul
REM 场景模型测试脚本 - 使用虚拟环境运行
REM 测试数据集不同场景下模型的性能表现

echo ============================================================
echo 场景模型性能测试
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

echo [信息] 使用虚拟环境运行测试
echo [信息] 测试配置:
echo   - 从 trainA, valA, testA 三个场景各选择1张图片
echo   - 测试所有可用模型
echo   - 结果保存到 generated/scene_test_results/
echo.
echo 开始测试...
echo.

REM 使用虚拟环境中的Python运行测试脚本
venv\Scripts\python.exe test_models_scenes.py

echo.
echo ============================================================
echo 测试完成！
echo ============================================================
pause


