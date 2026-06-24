#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将原始红队笔记 → 标准 RAG 可用 Markdown
"""

import os
from pathlib import Path
from langchain_community.llms import Ollama

RAW_DIR = "./raw_notes"
OUT_DIR = "./docs"
OLLAMA_MODEL = "deepseek-r1:7b"

llm = Ollama(model=OLLAMA_MODEL, temperature=0.1)


def convert_note(content: str) -> str:
    prompt = f"""
你是一名红队知识整理专家。
请将下面的原始笔记，转换为标准红队知识库 Markdown 文件。

要求：
- 使用 # 作为标题
- 必须包含：基本信息、技术原理、操作步骤、注意事项
- 命令必须使用代码块
- 不要编造不存在的细节
- 输出纯 Markdown

原始笔记：
{content}
"""
    return llm.invoke(prompt)


def main():
    Path(OUT_DIR).mkdir(exist_ok=True)

    for file in Path(RAW_DIR).glob("*"):
        if file.suffix not in [".txt", ".md"]:
            continue

        print(f"📄 处理: {file.name}")
        content = file.read_text(encoding="utf-8", errors="ignore")

        md = convert_note(content)

        out_path = Path(OUT_DIR) / f"{file.stem}.md"
        out_path.write_text(md, encoding="utf-8")
        print(f"✅ 生成: {out_path}")


if __name__ == "__main__":
    main()