"""聊天记录解析器 — 支持微信/QQ导出的txt文件和csv文件"""

import csv
import io
import re
from collections import Counter
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Message:
    sender: str
    time: str
    content: str


# 微信格式: "昵称 2024-01-01 12:00:00"
WECHAT_HEADER = re.compile(
    r'^(.+?)\s+(\d{4}[-/]\d{1,2}[-/]\d{1,2}\s+\d{1,2}:\d{2}(?::\d{2})?)$'
)

# QQ格式: "昵称(12345) 2024-01-01 12:00:00"
QQ_HEADER = re.compile(
    r'^(.+?)(?:\(\d+\))?\s+(\d{4}[-/]\d{1,2}[-/]\d{1,2}\s+\d{1,2}:\d{2}:\d{2})$'
)

# 系统消息
SYSTEM_MSG = re.compile(
    r'^(?:撤回了一条消息|你撤回了一条消息|加入了群聊|退出了群聊|修改群名为|——|----|====)'
)

# QQ 号特征：括号内5位以上数字
QQ_PATTERN = re.compile(r'\(\d{5,}\)')


def detect_platform(lines: List[str]) -> str:
    for line in lines[:50]:
        if QQ_PATTERN.search(line):
            return "qq"
    return "wechat"


def _parse_with_pattern(text: str, header_re: re.Pattern) -> List[Message]:
    """用指定正则解析聊天记录"""
    messages = []
    lines = text.strip().splitlines()
    current_sender = None
    current_time = None
    content_lines = []

    def flush():
        nonlocal current_sender, current_time, content_lines
        if current_sender and content_lines:
            content = "\n".join(content_lines).strip()
            if content and not SYSTEM_MSG.match(content):
                messages.append(Message(sender=current_sender, time=current_time, content=content))
        current_sender = None
        current_time = None
        content_lines = []

    for line in lines:
        header = header_re.match(line.strip())
        if header:
            flush()
            current_sender = header.group(1).strip()
            current_time = header.group(2).strip()
        else:
            content_lines.append(line)

    flush()
    return messages


def parse_chat_log(text: str, platform: Optional[str] = None, file_type: str = "txt") -> List[Message]:
    """解析聊天记录，支持txt和csv格式"""
    if file_type == "csv":
        return parse_csv(text)

    lines = text.strip().splitlines()
    if not lines:
        return []

    if platform is None:
        platform = detect_platform(lines)

    header_re = QQ_HEADER if platform == "qq" else WECHAT_HEADER
    return _parse_with_pattern(text, header_re)


def get_stats(messages: List[Message]) -> dict:
    """获取聊天统计信息"""
    if not messages:
        return {"total": 0, "senders": {}, "time_range": ""}

    senders = Counter(msg.sender for msg in messages)
    time_range = f"{messages[0].time} ~ {messages[-1].time}"
    return {
        "total": len(messages),
        "senders": dict(senders),
        "time_range": time_range,
    }


# CSV列名映射（小写匹配）
_SENDER_NAMES = {"sender", "user", "nickname", "昵称", "发送者", "用户", "name", "用户名"}
_TIME_NAMES = {"time", "date", "timestamp", "时间", "日期", "datetime", "发送时间"}
_CONTENT_NAMES = {"content", "message", "text", "msg", "内容", "消息", "消息内容"}


def _match_column(header: str) -> str:
    """匹配CSV列名，返回 'sender'/'time'/'content' 或空字符串"""
    h = header.strip().lower()
    if h in _SENDER_NAMES:
        return "sender"
    if h in _TIME_NAMES:
        return "time"
    if h in _CONTENT_NAMES:
        return "content"
    return ""


def parse_csv(text: str) -> List[Message]:
    """解析CSV格式的聊天记录，自动识别列名"""
    reader = csv.reader(io.StringIO(text))
    rows = list(reader)
    if len(rows) < 2:
        return []

    # 尝试根据表头匹配列
    header = rows[0]
    col_map = {}  # col_index -> "sender"/"time"/"content"
    for i, col in enumerate(header):
        matched = _match_column(col)
        if matched:
            col_map[i] = matched

    # 表头匹配失败，按位置假设：sender, time, content
    if len(col_map) < 3:
        if len(header) >= 3:
            col_map = {0: "sender", 1: "time", 2: "content"}
        else:
            return []

    messages = []
    for row in rows[1:]:
        if len(row) < len(col_map):
            continue
        msg = {}
        for i, field in col_map.items():
            msg[field] = row[i].strip() if i < len(row) else ""
        content = msg.get("content", "")
        if content and not SYSTEM_MSG.match(content):
            messages.append(Message(
                sender=msg.get("sender", ""),
                time=msg.get("time", ""),
                content=content,
            ))
    return messages
