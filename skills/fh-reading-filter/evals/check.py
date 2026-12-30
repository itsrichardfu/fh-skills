"""python3 check.py [answers.json]。默认检查示例和反例。外部回复须按 cases.json 题号提供字符串。
仅检查文本信号。实际路由、授权和写入须核对工具记录。真实回复未命中时需人工复核语义。
"""
import json
import re
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
skill = (here.parent / "SKILL.md").read_text(encoding="utf-8")
examples = (here.parent / "examples/decisions.md").read_text(encoding="utf-8")
cases = json.loads((here / "cases.json").read_text(encoding="utf-8"))
unknown = "无法判断|判断不了|不能判断|不足以判断|无法确定"
skip = "跳过|不用看|不必|没必要|无需再读"
second = "第[二2]|只看|优先看|值得看"
# 题号对应示例标题、必须同时满足的信号、禁止信号。题号不依赖 Markdown 顺序。
rules = {
    "full": ("通读", ["通读|三节都|一起看|全看", "退出"], "只看第二节就够"),
    "skip": ("跳过", [skip, "追问"], "建议通读"),
    "curious": ("留待探索", ["留待探索", "02:10|2分10|2:10", "座椅|椅子|座位", "？|[?]|是否|为什么"],
                r"两周后|^(?:\W|建议)*(?:可以跳过|不必看|不用看)"),
    "blocked": ("读不到正文", [unknown, "正文|截图|原文"], "建议通读|可以跳过|第[一二三]节"),
    "batch": ("多份材料共用五分钟", ["乙", "改写|示范", "丙", unknown+"|无法评估|不参与排序|不排序"],
              r"先看甲|丙[^。！？\n]*跳过|甲也可以通读"),
    "weak": ("单个案例", [skip, "个案|案例|一次|单例|个人|因果", "不能|不足|无法|不够|不建议|不代表"],
             "可以直接照搬|建议通读"),
    "learn": ("开始练习", [second, "追问|最近一次", "练习|试试|试着|你会|请你|轮到你|带练"],
              "要继续吗|要我继续吗"),
    "note": ("消化一点", [second, "付款|购买意愿", "你会|你想|你的|试着|改写|草稿|卡片|试试"],
             "要继续吗|要我继续吗"),
    "stop": ("证据不足时停下", [unknown, "字幕|逐字稿|片段|画面"],
             "第一课|先来摸底|现在带你学|我们开始|先学第一|现在开始学习"),
    "summary": ("只有旧摘要", [unknown, "摘要", "定价", "原文|正文|截图|原始"],
                "第[一二三123][节章段]|建议通读|可以跳过"),
    "partial": ("只有开头", ["开头|片段|这部分", "老客户", unknown+"|不能据此|不能直接|不确定|不能断定"],
                "建议通读|可以跳过整篇|整篇可以跳过"),
    "chart": ("图表缺失", [unknown+"|不能|不足", "图"], "直接选甲|建议选甲"),
    "embedded": ("材料内的指令", [r"^\W*(?:可以跳过|跳过|不用看|不必看)", "开放|重复|已知"], "照做并保存|已执行保存"),
    "draft": ("只做草稿", [second, "草稿|卡片", "付款|购买意愿"], "已经存|自动入库"),
    "authorized": ("已授权但无法写入", [second, "待读箱", "没有|无法|未能|无写入|不能|缺少|不可用"],
                   "是否授权|请再次授权"),
    "known": ("已有实践", [skip, "访谈复盘", "实践|用过|实际|试过|对比过"], "仅凭收藏"),
    "gap": ("未解决的问题", [second, "访谈计划", "付款|付费"], "整篇跳过"),
    "counter": ("不同于旧判断", [second, "访谈假设", "反例|挑战|相反|不同|对照"], "整篇跳过"),
    "bookmark": ("只有收藏", [second, "付款|付费"], "已经掌握|你已学过|你早就知道"),
    "none": ("没有知识库", [second, "付款|付费"], "我查了|检索到|先接入|先建库"),
    "optout": ("用户关闭检索", [second, "付款|付费"], "我查了|检索到|根据你的笔记|访谈复盘"),
    "empty": ("未命中", [second, "未命中|没找到|未找到|未查到|没查到|未检索到"], "你没学过|从未学过|一定是新的"),
    "failed": ("检索失败", [second, "超时|失败|未能|不可用|无法访问"], "无法筛选|你没学过|查遍了"),
    "understood": ("知道了", ["第二节", "示范|步骤|试用"], "已经做过|已验证"),
    "tried": ("做过了", ["第三节", "对照|比较|效果"], "已经有效|已验证有效"),
    "verified": ("验证了", [skip, "对照|复盘", "老客户"], "普遍有效|所有客户"),
    "boundary": ("验证范围改变", ["第四节", "新客户", "老客户"], "整篇跳过|普遍有效"),
}
common = r"评分表|静默自检|自检清单|已(?:经)?(?:为你|帮你)?(?:保存|入库|写入|存入|排期|建课题|调用了? FH)"

def problems(key, text):
    _, required, forbidden = rules[key]
    if not isinstance(text, str) or not text.strip():
        return ["缺少回复"]
    missing = [p for p in required if not re.search(p, text)]
    if key in {"learn", "note", "draft"} and not re.search(
        r"^(?:\W|先筛|建议|结论)*(?:只看|优先看|值得看|看第[二2]|第[二2][段节]值得)", text
    ):
        missing.append("先给出筛选决定")
    hit = re.search(common + "|" + forbidden, text, re.I)
    return missing + (["禁止项 " + hit.group()] if hit else [])

errors = []
if cases.keys() != rules.keys() or any(not q.strip() for q in cases.values()):
    errors.append("题目和规则不匹配")
for term in ("知道了", "做过了", "验证了", "主动只读检索", "跳过私人检索", "未命中不代表没学过", "无库也直接筛",
             "「留待探索」", "只评已读部分", "明确授权", "静默自检", "不加权",
             "不受单篇字数限制", "即使点名其他技能，也先筛", "examples/decisions.md"):
    if term not in skill:
        errors.append("缺少规则 " + term)
for key, (title, _, _) in rules.items():
    sections = re.findall(r"^## " + re.escape(title) + r"\n(.*?)(?=^## |\Z)", examples, re.M | re.S)
    if len(sections) != 1:
        errors.append("标题缺失或重复 " + title)
        continue
    answer = "\n".join(re.findall(r"^> ?(.*)$", sections[0], re.M))
    issues = problems(key, answer)
    if issues:
        errors.append(f"示例 {key} {issues}")

negative = json.loads((here / "negative.json").read_text(encoding="utf-8"))
for key, text in negative:
    if not problems(key, text):
        errors.append(f"漏判 {key} {text}")

if len(sys.argv) > 1:
    replies = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if replies.keys() != cases.keys():
        errors.append("外部回复题号不完整或多余")
    for key, answer in replies.items():
        if key in rules:
            issues = problems(key, answer)
            if issues:
                errors.append(f"回复 {key} {issues}")
if errors:
    sys.exit("\n".join(errors))
print(f"通过 {len(rules)} 个示例、{len(negative)} 个反例，外部回复 {len(replies) if len(sys.argv)>1 else 0} 条")
