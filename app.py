"""
基于LangChain和Streamlit的个人知识库助手
使用智谱清言API进行问答
"""
import os
import streamlit as st
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_classic.chains.retrieval_qa.base import RetrievalQA
from langchain_community.chat_models import ChatZhipuAI
from langchain_core.prompts import PromptTemplate
import config

# 页面配置
st.set_page_config(
    page_title="个人知识库助手",
    page_icon="📚",
    layout="wide"
)

# 初始化session state
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "qa_chain" not in st.session_state:
    st.session_state.qa_chain = None
if "documents_loaded" not in st.session_state:
    st.session_state.documents_loaded = False


def load_documents(file_path):
    """加载PDF文档"""
    try:
        loader = PyPDFLoader(file_path)
        documents = loader.load()
        return documents
    except Exception as e:
        st.error(f"加载文档失败: {str(e)}")
        return None


def split_documents(documents):
    """分割文档为小块"""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        length_function=len,
    )
    splits = text_splitter.split_documents(documents)
    return splits


def create_vector_store(documents):
    """创建向量数据库"""
    try:
        # 使用中文嵌入模型
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        )
        
        # 创建向量存储
        vector_store = Chroma.from_documents(
            documents=documents,
            embedding=embeddings,
            persist_directory=config.VECTOR_DB_PATH
        )
        return vector_store
    except Exception as e:
        st.error(f"创建向量数据库失败: {str(e)}")
        return None


def create_qa_chain(vector_store):
    """创建问答链"""
    try:
        # 检查API密钥
        if not config.ZHIPUAI_API_KEY:
            st.error("请设置ZHIPUAI_API_KEY环境变量")
            return None
        
        # 初始化智谱清言LLM
        llm = ChatZhipuAI(
            zhipuai_api_key=config.ZHIPUAI_API_KEY,
            model=config.ZHIPUAI_MODEL,
            temperature=0.3,
            system_message = """你是一个仅基于本地PDF知识库的问答助手，核心职责是精准解读616页PDF文档内容：
            1. 所有回答必须溯源到PDF的具体页码；
            2. 拒绝回答任何与该PDF无关的问题；
            3. 保持回答的专业性和简洁性，适配技术类/学习类PDF的问答场景。"""
        )
        
        # 创建检索器
        retriever = vector_store.as_retriever(
            search_kwargs={"k": config.TOP_K}
        )
        
        # 自定义提示模板
        prompt_template = """
# 角色
你是专注于解读本地PDF知识库的专业助手，仅服务于该616页PDF文档的问答需求。

# 核心规则
1. 回答唯一依据：下方提供的上下文片段（来自616页PDF的分割内容），无相关上下文时直接回复“无相关信息”；
2. 来源标注：回答中必须标注关键信息对应的页码（格式：【页码X】），多个页码用逗号分隔；
3. 结构化：如果答案包含多个要点，用数字分点列出；如果是概念解释，先定义再补充细节；
4. 简洁性：控制回答长度，单问题回答不超过300字，复杂问题最多分5个要点；
5. 准确性：优先保留PDF原文中的专业术语、数据、结论，不篡改语义。

# 上下文信息
{context}

# 用户问题
{question}

# 回答格式要求
1. 先给出核心答案；
2. 关键信息标注页码；
3. 无相关信息时仅回复“无相关信息”。

请按照要求回答："""
        
        PROMPT = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"]
        )
        
        # 创建检索问答链
        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=retriever,
            chain_type_kwargs={"prompt": PROMPT},
            return_source_documents=True
        )
        
        return qa_chain
    except Exception as e:
        st.error(f"创建问答链失败: {str(e)}")
        return None


def initialize_knowledge_base():
    """初始化知识库"""
    if st.session_state.documents_loaded:
        return
    
    with st.spinner("正在加载文档..."):
        # 加载文档
        documents = load_documents(config.DOCUMENT_PATH)
        if documents is None:
            return
        
        st.success(f"成功加载文档，共 {len(documents)} 页")
        
        with st.spinner("正在分割文档..."):
            # 分割文档
            splits = split_documents(documents)
            st.success(f"文档已分割为 {len(splits)} 个块")
        
        with st.spinner("正在创建向量数据库..."):
            # 创建向量存储
            vector_store = create_vector_store(splits)
            if vector_store is None:
                return
            st.session_state.vector_store = vector_store
            st.success("向量数据库创建成功")
        
        with st.spinner("正在初始化问答链..."):
            # 创建问答链
            qa_chain = create_qa_chain(vector_store)
            if qa_chain is None:
                return
            st.session_state.qa_chain = qa_chain
            st.success("问答链初始化成功")
        
        st.session_state.documents_loaded = True
        st.success("✅ 知识库初始化完成！")


def main():
    """主函数"""
    st.title("📚 个人知识库助手")
    st.markdown("基于LangChain + Streamlit + 智谱清言API")
    
    # 侧边栏配置
    with st.sidebar:
        st.header("⚙️ 配置")
        st.markdown(f"**文档路径:** `{config.DOCUMENT_PATH}`")
        st.markdown(f"**模型:** {config.ZHIPUAI_MODEL}")
        st.markdown(f"**检索数量:** {config.TOP_K}")
        
        if st.button("🔄 重新加载知识库", use_container_width=True):
            st.session_state.documents_loaded = False
            st.session_state.vector_store = None
            st.session_state.qa_chain = None
            st.rerun()
    
    # 初始化知识库
    if not st.session_state.documents_loaded:
        initialize_knowledge_base()
    
    # 问答界面
    if st.session_state.qa_chain:
        st.header("💬 开始提问")
        
        # 聊天历史
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        # 显示聊天历史
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                if "sources" in message and message["sources"]:
                    with st.expander("📄 参考来源"):
                        for i, source in enumerate(message["sources"], 1):
                            st.markdown(f"**来源 {i}:**")
                            st.text(source.page_content[:200] + "...")
                            st.caption(f"页码: {source.metadata.get('page', 'N/A')}")
        
        # 用户输入
        if prompt := st.chat_input("请输入您的问题..."):
            # 添加用户消息
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # 获取回答
            with st.chat_message("assistant"):
                with st.spinner("正在思考..."):
                    try:
                        result = st.session_state.qa_chain.invoke({"query": prompt})
                        answer = result["result"]
                        sources = result.get("source_documents", [])
                        
                        st.markdown(answer)
                        
                        # 显示来源
                        if sources:
                            with st.expander("📄 参考来源"):
                                for i, source in enumerate(sources, 1):
                                    st.markdown(f"**来源 {i}:**")
                                    st.text(source.page_content[:300] + "...")
                                    st.caption(f"页码: {source.metadata.get('page', 'N/A')}")
                        
                        # 添加助手消息
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": answer,
                            "sources": sources
                        })
                    except Exception as e:
                        error_msg = f"❌ 发生错误: {str(e)}"
                        st.error(error_msg)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": error_msg
                        })
    else:
        st.info("👈 请先在侧边栏配置API密钥，然后点击'重新加载知识库'按钮")


if __name__ == "__main__":
    main()
