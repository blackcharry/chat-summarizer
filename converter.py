"""Markdown 转 PDF — 通过 Pandoc"""

import subprocess
import sys
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# 根据操作系统选择可用的中文字体
if sys.platform == "darwin":
    CJK_FONT = "PingFang SC"
elif sys.platform == "win32":
    CJK_FONT = "Microsoft YaHei"
else:
    CJK_FONT = "Noto Sans CJK SC"


def md_to_pdf(markdown_text: str, filename: str = "summary") -> str:
    """将 Markdown 文本转为 PDF，返回 PDF 文件路径"""
    md_path = OUTPUT_DIR / f"{filename}.md"
    pdf_path = OUTPUT_DIR / f"{filename}.pdf"

    md_path.write_text(markdown_text, encoding="utf-8")

    try:
        subprocess.run(
            [
                "pandoc",
                str(md_path),
                "-o", str(pdf_path),
                "--pdf-engine=xelatex",
                "-V", f"mainfont={CJK_FONT}",
                "-V", "geometry:margin=2.5cm",
                "-V", "fontsize=11pt",
                "--highlight-style=tango",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        raise RuntimeError(
            "未找到 pandoc，请安装 Pandoc：https://pandoc.org/installing.html\n"
            "同时需要安装 MiKTeX 或 TeX Live 以支持 PDF 生成。"
        )
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Pandoc 转换失败：{e.stderr}")

    return str(pdf_path)
