# -*- coding: utf-8 -*-
"""下载 BGE 与 Qwen 到 models/。需要网络，模型不进入版本库。"""
import os, urllib.request
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
MODELS=BASE/'models'; MODELS.mkdir(exist_ok=True)
os.environ.setdefault('HF_ENDPOINT','https://hf-mirror.com')
os.environ.setdefault('HF_HUB_DISABLE_XET','1')
os.environ.setdefault('HF_HUB_DISABLE_SYMLINKS_WARNING','1')

def download(url, dest, timeout=1800):
    dest=Path(dest); dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists() and dest.stat().st_size>0:
        print('exists',dest); return
    print('download',url,'->',dest)
    with urllib.request.urlopen(url,timeout=timeout) as r, dest.open('wb') as f:
        while True:
            chunk=r.read(1024*1024)
            if not chunk: break
            f.write(chunk)
    print('done',dest,dest.stat().st_size)

def main():
    try:
        from huggingface_hub import snapshot_download
        print('BGE: snapshot_download BAAI/bge-small-zh-v1.5')
        snapshot_download('BAAI/bge-small-zh-v1.5', cache_dir=str(MODELS))
    except Exception as e:
        print('BGE download failed; try manual download:',e)
    qdir=MODELS/'Qwen2.5-0.5B-Instruct'
    base='https://www.modelscope.cn/models/Qwen/Qwen2.5-0.5B-Instruct/resolve/master/'
    for fn in ['config.json','generation_config.json','tokenizer_config.json','tokenizer.json','vocab.json','merges.txt','model.safetensors']:
        try:
            download(base+fn, qdir/fn)
        except Exception as e:
            print('failed',fn,e)
    print('Models ready under',MODELS)

if __name__=='__main__':
    main()
