# coding: utf-8
"""
测试路径处理是否正确（用于验证打包后的路径解析）
"""
import os
import sys

# 设置输出编码为UTF-8（Windows控制台）
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def get_base_path():
    """获取应用程序基础路径（exe所在目录或脚本所在目录）"""
    if getattr(sys, 'frozen', False):
        # PyInstaller打包后的exe
        return os.path.dirname(sys.executable)
    else:
        # 开发环境，使用当前脚本所在目录
        return os.path.dirname(os.path.abspath(__file__))

def get_relative_path(relative_path):
    """获取相对于应用程序基础路径的绝对路径"""
    base_path = get_base_path()
    return os.path.join(base_path, relative_path)

if __name__ == '__main__':
    print("=" * 60)
    print("路径测试")
    print("=" * 60)
    print(f"\n是否打包: {getattr(sys, 'frozen', False)}")
    print(f"基础路径: {get_base_path()}")
    print(f"当前工作目录: {os.getcwd()}")
    
    print("\n测试路径解析:")
    test_paths = [
        'models/impressionist_perfect/fast-style-model.ckpt-done',
        'models/cubist.ckpt-done',
        'pretrained/vgg_16.ckpt',
        'uploads',
        'generated',
    ]
    
    for rel_path in test_paths:
        abs_path = get_relative_path(rel_path)
        exists = os.path.exists(abs_path)
        status = "[OK]" if exists else "[X]"
        print(f"{status} {rel_path}")
        print(f"    -> {abs_path}")
    
    print("\n" + "=" * 60)

