# -*- coding: utf-8 -*-
"""
场景测试脚本：测试不同场景下模型的性能表现
从trainA, valA, testA三个场景各选择一张图片，测试所有模型的表现
"""
from __future__ import print_function
import tf_compat_init
import tensorflow as tf
import os
import time
import random
from pathlib import Path
import glob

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

# 数据集场景路径
DATASET_DIR = "数据集"
SCENES = {
    "trainA": os.path.join(DATASET_DIR, "trainA"),
    "valA": os.path.join(DATASET_DIR, "valA"),
    "testA": os.path.join(DATASET_DIR, "testA")
}

# 输出目录
OUTPUT_DIR = "generated/scene_test_results"

# 每个场景选择的图片数量（随机选择）
IMAGES_PER_SCENE = 1

# 设置随机种子以确保可重复性
random.seed(42)


def get_image_size(image_file):
    """获取图片尺寸"""
    height = 0
    width = 0
    with open(image_file, 'rb') as img:
        with tf.compat.v1.Session().as_default() as sess:
            img_bytes = img.read()
            if image_file.lower().endswith('png'):
                image = sess.run(tf.image.decode_png(img_bytes))
            else:
                image = sess.run(tf.image.decode_jpeg(img_bytes))
            height = image.shape[0]
            width = image.shape[1]
    return height, width


def get_all_models():
    """获取所有可用的模型"""
    # 优先从dist/models目录查找模型，如果没有则从models目录查找
    models_dirs = ["dist/models", "models"]
    models = []
    
    # 模型名称映射：将文件名映射到更友好的名称
    model_name_mapping = {
        'fast-style-model': 'impressionist',  # 印象派模型
        'cubist': 'cubist',
        'denoised_starry': 'denoised_starry',
        'feathers': 'feathers',
        'mosaic': 'mosaic',
        'scream': 'scream',
        'udnie': 'udnie',
        'wave': 'wave',
    }
    
    found_models = {}  # 用于去重，优先使用dist/models中的模型
    
    # 从多个目录查找模型（优先dist/models）
    for models_dir in models_dirs:
        if not os.path.exists(models_dir):
            continue
            
        # 查找所有.ckpt-done文件
        ckpt_files = glob.glob(os.path.join(models_dir, "*.ckpt-done"))
        
        for model_path in ckpt_files:
            model_file_name = Path(model_path).stem
            # 如果还没找到这个模型，或者当前路径在dist/models中，则添加/更新
            if model_file_name not in found_models or models_dir == "dist/models":
                # 使用映射表获取友好的模型名称，如果没有映射则使用原文件名
                model_name = model_name_mapping.get(model_file_name, model_file_name)
                found_models[model_file_name] = (model_path, model_name)
    
    # 转换为列表
    models = list(found_models.values())
    
    # 跳过impressionist_perfect目录，因为印象派应该使用fast-style-model.ckpt-done
    # 如果需要，可以在这里添加其他目录模型的识别逻辑
    
    return sorted(models, key=lambda x: x[1])


def select_images_from_scene(scene_path, num_images=1):
    """从场景目录中随机选择指定数量的图片"""
    if not os.path.exists(scene_path):
        return []
    
    # 获取所有jpg和png图片
    image_extensions = ['*.jpg', '*.jpeg', '*.png']
    images = []
    for ext in image_extensions:
        images.extend(glob.glob(os.path.join(scene_path, ext)))
        images.extend(glob.glob(os.path.join(scene_path, ext.upper())))
    
    if not images:
        return []
    
    # 随机选择指定数量的图片
    selected = random.sample(images, min(num_images, len(images)))
    return sorted(selected)


def process_image(model_path, image_path, output_path):
    """使用指定模型处理单张图片"""
    try:
        height, width = get_image_size(image_path)

        with tf.Graph().as_default():
            with tf.compat.v1.Session().as_default() as sess:
                # 图像预处理
                image_preprocessing_fn, _ = preprocessing_factory.get_preprocessing(
                    'vgg_16', is_training=False)
                image = reader.get_image(image_path, height, width, image_preprocessing_fn)
                image = tf.expand_dims(image, 0)

                # 生成风格化图像
                generated = model.net(image, training=False)
                generated = tf.cast(generated, tf.uint8)
                generated = tf.squeeze(generated, [0])

                # 恢复模型
                saver = tf.compat.v1.train.Saver(
                    tf.compat.v1.global_variables(),
                    write_version=tf.compat.v1.train.SaverDef.V1)
                sess.run([tf.compat.v1.global_variables_initializer(),
                         tf.compat.v1.local_variables_initializer()])

                # 处理模型路径：对于.ckpt-done文件直接使用，对于checkpoint需要去掉后缀
                model_file = os.path.abspath(model_path)
                # 如果是checkpoint路径（包含-数字后缀），直接使用
                # 如果是.ckpt-done文件，也直接使用
                saver.restore(sess, model_file)

                # 保存结果
                start_time = time.time()
                result = sess.run(tf.image.encode_jpeg(generated))
                end_time = time.time()

                # 确保输出目录存在
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                
                with open(output_path, 'wb') as f:
                    f.write(result)

                return True, end_time - start_time
    except Exception as e:
        print(f"    错误: {e}")
        import traceback
        traceback.print_exc()
        return False, 0


def test_models_on_scenes():
    """测试所有模型在不同场景下的表现"""
    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 获取所有模型
    models = get_all_models()
    if not models:
        print("错误: 未找到任何模型文件!")
        return

    # 为每个场景选择图片
    scene_images = {}
    for scene_name, scene_path in SCENES.items():
        images = select_images_from_scene(scene_path, IMAGES_PER_SCENE)
        if images:
            scene_images[scene_name] = images
            print(f"场景 {scene_name}: 选择了 {len(images)} 张图片")
            for img in images:
                print(f"  - {Path(img).name}")
        else:
            print(f"警告: 场景 {scene_name} 未找到图片")

    if not scene_images:
        print("错误: 未找到任何测试图片!")
        return

    print("\n" + "=" * 70)
    print("场景模型性能测试")
    print("=" * 70)
    print(f"模型数量: {len(models)}")
    print(f"测试场景: {len(scene_images)}")
    total_tasks = len(models) * sum(len(imgs) for imgs in scene_images.values())
    print(f"总任务数: {total_tasks}")
    print("=" * 70)

    results = []
    total_success = 0
    total_failed = 0

    for model_path, model_name in models:
        if not os.path.exists(model_path):
            print(f"\n[警告] 模型不存在: {model_path}")
            continue

        print(f"\n{'='*70}")
        print(f"测试模型: {model_name}")
        print(f"模型路径: {model_path}")
        print(f"{'='*70}")

        for scene_name, images in scene_images.items():
            for image_path in images:
                if not os.path.exists(image_path):
                    print(f"  [跳过] 图片不存在: {image_path}")
                    continue

                # 生成输出文件名
                image_name = Path(image_path).stem
                output_filename = f"{model_name}_{scene_name}_{image_name}.jpg"
                output_path = os.path.join(OUTPUT_DIR, output_filename)

                print(f"  [{scene_name}] {image_name} -> ", end='', flush=True)

                success, elapsed = process_image(model_path, image_path, output_path)

                if success:
                    print(f"✓ OK ({elapsed:.2f}s)")
                    results.append({
                        'model': model_name,
                        'scene': scene_name,
                        'image': image_name,
                        'output': output_path,
                        'time': elapsed,
                        'status': 'success'
                    })
                    total_success += 1
                else:
                    print("✗ FAILED")
                    results.append({
                        'model': model_name,
                        'scene': scene_name,
                        'image': image_name,
                        'output': output_path,
                        'time': 0,
                        'status': 'failed'
                    })
                    total_failed += 1

    # 打印总结
    print("\n" + "=" * 70)
    print("测试完成!")
    print("=" * 70)
    print(f"成功: {total_success}")
    print(f"失败: {total_failed}")
    print(f"输出目录: {OUTPUT_DIR}")
    print("=" * 70)

    # 按模型统计
    print("\n各模型处理统计:")
    print("-" * 70)
    model_stats = {}
    for r in results:
        m = r['model']
        if m not in model_stats:
            model_stats[m] = {'success': 0, 'failed': 0, 'times': []}
        if r['status'] == 'success':
            model_stats[m]['success'] += 1
            model_stats[m]['times'].append(r['time'])
        else:
            model_stats[m]['failed'] += 1

    for model_name in sorted(model_stats.keys()):
        stats = model_stats[model_name]
        total = stats['success'] + stats['failed']
        avg_time = sum(stats['times']) / len(stats['times']) if stats['times'] else 0
        print(f"  {model_name:25s}: 成功 {stats['success']:2d}/{total:2d}, "
              f"平均时间 {avg_time:.2f}s")

    # 按场景统计
    print("\n各场景处理统计:")
    print("-" * 70)
    scene_stats = {}
    for r in results:
        s = r['scene']
        if s not in scene_stats:
            scene_stats[s] = {'success': 0, 'failed': 0, 'times': []}
        if r['status'] == 'success':
            scene_stats[s]['success'] += 1
            scene_stats[s]['times'].append(r['time'])
        else:
            scene_stats[s]['failed'] += 1

    for scene_name in sorted(scene_stats.keys()):
        stats = scene_stats[scene_name]
        total = stats['success'] + stats['failed']
        avg_time = sum(stats['times']) / len(stats['times']) if stats['times'] else 0
        print(f"  {scene_name:25s}: 成功 {stats['success']:2d}/{total:2d}, "
              f"平均时间 {avg_time:.2f}s")


if __name__ == '__main__':
    tf.logging.set_verbosity(tf.logging.ERROR)
    print("场景模型性能测试脚本")
    print("=" * 70)
    test_models_on_scenes()

