"""Flask Web 服务 — 聊天记录总结工具"""

import os
from pathlib import Path
from flask import Flask, request, jsonify, render_template, send_file
from chat_parser import parse_chat_log, get_stats
from summarizer import summarize
from converter import md_to_pdf

app = Flask(__name__)

# 单用户本地工具，全局状态足够。不适用于多用户并发。
_session = {"messages": [], "markdown": ""}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    """上传并解析聊天记录文件"""
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "未上传文件"}), 400

    # 根据扩展名判断文件类型
    filename = file.filename or ""
    file_type = "csv" if filename.lower().endswith(".csv") else "txt"

    # 读取文件内容
    raw = file.read()
    # 尝试多种编码
    for encoding in ["utf-8", "gbk", "gb2312", "utf-16"]:
        try:
            text = raw.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        return jsonify({"error": "无法识别文件编码，请使用 UTF-8 或 GBK 编码"}), 400

    # 解析
    messages = parse_chat_log(text, file_type=file_type)
    if not messages:
        return jsonify({"error": "未能解析出任何消息，请检查文件格式"}), 400

    _session["messages"] = messages
    stats = get_stats(messages)

    return jsonify({
        "success": True,
        "stats": stats,
        "preview": [
            {"sender": m.sender, "time": m.time, "content": m.content[:100]}
            for m in messages[:20]
        ],
    })


@app.route("/summarize", methods=["POST"])
def do_summarize():
    """调用 Claude API 总结"""
    messages = _session.get("messages", [])
    if not messages:
        return jsonify({"error": "请先上传聊天记录文件"}), 400

    try:
        markdown = summarize(messages)
        _session["markdown"] = markdown
        return jsonify({"success": True, "markdown": markdown})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/export", methods=["GET"])
def export_pdf():
    """导出 PDF"""
    markdown = _session.get("markdown", "")
    if not markdown:
        return jsonify({"error": "请先进行总结"}), 400

    try:
        pdf_path = md_to_pdf(markdown)
        return send_file(pdf_path, as_attachment=True, download_name="聊天总结.pdf")
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/export_md", methods=["GET"])
def export_md():
    """导出 Markdown"""
    markdown = _session.get("markdown", "")
    if not markdown:
        return jsonify({"error": "请先进行总结"}), 400

    md_path = Path(__file__).parent / "output" / "summary.md"
    md_path.parent.mkdir(exist_ok=True)
    md_path.write_text(markdown, encoding="utf-8")
    return send_file(md_path, as_attachment=True, download_name="聊天总结.md")


if __name__ == "__main__":
    os.makedirs(Path(__file__).parent / "output", exist_ok=True)
    print("聊天记录总结工具已启动")
    print("请访问 http://localhost:5050")
    app.run(debug=True, port=5050)
