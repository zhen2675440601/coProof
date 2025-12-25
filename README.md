# 措文 CoProof

专业的中文文章分析工具，专注于语法、标点、错字和分段分析。

## 项目概述

CoProof（措文）是一个基于大语言模型的中文文章分析工具，提供结构化、可操作的分析结果。支持多种大模型接入，包括国内外主流API和本地Ollama模型。

## 核心特性

- **精准分析**：针对中文特有的语法、标点和错字问题提供专业分析
- **结构化输出**：提供可直接用于修改的JSON和Markdown格式结果
- **多模型支持**：支持OpenAI、Anthropic、智谱AI、百度千帆、阿里云通义千问、Ollama等
- **分页处理**：长文章自动分页，每页最多5000字
- **错误可视化**：原文中不同错误类型用不同颜色高亮显示
- **多种输入方式**：支持纯文本输入和文档上传（PDF/Word/Markdown）

## 技术架构

### 后端
- **框架**：FastAPI
- **大模型适配**：支持多种大模型提供商的统一接口
- **文本处理**：支持多种文档格式的文本提取
- **数据存储**：内存存储接口（可扩展为数据库）

### 前端
- **框架**：React 18 + Vite
- **UI库**：Tailwind CSS
- **图标**：Lucide React
- **特性**：步骤化界面、错误可视化、分页展示

## 项目结构

```
coProof/
├── backend/                 # 后端服务
│   ├── main.py             # FastAPI主应用
│   ├── config.py           # 配置管理
│   ├── models.py           # 数据模型
│   ├── llm_adapter.py      # 大模型适配器
│   ├── text_processor.py   # 文本处理
│   ├── analysis_service.py # 分析服务
│   ├── storage.py          # 数据存储接口
│   └── requirements.txt    # Python依赖
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── components/     # React组件
│   │   ├── App.jsx         # 主应用
│   │   └── main.jsx        # 入口文件
│   ├── package.json        # Node依赖
│   └── vite.config.js      # Vite配置
└── projectDesc.md          # 项目文档
```

## 快速开始

### 后端启动

1. 进入后端目录：
```bash
cd backend
```

2. 安装依赖：
```bash
pip install -r requirements.txt
```

3. 配置环境变量（可选）：
```bash
cp .env.example .env
# 编辑 .env 文件，填入相应的API密钥
```

4. 启动服务：
```bash
python main.py
```

后端服务将在 http://localhost:8000 启动

API文档：http://localhost:8000/docs

### 前端启动

1. 进入前端目录：
```bash
cd frontend
```

2. 安装依赖：
```bash
npm install
```

3. 启动开发服务器：
```bash
npm run dev
```

前端应用将在 http://localhost:3000 启动

## 支持的大模型

| 提供商 | 模型示例 | 说明 |
|--------|---------|------|
| OpenAI | GPT-4, GPT-3.5 | 需要API Key |
| Anthropic | Claude 3 Opus | 需要API Key |
| 智谱AI | GLM-4 | 需要API Key |
| 百度千帆 | ERNIE-Bot-4 | 需要Access Key和Secret Key |
| 阿里云通义千问 | Qwen-Max | 需要API Key |
| Ollama | qwen2.5, llama3 | 本地部署，无需API Key |

## 使用说明

1. **选择输入方式**：文字输入或文档上传
2. **配置模型**：选择模型提供商和模型名称
3. **开始分析**：点击开始分析按钮
4. **查看结果**：
   - 原文展示：错误位置用颜色高亮
   - 错误详情：点击高亮文本查看详细信息
   - 修改建议：一键复制所有修改建议

## 错误类型说明

- **语法错误**（蓝色）：主谓宾搭配不当、语序错误、成分残缺等
- **标点错误**（绿色）：逗号滥用、句号缺失、引号使用不当等
- **错别字**（红色）：同音字、形近字错误
- **分段优化**（紫色）：段落结构、逻辑衔接优化建议

## API 接口

### 文本分析
```
POST /api/analyze/text
Content-Type: application/json

{
  "input_method": "text",
  "text": "文章内容",
  "model_config": {
    "provider": "ollama",
    "model_name": "qwen2.5",
    "api_key": null,
    "base_url": null
  }
}
```

### 文件分析
```
POST /api/analyze/file
Content-Type: multipart/form-data

file: [文件]
model_provider: ollama
model_name: qwen2.5
api_key: [可选]
base_url: [可选]
```

### 获取模型提供商列表
```
GET /api/models/providers
```

## 开发说明

### 后端开发
- 使用FastAPI构建RESTful API
- 支持异步请求处理
- 模块化设计，易于扩展

### 前端开发
- 使用React Hooks进行状态管理
- 响应式设计，支持移动端
- 组件化开发，易于维护

## 许可证

MIT License
