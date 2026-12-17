# -*- coding: utf-8 -*-
import pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams['font.sans-serif']=['Microsoft YaHei']; plt.rcParams['axes.unicode_minus']=False
sp=pd.read_csv('data/specialties.csv').set_index('id')
cards=[
 ('SP01','粉','栖凤渡鱼粉','鱼汤 · 茶油 · 鲜辣','#F1E3C8','#8C5B2E'),
 ('SP03','鱼','东江鱼','冷水湖鱼 · 清鲜回甘','#DCE9E3','#2A6E63'),
 ('SP04','鸭','临武鸭','腊香 · 紧实 · 湘南腊味','#E7D9C4','#7B4B32'),
 ('SP05','血','桂阳血鸭','鸭血 · 鲜辣 · 重油抱芡','#EAD3CA','#8A3D2E'),
]
short={
 'SP01':'鱼汤、茶油和红椒，\n是郴州早餐的鲜辣记忆。',
 'SP03':'东江湖的冷水鱼，\n鲜甜，是柴火鱼和鱼粉的底色。',
 'SP04':'临武麻鸭腊制后，\n腊香紧实，是湘南腊味代表。',
 'SP05':'鸭血与鸭肉同炒，\n鲜辣浓稠，下饭佐酒。',
}
fig,axes=plt.subplots(2,2,figsize=(12,9),dpi=220)
for ax,(sid,ch,name,flavor,bg,fg) in zip(axes.flat,cards):
    ax.set_xlim(0,100); ax.set_ylim(0,100); ax.axis('off')
    ax.add_patch(FancyBboxPatch((3,4),94,92,boxstyle='round,pad=0,rounding_size=4',fc=bg,ec='none'))
    # 大字符装饰
    ax.text(74,58,ch,ha='center',va='center',fontsize=104,color=fg,alpha=0.16,fontweight='bold')
    ax.text(9,84,name,ha='left',va='center',fontsize=22,color=fg,fontweight='bold')
    ax.text(9,72,sp.loc[sid,'region'],ha='left',va='center',fontsize=10.5,color='#51606A')
    ax.text(9,58,flavor,ha='left',va='center',fontsize=12.5,color=fg)
    ax.text(9,45,sp.loc[sid,'type'],ha='left',va='center',fontsize=10,color='#51606A')
    bgtext=short[sid]
    ax.text(9,34,bgtext,ha='left',va='top',fontsize=11,color='#263238',linespacing=1.7)
    ax.text(9,8,'郴州 · 家乡味',ha='left',va='center',fontsize=8.5,color='#6B7A83')
fig.suptitle('郴州四味：一碗粉、一条鱼、一只鸭、一勺血',fontsize=18,fontweight='bold',color='#17324D')
fig.subplots_adjust(left=0.02,right=0.98,top=0.91,bottom=0.02,wspace=0.08,hspace=0.12)
fig.savefig('outputs/figures/culture_cards.png',dpi=220,facecolor='white',bbox_inches='tight',pad_inches=0.06)
print('done')
