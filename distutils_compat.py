# -*- coding: utf-8 -*-
"""
distutils 兼容性模块
用于 Python 3.12+ 版本，因为 distutils 已被移除
"""
import sys

# 尝试导入 distutils
try:
    import distutils
except ImportError:
    # Python 3.12+ 没有 distutils，尝试从 setuptools 导入
    try:
        import setuptools
        # 创建 distutils 模块的别名
        sys.modules['distutils'] = setuptools.distutils
        sys.modules['distutils.util'] = setuptools.distutils.util
        sys.modules['distutils.version'] = setuptools.distutils.version
        sys.modules['distutils.errors'] = setuptools.distutils.errors
    except (ImportError, AttributeError):
        # 如果 setuptools 也没有，创建一个最小化的 distutils 模块
        import types
        
        class DistutilsModule(types.ModuleType):
            """最小化的 distutils 兼容模块"""
            class util:
                @staticmethod
                def convert_path(pathname):
                    return pathname
            
            class version:
                class LooseVersion:
                    def __init__(self, v):
                        self.v = v
                    def __str__(self):
                        return str(self.v)
            
            class errors:
                class DistutilsError(Exception):
                    pass
        
        distutils = DistutilsModule('distutils')
        sys.modules['distutils'] = distutils
        sys.modules['distutils.util'] = distutils.util
        sys.modules['distutils.version'] = distutils.version
        sys.modules['distutils.errors'] = distutils.errors

