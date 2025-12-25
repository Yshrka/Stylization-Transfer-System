# -*- coding: utf-8 -*-
"""
TensorFlow 2.x 兼容性初始化模块
在所有其他模块导入之前先导入此模块
"""
import tensorflow as tf

# 启用TF 1.x兼容模式
tf.compat.v1.disable_eager_execution()

# 导入tf_slim并创建contrib模块
try:
    import tf_slim as slim
except ImportError:
    try:
        import tensorflow.contrib.slim as slim
    except:
        import tf_slim as slim

# 创建contrib模块（如果不存在）
if not hasattr(tf, 'contrib'):
    class ContribModule:
        pass
    tf.contrib = ContribModule()

# 设置slim
tf.contrib.slim = slim

# 兼容性别名
if not hasattr(tf, 'Session'):
    tf.Session = tf.compat.v1.Session
if not hasattr(tf, 'Graph'):
    tf.Graph = tf.compat.v1.Graph
if not hasattr(tf, 'Variable'):
    tf.Variable = tf.compat.v1.Variable
if not hasattr(tf, 'train'):
    tf.train = tf.compat.v1.train
if not hasattr(tf, 'summary'):
    tf.summary = tf.compat.v1.summary
if not hasattr(tf, 'logging'):
    tf.logging = tf.compat.v1.logging
if not hasattr(tf, 'app'):
    tf.app = tf.compat.v1.app
if not hasattr(tf, 'flags'):
    tf.flags = tf.compat.v1.flags
if not hasattr(tf, 'gfile'):
    tf.gfile = tf.compat.v1.gfile

print("TensorFlow兼容性模块已加载")

