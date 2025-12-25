# -*- coding: utf-8 -*-
"""
TensorFlow兼容层：让TF 1.x代码在TF 2.x上运行
在导入其他模块之前先导入此文件
"""
import tensorflow as tf

# 启用TF 1.x兼容模式
tf.compat.v1.disable_eager_execution()

# 将tf.contrib.slim映射到tf_slim（如果安装了tf-slim）
try:
    import tf_slim as slim
    # 将slim添加到tf.contrib
    if not hasattr(tf.contrib, 'slim'):
        tf.contrib.slim = slim
except ImportError:
    # 如果没有tf-slim，尝试使用tf.compat.v1中的slim
    try:
        import tensorflow.contrib.slim as slim
    except:
        # 最后的fallback
        import tf_slim as slim
        tf.contrib.slim = slim

# 兼容性别名
if not hasattr(tf, 'Session'):
    tf.Session = tf.compat.v1.Session
if not hasattr(tf, 'Graph'):
    tf.Graph = tf.compat.v1.Graph
if not hasattr(tf, 'Variable'):
    tf.Variable = tf.compat.v1.Variable
if not hasattr(tf, 'placeholder'):
    tf.placeholder = tf.compat.v1.placeholder
if not hasattr(tf, 'train'):
    tf.train = tf.compat.v1.train
if not hasattr(tf, 'summary'):
    tf.summary = tf.compat.v1.summary
if not hasattr(tf, 'image'):
    tf.image = tf.compat.v1.image
if not hasattr(tf, 'logging'):
    tf.logging = tf.compat.v1.logging
if not hasattr(tf, 'app'):
    tf.app = tf.compat.v1.app
if not hasattr(tf, 'flags'):
    tf.flags = tf.compat.v1.flags
if not hasattr(tf, 'global_variables_initializer'):
    tf.global_variables_initializer = tf.compat.v1.global_variables_initializer
if not hasattr(tf, 'local_variables_initializer'):
    tf.local_variables_initializer = tf.compat.v1.local_variables_initializer
if not hasattr(tf, 'trainable_variables'):
    tf.trainable_variables = tf.compat.v1.trainable_variables
if not hasattr(tf, 'global_variables'):
    tf.global_variables = tf.compat.v1.global_variables
if not hasattr(tf, 'Saver'):
    tf.train.Saver = tf.compat.v1.train.Saver
if not hasattr(tf, 'latest_checkpoint'):
    tf.train.latest_checkpoint = tf.compat.v1.train.latest_checkpoint
if not hasattr(tf, 'Coordinator'):
    tf.train.Coordinator = tf.compat.v1.train.Coordinator
if not hasattr(tf, 'start_queue_runners'):
    tf.train.start_queue_runners = tf.compat.v1.train.start_queue_runners
if not hasattr(tf, 'FileWriter'):
    tf.summary.FileWriter = tf.compat.v1.summary.FileWriter
if not hasattr(tf, 'scalar'):
    tf.summary.scalar = tf.compat.v1.summary.scalar
if not hasattr(tf, 'image'):
    tf.summary.image = tf.compat.v1.summary.image
if not hasattr(tf, 'merge_all'):
    tf.summary.merge_all = tf.compat.v1.summary.merge_all
if not hasattr(tf, 'gfile'):
    tf.gfile = tf.compat.v1.gfile

print("TensorFlow兼容层已加载")


