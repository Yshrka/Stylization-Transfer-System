# coding: utf-8
"""
风格迁移推理服务
用于Web应用的风格转换服务
"""
from __future__ import print_function
import tf_compat_init
import tensorflow as tf
import os
import sys
import io
import threading

# 获取基础路径（支持PyInstaller打包）
def get_base_path():
    """获取应用程序基础路径（exe所在目录或脚本所在目录）"""
    if getattr(sys, 'frozen', False):
        # PyInstaller打包后的exe
        return os.path.dirname(sys.executable)
    else:
        # 开发环境，使用当前脚本所在目录
        return os.path.dirname(os.path.abspath(__file__))

# 获取相对于基础路径的文件路径
def get_relative_path(relative_path):
    """获取相对于应用程序基础路径的绝对路径"""
    base_path = get_base_path()
    return os.path.join(base_path, relative_path)

# Enable TF 1.x compatibility mode
tf.compat.v1.disable_eager_execution()

# Use tf_slim for TF 2.x compatibility
try:
    import tf_slim as slim
except ImportError:
    try:
        import tensorflow.contrib.slim as slim
    except:
        import tf_slim as slim

# Create a mock contrib module if it doesn't exist
if not hasattr(tf, 'contrib'):
    class ContribModule:
        pass
    tf.contrib = ContribModule()
tf.contrib.slim = slim

from preprocessing import preprocessing_factory
import reader
import model

# 全局变量存储已加载的模型会话（用于性能优化）
_model_sessions = {}
_model_lock = threading.Lock()


def get_model_session(model_file):
    """
    获取或创建模型会话（使用缓存机制避免重复加载）
    
    Args:
        model_file: 模型文件路径（检查点基础路径，不含扩展名）
                   例如: /path/to/fast-style-model.ckpt
    """
    # 确保路径是绝对路径
    model_file = os.path.abspath(model_file)
    
    # 检查模型文件是否存在（尝试查找.ckpt, .ckpt-done, 或目录）
    model_exists = False
    if os.path.exists(model_file + '.ckpt-done'):
        model_exists = True
        model_file = model_file + '.ckpt-done'
    elif os.path.exists(model_file + '.ckpt-0'):
        model_exists = True
        model_file = model_file + '.ckpt-0'
    elif os.path.exists(model_file + '.ckpt'):
        model_exists = True
        model_file = model_file + '.ckpt'
    elif os.path.exists(model_file):
        model_exists = True
    elif os.path.isdir(model_file):
        # 目录形式，查找检查点文件
        checkpoint_files = [f for f in os.listdir(model_file) if f.startswith('fast-style-model.ckpt-') and not f.endswith('.meta')]
        if checkpoint_files:
            model_file = os.path.join(model_file, checkpoint_files[0].rsplit('.', 1)[0])  # 移除扩展名
            model_exists = True
    
    if not model_exists:
        raise FileNotFoundError(f'Model file not found: {model_file}')
    
    # 如果路径以.ckpt-done结尾，转换为.ckpt
    if model_file.endswith('.ckpt-done'):
        model_file = model_file[:-5]
    # 如果路径以.ckpt-0结尾，移除-0部分
    elif model_file.endswith('.ckpt-0'):
        model_file = model_file[:-2]
    
    # 使用规范化后的路径作为缓存键
    cache_key = model_file
    
    with _model_lock:
        if cache_key not in _model_sessions:
            tf.logging.info(f'Loading model from: {model_file}')
            
            # 创建新的图和会话
            graph = tf.Graph()
            sess = tf.compat.v1.Session(graph=graph)
            
            with graph.as_default():
                # 构建模型
                image_preprocessing_fn, _ = preprocessing_factory.get_preprocessing(
                    'vgg_16',
                    is_training=False)
                
                # 创建占位符用于输入（使用动态形状）
                input_image = tf.compat.v1.placeholder(tf.float32, shape=[None, None, None, 3], name='input_image')
                
                generated = model.net(input_image, training=False)
                generated = tf.cast(generated, tf.uint8)
                
                # Restore model variables
                saver = tf.compat.v1.train.Saver(tf.compat.v1.global_variables(), write_version=tf.compat.v1.train.SaverDef.V1)
                sess.run([tf.compat.v1.global_variables_initializer(), tf.compat.v1.local_variables_initializer()])
                
                # 尝试加载模型
                try:
                    saver.restore(sess, model_file)
                    tf.logging.info(f'Model successfully loaded from: {model_file}')
                except Exception as e:
                    tf.logging.error(f'Failed to load model from {model_file}: {str(e)}')
                    raise
                
                # 保存预处理函数和会话
                _model_sessions[cache_key] = {
                    'session': sess,
                    'graph': graph,
                    'input_placeholder': input_image,
                    'output_tensor': generated,
                    'preprocessing_fn': image_preprocessing_fn
                }
        
        return _model_sessions[cache_key]


# 最大图片尺寸（长边最大值），超过此尺寸将自动缩放以提高性能
MAX_IMAGE_SIZE = 1536


def resize_image_if_needed(image_data, max_size=MAX_IMAGE_SIZE):
    """
    如果图片尺寸过大则进行缩放

    Args:
        image_data: 图片字节数据
        max_size: 最大边长

    Returns:
        处理后的图片字节数据（JPEG格式）
    """
    with tf.compat.v1.Session() as sess:
        # 解码图片
        if image_data[:8] == b'\x89PNG\r\n\x1a\n':
            image = tf.image.decode_png(image_data, channels=3)
        else:
            image = tf.image.decode_jpeg(image_data, channels=3)

        image_tensor = sess.run(image)
        height, width = image_tensor.shape[:2]

        # 计算缩放比例
        max_dim = max(height, width)
        if max_dim > max_size:
            scale = max_size / max_dim
            new_height = int(height * scale)
            new_width = int(width * scale)

            # 使用tf.image.resize_images进行缩放
            image_resized = tf.cast(tf.expand_dims(image_tensor, 0), tf.float32)
            # 兼容TF1.x和TF2.x的API
            try:
                image_resized = tf.image.resize_images(image_resized, [new_height, new_width])
            except AttributeError:
                image_resized = tf.image.resize(image_resized, [new_height, new_width])

            image_resized = tf.cast(tf.squeeze(image_resized, 0), tf.uint8)
            # 编码为JPEG
            resized_data = sess.run(tf.image.encode_jpeg(image_resized))
            tf.logging.info(f'Image resized from {width}x{height} to {new_width}x{new_height}')
            return resized_data

    return image_data


def transfer_style(image_data, model_file):
    """
    执行风格转换

    Args:
        image_data: 图片字节数据
        model_file: 模型文件路径

    Returns:
        风格化后的图片字节数据 (JPEG格式)
    """
    try:
        # 如果图片过大则先缩放
        image_data = resize_image_if_needed(image_data)

        # 获取模型会话
        model_info = get_model_session(model_file)
        sess = model_info['session']
        graph = model_info['graph']
        input_placeholder = model_info['input_placeholder']
        output_tensor = model_info['output_tensor']
        preprocessing_fn = model_info['preprocessing_fn']

        # 先在临时会话中解码获取图片尺寸
        with tf.compat.v1.Session() as temp_sess:
            if image_data[:8] == b'\x89PNG\r\n\x1a\n':
                image_temp = temp_sess.run(tf.image.decode_png(image_data, channels=3))
            else:
                image_temp = temp_sess.run(tf.image.decode_jpeg(image_data, channels=3))
            height = image_temp.shape[0]
            width = image_temp.shape[1]

        # 在模型会话中执行风格转换
        with graph.as_default():
            with sess.as_default():
                # 重新解码图片（在模型图中）
                if image_data[:8] == b'\x89PNG\r\n\x1a\n':
                    image_decoded = tf.image.decode_png(tf.constant(image_data), channels=3)
                else:
                    image_decoded = tf.image.decode_jpeg(tf.constant(image_data), channels=3)

                # 预处理图片
                processed_image = preprocessing_fn(image_decoded, height, width)
                processed_image = tf.expand_dims(processed_image, 0)

                # 执行风格转换
                processed_image_val = sess.run(processed_image)
                generated = sess.run(output_tensor, feed_dict={input_placeholder: processed_image_val})

                # 移除batch维度
                if len(generated.shape) == 4:
                    generated = generated[0]

                # 编码为JPEG
                encoded_image = sess.run(tf.image.encode_jpeg(generated))

                return encoded_image

    except Exception as e:
        tf.logging.error(f'Error during style transfer: {str(e)}')
        raise


# 可用模型列表（使用相对路径，将在运行时解析为绝对路径）
AVAILABLE_MODELS = [
    {
        'id': 'oil_painting',
        'name': '油画风格',
        'path': 'models/fast-style-model.ckpt-done',
        'description': '经典印象派油画风格，主体清晰，笔触自然',
        'is_dir': False
    },
    {
        'id': 'impressionist_perfect',
        'name': '印象派完美版',
        'path': 'models/impressionist_perfect',
        'description': '优化的印象派风格，效果更佳',
        'is_dir': True,
        'checkpoint_file': 'fast-style-model.ckpt-0'  # 目录中的检查点文件
    },
    {
        'id': 'cubist',
        'name': 'Cubist (立体主义)',
        'path': 'models/cubist.ckpt-done',
        'description': '几何形状、多角度视角',
        'is_dir': False
    },
    {
        'id': 'denoised_starry',
        'name': 'Denoised Starry (去噪星空)',
        'path': 'models/denoised_starry.ckpt-done',
        'description': '星空风格，去噪处理',
        'is_dir': False
    },
    {
        'id': 'feathers',
        'name': 'Feathers (羽毛)',
        'path': 'models/feathers.ckpt-done',
        'description': '羽毛纹理风格',
        'is_dir': False
    },
    {
        'id': 'mosaic',
        'name': 'Mosaic (马赛克)',
        'path': 'models/mosaic.ckpt-done',
        'description': '马赛克拼贴风格',
        'is_dir': False
    },
    {
        'id': 'scream',
        'name': 'Scream (呐喊)',
        'path': 'models/scream.ckpt-done',
        'description': '表现主义风格，灵感来自蒙克的《呐喊》',
        'is_dir': False
    },
    {
        'id': 'udnie',
        'name': 'Udnie',
        'path': 'models/udnie.ckpt-done',
        'description': '抽象艺术风格',
        'is_dir': False
    },
    {
        'id': 'wave',
        'name': 'Wave (海浪)',
        'path': 'models/wave.ckpt-done',
        'description': '海浪纹理风格，灵感来自日本浮世绘',
        'is_dir': False
    },
]


def get_available_models():
    """获取所有可用模型（过滤掉不存在的模型，使用绝对路径）"""
    available = []
    base_path = get_base_path()
    
    for model_info in AVAILABLE_MODELS:
        # 将相对路径转换为绝对路径（相对于exe所在目录）
        relative_path = model_info['path']
        absolute_path = get_relative_path(relative_path)
        
        # 检查模型是否存在
        model_exists = False
        
        if model_info.get('is_dir', False):
            # 目录形式的模型（如 impressionist_perfect）
            if os.path.isdir(absolute_path):
                # 检查目录中是否有检查点文件
                checkpoint_file = model_info.get('checkpoint_file', 'fast-style-model.ckpt-0')
                checkpoint_path = os.path.join(absolute_path, checkpoint_file)
                if os.path.exists(checkpoint_path):
                    model_exists = True
                    # 使用目录路径作为模型路径（加载时会自动查找检查点文件）
                    absolute_path = absolute_path
        else:
            # 文件形式的模型（.ckpt-done文件）
            if os.path.isfile(absolute_path):
                model_exists = True
        
        if model_exists:
            # 创建副本并更新路径为绝对路径
            model_copy = model_info.copy()
            model_copy['path'] = absolute_path
            # 移除内部使用的字段
            model_copy.pop('is_dir', None)
            model_copy.pop('checkpoint_file', None)
            available.append(model_copy)
            tf.logging.info(f'Found model: {model_info["id"]} at {absolute_path}')
        else:
            tf.logging.warning(f'Model not found: {model_info["id"]} at {absolute_path}')
    
    tf.logging.info(f'Total available models: {len(available)}')
    return available


def get_model_path(model_id):
    """
    根据模型ID获取模型路径（返回绝对路径，用于saver.restore）
    返回的路径应该是检查点文件的基础路径（不含扩展名）
    例如: /path/to/fast-style-model.ckpt-done -> /path/to/fast-style-model.ckpt
    """
    for model_info in AVAILABLE_MODELS:
        if model_info['id'] == model_id:
            relative_path = model_info['path']
            absolute_path = get_relative_path(relative_path)
            
            # 检查模型是否存在
            if model_info.get('is_dir', False):
                # 目录形式的模型（如 impressionist_perfect）
                if os.path.isdir(absolute_path):
                    checkpoint_file = model_info.get('checkpoint_file', 'fast-style-model.ckpt-0')
                    checkpoint_path = os.path.join(absolute_path, checkpoint_file)
                    if os.path.exists(checkpoint_path):
                        # 返回检查点文件路径（不含扩展名，用于saver.restore）
                        # 例如: /path/to/impressionist_perfect/fast-style-model.ckpt-0
                        # 返回: /path/to/impressionist_perfect/fast-style-model.ckpt-0 (去掉.ckpt-0的.ckpt部分)
                        # 实际上saver.restore需要完整路径，但TensorFlow会自动查找.meta等文件
                        base_path = checkpoint_path.rsplit('.ckpt', 1)[0]  # 移除.ckpt-0的.ckpt部分
                        tf.logging.info(f'Model path (directory): {base_path}')
                        return base_path
            else:
                # 文件形式的模型（.ckpt-done文件）
                if os.path.isfile(absolute_path):
                    if absolute_path.endswith('.ckpt-done'):
                        # 转换为.ckpt路径（saver.restore会自动查找.meta等文件）
                        ckpt_path = absolute_path[:-5]  # 移除-done后缀
                        tf.logging.info(f'Model path (file): {ckpt_path}')
                        return ckpt_path
                    else:
                        # 已经是.ckpt格式
                        tf.logging.info(f'Model path (direct): {absolute_path}')
                        return absolute_path
    
    tf.logging.warning(f'Model not found: {model_id}')
    return None

