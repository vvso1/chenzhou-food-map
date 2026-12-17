# -*- coding: utf-8 -*-
"""小规模幻觉审计：LLM-only 与 RAG 两种回答方式的事实命中率。"""
import json, re
from pathlib import Path
import pandas as pd
from .config import DATA, OUTPUTS
from .llm import LocalLLM
from .recommend import BM25

QUESTIONS = [
 ("CZ001","price","稻谷熟了(龙泉名邸店)的人均消费是多少？","58",["58"]),
 ("CZ022","address","白露塘杀猪粉(冲口路店)的地址在哪里？","五岭大道27-18号",["五岭大道"]),
 ("CZ007","signature","东江湖华兰家柴火鱼的招牌菜是什么？","回头鱼/柴火鱼",["回头鱼"]),
 ("CZ008","shop","临武血鸭在哪个店能吃到？","陈厨老味·老派郴州菜(临武店)",["陈厨"]),
 ("CZ021","price","郴州人鱼粉王(苏园路店)的人均消费是多少？","7",["7元","7块","7"]),
 ("CZ006","address","高子烧鸡公(五里堆路店)的地址在哪里？","五里堆路11号",["五里堆路11号"]),
 ("CZ023","price","万家乐烧鸡公(五里堆路店)的人均消费是多少？","66",["66"]),
 ("CZ012","signature","阿泉烧烤的招牌菜有哪些？","坑山螺、牛肉串、烤脑花、炒粉",["坑山螺","牛肉串","烤脑花"]),
 ("CZ024","address","来家·郴州菜在哪家商场？","友阿国际广场",["友阿"]),
 ("CZ004","district","湘味如意里在哪个县？","临武县",["临武"]),
 ("CZ009","district","东乡土菜馆在哪个市？","资兴市",["资兴"]),
 ("CZ016","price","合作社烧烤铺的人均消费是多少？","66",["66"]),
 ("CZ021","phone","郴州人鱼粉王(苏园路店)的电话是多少？","+8615886546469",["15886546469"]),
 ("CZ022","rating","白露塘杀猪粉(冲口路店)的评分是多少？","4.0",["4.0","4分"]),
]

def normalize(s):
    return str(s).replace(" ", "").replace("，", ",").replace("。", "")

def is_correct(answer, keywords):
    a = normalize(answer)
    return any(normalize(k) in a for k in keywords)

def main():
    shops = pd.read_csv(DATA / "shops_clean.csv")
    docs = shops["search_document"].tolist()
    bm25 = BM25(docs)
    llm = LocalLLM.get()
    rows = []
    for sid, typ, q, truth, kws in QUESTIONS:
        ctx = shops[shops.shop_id == sid]
        # 检索相关店铺，给出 3 条资料
        scores = bm25.score(q, docs)
        top_idx = list(scores.argsort()[::-1][:3])
        exact_idx = shops.index[shops.shop_id == sid].tolist()
        ordered = exact_idx + [i for i in top_idx if i not in exact_idx]
        context_rows = shops.iloc[ordered[:3]]
        lines=[]
        for _, r in context_rows.iterrows():
            phone = "" if pd.isna(r.get("source_phone", "")) else str(r.get("source_phone", ""))
            lines.append(f"店名：{r['name']}；地址：{r['address']}；人均：{r['avg_price']}元；评分：{r['rating']}；"
                         f"招牌：{r['signature_dishes']}；口味：{r['taste_tags']}；地区：{r['district']}；电话：{phone or '未提供'}")
        ctx_text = "\n".join(lines)
        prompt_rag = ("资料：\n" + ctx_text + "\n\n请只根据资料回答，问题：" + q + " 如果资料没有答案，回答“不知道”。")
        prompt_plain = "请直接回答这个问题，不知道就回答不知道，不要编造：" + q
        ans_plain = llm.chat(prompt_plain, system="你是郴州美食助手，回答要简短。", max_new_tokens=80)
        ans_rag = llm.chat(prompt_rag, system="你是郴州美食助手。只能根据给定资料回答，禁止添加资料外的地址、价格、电话和店名。", max_new_tokens=80)
        rows.append({
            "shop_id": sid, "type": typ, "question": q, "ground_truth": truth,
            "llm_only": ans_plain, "rag": ans_rag,
            "llm_only_correct": is_correct(ans_plain, kws),
            "rag_correct": is_correct(ans_rag, kws),
            "llm_only_abstain": ("不知道" in ans_plain or "无法" in ans_plain),
            "rag_abstain": ("不知道" in ans_rag or "无法" in ans_rag),
        })
    df = pd.DataFrame(rows)
    df.to_csv(OUTPUTS / "hallucination_results.csv", index=False, encoding="utf-8-sig")
    n = len(df)
    summary = {
        "n": n,
        "llm_only_accuracy": float(df.llm_only_correct.mean()),
        "rag_accuracy": float(df.rag_correct.mean()),
        "llm_only_hallucination_rate": float((~df.llm_only_correct & ~df.llm_only_abstain).mean()),
        "rag_hallucination_rate": float((~df.rag_correct & ~df.rag_abstain).mean()),
        "llm_only_abstention_rate": float(df.llm_only_abstain.mean()),
        "rag_abstention_rate": float(df.rag_abstain.mean()),
    }
    (OUTPUTS / "hallucination_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    lines=["# 幻觉审计结果\n", f"问题数：{n}\n", f"- LLM-only 正确率：{summary['llm_only_accuracy']:.1%}；拒答率：{summary['llm_only_abstention_rate']:.1%}；错误/幻觉率：{summary['llm_only_hallucination_rate']:.1%}\n",
           f"- RAG 正确率：{summary['rag_accuracy']:.1%}；拒答率：{summary['rag_abstention_rate']:.1%}；错误/幻觉率：{summary['rag_hallucination_rate']:.1%}\n"]
    for _, r in df.iterrows():
        lines.append(f"\n## {r['question']}\n- 标准答案：{r['ground_truth']}\n- LLM-only：{r['llm_only']}\n- RAG：{r['rag']}\n- 判定：LLM-only={'正确' if r['llm_only_correct'] else ('拒答' if r['llm_only_abstain'] else '错误')}；RAG={'正确' if r['rag_correct'] else ('拒答' if r['rag_abstain'] else '错误')}\n")
    (OUTPUTS / "hallucination_report.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
