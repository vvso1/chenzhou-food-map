# -*- coding: utf-8 -*-
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams['font.sans-serif']=['Microsoft YaHei']; plt.rcParams['axes.unicode_minus']=False
OUT='outputs/figures'
df=pd.read_csv('outputs/experiment_results.csv')
methods=['random','cheap','rating','embedding','bm25','hybrid','hybrid_mmr']
labels=['随机','低价','评分','BGE','BM25','混合','混合+MMR']
profiles=[('P1','鲜辣鱼粉控'),('P2','鲜汤微辣派'),('P3','腊味酸香寻根派')]
x=np.arange(len(methods)); w=0.26
fig,ax=plt.subplots(figsize=(10.5,5.2),dpi=220)
colors=['#2A7F7D','#C9A66B','#7A5C8E']
for j,(pid,pname) in enumerate(profiles):
    vals=[]
    for m in methods:
        row=df[(df.profile_id==pid)&(df.method==m)]
        vals.append(float(row['ndcg@5'].mean()))
    ax.bar(x+(j-1)*w,vals,w,label=pname,color=colors[j],alpha=.92)
ax.set_xticks(x); ax.set_xticklabels(labels,fontsize=10)
ax.set_ylabel('nDCG@5'); ax.set_ylim(0,1.05)
ax.set_title('不同推荐方法的 nDCG@5 对照',fontsize=14,fontweight='bold',color='#17324D')
ax.legend(frameon=False,ncol=3,loc='upper left',fontsize=9)
ax.grid(axis='y',alpha=.25,ls='--')
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
fig.tight_layout(); fig.savefig(f'{OUT}/exp_ndcg.png',dpi=220,facecolor='white',bbox_inches='tight'); plt.close(fig)

# 幻觉对比
hs=json.load(open('outputs/hallucination_summary.json',encoding='utf-8'))
fig,ax=plt.subplots(figsize=(7.2,4.4),dpi=220)
names=['LLM-only','RAG']
acc=[hs['llm_only_accuracy'],hs['rag_accuracy']]
hal=[hs['llm_only_hallucination_rate'],hs['rag_hallucination_rate']]
ab=[hs['llm_only_abstention_rate'],hs['rag_abstention_rate']]
x=np.arange(2); w=.24
ax.bar(x-w,acc,w,label='正确',color='#2A7F7D')
ax.bar(x,hal,w,label='错误/幻觉',color='#B64232')
ax.bar(x+w,ab,w,label='拒答',color='#C9A66B')
for i in range(2):
    for off,v in [(-w,acc[i]),(0,hal[i]),(w,ab[i])]:
        ax.text(i+off,v+0.02,f'{v:.0%}',ha='center',fontsize=8)
ax.set_xticks(x); ax.set_xticklabels(names,fontsize=10); ax.set_ylim(0,1.05)
ax.set_title('事实问答：LLM-only 与 RAG 对比',fontsize=14,fontweight='bold',color='#17324D')
ax.legend(frameon=False,fontsize=9); ax.grid(axis='y',alpha=.25,ls='--')
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
fig.tight_layout(); fig.savefig(f'{OUT}/exp_hallucination.png',dpi=220,facecolor='white',bbox_inches='tight'); plt.close(fig)

# 数据概览
shops=pd.read_csv('data/shops_clean.csv')
def grp(c):
    if ('粉' in c) or ('早餐' in c): return '粉面早餐'
    if ('烧烤' in c) or ('夜宵' in c) or ('小龙虾' in c): return '烧烤/夜宵'
    return '湘菜/湖鲜'
shops['group']=shops.category.map(grp)
fig,ax=plt.subplots(figsize=(8.4,4.8),dpi=220)
colors={'湘菜/湖鲜':'#2A7F7D','粉面早餐':'#D97706','烧烤/夜宵':'#365A7A'}
for g in ['湘菜/湖鲜','粉面早餐','烧烤/夜宵']:
    sub=shops[shops.group==g]
    ax.scatter(sub.avg_price,sub.rating,s=80,color=colors[g],alpha=.9,edgecolor='white',linewidth=.8,label=g)
ax.set_xlabel('人均价格（元）'); ax.set_ylabel('平台评分')
ax.set_title('24家店铺：价格与评分分布',fontsize=14,fontweight='bold',color='#17324D')
ax.grid(alpha=.22,ls='--'); ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
ax.legend(frameon=False,fontsize=9,loc='lower right')
fig.tight_layout(); fig.savefig(f'{OUT}/data_overview.png',dpi=220,facecolor='white',bbox_inches='tight'); plt.close(fig)
print('charts done')
