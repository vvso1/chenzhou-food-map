# -*- coding: utf-8 -*-
"""本地开源 LLM 封装：Qwen2.5-0.5B-Instruct。"""
import re
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from .config import LLM_MODEL, LLM_CACHE, MODELS

class LocalLLM:
    _instance = None
    def __init__(self, model_name=LLM_MODEL):
        source = str(LLM_CACHE) if (LLM_CACHE / "config.json").exists() else model_name
        self.tokenizer = AutoTokenizer.from_pretrained(source, cache_dir=str(MODELS), local_files_only=True)
        dtype = torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(source, cache_dir=str(MODELS), dtype=dtype, local_files_only=True)
        self.model.eval()
        self.model.to("cpu")
    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    def chat(self, user, system=None, max_new_tokens=160, temperature=None):
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": user})
        text = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = self.tokenizer([text], return_tensors="pt")
        with torch.inference_mode():
            out = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                pad_token_id=self.tokenizer.eos_token_id,
            )
        answer = self.tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        return answer.strip()
