# -*- coding: utf-8 -*-
"""对照实验：随机/评分/低价/BM25/向量/混合/混合+MMR。"""
import json, math
from pathlib import Path
import numpy as np
import pandas as pd
from .config import DATA, OUTPUTS
from .recommend import load_shops, load_profiles, rank

METHODS = ["random","rating","cheap","bm25","embedding","hybrid","hybrid_mmr"]
LABELS = {"random":"随机","rating":"评分排序","cheap":"低价排序","bm25":"BM25关键词",
          "embedding":"BGE向量","hybrid":"混合排序","hybrid_mmr":"混合+MMR"}

def dcg(rels):
    return sum((2**r - 1) / math.log2(i + 2) for i, r in enumerate(rels))

def metrics(indices, df, rel):
    rows = df.iloc[list(indices)]
    rs = [rel.get(sid, 0) for sid in rows.shop_id]
    ideal = sorted(rel.values(), reverse=True)[:len(rs)]
    ndcg = dcg(rs) / dcg(ideal) if dcg(ideal) else 0
    return {
        "ndcg@5": ndcg,
        "high_precision@5": sum(1 for x in rs if x == 2) / len(rs),
        "hit@3": 1.0 if any(x == 2 for x in rs[:3]) else 0.0,
        "avg_relevance@5": sum(rs) / len(rs),
        "avg_price": rows.avg_price.mean(),
        "avg_localness": rows.localness.mean(),
        "avg_hype_risk": rows.touristification_risk.mean(),
        "category_diversity": rows.category.nunique() / len(rows),
        "avg_rating": rows.rating.mean(),
    }

def main():
    shops = load_shops()
    profiles = load_profiles()
    labels = pd.read_csv(DATA / "relevance_labels.csv")
    all_rows = []
    top5 = {}
    for pid, profile in profiles.items():
        rel = dict(zip(labels[labels.profile_id == pid].shop_id, labels[labels.profile_id == pid].relevance))
        for method in METHODS:
            if method == "random":
                vals = []
                for seed in range(200):
                    rng = np.random.default_rng(seed)
                    idx = rng.choice(len(shops), size=5, replace=False)
                    vals.append(metrics(idx, shops, rel))
                m = {k: float(np.mean([v[k] for v in vals])) for k in vals[0]}
                m["ndcg@5_std"] = float(np.std([v["ndcg@5"] for v in vals]))
                top = [str(x) for x in np.random.default_rng(0).choice(shops.shop_id.values,5,replace=False)]
            else:
                recs = rank(profile, method, 5)
                idx = [shops.index[shops.shop_id == r["shop_id"]][0] for r in recs]
                m = metrics(idx, shops, rel)
                top = [r["shop_id"] for r in recs]
                top5[f"{pid}:{method}"] = recs
            m.update({"profile_id": pid, "profile_name": profile["name"], "method": method,
                      "method_name": LABELS[method], "top5": ",".join(top)})
            all_rows.append(m)
    df = pd.DataFrame(all_rows)
    order = ["profile_id","profile_name","method","method_name","ndcg@5","ndcg@5_std","high_precision@5",
             "hit@3","avg_relevance@5","avg_price","avg_localness","avg_hype_risk","category_diversity",
             "avg_rating","top5"]
    df = df[[c for c in order if c in df.columns]]
    df.to_csv(OUTPUTS / "experiment_results.csv", index=False, encoding="utf-8-sig")
    (OUTPUTS / "experiment_top5.json").write_text(json.dumps(top5, ensure_ascii=False, indent=2), encoding="utf-8")
    # markdown summary
    lines = ["# 对照实验结果\n", "标签为作者按画像逐条编码的 0/1/2 相关性；随机基线为200次抽样均值。\n"]
    for metric, label in [("ndcg@5","nDCG@5"),("high_precision@5","高相关命中率@5"),("avg_price","平均人均"),("avg_localness","平均本地性"),("avg_hype_risk","平均网红风险"),("category_diversity","品类多样性")]:
        piv = df.pivot_table(index="profile_name", columns="method_name", values=metric, aggfunc="mean")
        lines.append(f"## {label}\n")
        lines.append(piv.round(3).to_markdown())
        lines.append("")
    (OUTPUTS / "experiment_summary.md").write_text("\n".join(lines), encoding="utf-8")
    print(df[["profile_name","method_name","ndcg@5","high_precision@5","avg_price","avg_localness","avg_hype_risk"]].round(3).to_string(index=False))

if __name__ == "__main__":
    main()
