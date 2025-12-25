# CoProof Backend

中文文章分析工具后端服务

## 安装依赖

```bash
pip install -r requirements.txt
```

## 配置

创建 `.env` 文件（可选）：

```
DEBUG=True
PAGE_SIZE=5000
OLLAMA_BASE_URL=http://localhost:11434
OPENAI_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here
ZHIPUAI_API_KEY=your_key_here
QIANFAN_ACCESS_KEY=your_key_here
QIANFAN_SECRET_KEY=your_key_here
DASHSCOPE_API_KEY=your_key_here
```

## 运行

```bash
python main.py
```

或使用 uvicorn：

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API 文档

启动后访问 http://localhost:8000/docs 查看完整 API 文档
