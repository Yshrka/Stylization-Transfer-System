# 基于深度学习的图像风格迁移系统

本项目实现了基于Fast Style Transfer技术的图像风格迁移系统，支持快速、高效的图像风格转换和Web应用部署。

## 功能特点

- ✅ 快速风格迁移：单张图片处理时间2-3秒（GPU环境）
- ✅ 多种艺术风格：支持油画、立体主义、星空、羽毛等多种风格
- ✅ Web应用界面：友好的Web界面，支持拖拽上传和实时预览
- ✅ 模型训练：支持自定义风格模型的训练
- ✅ 场景测试：支持在不同场景下测试模型性能

## 项目结构

```
Stylization Transfer System/
├── app.py                      # Flask Web应用主文件
├── style_transfer_service.py   # 风格迁移服务
├── train.py                    # 模型训练脚本
├── eval.py                     # 模型评估/推理脚本
├── batch_test.py              # 批量测试脚本
├── test_models_scenes.py      # 场景模型测试脚本
├── model.py                   # 生成网络模型定义
├── losses.py                  # 损失函数实现
├── reader.py                  # 数据读取工具
├── utils.py                   # 工具函数
├── tf_compat_init.py          # TensorFlow兼容性初始化
├── tf_compat.py               # TensorFlow兼容性代码
├── requirements.txt           # Python依赖包
├── conf/                      # 配置文件目录
│   ├── impressionist_perfect.yml
│   └── ...                    # 其他风格配置
├── models/                    # 训练好的模型目录（需要下载）
│   └── *.ckpt-done           # 模型文件
├── dist/models/              # 模型目录（优先使用）
├── pretrained/               # 预训练模型（需要下载）
│   └── vgg_16.ckpt          # VGG16预训练模型
├── nets/                     # 神经网络定义（VGG等）
├── preprocessing/            # 图像预处理工具
├── templates/                # Web模板
│   └── index.html
├── static/                   # 静态资源
│   ├── css/style.css
│   └── js/app.js
├── img/                      # 示例图片
├── generated/                # 生成结果目录（自动创建）
└── 数据集/                    # 训练数据集（需要下载）
    ├── trainA/              # 训练图片
    ├── valA/                # 验证图片
    └── testA/               # 测试图片
```

## 环境要求

- Python 3.6-3.10（推荐3.8）
- TensorFlow 1.x（兼容TensorFlow 2.x，通过兼容层）
- CUDA（GPU推荐，可选）
- 其他依赖见 `requirements.txt`



## 本地快速开始

**加载虚拟环境后，直接python app.py 便会自动启动模型服务 ，我已经训练完模型。直接调用即可 。模型存放在model文件夹下 。**





## 远程仓库快速开始

### 1. 克隆项目

```bash
git clone https://gitee.com/shkstark-fixbox-com/Stylization-Transfer-System.git
cd Stylization-Transfer-System
```

### 2. 创建虚拟环境（推荐）

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

**注意：** 如果使用TensorFlow 2.x，可能需要安装兼容包：
```bash
pip install tf-slim
```

### 4. 下载必要文件

#### 下载预训练模型（必需）

VGG16预训练模型是必需的，请下载并放置到 `pretrained/` 目录：
- 下载地址：[VGG16预训练模型](https://github.com/tensorflow/models/tree/master/research/slim#pre-trained-models)
- 文件：`vgg_16.ckpt`
- 放置位置：`pretrained/vgg_16.ckpt`

#### 下载风格模型（可选，用于推理）

风格模型文件较大，可以从以下位置下载：
- 模型文件格式：`*.ckpt-done`
- 放置位置：`dist/models/` 或 `models/`
- 支持的风格：impressionist（印象派）、cubist（立体主义）、wave（浮世绘）、mosaic（马赛克）等

详见 [MODELS.md](MODELS.md)

#### 下载数据集（仅训练时需要）

如果需要训练自定义模型，需要下载数据集：
- 数据集应包含 `trainA/`、`valA/`、`testA/` 三个目录
- 放置位置：`数据集/` 目录

详见 [DATASET.md](DATASET.md)

### 5. 使用预训练模型进行风格迁移

```bash
# 使用虚拟环境运行
venv\Scripts\python.exe eval.py --model_file dist/models/fast-style-model.ckpt-done --image_file img/test.jpg
```

结果将保存到 `generated/res.jpg`

### 6. 启动Web应用

**Windows:**
```bash
# 使用GPU（推荐）
start_web_gpu.bat

# 或直接运行
venv\Scripts\python.exe app.py
```

**Linux/Mac:**
```bash
python app.py
```

然后在浏览器中访问 `http://localhost:5000`

### 7. 打包为可执行文件（EXE）

使用 PyInstaller 将应用打包为独立的可执行文件：

**重要提示：** 建议使用 Python 3.10 虚拟环境进行打包，以避免兼容性问题。

**Windows (Python 3.10):**
```bash
# 方法一：使用Python 3.10专用打包脚本（推荐）
build_exe_py310.bat

# 方法二：使用通用打包脚本
build_exe.bat

# 方法三：手动打包（在虚拟环境中）
venv\Scripts\activate
pip install pyinstaller
pyinstaller app.spec --clean --noconfirm
```

**确保使用Python 3.10虚拟环境：**
```bash
# 创建Python 3.10虚拟环境
python3.10 -m venv venv
# 或
py -3.10 -m venv venv

# 激活虚拟环境
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
pip install pyinstaller
```

打包完成后：
1. 进入 `dist` 目录
2. 确保 `models/` 目录已复制到 `dist` 目录
3. 双击 `风格迁移Web应用.exe` 运行

**详细说明请参考：** [README_EXE.md](README_EXE.md)

### 8. 场景模型测试

测试不同场景下模型的性能表现：

**Windows:**
```bash
run_scene_test.bat
```

**Linux/Mac:**
```bash
python test_models_scenes.py
```

测试会从 `数据集/trainA`、`数据集/valA`、`数据集/testA` 各选择一张图片，使用所有可用模型进行测试。

## 配置文件说明

主要配置文件位于 `conf/` 目录，例如 `conf/impressionist_perfect.yml`

关键参数：
- `content_weight: 2.0` - 内容权重（确保主体清晰）
- `style_weight: 180.0` - 风格权重（平衡风格与内容）
- `tv_weight: 0.0` - 总变分权重（已禁用，避免模糊）
- `epoch: 50` - 训练轮数
- `batch_size: 2` - 批次大小
- `image_size: 256` - 图片尺寸

## 模型说明

### impressionist（印象派风格）

- **模型文件**: `fast-style-model.ckpt-done`
- **效果**: 主体清晰，印象派风格明显，平衡良好

### 其他风格模型

- **cubist**: 立体主义风格
- **denoised_starry**: 去噪星空风格
- **feathers**: 羽毛纹理风格
- **mosaic**: 马赛克风格
- **scream**: 呐喊风格
- **udnie**: 乌迪内风格
- **wave**: 浮世绘风格

## 训练自定义模型

### 1. 准备数据集

将训练图片放入 `数据集/trainA/`，验证图片放入 `数据集/valA/`

### 2. 准备风格图片

将风格参考图片放入 `img/` 目录，并在配置文件中指定路径

### 3. 修改配置文件

复制并修改 `conf/impressionist_perfect.yml`，设置：
- `style_image_path`: 风格图片路径
- `train_path`: 训练数据路径
- `val_path`: 验证数据路径

### 4. 开始训练

```bash
python train.py -c conf/your_style.yml
```

使用TensorBoard监控训练过程：
```bash
tensorboard --logdir models/your_style/
```

## 常见问题

### 1. TensorFlow版本问题

如果遇到TensorFlow兼容性问题，请确保：
- 安装了 `tf-slim` 包
- 使用TensorFlow 1.15.0或通过兼容层运行

### 2. 模型文件找不到

- 确保模型文件在 `dist/models/` 或 `models/` 目录
- 检查文件扩展名是否为 `.ckpt-done`
- 运行 `test_paths.py` 检查路径配置

### 3. 内存不足

- 减小 `batch_size`
- 减小 `image_size`
- 使用CPU模式（较慢）

### 4. GPU不可用

项目可以在CPU上运行，但速度较慢。确保安装了正确的CUDA和cuDNN版本。

## 技术特点

- **生成网络**：编码器-解码器架构，包含5个残差块
- **损失网络**：VGG16（ImageNet预训练）用于特征提取
- **损失函数**：内容损失 + 风格损失（Gram矩阵）
- **关键技术**：Instance Normalization、反射填充、双线性插值上采样

## 许可证

本项目仅用于学习和研究目的。

## 贡献

欢迎提交Issue和Pull Request！

## 更新日志

- 2025-12 成功跑通训练
