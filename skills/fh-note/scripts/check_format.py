"""Read-only checks for the bundled templates or a complete card on stdin."""

import argparse
import re
import sys
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SECTIONS = ["回顾重点", "思考过程", "无意识用到的模型", "关联旧知", "原始记录"]
FIELDS = ["title", "type", "card_type", "source_type", "status", "created", "updated", "source"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def template(name, language):
    text = (ROOT / "templates" / name).read_text(encoding="utf-8")
    match = re.search(rf"^```{language}\n(.*?)\n```$", text, re.M | re.S)
    require(match, f"缺少模板内容 {name}")
    return match.group(1)


def check_sections(text):
    headings = re.findall(r"^##[ \t]+(.+)$", text, re.M)
    require([s.strip() for s in headings] == SECTIONS, "请核对五个二级标题及顺序")


def check_thoughts(text, *, is_template):
    parts = re.split(r"^###[ \t]+(.+)$", text, flags=re.M)
    require(len(parts) > 1 and not parts[0].strip(), "思考过程要先写三级日期标题")
    seen = set()
    last = ""
    for heading, entries in zip(parts[1::2], parts[2::2]):
        day = heading.strip()
        require(day not in seen, "同一天的想法请放在同一个日期标题下")
        seen.add(day)
        if day != "日期未提供" and not (is_template and day == "YYYY-MM-DD"):
            try:
                valid = date.fromisoformat(day).isoformat() == day
            except ValueError:
                valid = False
            require(valid, "日期请用 YYYY-MM-DD，旧记录日期不明可写「日期未提供」")
            require(day > last, "思考过程按日期从早到晚排列")
            last = day
        require(entries.strip(), "日期下缺少思考内容")
        for line in entries.strip().splitlines():
            if not line.strip() or line.startswith(("  ", "\t")):
                continue
            require(re.match(r"^[-*+]\s+\*\*[^*]+\*\*\s*\S", line),
                    "每一步思考单独列一条，开头用加粗的短语")


def check_card(text, *, is_template=False):
    text = text.strip().replace("\r\n", "\n")
    front = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    require(front, "请保留 Markdown 卡片的 YAML 属性")
    for name in FIELDS:
        require(re.search(rf"^{name}:[ \t]+\S", front.group(1), re.M), f"请检查属性 {name}")
    body = text[front.end():]
    check_sections(body)
    sections = re.split(r"^##[ \t]+.+$", body, flags=re.M)
    review = sections[1]
    check_thoughts(sections[2], is_template=is_template)
    for label in ("遇到的问题", "核心判断", "失效边界", "状态"):
        require(f"**{label}**" in review, f"回顾重点缺少 {label}")
    if not re.search(r"""^card_type:[ \t]*['"]?洞见['"]?[ \t]*$""", front.group(1), re.M):
        require("**我可以怎么做**" in review, "问题卡缺少用户选择的行动")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stdin", action="store_true", help="从标准输入检查一张完整 Markdown 卡片")
    args = parser.parse_args()
    try:
        if args.stdin:
            check_card(sys.stdin.read())
        else:
            check_card(template("knowledge-card.md", "markdown"), is_template=True)
            prompt = template("prompt-only.md", "text")
            check_sections(prompt)
            require("### YYYY-MM-DD" in prompt, "免安装提示词缺少日期分组说明")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"检查未通过：{exc}\n")
    print("格式检查通过。原话、模型出处和写入授权仍需单独核对。")


if __name__ == "__main__":
    main()
