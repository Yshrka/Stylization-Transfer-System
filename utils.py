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

import yaml

slim = tf.contrib.slim


def _get_init_fn(FLAGS):
    """
    This function is copied from TF slim.

    Returns a function run by the chief worker to warm-start the training.

    Note that the init_fn is only run when initializing the model during the very
    first global step.

    Returns:
      An init function run by the supervisor.
    """
    tf.logging.info('Use pretrained model %s' % FLAGS.loss_model_file)

    exclusions = []
    if FLAGS.checkpoint_exclude_scopes:
        exclusions = [scope.strip()
                      for scope in FLAGS.checkpoint_exclude_scopes.split(',')]

    # TODO(sguada) variables.filter_variables()
    variables_to_restore = []
    for var in slim.get_model_variables():
        excluded = False
        for exclusion in exclusions:
            if var.op.name.startswith(exclusion):
                excluded = True
                break
        if not excluded:
            variables_to_restore.append(var)

    return slim.assign_from_checkpoint_fn(
        FLAGS.loss_model_file,
        variables_to_restore,
        ignore_missing_vars=True)


class Flag(object):
    def __init__(self, **entries):
        self.__dict__.update(entries)


def read_conf_file(conf_file):
    with open(conf_file, encoding='utf-8') as f:
        FLAGS = Flag(**yaml.load(f, Loader=yaml.FullLoader))
    return FLAGS


def mean_image_subtraction(image, means):
    image = tf.cast(image, tf.float32)

    num_channels = 3
    channels = tf.split(image, num_channels, 2)
    for i in range(num_channels):
        channels[i] -= means[i]
    return tf.concat(channels, 2)


if __name__ == '__main__':
    f = read_conf_file('conf/mosaic.yml')
    print(f.loss_model_file)
