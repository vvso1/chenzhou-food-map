# -*- coding: utf-8 -*-
"""本地开源向量模型：BAAI/bge-small-zh-v1.5。"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from .config import DATA, OUTPUTS, MODELS, EMBED_MODEL

_QUERY_PREFIX = "为这个句子生成表示以用于检索相关文章："
_MODEL_CACHE = None

def get_model():
    global _MODEL_CACHE
    if _MODEL_CACHE is not None:
        return _MODEL_CACHE
    snapshot_root = MODELS / "models--BAAI--bge-small-zh-v1.5" / "snapshots"
    if snapshot_root.exists():
        snaps = sorted(snapshot_root.iterdir())
        if snaps:
            _MODEL_CACHE = SentenceTransformer(str(snaps[0]), local_files_only=True)
            return _MODEL_CACHE
    _MODEL_CACHE = SentenceTransformer(EMBED_MODEL, cache_folder=str(MODELS))
    return _MODEL_CACHE

def encode_texts(texts, model=None, is_query=False):
    model = model or get_model()
    if is_query:
        texts = [_QUERY_PREFIX + t for t in texts]
    emb = model.encode(texts, normalize_embeddings=True, show_progress_bar=False, convert_to_numpy=True)
    return emb.astype("float32")

def build_embeddings(force=False):
    cache = OUTPUTS / "embeddings" / "shop_embeddings.npy"
    ids_path = OUTPUTS / "embeddings" / "shop_ids.json"
    meta_path = OUTPUTS / "embeddings" / "embedding_meta.json"
    if cache.exists() and ids_path.exists() and not force:
        ids = json.loads(ids_path.read_text(encoding="utf-8"))
        return ids, np.load(cache), json.loads(meta_path.read_text(encoding="utf-8"))
    df = pd.read_csv(DATA / "shops_clean.csv")
    model = get_model()
    emb = encode_texts(df["search_document"].tolist(), model=model, is_query=False)
    ids = df["shop_id"].tolist()
    np.save(cache, emb)
    ids_path.write_text(json.dumps(ids, ensure_ascii=False, indent=2), encoding="utf-8")
    meta = {"model": EMBED_MODEL, "dim": int(emb.shape[1]), "docs": int(emb.shape[0]),
            "normalized": True, "query_prefix": _QUERY_PREFIX}
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return ids, emb, meta

if __name__ == "__main__":
    ids, emb, meta = build_embeddings(force=True)
    print(meta, len(ids))
