# 📚 Local-RAG-System | 本地简易文档问答系统

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B)
![LangChain](https://img.shields.io/badge/Framework-LangChain-green)
![Ollama](https://img.shields.io/badge/LLM-Ollama-white)
![License](https://img.shields.io/badge/License-MIT-yellow)

> **简介：** 这是一个完全断网运行的本地 RAG（检索增强生成）系统。将您的文档放入其中，利用本地 GPU 算力进行高维向量解析与问答，彻底告别数据泄露风险。

## ✨ 核心亮点 (Why this project stands out?)

* 🔒 **绝对隐私 (100% Offline)：** 基于本地 Ollama 引擎与轻量级向量数据库 FAISS 构建，所有文档解析与模型推理均在本地完成，无任何云端 API 依赖。
* ⚡ **极致性能优化 (Session & Cache)：** 引入状态记忆（Session State）机制，杜绝重复切片与向量化，将二次提问的算力消耗降至 0。
* 🌊 **丝滑的用户体验 (TTFT & Streaming)：** 完美解决 RAG 系统的 TTFT（首字响应时间）痛点。在检索阶段提供优雅的 UI 等待动画，首字生成后无缝切换为打字机流式输出（Streaming），体验媲美商用闭源大模型。
* 🧩 **现代化底层架构：** 抛弃过时的 LangChain 社区庞杂包，全面采用 `langchain-core` 与官方独立集成包构建，底层代码极简且稳定。

## 📸 运行演示 (Demo)

![Demo](C:\Users\10052\Desktop\Demo.png)

## 🛠️ 技术栈 (Tech Stack)

* **前端交互：** Streamlit (实现响应式 Web 界面与聊天流)
* **大语言模型：** Qwen3 (0.6B) via Ollama  (Only for testing)
* **向量化引擎：** Sentence-Transformers (`all-MiniLM-L6-v2`) via HuggingFace
* **知识库与检索：** FAISS (Facebook AI Similarity Search)
* **核心框架：** LangChain 生态 (`langchain-core`, `langchain-huggingface`, `langchain-ollama`)

## 🚀 极速上手 (Quick Start)

### 1. 环境准备
确保您的电脑已安装 Python 3.10+，并在后台运行 [Ollama](https://ollama.com/) 且下载了相应模型：
```bash
ollama run qwen3:0.6B
```

### 2. 克隆与安装

```bash
git clone [https://github.com/YourUsername/Local-RAG-System.git]
cd Local-RAG-System
pip install -r requirements.txt
```

### 3.一键启动

```bash
streamlit run app.py
```

启动后，浏览器会自动打开 `http://localhost:8501`。在侧边栏上传您的 PDF 文档即可开始对话！