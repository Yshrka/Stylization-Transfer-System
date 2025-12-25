# coding: utf-8
from __future__ import print_function
import tf_compat_init
import tensorflow as tf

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
import time
import os

import argparse

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--loss_model', default='vgg_16', help='The name of the architecture to evaluate.')
    parser.add_argument('--image_size', type=int, default=256, help='Image size to train.')
    parser.add_argument('--model_file', default='models/fast-style-model.ckpt-done', help='Path to model checkpoint')
    parser.add_argument('--image_file', default='img/test.jpg', help='Path to input image')
    return parser.parse_args()


def main(FLAGS):

    # Get image's height and width.
    height = 0
    width = 0
    with open(FLAGS.image_file, 'rb') as img:
        with tf.compat.v1.Session().as_default() as sess:
            img_bytes = img.read()
            if FLAGS.image_file.lower().endswith('png'):
                image = sess.run(tf.image.decode_png(img_bytes))
            else:
                image = sess.run(tf.image.decode_jpeg(img_bytes))
            height = image.shape[0]
            width = image.shape[1]
    tf.logging.info('Image size: %dx%d' % (width, height))

    with tf.Graph().as_default():
        with tf.compat.v1.Session().as_default() as sess:

            # Read image data.
            image_preprocessing_fn, _ = preprocessing_factory.get_preprocessing(
                FLAGS.loss_model,
                is_training=False)
            image = reader.get_image(FLAGS.image_file, height, width, image_preprocessing_fn)

            # Add batch dimension
            image = tf.expand_dims(image, 0)

            generated = model.net(image, training=False)
            generated = tf.cast(generated, tf.uint8)

            # Remove batch dimension
            generated = tf.squeeze(generated, [0])

            # Restore model variables.
            saver = tf.compat.v1.train.Saver(tf.compat.v1.global_variables(), write_version=tf.compat.v1.train.SaverDef.V1)
            sess.run([tf.compat.v1.global_variables_initializer(), tf.compat.v1.local_variables_initializer()])
            # Use absolute path
            model_file = os.path.abspath(FLAGS.model_file)
            saver.restore(sess, model_file)

            # Make sure 'generated' directory exists.
            generated_file = 'generated/res.jpg'
            if os.path.exists('generated') is False:
                os.makedirs('generated')

            # Generate and write image data to file.
            with open(generated_file, 'wb') as img:
                start_time = time.time()
                img.write(sess.run(tf.image.encode_jpeg(generated)))
                end_time = time.time()
                tf.logging.info('Elapsed time: %fs' % (end_time - start_time))

                tf.logging.info('Done. Please check %s.' % generated_file)


if __name__ == '__main__':
    tf.logging.set_verbosity(tf.logging.INFO)
    FLAGS = parse_args()
    main(FLAGS)
