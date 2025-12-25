# -*- coding: utf-8 -*-
"""
批量风格迁移测试脚本
支持使用多个模型对多张图片进行批量处理
"""
from __future__ import print_function
import tf_compat_init
import tensorflow as tf
import os
import time
from pathlib import Path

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


# 配置
MODELS = [
    ("models/fast-style-model.ckpt-done", "default"),
    ("models/cubist.ckpt-done", "cubist"),
    ("models/denoised_starry.ckpt-done", "denoised_starry"),
    ("models/feathers.ckpt-done", "feathers"),
    ("models/mosaic.ckpt-done", "mosaic"),
    ("models/scream.ckpt-done", "scream"),
    ("models/udnie.ckpt-done", "udnie"),
    ("models/wave.ckpt-done", "wave"),
]

TEST_IMAGES = [
    "img/test.jpg",
    "img/test1.jpg",
    "img/test2.jpg",
    "img/test3.jpg",
    "img/test4.jpg",
    "img/test5.jpg",
]

OUTPUT_DIR = "generated/batch_results"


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

                model_file = os.path.abspath(model_path)
                saver.restore(sess, model_file)

                # 保存结果
                start_time = time.time()
                result = sess.run(tf.image.encode_jpeg(generated))
                end_time = time.time()

                with open(output_path, 'wb') as f:
                    f.write(result)

                return True, end_time - start_time
    except Exception as e:
        print(f"    错误: {e}")
        return False, 0


def batch_test():
    """批量测试所有模型和图片组合"""
    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("=" * 60)
    print("批量风格迁移测试")
    print("=" * 60)
    print(f"模型数量: {len(MODELS)}")
    print(f"图片数量: {len(TEST_IMAGES)}")
    print(f"总处理数: {len(MODELS) * len(TEST_IMAGES)}")
    print("=" * 60)

    results = []
    total_success = 0
    total_failed = 0

    for model_path, model_name in MODELS:
        if not os.path.exists(model_path):
            print(f"\n[警告] 模型不存在: {model_path}")
            continue

        print(f"\n{'='*60}")
        print(f"测试模型: {model_name}")
        print(f"{'='*60}")

        for image_path in TEST_IMAGES:
            if not os.path.exists(image_path):
                print(f"  [跳过] 图片不存在: {image_path}")
                continue

            # 生成输出文件名
            image_name = Path(image_path).stem
            output_path = os.path.join(OUTPUT_DIR, f"{model_name}_{image_name}.jpg")

            print(f"  处理: {image_name} -> ", end='', flush=True)

            success, elapsed = process_image(model_path, image_path, output_path)

            if success:
                print(f"OK ({elapsed:.2f}s)")
                results.append({
                    'model': model_name,
                    'image': image_name,
                    'output': output_path,
                    'time': elapsed,
                    'status': 'success'
                })
                total_success += 1
            else:
                print("FAILED")
                results.append({
                    'model': model_name,
                    'image': image_name,
                    'output': output_path,
                    'time': 0,
                    'status': 'failed'
                })
                total_failed += 1

    # 打印总结
    print("\n" + "=" * 60)
    print("测试完成!")
    print("=" * 60)
    print(f"成功: {total_success}")
    print(f"失败: {total_failed}")
    print(f"输出目录: {OUTPUT_DIR}")
    print("=" * 60)

    # 打印各模型平均处理时间
    print("\n各模型平均处理时间:")
    print("-" * 40)
    model_times = {}
    for r in results:
        if r['status'] == 'success':
            m = r['model']
            if m not in model_times:
                model_times[m] = []
            model_times[m].append(r['time'])

    for model, times in sorted(model_times.items()):
        avg_time = sum(times) / len(times)
        print(f"  {model:20s}: {avg_time:.2f}s")


if __name__ == '__main__':
    tf.logging.set_verbosity(tf.logging.ERROR)
    batch_test()
