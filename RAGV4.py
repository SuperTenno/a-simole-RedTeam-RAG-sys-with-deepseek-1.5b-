#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
护网红队知识库 RAG 系统
✅ LangChain 0.1.x+ LCEL 架构
✅ Embedding & LLM 全部走 Ollama（无 HuggingFace 下载）
"""

import os
import shutil
import traceback
from pathlib import Path
from typing import List

# ---------- LangChain ----------
from langchain_community.document_loaders import (
    DirectoryLoader,
    TextLoader,
    PyPDFLoader,
    UnstructuredMarkdownLoader,
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableParallel
from langchain_core.output_parsers import StrOutputParser

# ---------- UI ----------
import gradio as gr

# ==================== 配置区 ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = os.path.join(BASE_DIR, "docs")
CHROMA_PERSIST_DIR = os.path.join(BASE_DIR, "chroma_redteam_db")

OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_EMBEDDING_MODEL = "nomic-embed-text"
OLLAMA_LLM_MODEL = "deepseek-r1:1.5b"

LLM_TEMPERATURE = 0.1
CHUNK_SIZE = 400
CHUNK_OVERLAP = 80
RETRIEVER_K = 6
FORCE_REBUILD = False
# ===============================================

REDTEAM_PROMPT = ChatPromptTemplate.from_template(
    """
你是专业红队攻击专家，仅根据以下已知信息回答问题。
如无法从知识库得出答案，请明确说明「根据现有知识库无法回答」。
回答应具体、可执行，并标注适用场景与风险。
所有内容仅限授权安全测试，禁止非法攻击指导。

已知信息：
{context}

问题：
{question}

回答：
"""
)

# ==================== 全局状态 ====================
qa_chain = None
current_retriever = None
system_status = "⚠️ 系统尚未初始化"


# ==================== 启动自检 ====================
def check_environment():
    import requests

    if not os.path.exists(DOCS_DIR):
        raise RuntimeError(f"⚠️ 文档目录不存在：{DOCS_DIR}")

    try:
        r = requests.get(OLLAMA_BASE_URL, timeout=3)
        if r.status_code != 200:
            raise RuntimeError("⚠️ Ollama 服务未启动")
    except Exception as e:
        raise RuntimeError(f"⚠️ 无法连接 Ollama：{e}")


# ==================== 文档处理 ====================
def load_documents(docs_dir: str) -> List:
    docs = []

    patterns = {
        "**/*.md": UnstructuredMarkdownLoader,
        "**/*.txt": TextLoader,
        "**/*.pdf": PyPDFLoader,
    }

    for pattern, loader_cls in patterns.items():
        try:
            loader = DirectoryLoader(
                docs_dir,
                glob=pattern,
                loader_cls=loader_cls,
                recursive=True,
            )
            loaded_docs = loader.load()
            print(f"[INFO] {pattern} 加载 {len(loaded_docs)} 个文档")
            docs.extend(loaded_docs)
        except Exception as e:
            print(f"[WARN] {pattern} 加载失败: {e}")

    if not docs:
        raise RuntimeError("❌ 未加载到任何文档，请检查 docs 目录")

    for doc in docs:
        path = Path(doc.metadata.get("source", ""))
        doc.metadata["category"] = path.parent.name or "root"

    return docs


def split_documents(docs):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", "。", "！", "？", " ", ""],
    )

    chunks = splitter.split_documents(docs)

    # ✅ 关键：过滤空内容
    valid_chunks = []
    for chunk in chunks:
        content = chunk.page_content.strip()
        if len(content) < 30:  # 小于 30 字符的视为无效
            continue
        chunk.page_content = content
        valid_chunks.append(chunk)

    print(f"[INFO] 文档切分完成：{len(docs)} 篇 → {len(chunks)} 块 → 过滤后 {len(valid_chunks)} 块")
    return valid_chunks


# ==================== 向量库 ====================
def get_embedding_model():
    return OllamaEmbeddings(
        model=OLLAMA_EMBEDDING_MODEL,
        base_url=OLLAMA_BASE_URL,
    )


def build_vectorstore(chunks):
    if os.path.exists(CHROMA_PERSIST_DIR):
        shutil.rmtree(CHROMA_PERSIST_DIR)

    return Chroma.from_documents(
        documents=chunks,
        embedding=get_embedding_model(),
        persist_directory=CHROMA_PERSIST_DIR,
    )


def load_vectorstore():
    return Chroma(
        persist_directory=CHROMA_PERSIST_DIR,
        embedding_function=get_embedding_model(),
    )


# ==================== RAG Chain ====================
def create_rag_chain(vectordb):
    retriever = vectordb.as_retriever(
        search_type="similarity",
        search_kwargs={"k": RETRIEVER_K},
    )

    llm = ChatOllama(
        model=OLLAMA_LLM_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=LLM_TEMPERATURE,
    )

    rag_chain = (
        RunnableParallel(
            context=retriever,
            question=RunnablePassthrough(),
        )
        | REDTEAM_PROMPT  # ✅ 修复：原来是 prompt，改为 REDTEAM_PROMPT
        | llm
        | StrOutputParser()
    )

    global current_retriever
    current_retriever = retriever
    return rag_chain, retriever


# ==================== 查询 ====================
def answer_question(chain, question: str):
    global system_status, current_retriever

    if not question or not question.strip():
        return "⚠️ 请输入有效问题", "", ""

    try:
        answer = chain.invoke(question)

        source_docs = current_retriever.invoke(question)
        print(f"DEBUG: 检索到了 {len(source_docs)} 个文档")

        if not source_docs:
            return "⚠️ 未检索到相关知识库内容", "", ""

        sources = set()
        preview = []
        for doc in source_docs:
            name = os.path.basename(doc.metadata.get("source", "未知"))
            category = doc.metadata.get("category", "未知")
            sources.add(f"{category}/{name}")
            preview.append(doc.page_content[:300])

        return (
            answer,
            "\n".join(f"- {s}" for s in sources),
            "\n---\n".join(preview[:2]),
        )

    except Exception as e:
        traceback.print_exc()
        return f"❌ 查询失败：{e}", "", ""


# ==================== 初始化 ====================
def init_system():
    global qa_chain, current_retriever, system_status

    try:
        check_environment()

        if FORCE_REBUILD or not os.path.exists(CHROMA_PERSIST_DIR):
            print("[INFO] 开始加载文档...")
            docs = load_documents(DOCS_DIR)
            print(f"[INFO] 共加载 {len(docs)} 个文档")

            chunks = split_documents(docs)
            print(f"[INFO] 共切分 {len(chunks)} 个片段")

            vectordb = build_vectorstore(chunks)
            print("[INFO] 向量库构建完成")
        else:
            vectordb = load_vectorstore()
            print("[INFO] 已加载已有向量库")

        qa_chain, current_retriever = create_rag_chain(vectordb)
        system_status = f"✅ 系统就绪 | LLM: {OLLAMA_LLM_MODEL} | Embedding: {OLLAMA_EMBEDDING_MODEL}"
        print(system_status)

    except Exception as e:
        traceback.print_exc()
        system_status = f"❌ 初始化失败：{e}"


# ==================== UI ====================
def create_ui():
    status = gr.Textbox(label="系统状态", interactive=False, value=system_status)

    question = gr.Textbox(
        label="红队技术问题",
        lines=4,
        placeholder="例如：如何绕过 Windows Defender？",
        interactive=True,
    )

    answer = gr.Textbox(label="回答", lines=10, interactive=False)
    sources = gr.Textbox(label="参考来源", lines=4, interactive=False)
    snippet = gr.Textbox(label="命中片段预览", lines=4, interactive=False)

    def on_query(q):
        if qa_chain is None:
            return "⚠️ 系统未就绪，请检查日志", "", ""
        return answer_question(qa_chain, q)

    def on_rebuild():
        try:
            init_system()
            return system_status
        except Exception as e:
            return f"❌ 重建失败：{e}"

    with gr.Blocks(title="护网红队 RAG") as demo:
        gr.Markdown("# 🔴 护网红队知识库 RAG 系统")

        with gr.Row():
            with gr.Column(scale=3):
                with gr.Row():
                    submit = gr.Button("🔍 查询", variant="primary")
                    rebuild = gr.Button("♻️ 重建知识库")
                question.render()

            with gr.Column(scale=2):
                answer.render()
                sources.render()
                snippet.render()

        status.render()

        submit.click(
            fn=on_query,
            inputs=question,
            outputs=[answer, sources, snippet],
        )

        rebuild.click(
            fn=on_rebuild,
            inputs=None,
            outputs=status,
        )

    return demo


# ==================== 主入口 ====================
def main():
    init_system()
    demo = create_ui()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        inbrowser=True,
    )


if __name__ == "__main__":
    main()
