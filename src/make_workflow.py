# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
plt.rcParams['font.sans-serif']=['Microsoft YaHei']; plt.rcParams['axes.unicode_minus']=False
fig,ax=plt.subplots(figsize=(14,5.8),dpi=220)
ax.set_xlim(0,100); ax.set_ylim(0,100); ax.axis('off')
NAVY='#17324D'; TEAL='#2A7F7D'; SAND='#C9A66B'; INK='#263238'
def box(x,y,w,h,title,sub,fc,ec):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=1.0',fc=fc,ec=ec,lw=1.2,zorder=2))
    ax.text(x+w/2,y+h*0.64,title,ha='center',va='center',fontsize=13.5,color=INK,fontweight='bold',zorder=3)
    ax.text(x+w/2,y+h*0.27,sub,ha='center',va='center',fontsize=8.6,color='#51606A',zorder=3)
def arrow(x1,y1,x2,y2):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=14,color=TEAL,lw=1.6,zorder=4))
ax.text(50,91,'从数据到可验证的家乡美食地图：五段闭环',ha='center',va='center',fontsize=17,color=NAVY,fontweight='bold')
boxes=[
 (2,50,17.2,30,'采集 · 清洗 · 核验','高德榜单 / 携程 / 官方资料\n去重 / 范围校验 / 待电话复核','#E7F0EC',TEAL),
 (21.7,50,17.2,30,'门店语料 · 向量','口味 / 招牌 / 风土 / 场景\nBGE-small-zh-v1.5','#E7F0EC',TEAL),
 (41.4,50,17.2,30,'画像 · 排序','Qwen 画像解析\n向量 + BM25 + 规则 + MMR','#E6ECF2','#5B7692'),
 (61.1,50,17.2,30,'地图 · 文化','高德瓦片 / 点位 / 路线\n四味卡 / 路线叙事','#E7F0EC',TEAL),
 (80.8,50,17.2,30,'评估 · 审计','7 方法 × 3 画像\nLLM-only vs RAG','#F3E8D5',SAND),
]
for b in boxes: box(*b)
for x in [19.3,39.0,58.7,78.4]: arrow(x,65,x+2.3,65)
# bottom repo
ax.add_patch(FancyBboxPatch((18,7),64,23,boxstyle='round,pad=0,rounding_size=1.0',fc='#FFFFFF',ec='#B7C4CB',lw=1.2,zorder=2))
ax.text(50,22,'开源仓库',ha='center',va='center',fontsize=15,color=NAVY,fontweight='bold',zorder=3)
ax.text(50,14,'README / 数据卡 / 推荐代码 / 地图 HTML / 对照实验 / 参考文献 / CC-BY-NC 数据许可',ha='center',va='center',fontsize=9,color='#51606A',zorder=3)
# connector from last box to repo
ax.plot([89.4,89.4,50,50],[50,38,38,30],color='#B7C4CB',lw=1.2,ls=(0,(4,3)),zorder=1)
ax.add_patch(FancyArrowPatch((50,36),(50,30.2),arrowstyle='-|>',mutation_scale=13,color='#7C8B94',lw=1.2,zorder=4))
fig.subplots_adjust(0,0,1,1)
fig.savefig('outputs/figures/fig_workflow.png',dpi=220,facecolor='white',bbox_inches='tight',pad_inches=0.06)
print('done')
