// 全局变量
let selectedFile = null;
let previewImageUrl = null;

// 页面加载时检查模型列表
document.addEventListener('DOMContentLoaded', async () => {
    // 尝试从API获取模型列表（如果模板中没有模型）
    const modelGrid = document.getElementById('modelGrid');
    if (!modelGrid || modelGrid.children.length === 0) {
        try {
            const response = await fetch('/api/models');
            const data = await response.json();
            if (data.models && data.models.length > 0) {
                console.log('Loaded models from API:', data.models.length);
                // 可以在这里动态创建模型选项
            } else {
                console.warn('No models available');
            }
        } catch (error) {
            console.error('Failed to load models:', error);
        }
    }
});

// DOM元素
const uploadBox = document.getElementById('uploadBox');
const imageInput = document.getElementById('imageInput');
const previewSection = document.getElementById('previewSection');
const previewImage = document.getElementById('previewImage');
const removeImageBtn = document.getElementById('removeImageBtn');
const transferBtn = document.getElementById('transferBtn');
const resultSection = document.getElementById('resultSection');
const resultImage = document.getElementById('resultImage');
const originalImage = document.getElementById('originalImage');
const downloadBtn = document.getElementById('downloadBtn');
const resetBtn = document.getElementById('resetBtn');
const errorMessage = document.getElementById('errorMessage');
const processingInfo = document.getElementById('processingInfo');

// 上传框点击事件
uploadBox.addEventListener('click', () => {
    imageInput.click();
});

// 文件选择事件
imageInput.addEventListener('change', (e) => {
    handleFileSelect(e.target.files[0]);
});

// 删除图片按钮事件
removeImageBtn.addEventListener('click', (e) => {
    e.stopPropagation(); // 防止触发上传框点击
    removeImage();
});

// 拖拽事件
uploadBox.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadBox.classList.add('dragover');
});

uploadBox.addEventListener('dragleave', () => {
    uploadBox.classList.remove('dragover');
});

uploadBox.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadBox.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
        handleFileSelect(file);
    } else {
        showError('请上传图片文件');
    }
});

// 处理文件选择
function handleFileSelect(file) {
    if (!file) return;
    
    // 检查文件大小（16MB）
    if (file.size > 16 * 1024 * 1024) {
        showError('文件过大，最大支持16MB');
        return;
    }
    
    selectedFile = file;
    
    // 创建预览
    const reader = new FileReader();
    reader.onload = (e) => {
        previewImageUrl = e.target.result;
        previewImage.src = previewImageUrl;
        previewSection.style.display = 'block';
        transferBtn.disabled = false;
        hideError();
    };
    reader.readAsDataURL(file);
}

// 风格转换
transferBtn.addEventListener('click', async () => {
    if (!selectedFile) {
        showError('请先选择图片');
        return;
    }
    
    // 获取选中的模型
    const selectedModel = document.querySelector('input[name="model"]:checked');
    if (!selectedModel) {
        showError('请选择风格模型');
        return;
    }
    
    // 显示加载状态
    transferBtn.disabled = true;
    transferBtn.querySelector('.btn-text').style.display = 'none';
    transferBtn.querySelector('.btn-loading').style.display = 'inline';
    processingInfo.style.display = 'block';
    hideError();
    resultSection.style.display = 'none';
    
    try {
        // 创建FormData
        const formData = new FormData();
        formData.append('image', selectedFile);
        formData.append('model_id', selectedModel.value);
        
        // 发送请求
        const response = await fetch('/api/transfer', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || '转换失败');
        }
        
        // 获取图片blob
        const blob = await response.blob();
        const imageUrl = URL.createObjectURL(blob);
        
        // 显示结果
        resultImage.src = imageUrl;
        originalImage.src = previewImageUrl; // 显示原图用于对比
        downloadBtn.href = imageUrl;
        downloadBtn.download = `stylized_${selectedModel.value}_${Date.now()}.jpg`;
        resultSection.style.display = 'block';
        
        // 滚动到结果区域
        setTimeout(() => {
            resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }, 100);
        
    } catch (error) {
        console.error('Error:', error);
        showError(error.message || '转换失败，请重试');
    } finally {
        // 恢复按钮状态
        transferBtn.disabled = false;
        transferBtn.querySelector('.btn-text').style.display = 'inline';
        transferBtn.querySelector('.btn-loading').style.display = 'none';
        processingInfo.style.display = 'none';
    }
});

// 重置
resetBtn.addEventListener('click', () => {
    selectedFile = null;
    previewImageUrl = null;
    previewSection.style.display = 'none';
    resultSection.style.display = 'none';
    imageInput.value = '';
    transferBtn.disabled = true;
    hideError();
    
    // 清理URL对象
    if (previewImageUrl) {
        URL.revokeObjectURL(previewImageUrl);
    }
    if (resultImage.src.startsWith('blob:')) {
        URL.revokeObjectURL(resultImage.src);
    }
});

// 显示错误
function showError(message) {
    errorMessage.textContent = message;
    errorMessage.style.display = 'block';
}

// 隐藏错误
function hideError() {
    errorMessage.style.display = 'none';
}

// 删除图片
function removeImage() {
    selectedFile = null;
    if (previewImageUrl) {
        URL.revokeObjectURL(previewImageUrl);
        previewImageUrl = null;
    }
    previewImage.src = '';
    previewSection.style.display = 'none';
    uploadBox.style.display = 'block';
    imageInput.value = '';
    transferBtn.disabled = true;
    // 同时隐藏结果区域
    resultSection.style.display = 'none';
    hideError();
}

