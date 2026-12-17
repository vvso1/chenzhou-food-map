# -*- coding: utf-8 -*-
"""一键运行核心流程（不包含抓取与报告）。"""
import subprocess, sys
STEPS=[
 ('清洗', [sys.executable,'-m','src.data_pipeline']),
 ('向量', [sys.executable,'-m','src.embedding']),
 ('推荐', [sys.executable,'-m','src.recommend']),
 ('对照实验', [sys.executable,'-m','src.evaluate']),
 ('幻觉审计', [sys.executable,'-m','src.hallucination_eval']),
 ('静态地图', [sys.executable,'-m','src.map_builder']),
 ('交互地图', [sys.executable,'-m','src.web_map']),
 ('文化卡', [sys.executable,'-m','src.culture_cards']),
 ('图表', [sys.executable,'-m','src.make_charts']),
 ('工作流图', [sys.executable,'-m','src.make_workflow']),
]
for name,cmd in STEPS:
    print('\n===',name,'===')
    r=subprocess.run(cmd)
    if r.returncode!=0:
        print('failed',name); sys.exit(r.returncode)
print('\nDone.')
