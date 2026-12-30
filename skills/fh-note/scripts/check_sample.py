"""Read-only checks for the bundled examples. Run with Python 3.9+."""

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SECTIONS = ["回顾重点", "思考过程", "无意识用到的模型", "关联旧知", "原始记录"]


def read(name):
    path = (ROOT / name).resolve()
    if ROOT not in path.parents or not path.is_file():
        raise ValueError(f"缺少包内文件或路径越界: {name}")
    return path.read_text(encoding="utf-8")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def block(text, start, end):
    _, found, tail = text.partition(start)
    content, closed, _ = tail.partition(end)
    require(found and closed, f"请检查分隔符 {start!r} 至 {end!r}")
    return content.strip()


def check_card(card):
    require(re.findall(r"^## (.+)$", card, re.M) == SECTIONS, "请检查卡片五节及顺序")
    for label in ("遇到的问题", "核心判断", "我可以怎么做", "失效边界", "状态"):
        require(f"**{label}**" in card, f"回顾重点缺少 {label}")
    for key in ("title", "type", "card_type", "source_type", "status", "created", "updated", "source"):
        require(re.search(rf"^{key}: .+", card, re.M), f"缺少 {key}")


def check_example(filename, *, update):
    example = read("examples/" + filename)
    question = block(example, "## 第一轮\n", "\n## 用户回应")
    require(len(question) <= 200 and len(re.findall(r"[？?]", question)) == 1,
            f"{filename} 第一轮应不超过 200 字且只有一个问号")
    source = block(example, "## 用户\n", "\n## 第一轮")
    reply = block(example, "## 用户回应\n", "\n## 第二轮")
    card = block(example, "```markdown\n", "\n```")
    original = card.split("## 原始记录\n", 1)[-1]
    require(reply.startswith("> ") and original.splitlines().count(reply) == 1,
            f"{filename} 回应引文缺失、被改动或重复")
    require("AI 识别，待确认" in card, f"{filename} 缺少模型匹配说明")
    if update:
        require(source not in card and "created:" not in card, "增补不应重抄旧原文或更改创建日期")
        require("方法/逆向排程.md" in card and "`方法/逆向排程.md`" in example,
                "请核对示例库内的模型名和路径")
    else:
        check_card(card)
        require(source.startswith("> ") and original.splitlines().count(source) == 1,
                "新卡缺少逐字原文或原文重复")
        require("https://" in block(card, "## 无意识用到的模型", "## 关联旧知"),
                "示例公开模型缺少来源")
    print(f"通过 {filename}（第一轮 {len(question)} 字）")


def main():
    skill = read("SKILL.md")
    require("\nname: fh-note\n" in skill, "技能名不匹配")
    for link in re.findall(r"\]\(([^)]+)\)", skill):
        if "://" not in link:
            read(link.split("#", 1)[0])
    read("templates/prompt-only.md")
    check_card(block(read("templates/knowledge-card.md"), "```markdown\n", "\n```"))
    check_example("first-note.md", update=False)
    check_example("connected-note.md", update=True)
    print("示例结构与引文检查通过。提问质量、授权和真实写入需在对话中另测。")


if __name__ == "__main__":
    main()
