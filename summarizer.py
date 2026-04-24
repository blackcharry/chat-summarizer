"""Claude API 聊天记录总结"""

import os
from collections import Counter
from typing import List
import anthropic
from chat_parser import Message, get_stats


# 每块最多的消息数（避免超 token）
CHUNK_SIZE = 200

# 模型名称，优先从环境变量读取
DEFAULT_MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """你是一个聊天记录总结助手。请对给定的群聊聊天记录进行总结。

严格按照以下格式输出（Markdown，中文）：

### 主要内容：（核心话题）
- **话题1名称**：详细描述该话题的讨论内容
- **话题2名称**：详细描述该话题的讨论内容
- **话题3名称**：详细描述该话题的讨论内容

### 工作与决策
- 列出涉及的工作事项和重要决策，如果没有则写"无明显工作决策（以轻松闲聊和信息分享为主）"

### 今日亮点
- **亮点1**：描述
- **亮点2**：描述
- **亮点3**：描述

### 其他重要信息
- **信息1**：描述
- **信息2**：描述

注意：
- "主要内容"部分根据聊天内容归纳3-6个核心话题
- 每个话题用加粗标题+冒号+详细描述的形式
- 如果某个章节没有相关内容，也要保留标题并简要说明
- 语气客观、简洁，突出重点
- 不要输出"## 群聊总结"这一级标题，直接从"### 主要内容"开始"""


def chunk_messages(messages: List[Message], chunk_size: int = CHUNK_SIZE) -> List[str]:
    """将消息分块，每块格式化为可读文本"""
    chunks = []
    for i in range(0, len(messages), chunk_size):
        batch = messages[i:i + chunk_size]
        lines = []
        for msg in batch:
            lines.append(f"[{msg.time}] {msg.sender}: {msg.content}")
        chunks.append("\n".join(lines))
    return chunks


def _extract_text(response) -> str:
    """从 API 响应中提取文本内容，过滤掉 ThinkingBlock"""
    # 优先返回 TextBlock
    for block in response.content:
        if hasattr(block, 'text'):
            return block.text
        if isinstance(block, dict) and 'text' in block:
            return block['text']
    # 如果只有 ThinkingBlock，返回其 thinking 内容
    for block in response.content:
        if hasattr(block, 'thinking'):
            return block.thinking
        if isinstance(block, dict) and 'thinking' in block:
            return block['thinking']
    raise RuntimeError(f"API 响应中未找到文本内容，响应类型: {[type(b).__name__ for b in response.content]}")


def summarize_chunk(client: anthropic.Anthropic, chunk: str, chunk_idx: int, total: int, model: str) -> str:
    """总结单个块"""
    prompt = f"{SYSTEM_PROMPT}\n\n以下是聊天记录（第 {chunk_idx + 1}/{total} 部分）：\n\n{chunk}"
    if total > 1:
        prompt += "\n\n请对这部分内容进行要点总结，后续我会将所有部分的总结合并。"

    response = client.messages.create(
        model=model,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
        thinking={"type": "disabled"},
    )
    return _extract_text(response)


def merge_summaries(client: anthropic.Anthropic, summaries: List[str], stats: dict, sender_info: str, model: str) -> str:
    """合并多个块的总结为最终总结"""
    combined = "\n\n---\n\n".join(
        f"**第 {i + 1} 部分总结：**\n{s}" for i, s in enumerate(summaries)
    )

    prompt = f"""{SYSTEM_PROMPT}

以下是群聊记录各部分的总结，请合并为一份完整的每日总结。

基本信息：
- 消息总数：{stats['total']} 条
- 时间范围：{stats['time_range']}
- 活跃成员：{sender_info}

各部分总结：
{combined}

请严格按照上述格式要求，输出完整的每日总结。不要输出"## 群聊总结"这一级标题，直接从"### 主要内容"开始。"""

    response = client.messages.create(
        model=model,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
        thinking={"type": "disabled"},
    )
    return _extract_text(response)


def summarize(messages: List[Message]) -> str:
    """主函数：总结聊天记录"""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("请设置 ANTHROPIC_API_KEY 环境变量")

    model = os.environ.get("ANTHROPIC_MODEL", DEFAULT_MODEL)

    client = anthropic.Anthropic()
    stats = get_stats(messages)

    sender_info = ", ".join(f"{k}({v}条)" for k, v in
                           Counter(msg.sender for msg in messages).most_common(10))

    # 从时间范围提取日期
    date_str = stats['time_range'].split(' ')[0] if stats['time_range'] else ''

    header = f"""# 今日总结 {date_str}

"""

    chunks = chunk_messages(messages)
    if len(chunks) == 1:
        summary = summarize_chunk(client, chunks[0], 0, 1, model)
        return header + summary
    else:
        chunk_summaries = []
        for i, chunk in enumerate(chunks):
            s = summarize_chunk(client, chunk, i, len(chunks), model)
            chunk_summaries.append(s)

        final = merge_summaries(client, chunk_summaries, stats, sender_info, model)
        return header + final
