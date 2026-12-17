# -*- coding: utf-8 -*-
"""项目配置。"""
from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
OUTPUTS = BASE / "outputs"
MODELS = BASE / "models"
EMBED_MODEL = "BAAI/bge-small-zh-v1.5"
LLM_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
EMBED_CACHE = MODELS / "bge-small-zh-v1.5"
LLM_CACHE = MODELS / "Qwen2.5-0.5B-Instruct"
RANDOM_SEED = 42
