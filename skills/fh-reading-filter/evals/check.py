"""python3 check.py [answers.json]。无参数检查规则与样例。有参数时另检查按题号映射的真实回复。
cases.json 每项为题号、输入、两个应命中模式、一个禁止模式。只做文本冒烟检查，调用顺序仍须核对执行记录。
"""
import json
import re
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
skill = (here.parent / "SKILL.md").read_text(encoding="utf-8")
examples = (here.parent / "examples/decisions.md").read_text(encoding="utf-8")
cases = json.loads((here / "cases.json").read_text(encoding="utf-8"))
errors = []
for term in ("先看证据", "好奇", "不加权", "静默自检", "不受单篇字数限制",
             "即使点名其他技能，也先筛", "examples/decisions.md"):
    if term not in skill:
        errors.append("缺少规则 " + term)
if "直接点名其他技能时跳过初筛" in skill:
    errors.append("点名冲突")
samples = re.findall(r"^> (.+(?:\n>.*)*)$", examples, re.M)
ids = [case[0] for case in cases]
if len(set(ids)) != len(ids) or len(samples) != 5:
    errors.append("题号重复或样例数量异常")
groups = [("示例", dict(zip(["full", "skip", "curious", "blocked", "batch"], samples)))]
if len(sys.argv) > 1:
    replies = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if set(replies) != set(ids):
        errors.append("回复题号不完整或多余")
    groups.append(("回复", replies))
for key, prompt, first, second, forbidden in cases:
    patterns = [re.compile(s) for s in (first, second, forbidden)]
    for label, answers in groups:
        if key not in answers:
            continue
        hits = [bool(p.search(answers[key])) for p in patterns]
        if hits != [True, True, False]:
            errors.append(f"{label} {key} {hits}")
if errors:
    sys.exit("\n".join(errors))
print(f"通过规则检查、{len(samples)} 个样例、{len(ids)} 题格式检查，外部回复检查 {len(groups) - 1} 组")
