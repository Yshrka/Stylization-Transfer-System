# 风格迁移Web应用 - EXE版本使用说明

## 快速开始

### 方法一：使用打包脚本（推荐）

1. **安装依赖**
   ```bash
   pip install -r requirements.txt
   pip install pyinstaller
   ```

2. **运行打包脚本**
   ```bash
   # Windows
   build_exe.bat
   ```

3. **运行程序**
   - 打包完成后，进入 `dist` 目录
   - 双击 `风格迁移Web应用.exe` 运行
   - 浏览器会自动打开 `http://localhost:5000`

### 方法二：手动打包

1. **安装PyInstaller**
   ```bash
   pip install pyinstaller
   ```

2. **执行打包命令**
   ```bash
   pyinstaller app.spec --clean --noconfirm
   ```

3. **复制必要文件**
   - 将 `models/` 目录复制到 `dist/` 目录
   - 将 `pretrained/` 目录复制到 `dist/` 目录（可选）

## 文件结构

打包后的 `dist` 目录结构：

```
dist/
├── 风格迁移Web应用.exe    # 主程序
└── models/                # 必须：模型文件目录
    ├── cubist.ckpt-done
    ├── denoised_starry.ckpt-done
    ├── feathers.ckpt-done
    ├── mosaic.ckpt-done
    ├── scream.ckpt-done
    ├── udnie.ckpt-done
    ├── wave.ckpt-done
    └── impressionist_perfect/
        └── fast-style-model.ckpt-0

注意：pretrained/vgg_16.ckpt 不需要（仅训练时需要，推理时不需要）
```

**重要**：
- `models/` 目录是必需的，需要手动复制到 `dist` 目录下
- `pretrained/vgg_16.ckpt` 不需要（仅训练时需要，推理时不需要）

## 使用步骤

1. **选择图片**：点击"选择图片"按钮，选择要风格化的图片
2. **选择风格**：从下拉菜单中选择风格（如"油画风格"、"立体主义"等）
3. **开始转换**：点击"开始风格转换"按钮
4. **等待处理**：等待2-5秒，查看风格化结果
5. **下载图片**：点击"下载图片"保存结果

## 系统要求

- **操作系统**：Windows 7 或更高版本
- **运行库**：Visual C++ Redistributable
  - [下载地址](https://aka.ms/vs/17/release/vc_redist.x64.exe)
- **硬件要求**：
  - 内存：至少 4GB RAM（推荐 8GB+）
  - 存储：至少 2GB 可用空间
  - GPU：可选，NVIDIA GPU + CUDA（用于加速）

## 常见问题

### Q: 提示"模型文件不存在"？
**A:** 确保 `models/` 目录与exe文件在同一目录下，并且包含所有模型文件。

### Q: 浏览器未自动打开？
**A:** 手动打开浏览器，访问 `http://localhost:5000`。

### Q: 端口被占用？
**A:** 
- 关闭占用5000端口的其他程序
- 或者修改 `app_exe.py` 中的端口号（第96行）

### Q: 运行速度慢？
**A:** 
- 首次运行需要加载模型（约3-5秒），后续会更快
- 建议使用GPU版本的TensorFlow以加速处理
- 大图片会自动缩放以提高性能

### Q: 提示"找不到模块"？
**A:** 
- 确保所有依赖都已安装：`pip install -r requirements.txt`
- 检查是否在虚拟环境中打包

### Q: exe文件很大？
**A:** 
- 这是正常的，因为包含了TensorFlow等大型库
- 通常exe文件大小在200-500MB之间
- 模型文件未打包进exe，需要单独复制

### Q: 杀毒软件报毒？
**A:** 
- PyInstaller打包的exe可能被误报
- 这是正常现象，可以添加到白名单
- 或者使用代码签名证书签名exe文件

## 停止服务

关闭控制台窗口即可停止服务。

## 打包优化建议

1. **减小文件大小**：
   - 使用 `--exclude-module` 排除不需要的模块
   - 使用 UPX 压缩（已在spec文件中启用）

2. **提高启动速度**：
   - 使用 `--onefile` 模式（已在spec文件中配置）
   - 减少隐藏导入的模块

3. **添加图标**：
   - 在 `app.spec` 文件的 `icon` 参数中指定图标文件路径
   - 图标文件格式：`.ico`（Windows）

## 技术说明

- **打包工具**：PyInstaller
- **Web框架**：Flask
- **深度学习框架**：TensorFlow 1.x
- **打包模式**：单文件模式（onefile）

## 许可证

请参考项目主README文件。

