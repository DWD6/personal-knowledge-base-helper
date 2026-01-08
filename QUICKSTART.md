# 快速开始指南

## 5分钟快速上手

### 步骤1: 安装依赖

```bash
pip install -r requirements.txt
```

### 步骤2: 配置API密钥

创建 `.env` 文件（复制 `env_template.txt` 并重命名为 `.env`），填入你的智谱清言API密钥：

```env
ZHIPUAI_API_KEY=你的API密钥
```

### 步骤3: 启动应用

**Windows:**
```bash
run.bat
```

**Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

**或直接运行:**
```bash
streamlit run app.py
```

### 步骤4: 开始使用

1. 浏览器会自动打开应用界面（通常是 http://localhost:8501）
2. 首次运行会自动加载PDF文档并创建向量数据库（可能需要几分钟）
3. 加载完成后，在输入框中输入问题即可开始问答

## 常见问题排查

### 问题1: 找不到模块

**解决方案:** 确保已安装所有依赖
```bash
pip install -r requirements.txt
```

### 问题2: API密钥错误

**解决方案:** 检查 `.env` 文件中的 `ZHIPUAI_API_KEY` 是否正确设置

### 问题3: 文档加载失败

**解决方案:** 
- 检查 `DOCUMENT_PATH` 配置的路径是否正确
- 确保PDF文件存在且可读

### 问题4: 向量数据库创建慢

**解决方案:** 
- 首次创建需要下载嵌入模型，请耐心等待
- 确保网络连接正常

## 下一步

- 查看 [README.md](README.md) 了解详细配置
- 修改 `config.py` 调整参数
- 在阿里云服务器上部署应用
