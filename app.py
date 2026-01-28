# coding: utf-8
"""
风格迁移Web应用
Flask应用主文件
"""
from flask import Flask, render_template, request, jsonify, send_file
import os
import io
import uuid
from werkzeug.utils import secure_filename
import style_transfer_service as sts
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# 获取基础路径（支持PyInstaller打包）
def get_base_path():
    """获取应用程序基础路径（exe所在目录或脚本所在目录）"""
    import sys
    if getattr(sys, 'frozen', False):
        # PyInstaller打包后的exe
        return os.path.dirname(sys.executable)
    else:
        # 开发环境，使用当前脚本所在目录
        return os.path.dirname(os.path.abspath(__file__))

base_path = get_base_path()
app.config['UPLOAD_FOLDER'] = os.path.join(base_path, 'uploads')
app.config['GENERATED_FOLDER'] = os.path.join(base_path, 'generated')

# 确保上传和生成目录存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['GENERATED_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """主页"""
    models = sts.get_available_models()
    logger.info(f'Available models count: {len(models)}')
    if len(models) == 0:
        logger.warning('No models found! Check models directory.')
    return render_template('index.html', models=models)


@app.route('/api/models', methods=['GET'])
def get_models():
    """获取可用模型列表"""
    models = sts.get_available_models()
    logger.info(f'API: Available models count: {len(models)}')
    return jsonify({'models': models})


@app.route('/api/transfer', methods=['POST'])
def transfer():
    """执行风格转换"""
    try:
        # 检查文件是否上传
        if 'image' not in request.files:
            return jsonify({'error': '没有上传图片'}), 400
        
        file = request.files['image']
        model_id = request.form.get('model_id', 'oil_painting')
        
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': '不支持的文件格式，请上传图片文件（jpg, png, gif, bmp）'}), 400
        
        # 读取图片数据
        image_data = file.read()
        
        # 获取模型路径
        model_path = sts.get_model_path(model_id)
        if not model_path:
            logger.error(f'Model not found: {model_id}')
            return jsonify({'error': f'模型不存在: {model_id}'}), 404
        
        # 检查模型文件是否存在（支持多种格式）
        model_exists = False
        if os.path.exists(model_path + '.ckpt-done'):
            model_exists = True
        elif os.path.exists(model_path + '.ckpt-0'):
            model_exists = True
        elif os.path.exists(model_path + '.ckpt'):
            model_exists = True
        elif os.path.exists(model_path):
            model_exists = True
        elif os.path.isdir(model_path):
            # 目录形式，检查是否有检查点文件
            checkpoint_files = [f for f in os.listdir(model_path) if f.startswith('fast-style-model.ckpt-')]
            model_exists = len(checkpoint_files) > 0
        
        if not model_exists:
            logger.error(f'Model file not found: {model_path}')
            return jsonify({'error': f'模型文件不存在: {model_path}'}), 404
        
        logger.info(f'Processing image with model: {model_id}')
        
        # 执行风格转换
        try:
            result_image = sts.transfer_style(image_data, model_path)
            logger.info(f'Style transfer completed successfully')
        except Exception as e:
            logger.error(f'Style transfer error: {str(e)}')
            return jsonify({'error': f'风格转换失败: {str(e)}'}), 500
        
        # 返回图片
        return send_file(
            io.BytesIO(result_image),
            mimetype='image/jpeg',
            as_attachment=True,
            download_name=f'stylized_{model_id}_{uuid.uuid4().hex[:8]}.jpg'
        )
        
    except Exception as e:
        logger.error(f'Unexpected error: {str(e)}')
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500


@app.route('/api/transfer_base64', methods=['POST'])
def transfer_base64():
    """执行风格转换（返回base64编码的图片）"""
    try:
        data = request.get_json()
        
        if not data or 'image' not in data:
            return jsonify({'error': '没有提供图片数据'}), 400
        
        model_id = data.get('model_id', 'oil_painting')
        
        # 解码base64图片
        import base64
        try:
            # 移除data:image/jpeg;base64,前缀（如果有）
            image_data = data['image']
            if ',' in image_data:
                image_data = image_data.split(',')[1]
            image_bytes = base64.b64decode(image_data)
        except Exception as e:
            return jsonify({'error': f'图片数据解码失败: {str(e)}'}), 400
        
        # 获取模型路径
        model_path = sts.get_model_path(model_id)
        if not model_path:
            logger.error(f'Model not found: {model_id}')
            return jsonify({'error': f'模型不存在: {model_id}'}), 404
        
        # 检查模型文件是否存在（支持多种格式）
        model_exists = False
        if os.path.exists(model_path + '.ckpt-done'):
            model_exists = True
        elif os.path.exists(model_path + '.ckpt-0'):
            model_exists = True
        elif os.path.exists(model_path + '.ckpt'):
            model_exists = True
        elif os.path.exists(model_path):
            model_exists = True
        elif os.path.isdir(model_path):
            checkpoint_files = [f for f in os.listdir(model_path) if f.startswith('fast-style-model.ckpt-')]
            model_exists = len(checkpoint_files) > 0
        
        if not model_exists:
            logger.error(f'Model file not found: {model_path}')
            return jsonify({'error': f'模型文件不存在: {model_path}'}), 404
        
        logger.info(f'Processing image with model: {model_id}')
        
        # 执行风格转换
        try:
            result_image = sts.transfer_style(image_bytes, model_path)
            logger.info(f'Style transfer completed successfully')
        except Exception as e:
            logger.error(f'Style transfer error: {str(e)}')
            return jsonify({'error': f'风格转换失败: {str(e)}'}), 500
        
        # 编码为base64返回
        result_base64 = base64.b64encode(result_image).decode('utf-8')
        
        return jsonify({
            'success': True,
            'image': f'data:image/jpeg;base64,{result_base64}'
        })
        
    except Exception as e:
        logger.error(f'Unexpected error: {str(e)}')
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500


@app.errorhandler(413)
def too_large(e):
    """处理文件过大错误"""
    return jsonify({'error': '文件过大，最大支持16MB'}), 413


if __name__ == '__main__':
    print("=" * 60)
    print("风格迁移Web应用")
    print("=" * 60)
    print("\n检查可用模型...")
    models = sts.get_available_models()
    if len(models) > 0:
        print(f"\n✓ 找到 {len(models)} 个可用模型:")
        for model in models:
            print(f"  - {model['name']} ({model['id']})")
    else:
        print("\n⚠ 警告: 未找到任何可用模型！")
        print("  请检查 models 目录是否存在并包含模型文件")
    print("\n启动Web服务器...")
    print("访问 http://localhost:5000 使用应用")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)

