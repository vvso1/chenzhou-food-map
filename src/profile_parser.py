# -*- coding: utf-8 -*-
"""自由文本口味输入 -> 结构化画像。Qwen 抽取 + 规则补全。"""
import json, re
from .llm import LocalLLM

RULE_TAGS = {
    "鲜辣":["鲜辣","鲜","辣"], "香辣":["香辣","辣"], "腊味":["腊味","腊肉","腊香"],
    "酸香":["酸","酸香","酸菜"], "茶油":["茶油"], "鱼汤":["鱼汤","鱼粉","鱼"], "湖鲜":["湖鲜","东江湖","鱼"],
    "清淡":["清淡","清鲜","不辣","微辣"], "炭火":["炭火","烧烤","炭烤"], "血鸭":["血鸭"],
    "烧鸡公":["烧鸡公"], "坛子肉":["坛子肉"], "锅气":["锅气","家常"], "甜":["甜"],
}

def rule_tags(text):
    out=[]
    for tag, kws in RULE_TAGS.items():
        if any(k in text for k in kws):
            if tag not in out: out.append(tag)
    return out

def parse_profile(text, use_llm=True):
    tags = rule_tags(text)
    raw = ""
    data = {}
    if use_llm:
        prompt = ("把下面这段口味描述抽取为 JSON，字段为 taste_tags(字符串数组)、spice(0-3的数字)、budget(数字)、avoid(字符串数组)。"
                  "只输出 JSON，不要解释。描述：" + text)
        raw = LocalLLM.get().chat(prompt, system="你是严格的信息抽取器，只输出 JSON。", max_new_tokens=120)
        m = re.search(r"\{.*\}", raw, re.S)
        if m:
            try:
                data = json.loads(m.group(0))
            except Exception:
                data = {}
    # 规则补全
    llm_tags = data.get("taste_tags", []) if isinstance(data.get("taste_tags", []), list) else []
    merged = []
    for t in llm_tags + tags:
        if t and t not in merged:
            merged.append(t)
    try:
        budget = int(data.get("budget", 60))
    except Exception:
        budget = 60
    try:
        spice = float(data.get("spice", 2))
    except Exception:
        spice = 2
    prefs=[]; must=[]
    if "鱼粉" in text or "杀猪粉" in text:
        prefs += ["鱼粉/早餐","杀猪粉/早餐"]; must += ["鱼粉","杀猪粉"]
    if "血鸭" in text or "腊味" in text or "坛子肉" in text:
        prefs += ["老派郴州菜","湘菜","湘菜（临武）","郴州菜"]; must += ["血鸭","腊味","坛子肉"]
    if "烧鸡公" in text:
        prefs += ["烧鸡公"]; must += ["烧鸡公"]
    if "烧烤" in text or "炭火" in text:
        prefs += ["烧烤","夜宵湘菜"]; must += ["烧烤"]
    if "湖鲜" in text or "东江" in text or "鱼汤" in text:
        prefs += ["柴火鱼","湖鲜湘菜","农家菜"]; must += ["鱼汤","湖鲜","鱼"]
    if not prefs:
        prefs = ["湘菜","鱼粉/早餐","烧烤"]
    return {
        "id": "P_CUSTOM", "name": "自定义画像", "free_text": text,
        "taste_tags": merged or tags, "spice": max(0,min(3,spice)), "budget": budget,
        "localness_weight": 0.7, "anti_hype": 0.7, "adventure": 0.5,
        "category_preferences": list(dict.fromkeys(prefs)), "must_try": list(dict.fromkeys(must)),
        "llm_raw": raw,
    }
