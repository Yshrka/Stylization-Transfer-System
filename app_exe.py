# coding: utf-8
"""
风格迁移Web应用 - EXE版本启动脚本
处理PyInstaller打包后的路径问题，自动打开浏览器
"""
import sys
import os

# 必须在导入其他模块之前处理 distutils 兼容性
try:
    import distutils
except ImportError:
    # 导入兼容性模块
    import distutils_compat

import webbrowser
import threading
import time

# PyInstaller打包后会在_temp目录中运行，需要获取资源路径
def resource_path(relative_path):
    """获取资源文件的绝对路径（支持PyInstaller打包）"""
    try:
        # PyInstaller创建的临时文件夹路径
        base_path = sys._MEIPASS
    except Exception:
        # 开发环境，使用当前脚本所在目录
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)


# 设置工作目录为exe所在目录（不是临时目录）
if getattr(sys, 'frozen', False):
    # 如果是打包后的exe
    exe_dir = os.path.dirname(sys.executable)
    os.chdir(exe_dir)
    # 确保必要的目录存在
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('generated', exist_ok=True)


# 修改模块搜索路径，确保能找到项目模块
if getattr(sys, 'frozen', False):
    # 打包后，模块在临时目录中
    sys.path.insert(0, sys._MEIPASS)
else:
    # 开发环境
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


# 在导入Flask之前，设置环境变量
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # 减少TensorFlow日志输出


# 导入Flask应用
from app import app

# 修改app的配置路径（使用exe所在目录，而不是临时目录）
if getattr(sys, 'frozen', False):
    app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(sys.executable), 'uploads')
    app.config['GENERATED_FOLDER'] = os.path.join(os.path.dirname(sys.executable), 'generated')
    # 确保目录存在
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['GENERATED_FOLDER'], exist_ok=True)


def open_browser():
    """延迟打开浏览器，等待服务器启动"""
    time.sleep(1.5)  # 等待服务器启动
    url = 'http://localhost:5000'
    webbrowser.open(url)
    print(f"\n浏览器已自动打开: {url}")
    print("如果浏览器未自动打开，请手动访问上述地址\n")


if __name__ == '__main__':
    print("=" * 60)
    print("风格迁移Web应用 - EXE版本")
    print("=" * 60)
    
    # 检查模型文件
    print("\n检查模型文件...")
    exe_dir = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else '.'
    models_dir = os.path.join(exe_dir, 'models')
    print(f"模型目录路径: {models_dir}")
    
    if os.path.exists(models_dir):
        model_files = []
        for item in os.listdir(models_dir):
            item_path = os.path.join(models_dir, item)
            if item.endswith('.ckpt-done') or os.path.isdir(item_path):
                model_files.append(item)
        print(f"✓ 找到模型目录，包含 {len(model_files)} 个模型文件/目录")
        if len(model_files) > 0:
            print("  模型列表:")
            for mf in model_files[:5]:  # 只显示前5个
                print(f"    - {mf}")
            if len(model_files) > 5:
                print(f"    ... 还有 {len(model_files) - 5} 个")
    else:
        print(f"⚠ 警告: 模型目录不存在: {models_dir}")
        print("  请确保 models 目录与 exe 文件在同一目录下")
    
    print("\n启动Web服务器...")
    print("服务器地址: http://localhost:5000")
    print("按 Ctrl+C 停止服务器")
    print("=" * 60)
    
    # 在新线程中打开浏览器
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    try:
        # 启动Flask服务器
        # 使用127.0.0.1而不是0.0.0.0，只监听本地连接（更安全）
        app.run(debug=False, host='127.0.0.1', port=5000, threaded=True, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\n服务器已停止")
    except Exception as e:
        print(f"\n\n启动失败: {str(e)}")
        input("\n按回车键退出...")

