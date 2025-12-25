#!/bin/bash
# 项目安装脚本 (Linux/Mac)
# 用于快速设置项目环境

echo "============================================================"
echo "风格迁移系统 - 环境安装脚本"
echo "============================================================"
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未检测到Python3！"
    echo "请先安装Python 3.6-3.10"
    exit 1
fi

echo "[信息] 检测到Python版本:"
python3 --version
echo ""

# 创建虚拟环境
if [ ! -d "venv" ]; then
    echo "[信息] 创建虚拟环境..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "[错误] 虚拟环境创建失败！"
        exit 1
    fi
    echo "[成功] 虚拟环境创建完成"
else
    echo "[信息] 虚拟环境已存在，跳过创建"
fi
echo ""

# 激活虚拟环境并安装依赖
echo "[信息] 安装依赖包..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "[错误] 依赖安装失败！"
    echo ""
    echo "如果使用TensorFlow 2.x，请运行:"
    echo "  pip install tf-slim"
    exit 1
fi

echo ""
echo "[成功] 依赖安装完成"
echo ""

# 检查必要的目录
echo "[信息] 检查项目目录结构..."
mkdir -p generated
mkdir -p uploads
mkdir -p models
mkdir -p pretrained

if [ ! -d "conf" ]; then
    echo "[警告] conf目录不存在！"
fi

echo ""
echo "============================================================"
echo "安装完成！"
echo "============================================================"
echo ""
echo "下一步:"
echo "1. 下载VGG16预训练模型到 pretrained/vgg_16.ckpt"
echo "2. 下载风格模型到 models/ 或 dist/models/ 目录"
echo "3. 运行 python app.py 启动Web应用"
echo ""
echo "详细说明请查看 README.md"
echo ""



