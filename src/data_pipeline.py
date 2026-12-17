# -*- coding: utf-8 -*-
"""数据清洗与校验：只保留公开商家信息，不包含个人评论者信息。"""
import csv, json, math
from pathlib import Path
import pandas as pd
from .config import DATA, OUTPUTS

def _in_chenzhou(lng, lat):
    return 112.4 <= float(lng) <= 113.4 and 25.1 <= float(lat) <= 26.1

def clean():
    raw = pd.read_csv(DATA / "shops_raw.csv")
    n0 = len(raw)
    raw = raw.drop_duplicates(subset=["name", "address"], keep="first").copy()
    raw["avg_price"] = pd.to_numeric(raw["avg_price"], errors="coerce")
    raw["rating"] = pd.to_numeric(raw["rating"], errors="coerce")
    raw = raw[(raw["avg_price"].between(5, 200)) & (raw["rating"].between(3, 5))].copy()
    raw = raw[raw.apply(lambda r: _in_chenzhou(r["coord_lng"], r["coord_lat"]), axis=1)].copy()
    raw["taste_tags"] = raw["taste_tags"].fillna("").astype(str).str.strip()
    raw["search_document"] = raw.apply(lambda r: (
        f"{r['name']}；类别：{r['category']}；地区：{r['district']}；口味：{r['taste_tags'].replace('|','、')}；"
        f"招牌：{r['signature_dishes']}；风土：{r['local_context']}；场景：{r['scene_tags']}；人均：{int(r['avg_price'])}元"
    ), axis=1)
    # 隐私最小化：删除任何可能的评论者字段（若上游后续增加）
    drop_cols = [c for c in raw.columns if c.lower() in {"reviewer", "user_name", "avatar", "phone", "contact"}]
    raw = raw.drop(columns=drop_cols, errors="ignore")
    raw["manual_verified"] = raw["manual_verified"].astype(str).str.upper().eq("TRUE")
    raw["verification_status"] = raw["verification_status"].fillna("待人工复核")
    raw = raw.sort_values("shop_id").reset_index(drop=True)
    raw.to_csv(DATA / "shops_clean.csv", index=False, encoding="utf-8-sig")
    with (DATA / "shops.jsonl").open("w", encoding="utf-8") as f:
        for rec in raw.to_dict(orient="records"):
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    # 核验清单：保留电话（仅公开商家电话），供作者逐条确认
    log = raw[["shop_id","name","address","avg_price","source_platform","source_url","source_phone","verification_status"]].copy()
    log["required_action"] = "电话或到店确认地址/营业状态/人均；确认后把 manual_verified 改为 TRUE"
    log.to_csv(DATA / "verification_log.csv", index=False, encoding="utf-8-sig")
    report = {
        "raw_rows": int(n0), "clean_rows": int(len(raw)), "duplicates_removed": int(n0-len(raw)),
        "price_min": int(raw.avg_price.min()), "price_max": int(raw.avg_price.max()),
        "districts": raw.district.value_counts().to_dict(),
        "categories": raw.category.value_counts().to_dict(),
        "manual_verified": int(raw.manual_verified.sum()),
        "note": "地址、价格为公开平台页面字段；电话/到店复核前不视为人工确认。"
    }
    (DATA / "cleaning_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return raw, report

if __name__ == "__main__":
    df, rep = clean()
    print(json.dumps(rep, ensure_ascii=False, indent=2))
