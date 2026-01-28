# 模型文件说明

## 模型文件位置

项目支持从两个位置加载模型（按优先级）：
1. `dist/models/` （优先）
2. `models/` （备用）

## 必需的预训练模型

### VGG16预训练模型

**文件**: `pretrained/vgg_16.ckpt`

**下载方式**:
1. 从TensorFlow官方下载：
   ```bash
   wget http://download.tensorflow.org/models/vgg_16_2016_08_28.tar.gz
   tar -xzf vgg_16_2016_08_28.tar.gz
   mv vgg_16.ckpt pretrained/
   ```

2. 或从GitHub下载：
   - 访问：https://github.com/tensorflow/models/tree/master/research/slim#pre-trained-models
   - 下载 `vgg_16_2016_08_28.tar.gz`
   - 解压后放入 `pretrained/` 目录

**文件大小**: 约528MB

## 风格模型文件

风格模型文件较大（每个约10-50MB），建议从以下方式获取：

### 方式1：从训练获得

使用 `train.py` 训练自定义风格模型，训练完成后会在 `models/` 目录生成 `.ckpt-done` 文件。

### 方式2：下载预训练模型

如果提供了模型下载链接，请下载后放入 `dist/models/` 或 `models/` 目录。

### 支持的风格模型

| 模型名称 | 文件名 | 说明 |
|---------|--------|------|
| 印象派 | `fast-style-model.ckpt-done` | 默认印象派风格 |
| 立体主义 | `cubist.ckpt-done` | 立体主义风格 |
| 星空 | `denoised_starry.ckpt-done` | 去噪星空风格 |
| 羽毛 | `feathers.ckpt-done` | 羽毛纹理风格 |
| 马赛克 | `mosaic.ckpt-done` | 马赛克风格 |
| 呐喊 | `scream.ckpt-done` | 呐喊风格 |
| 乌迪内 | `udnie.ckpt-done` | 乌迪内风格 |
| 浮世绘 | `wave.ckpt-done` | 浮世绘风格 |

## 模型文件结构

```
models/
├── *.ckpt-done          # 训练完成的模型文件
└── impressionist_perfect/  # 训练中的模型目录
    ├── checkpoint
    ├── *.ckpt-*
    └── *.meta
```

## 使用模型

### 单个图片推理

```bash
python eval.py --model_file dist/models/fast-style-model.ckpt-done --image_file img/test.jpg
```

### Web应用

模型会自动从 `dist/models/` 或 `models/` 目录加载。

### 批量测试

```bash
python batch_test.py
```

### 场景测试

```bash
python test_models_scenes.py
```

## 注意事项

1. **模型文件较大**：每个模型文件约10-50MB，请确保有足够存储空间
2. **路径优先级**：`dist/models/` 优先于 `models/`
3. **文件格式**：确保模型文件扩展名为 `.ckpt-done`
4. **印象派模型**：`fast-style-model.ckpt-done` 是印象派模型，不是默认模型


