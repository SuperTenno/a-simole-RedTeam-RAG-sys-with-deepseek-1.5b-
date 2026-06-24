#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
红队笔记 → Markdown 转换器（GUI 版）
✅ 无 LLM
✅ 实时日志
✅ 图形化界面
"""

import os
import re
from pathlib import Path
import gradio as gr

RAW_ROOT = Path("raw_notes")
OUT_ROOT = Path("docs")

CATEGORY_MAP = {
    "web": "Web 攻击",
    "av": "AV / EDR 绕过",
    "osint": "情报收集",
    "internal": "内网渗透",
    "post": "后利用",
    "persistence": "权限维持",
    "concept":"红队技术概念",
}

RISK_KEYWORDS = {
    "bypass": "高",
    "exploit": "高",
    "rce": "高",
    "scan": "中",
    "leak": "中",
    "enum": "低",
}


def guess_category(path: Path) -> str:
    for k in CATEGORY_MAP:
        if k in path.parts:
            return CATEGORY_MAP[k]
    return "未分类"


def extract_risk(text: str) -> str:
    for kw, level in RISK_KEYWORDS.items():
        if re.search(rf"\b{kw}\b", text, re.I):
            return level
    return "未评估"


def normalize(lines):
    result = []
    block = []

    for line in lines:
        s = line.strip()

        if (
            s.startswith(("$", "sudo", "powershell", "cmd"))
            or s.endswith((".exe", ".ps1", ".sh", ".py"))
            or re.match(r"^[a-zA-Z0-9_\-\.\\/]+(\s+-[a-z])+", s)
        ):
            block.append(s)
            continue

        if block:
            result.append("```bash")
            result.extend(block)
            result.append("```\n")
            block = []

        if not s:
            result.append("")
        elif len(s) < 60 and s.endswith(("方法", "技巧", "记录")):
            result.append(f"## {s}")
        else:
            result.append(s)

    return result


def convert_one(file: Path, log):
    try:
        content = file.read_text(encoding="utf-8", errors="ignore")
        category = guess_category(file)
        risk = extract_risk(content)

        md = []
        md.append(f"# {file.stem.replace('_', ' ').title()}\n")
        md.append("## 基本信息")
        md.append(f"- 分类：{category}")
        md.append(f"- 风险等级：{risk}")
        md.append("- 适用场景：红队授权测试\n")

        md.append("## 技术说明")
        md.extend(normalize(content.splitlines()))

        md.append("\n## 注意事项")
        md.append("- 仅限授权环境测试")

        out_dir = OUT_ROOT / file.parent.relative_to(RAW_ROOT)
        out_dir.mkdir(parents=True, exist_ok=True)

        out_file = out_dir / f"{file.stem}.md"
        out_file.write_text("\n".join(md), encoding="utf-8")

        log.append(f"✅ {file} → {out_file}")
        return "success"

    except Exception as e:
        log.append(f"❌ {file}: {e}")
        return "error"


def run_convert(raw_path):
    global RAW_ROOT
    RAW_ROOT = Path(raw_path)

    if not RAW_ROOT.exists():
        return "❌ 目录不存在", "", ""

    logs = []
    stats = {"success": 0, "skip": 0, "error": 0}

    for txt in RAW_ROOT.rglob("*.txt"):
        res = convert_one(txt, logs)
        stats[res] += 1

    tree = "\n".join(
        f"- {p.relative_to(OUT_ROOT)}"
        for p in OUT_ROOT.rglob("*.md")
    )

    summary = (
        f"✅ 成功: {stats['success']}\n"
        f"⚠️ 跳过: {stats['skip']}\n"
        f"❌ 失败: {stats['error']}"
    )

    return summary, "\n".join(logs), tree


# ==================== Gradio UI ====================

with gr.Blocks(title="红队笔记 → Markdown 转换器") as demo:
    gr.Markdown("# 🛡️ 红队笔记标准化工具（无 LLM）")

    with gr.Row():
        with gr.Column(scale=2):
            raw_dir = gr.Textbox(
                label="原始笔记目录",
                placeholder="./raw_notes",
                value="./raw_notes",
            )
            btn = gr.Button("▶ 开始转换", variant="primary")

        with gr.Column(scale=1):
            summary = gr.Textbox(label="统计结果", interactive=False)

    with gr.Row():
        log_box = gr.Textbox(
            label="处理日志",
            lines=15,
            interactive=False,
        )
        tree_box = gr.Textbox(
            label="生成的 docs 结构",
            lines=15,
            interactive=False,
        )

    btn.click(
        fn=run_convert,
        inputs=raw_dir,
        outputs=[summary, log_box, tree_box],
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7861, inbrowser=True)
