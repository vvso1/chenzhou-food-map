# -*- coding: utf-8 -*-
"""用本地 Qwen + 结构化资料生成路线人文介绍草稿（展示 0.5B 的生成局限）。"""
import json
from pathlib import Path
import pandas as pd
from .config import DATA, OUTPUTS
from .llm import LocalLLM

def main():
    shops=pd.read_csv(DATA/'shops_clean.csv').set_index('shop_id')
    routes=json.loads((DATA/'routes.json').read_text(encoding='utf-8'))['routes']
    llm=LocalLLM.get()
    out=[]
    for r in routes:
        facts=[]
        for st in r['stops']:
            if st['type']=='food':
                s=shops.loc[st['shop_id']]
                facts.append(f"{st['time']}，{st['name']}（{s.category}，人均{s.avg_price}元）：招牌{s.signature_dishes}；{s.local_context}")
            else:
                facts.append(f"{st['time']}，{st['name']}：{st['note']}")
        prompt=("请根据下面的行程资料，写一段约120字的路线介绍。要求：只使用资料中的事实，不添加地址、价格或店名；"
                "语气像本地人带朋友，强调风土和吃法，不要用“必吃榜”“网红打卡”等营销词；最后给一句实用提示。\n\n资料：\n"+"\n".join(facts))
        text=llm.chat(prompt, system="你是郴州本地美食向导，写作克制、具体，不编造资料之外的事实。", max_new_tokens=180)
        out.append({'route_id':r['id'],'name':r['name'],'theme':r['theme'],'text':text})
        print(r['id'], text)
    (OUTPUTS/'llm_baseline_culture.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=["# 路线人文介绍（Qwen2.5-0.5B-Instruct, RAG）\n"]
    for x in out:
        lines.append(f"## {x['name']}\n\n{x['text']}\n")
    (OUTPUTS/'llm_baseline_culture.md').write_text("\n".join(lines),encoding='utf-8')

if __name__=='__main__':
    main()
