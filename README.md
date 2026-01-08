# 个人知识库助手

基于LangChain、Streamlit和智谱清言API开发的个人知识库问答助手，支持PDF文档的智能问答。

## 功能特点

- 📄 支持PDF文档加载和解析
- 🔍 基于向量数据库的语义检索
- 💬 基于智谱清言API的智能问答
- 🎨 友好的Streamlit Web界面
- 📚 支持文档来源追溯

## 技术栈

- **LangChain**: 文档处理和LLM集成框架
- **Streamlit**: Web应用框架
- **智谱清言API**: 大语言模型服务
- **ChromaDB**: 向量数据库
- **Sentence Transformers**: 文本嵌入模型

## 安装步骤

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件（参考 `.env.example`），配置以下内容：

```env
ZHIPUAI_API_KEY=your_api_key_here
ZHIPUAI_MODEL=glm-4
DOCUMENT_PATH=E:\cursor-study\大语言模型基础与实践学习笔记.pdf
VECTOR_DB_PATH=./vector_db
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K=3
```

### 3. 获取智谱清言API密钥

1. 访问 [智谱清言开放平台](https://open.bigmodel.cn/)
2. 注册并登录账号
3. 创建API密钥
4. 将API密钥配置到 `.env` 文件中

## 使用方法

### 启动应用

```bash
streamlit run app.py
```

应用将在浏览器中自动打开，默认地址为 `http://localhost:8501`

### 使用流程

1. **初始化知识库**: 首次运行时，系统会自动加载PDF文档并创建向量数据库
2. **提问**: 在输入框中输入问题，按回车发送
3. **查看回答**: 系统会基于文档内容生成回答，并显示参考来源
4. **重新加载**: 如需更新文档，可在侧边栏点击"重新加载知识库"

## 项目结构

```
cursor-study/
├── app.py              # Streamlit主应用
├── config.py           # 配置文件
├── requirements.txt    # Python依赖
├── README.md          # 使用说明
├── .env               # 环境变量配置（需自行创建）
├── vector_db/         # 向量数据库存储目录（自动生成）
└── 大语言模型基础与实践学习笔记.pdf  # 文档文件
```

## 配置说明

### 环境变量

- `ZHIPUAI_API_KEY`: 智谱清言API密钥（必需）
- `ZHIPUAI_MODEL`: 使用的模型名称，默认为 `glm-4`
- `DOCUMENT_PATH`: PDF文档路径
- `VECTOR_DB_PATH`: 向量数据库存储路径
- `CHUNK_SIZE`: 文档分块大小，默认1000
- `CHUNK_OVERLAP`: 文档分块重叠大小，默认200
- `TOP_K`: 检索返回的文档数量，默认3

### 模型选择

智谱清言支持以下模型：
- `glm-4`: 最新通用模型（推荐）
- `glm-3-turbo`: 快速响应模型

## 在阿里云云CPU服务上部署

### 1. 准备服务器

确保云服务器已安装：
- Python 3.8+
- pip

### 2. 上传项目文件

使用SCP或FTP工具将项目文件上传到服务器：

```bash
scp -r cursor-study/ user@your-server-ip:/path/to/destination/
```

### 3. 安装依赖

```bash
cd /path/to/cursor-study
pip install -r requirements.txt
```

### 4. 配置环境变量

在服务器上创建 `.env` 文件并配置API密钥等参数。

### 5. 运行应用

```bash
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

### 6. 配置防火墙

确保云服务器的安全组规则允许8501端口访问。

### 7. 使用Nginx反向代理（可选）

如果需要通过域名访问，可以配置Nginx反向代理：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 8. 使用systemd管理服务（可选）

创建服务文件 `/etc/systemd/system/knowledge-assistant.service`:

```ini
[Unit]
Description=Knowledge Assistant Streamlit App
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/cursor-study
Environment="PATH=/usr/bin:/usr/local/bin"
ExecStart=/usr/local/bin/streamlit run app.py --server.port 8501 --server.address 0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl enable knowledge-assistant
sudo systemctl start knowledge-assistant
```

## 常见问题

### Q: 如何更换文档？

A: 修改 `.env` 文件中的 `DOCUMENT_PATH` 配置，然后在应用中点击"重新加载知识库"。

### Q: 向量数据库存储在哪里？

A: 默认存储在 `./vector_db` 目录下，可通过 `VECTOR_DB_PATH` 环境变量修改。

### Q: 支持哪些文档格式？

A: 当前版本支持PDF格式，如需支持其他格式，可以修改 `load_documents` 函数。

### Q: API调用失败怎么办？

A: 检查API密钥是否正确，网络连接是否正常，以及API配额是否充足。

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！
