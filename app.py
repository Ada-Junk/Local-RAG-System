import streamlit as st
import os
from rag_engine import process_pdf, ask_question

# 设置网页的标题和布局
st.set_page_config(page_title="私有化知识库", page_icon="📚", layout="wide")

st.title("📚 本地简易文档问答系统")

# --- 侧边栏：文件上传区 ---
with st.sidebar:
    st.header("📄 文档管理")
    uploaded_file = st.file_uploader("请拖拽上传 PDF 文档", type="pdf")
    
    if uploaded_file is not None:
        # 【文件标记】：检查 session_state 中记录的文件名是否和当前上传的一样
        if st.session_state.get("processed_file") != uploaded_file.name:
            # 如果不一样，说明是新文件，开始处理

            if not os.path.exists("data"):
                os.makedirs("data")

            file_path = os.path.join("data", uploaded_file.name)

            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            with st.spinner("首次上传，正在解析文档并构建向量库..."):
                process_pdf(file_path)
                
                # 【打上标记】：处理完成后，把文件名存入记忆中
                st.session_state["processed_file"] = uploaded_file.name
                
            st.success(f"《{uploaded_file.name}》处理完毕！")
        else:
            # 如果名字一样，直接跳过处理步骤
            st.success(f"《{uploaded_file.name}》已在知识库中，随时可以提问！")

# --- 主界面：聊天交互区 ---
st.header("💬 对话区")

# 初始化聊天历史记录（利用 Session State 记住历史对话）
if "messages" not in st.session_state:
    st.session_state.messages = []

# 在界面上展示历史聊天记录
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 接收用户的提问输入框
if prompt := st.chat_input("请在此提出你的问题"):
    
    # 1. 把用户的提问显示在界面上，并存入历史记录
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 2. 调用后端大模型思考答案 (流式输出 + TTFT 动画加载)
    with st.chat_message("assistant"):
        
        with st.spinner("AI 正在检索私有文档并思考..."):
            # 获取后端返回的生成器 (streamlit)
            stream_generator = ask_question(prompt)
            
            # 手动催促模型吐出第一个字 (Token)
            try:
                first_chunk = next(stream_generator)
            except StopIteration:
                first_chunk = ""
        
        # 定义一个拼接器，把被我们“揪出来”的第一个字，跟后面的水流重新接上
        def stream_with_first_chunk():
            if first_chunk:
                yield first_chunk
            yield from stream_generator # 继续放出剩余的流
            
        # 前端接收拼接好的完整回答
        full_answer = st.write_stream(stream_with_first_chunk)
            
    # 3. 将最终完整拼合的 AI 回答存入历史记录
    st.session_state.messages.append({"role": "assistant", "content": full_answer})