# -*- coding: utf-8 -*-
"""命令行入口：按预设画像或自由文本推荐。"""
import argparse, json
from .recommend import load_profiles, rank
from .profile_parser import parse_profile

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--profile", default="P1", help="P1/P2/P3")
    ap.add_argument("--text", default="", help="自由文本口味描述")
    ap.add_argument("--method", default="hybrid_mmr")
    ap.add_argument("--topk", type=int, default=5)
    args=ap.parse_args()
    if args.text:
        profile=parse_profile(args.text)
    else:
        profile=load_profiles()[args.profile]
    recs=rank(profile,args.method,args.topk)
    print(f"画像：{profile['name']}｜预算{profile['budget']}元｜辣度{profile['spice']}｜口味：{'、'.join(profile['taste_tags'])}")
    for i,r in enumerate(recs,1):
        print(f"{i}. {r['name']}｜{r['category']}｜人均{r['avg_price']}元｜评分{r['rating']}｜{r['explanation']}")

if __name__=='__main__':
    main()
