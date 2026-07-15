import os
from pypdf import PdfReader
# 使用核心库的标准 Document 数据结构
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import PromptTemplate



def load_pdf_natively(pdf_path):
    print("正在使用原生 pypdf 加载文档...")
    reader = PdfReader(pdf_path)
    docs = []
    # 逐页提取文本，并手动打上元数据标签 (Metadata)
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text:
            docs.append(Document(page_content=text, metadata={"source": pdf_path, "page": i}))
    return docs

def process_pdf(pdf_path):
    # 1. 调用我们手写的原生解析器
    docs = load_pdf_natively(pdf_path)
    
    # 2. 文档切片 (Chunking)
    print("正在进行文档切片...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50    #重叠50
    )
    chunks = text_splitter.split_documents(docs)
    print(f"成功将文档切分为 {len(chunks)} 个碎片！")
    
    # 3. 向量化并保存 (调用全新的 langchain_huggingface 包)
    print("正在调用本地 Embedding 模型进行向量化...")
    embeddings = HuggingFaceEmbeddings(model_name = "sentence-transformers/all-MiniLM-L6-v2")
    
    # 创建 FAISS 向量库并保存
    db = FAISS.from_documents(chunks, embeddings)
    db.save_local("faiss_index")
    print("🎉 向量数据库已成功保存到本地目录 'faiss_index'！")

def ask_question(query):
    print(f"\n正在思考问题: {query}")
    
    # 1. 再次加载相同的向量模型（用于把你的问题也转成向量）
    embeddings = HuggingFaceEmbeddings(model_name = "sentence-transformers/all-MiniLM-L6-v2")
    
    # 2. 读取我们刚才保存的本地数据库 
    # (注意：新版 FAISS 增加了安全机制，读取本地文件需要设置 allow_dangerous_deserialization = True)
    db = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization = True)
    
    # 3. 检索最相关的 3 个文档碎片
    print("正在去知识库中检索最相关的片段...")
    docs = db.similarity_search(query, k = 3)
    
    # 把检索到的文本拼接到一起
    context = "\n\n".join([doc.page_content for doc in docs])
    
    # 4. 构建提示词模板 (Prompt) 
    prompt_template = """
    你是一个严谨的 AI 助手。请严格根据以下提供的【参考资料】来回答用户的【问题】。
    如果参考资料中没有相关信息，请直接回答“根据提供的文档，我无法找到相应的内容我”，不要胡编乱造。
    
    【参考资料】：
    {context}
    
    【问题】：
    {question}
    
    请用中文输出你的回答：
    """
    prompt = PromptTemplate(template = prompt_template, input_variables = ["context", "question"])
    final_prompt = prompt.format(context = context, question = query)
    
    # 5. 呼叫本地大模型
    print("已找到相关片段，正在交给本地大模型生成最终答案...")
    llm = OllamaLLM(model = "qwen3:0.6B", temperature = 0.1) # temperature 调低，让回答更严谨
    
    # 获取回答
    # 使用 stream() 方法返回一个生成器，模型会吐出字符片段而不是全部同时输出
    return llm.stream(final_prompt)


if __name__ == "__main__":
    # 直接向它提问
    user_query = "2025年全球零售场景虚拟试衣行业市场规模达到多少？" 
    ask_question(user_query)