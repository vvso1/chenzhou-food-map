# -*- coding: utf-8 -*-
"""个性化口味推荐：BGE 向量 + 口味/辣度/预算/性价比/本地性/反网红 + MMR 多样性。"""
import json, math, re
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
from .config import DATA, OUTPUTS, RANDOM_SEED
from .embedding import encode_texts

TAG_SYNONYMS = {
    "鲜辣": ["鲜辣", "香辣", "辣", "鱼汤", "鲜"],
    "茶油": ["茶油", "鱼汤", "鲜"],
    "鱼汤": ["鱼汤", "鲜", "鲜甜", "汤鲜"],
    "香辣": ["香辣", "鲜辣", "辣", "重口", "锅气"],
    "炭火": ["炭火", "炭烤", "烧烤", "夜宵", "市井"],
    "鲜甜": ["鲜甜", "鲜", "汤鲜", "湖鲜", "清淡"],
    "汤鲜": ["汤鲜", "鱼汤", "鲜甜", "鲜"],
    "湖鲜": ["湖鲜", "鲜甜", "鱼", "柴火鱼"],
    "微辣": ["微辣", "鲜辣", "香辣", "清淡"],
    "清淡": ["清淡", "鲜甜", "汤鲜", "鲜"],
    "腊味": ["腊味", "腊香", "血鸭", "坛子肉"],
    "酸香": ["酸香", "酸", "酸菜"],
    "血鸭": ["血鸭", "鸭"],
    "坛子肉": ["坛子肉", "腊味"],
    "锅气": ["锅气", "家常", "香辣"],
}

def load_shops():
    return pd.read_csv(DATA / "shops_clean.csv")

def load_profiles():
    return {p["id"]: p for p in json.loads((DATA / "profiles.json").read_text(encoding="utf-8"))["profiles"]}

def tokenize(text):
    text = str(text)
    chars = re.findall(r"[\u4e00-\u9fff]", text)
    words = re.findall(r"[A-Za-z0-9]+", text)
    bigrams = ["".join(chars[i:i+2]) for i in range(len(chars)-1)]
    return chars + words + bigrams

class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.tokens = [tokenize(d) for d in docs]
        self.N = len(self.tokens)
        self.avgdl = sum(len(t) for t in self.tokens) / max(1, self.N)
        self.df = Counter()
        for t in self.tokens:
            for w in set(t): self.df[w] += 1
    def score(self, query, docs):
        q = tokenize(query); out = []
        for t in self.tokens:
            tf = Counter(t); dl = len(t); s = 0.0
            for w in q:
                if w not in tf: continue
                idf = math.log(1 + (self.N - self.df.get(w, 0) + 0.5) / (self.df.get(w, 0) + 0.5))
                f = tf[w]
                s += idf * (f * (self.k1 + 1)) / (f + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
            out.append(s)
        return np.array(out, dtype=float)

def profile_query(profile):
    tags = profile.get("taste_tags", [])
    return f"{profile.get('free_text','')} 口味偏好：{'、'.join(tags)}；预算：{profile.get('budget',60)}元。"

def category_match(profile_cats, shop_cat):
    shop_cat = str(shop_cat)
    for c in profile_cats:
        if c == shop_cat or c in shop_cat:
            return 1.0
    return 0.0

def tag_match(profile_tags, shop_tags):
    st = set(str(shop_tags).split("|"))
    hits = 0
    for tag in profile_tags:
        syns = set(TAG_SYNONYMS.get(tag, [tag]))
        if st & syns or any(any(k in s for k in syns) for s in st):
            hits += 1
    return hits / max(1, len(profile_tags))

def _value_series(shops):
    quality = shops["rating"].astype(float) / 5.0
    price_factor = np.minimum(1.0, 50.0 / shops["avg_price"].astype(float))
    raw = 0.6 * quality + 0.4 * price_factor
    return (raw - raw.min()) / max(1e-9, raw.max() - raw.min())

def anchor_match(must_try, row):
    text = f"{row.get('name','')} {row.get('taste_tags','')} {row.get('signature_dishes','')} {row.get('local_context','')} {row.get('category','')}"
    hits = sum(1 for k in must_try if k in text)
    return min(1.0, 0.7 * hits)

def components(profile, shops, shop_emb, query_emb, docs, bm25=None):
    sim = shop_emb @ query_emb
    tag = np.array([tag_match(profile.get("taste_tags", []), t) for t in shops["taste_tags"]])
    spice = 1 - np.abs(shops["spice_level"].astype(float) - float(profile.get("spice", 2))) / 3.0
    budget = np.where(shops["avg_price"].astype(float) <= float(profile.get("budget", 60)), 1.0,
                      np.exp(-(shops["avg_price"].astype(float) - float(profile.get("budget", 60))) / 20.0))
    value = _value_series(shops).values
    local = shops["localness"].astype(float) / 5.0
    anti_hype = 1 - (shops["touristification_risk"].astype(float) - 1) / 4.0
    rating = shops["rating"].astype(float) / 5.0
    cats = shops["category"].astype(str).tolist()
    cat = np.array([category_match(profile.get("category_preferences", []), c) for c in cats])
    anchor = np.array([anchor_match(profile.get("must_try", []), r) for _, r in shops.iterrows()])
    bm = bm25.score(profile_query(profile), docs) if bm25 is not None else np.zeros(len(shops))
    bm = bm / max(1e-9, bm.max()) if bm.max() > 0 else bm
    return {"embedding": sim, "tag": tag, "spice": spice, "budget": budget, "value": value,
            "localness": local, "anti_hype": anti_hype, "rating": rating, "category": cat,
            "anchor": anchor, "bm25": bm}

def hybrid_score(profile, comp):
    wl = float(profile.get("localness_weight", 0.6))
    wh = float(profile.get("anti_hype", 0.5))
    return (0.25 * comp["embedding"] + 0.18 * comp["bm25"] + 0.15 * comp["tag"] +
            0.10 * comp["category"] + 0.06 * comp["anchor"] + 0.08 * comp["spice"] +
            0.06 * comp["budget"] + 0.05 * comp["value"] + 0.03 * wl * comp["localness"] +
            0.02 * wh * comp["anti_hype"] + 0.02 * comp["rating"])

def mmr_select(scores, shop_emb, k=5, lam=0.88):
    selected = []
    candidates = list(range(len(scores)))
    while candidates and len(selected) < k:
        best, best_val = None, -1e9
        for i in candidates:
            if not selected:
                val = scores[i]
            else:
                val = lam * scores[i] - (1 - lam) * max(float(shop_emb[i] @ shop_emb[j]) for j in selected)
            if val > best_val:
                best, best_val = i, val
        selected.append(best)
        candidates.remove(best)
    return selected

def rank(profile, method="hybrid_mmr", top_k=5, force_recompute=False):
    shops = load_shops()
    docs = shops["search_document"].tolist()
    ids = shops["shop_id"].tolist()
    cache = OUTPUTS / "embeddings" / "shop_embeddings.npy"
    if cache.exists() and not force_recompute:
        shop_emb = np.load(cache)
    else:
        shop_emb = encode_texts(docs)
    query = profile_query(profile)
    q_emb = encode_texts([query], is_query=True)[0]
    bm25 = BM25(docs)
    comp = components(profile, shops, shop_emb, q_emb, docs, bm25)
    if method == "random":
        idx = list(np.random.default_rng(RANDOM_SEED).permutation(len(shops))[:top_k])
    elif method == "rating":
        idx = list(np.argsort(-shops["rating"].astype(float).values)[:top_k])
    elif method == "cheap":
        idx = list(np.lexsort((shops["rating"].astype(float).values, shops["avg_price"].astype(float).values))[:top_k])
    elif method == "bm25":
        idx = list(np.argsort(-comp["bm25"])[:top_k])
    elif method == "embedding":
        idx = list(np.argsort(-comp["embedding"])[:top_k])
    elif method == "hybrid":
        tscores = hybrid_score(profile, comp)
        idx = list(np.argsort(-tscores)[:top_k])
    elif method == "hybrid_mmr":
        tscores = hybrid_score(profile, comp)
        idx = mmr_select(tscores, shop_emb, k=top_k)
    else:
        raise ValueError(method)
    final = hybrid_score(profile, comp)
    return [{
        "shop_id": ids[i], "name": shops.iloc[i]["name"], "category": shops.iloc[i]["category"],
        "avg_price": int(shops.iloc[i]["avg_price"]), "rating": float(shops.iloc[i]["rating"]),
        "taste_tags": shops.iloc[i]["taste_tags"], "localness": int(shops.iloc[i]["localness"]),
        "touristification_risk": int(shops.iloc[i]["touristification_risk"]),
        "score": round(float(final[i]), 4),
        "components": {k: round(float(v[i]), 4) for k, v in comp.items()},
        "explanation": explain(profile, comp, i),
    } for i in idx]

def explain(profile, comp, i):
    hits = [t for t in profile.get("taste_tags", []) if tag_match([t], ["|".join([])]) is not None]
    return (f"口味匹配 {comp['tag'][i]:.0%}；辣度适配 {comp['spice'][i]:.0%}；"
            f"预算适配 {comp['budget'][i]:.0%}；本地性 {comp['localness'][i]:.0%}；"
            f"反网红 {comp['anti_hype'][i]:.0%}；性价比 {comp['value'][i]:.0%}。")

def demo():
    profiles = load_profiles()
    out = {}
    for pid, p in profiles.items():
        out[pid] = {"profile": p, "results": {}}
        for method in ["random","rating","cheap","bm25","embedding","hybrid","hybrid_mmr"]:
            out[pid]["results"][method] = rank(p, method, 5)
    (OUTPUTS / "recommendations.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    lines=[]
    for pid, p in profiles.items():
        lines.append(f"# {p['name']} ({pid})\n\n> {p['free_text']}\n")
        for method in ["rating","embedding","hybrid","hybrid_mmr"]:
            lines.append(f"## {method}\n")
            for k, r in enumerate(out[pid]["results"][method],1):
                lines.append(f"{k}. **{r['name']}**｜{r['category']}｜人均¥{r['avg_price']}｜评分{r['rating']}｜{r['taste_tags']}｜{r['explanation']}\n")
            lines.append("")
    (OUTPUTS / "recommendations.md").write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUTPUTS / "recommendations.json")
    for pid, p in profiles.items():
        print(pid, p["name"])
        for k, r in enumerate(out[pid]["results"]["hybrid_mmr"],1):
            print(" ", k, r["name"], r["avg_price"], r["score"])

if __name__ == "__main__":
    demo()
