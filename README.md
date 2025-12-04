# 录音文本与演讲稿匹配系统

根据录音文本自动定位到演讲稿（PPT或PDF）文档的位置，实现录音和演讲稿的智能匹配。

## 功能特性

- 📄 **多格式支持**：支持PPT（.pptx, .ppt）和PDF文档处理
- 🎤 **智能分段**：自动识别时间戳或按句子分段处理录音文本
- 🤖 **AI匹配**：使用DeepSeek大模型进行语义匹配
- 💾 **数据持久化**：使用SQLite存储映射关系，支持数据持久化
- 🖥️ **交互界面**：基于Streamlit的现代化Web界面
- 🔗 **双向交互**：点击文本片段自动跳转到对应页码，支持手动调整

## 技术栈

- **大模型**：DeepSeek API（兼容OpenAI接口）
- **文档处理**：python-pptx（PPT）、pdfplumber（PDF）
- **Web框架**：Streamlit
- **配置管理**：Pydantic + Pydantic Settings
- **日志**：Loguru
- **数据存储**：SQLite

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd presentation-match
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，设置DeepSeek API密钥：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
```

### 4. 运行应用

```bash
streamlit run ui/app.py
```

应用将在浏览器中自动打开，默认地址：http://localhost:8501

## 使用说明

### 1. 上传文件

- **上传演讲稿**：在左侧栏上传PPT或PDF文件，点击"处理文档"按钮
- **上传录音文本**：在左侧栏上传文本文件（.txt或.md），点击"处理文本"按钮

### 2. 开始匹配

当文档和文本都处理完成后，点击"开始匹配"按钮，系统将使用DeepSeek API进行智能匹配。

### 3. 查看结果

- **左侧栏**：显示录音文本的所有片段，已匹配的片段会显示对应的页码
- **右侧栏**：显示演讲稿的页面内容，可以翻页查看
- **交互功能**：点击左侧的文本片段，右侧会自动跳转到对应的页码

### 4. 编辑映射关系

系统支持手动调整映射关系，可以在界面上进行编辑和修改。

## 项目结构

```
presentation-match/
├── config/                 # 配置文件
│   ├── __init__.py
│   └── settings.py         # Pydantic配置
├── core/                   # 核心业务逻辑
│   ├── __init__.py
│   ├── document_processor.py    # 文档处理（PPT/PDF）
│   ├── text_processor.py        # 文本处理
│   ├── matcher.py               # 匹配逻辑
│   └── storage.py               # 数据持久化
├── models/                 # 数据模型
│   ├── __init__.py
│   └── mapping.py          # 映射关系模型
├── ui/                     # Streamlit界面
│   ├── __init__.py
│   └── app.py              # 主界面
├── utils/                  # 工具函数
│   ├── __init__.py
│   └── logger.py           # 日志配置
├── data/                   # 数据目录
│   ├── documents/          # 上传的文档
│   ├── transcripts/        # 录音文本
│   └── mappings/           # 映射关系存储
├── .env.example            # 环境变量示例
├── requirements.txt        # 依赖列表
└── README.md               # 项目说明
```

## 配置说明

### 环境变量

- `DEEPSEEK_API_KEY`: DeepSeek API密钥（必需）
- `DEEPSEEK_API_BASE`: API基础URL（默认：https://api.deepseek.com/v1）
- `DEEPSEEK_MODEL`: 模型名称（默认：deepseek-chat）
- `MATCH_CONFIDENCE_THRESHOLD`: 匹配置信度阈值（默认：0.6）
- `LOG_LEVEL`: 日志级别（默认：INFO）

## 注意事项

1. **API密钥**：确保已正确配置DeepSeek API密钥
2. **文件格式**：支持的文档格式为PPT（.pptx, .ppt）和PDF（.pdf）
3. **文本格式**：录音文本支持.txt和.md格式，可以包含时间戳
4. **匹配时间**：匹配过程可能需要一些时间，取决于文档大小和文本长度
5. **数据存储**：映射关系存储在SQLite数据库中，位于 `data/mappings/mappings.db`

## 开发说明

### 代码规范

- 使用Pydantic进行配置管理和数据验证
- 使用Loguru进行日志记录
- 遵循Python PEP 8代码规范

### 扩展功能

- 支持更多文档格式（Word、Markdown等）
- 支持视频字幕匹配
- 支持批量文档处理
- 支持导出映射关系（JSON、CSV等）

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

