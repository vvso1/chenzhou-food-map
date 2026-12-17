# -*- coding: utf-8 -*-
"""静态地图：高德瓦片 + 店铺点位 + 美食路线。"""
import json, math, time, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
from PIL import Image
from .config import DATA, OUTPUTS

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False
TILE_DIR = OUTPUTS / 'tiles'
TILE_DIR.mkdir(parents=True, exist_ok=True)

def tile_xy(lng, lat, z):
    n = 2 ** z
    x = (lng + 180.0) / 360.0 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y

def get_tile(z,x,y):
    p = TILE_DIR / f'{z}_{x}_{y}.png'
    if p.exists() and p.stat().st_size > 1000:
        return p
    url = f'https://webrd0{1 + (x+y) % 4}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}'
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
    p.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    time.sleep(0.12)
    return p

def stitch(z, x0, x1, y0, y1):
    w=(x1-x0+1)*256; h=(y1-y0+1)*256
    img=Image.new('RGB',(w,h),'white')
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            im=Image.open(get_tile(z,x,y)).convert('RGB')
            img.paste(im,((x-x0)*256,(y-y0)*256))
    return img

def to_px(lng,lat,z,x0,y0):
    x,y=tile_xy(lng,lat,z)
    return (x-x0)*256, (y-y0)*256

def category_color(cat):
    if cat in ('鱼粉/早餐','杀猪粉/早餐'):
        return '#D97706'
    if '烧烤' in cat or '夜宵' in cat or '小龙虾' in cat:
        return '#365A7A'
    return '#2A7F7D'

def draw_city():
    shops=pd.read_csv(DATA/'shops_clean.csv')
    routes=json.loads((DATA/'routes.json').read_text(encoding='utf-8'))['routes']
    city=shops[shops.district.isin(['北湖区','苏仙区'])].copy()
    z=14; x0,x1,y0,y1=13333,13338,6974,6979
    img=stitch(z,x0,x1,y0,y1)
    fig,ax=plt.subplots(figsize=(11,11.4),dpi=220)
    ax.imshow(img,extent=[0,(x1-x0+1)*256,(y1-y0+1)*256,0],zorder=0)
    # route R1
    r=routes[0]
    pts=[]
    for st in r['stops']:
        if st['type']=='food':
            row=shops[shops.shop_id==st['shop_id']].iloc[0]
            pts.append((row.coord_lng,row.coord_lat))
        else:
            pts.append((st['lng'],st['lat']))
    xy=[to_px(lng,lat,z,x0,y0) for lng,lat in pts]
    ax.plot([p[0] for p in xy],[p[1] for p in xy],color='#B64232',lw=3.2,alpha=0.9,zorder=3,solid_capstyle='round')
    # shops
    for _, row in city.iterrows():
        x,y=to_px(row.coord_lng,row.coord_lat,z,x0,y0)
        ax.scatter([x],[y],s=80,color=category_color(row.category),edgecolor='white',linewidth=1.2,zorder=5)
    # route stops labels
    for i,st in enumerate(r['stops'],1):
        if st['type']=='food':
            row=shops[shops.shop_id==st['shop_id']].iloc[0]; x,y=to_px(row.coord_lng,row.coord_lat,z,x0,y0)
        else:
            x,y=to_px(st['lng'],st['lat'],z,x0,y0)
        ax.scatter([x],[y],s=220,color='#B64232',edgecolor='white',linewidth=1.8,zorder=6)
        ax.text(x,y,str(i),ha='center',va='center',color='white',fontsize=10,fontweight='bold',zorder=7)
        # offset label
        text=st['name']
        off=(14, -22) if i%2==1 else (16, 18)
        ax.annotate(text,xy=(x,y),xytext=(x+off[0],y+off[1]),fontsize=10.5,color='#1E2A32',zorder=8,
                    bbox=dict(boxstyle='round,pad=0.25',fc='white',ec='#D6DEE3',alpha=0.93,lw=0.8),
                    arrowprops=dict(arrowstyle='-',color='#6B7B85',lw=0.7))
    # legend
    handles=[Patch(facecolor='#2A7F7D',label='湘菜/湖鲜'),Patch(facecolor='#D97706',label='粉面早餐'),
             Patch(facecolor='#365A7A',label='烧烤/夜宵'),Patch(facecolor='#B64232',label='一日路线')]
    ax.legend(handles=handles,loc='upper left',frameon=True,fontsize=9.5,framealpha=0.95)
    ax.set_title('郴州城区：一日寻味路线',fontsize=18,fontweight='bold',pad=12,color='#17324D')
    ax.text(10,(y1-y0+1)*256-10,'底图 © 高德地图  |  点位来自公开平台，门店信息待电话/到店复核  |  仅课程研究',
            fontsize=8.5,color='#5E6B73',va='bottom',ha='left',zorder=10,
            bbox=dict(boxstyle='round,pad=0.3',fc='white',ec='none',alpha=0.85))
    ax.set_xlim(0,(x1-x0+1)*256); ax.set_ylim((y1-y0+1)*256,0); ax.axis('off')
    fig.subplots_adjust(0,0,1,1)
    out=OUTPUTS/'figures'; out.mkdir(parents=True,exist_ok=True)
    fig.savefig(out/'map_city.png',dpi=220,facecolor='white',bbox_inches='tight',pad_inches=0.05)
    plt.close(fig)

def draw_region():
    shops=pd.read_csv(DATA/'shops_clean.csv')
    routes=json.loads((DATA/'routes.json').read_text(encoding='utf-8'))['routes']
    z=10; x0,x1,y0,y1=832,834,435,437
    img=stitch(z,x0,x1,y0,y1)
    fig,ax=plt.subplots(figsize=(9.4,9.8),dpi=220)
    ax.imshow(img,extent=[0,(x1-x0+1)*256,(y1-y0+1)*256,0],zorder=0)
    for _,row in shops.iterrows():
        x,y=to_px(row.coord_lng,row.coord_lat,z,x0,y0)
        ax.scatter([x],[y],s=36,color=category_color(row.category),edgecolor='white',linewidth=0.7,zorder=5)
    # routes R2/R3
    for ri in [1,2]:
        pts=[]
        for st in routes[ri]['stops']:
            if st['type']=='food':
                row=shops[shops.shop_id==st['shop_id']].iloc[0]; pts.append((row.coord_lng,row.coord_lat))
            else: pts.append((st['lng'],st['lat']))
        xy=[to_px(lng,lat,z,x0,y0) for lng,lat in pts]
        ax.plot([p[0] for p in xy],[p[1] for p in xy],color='#B64232',lw=1.7,alpha=0.8,zorder=3)
    # cluster labels
    for text,lng,lat in [('北湖 / 苏仙\n城区 19 家',113.018,25.785),('资兴东江湖\n3 家',113.245,25.925),('临武县城\n2 家',112.565,25.278)]:
        x,y=to_px(lng,lat,z,x0,y0)
        ax.text(x,y,text,ha='center',va='center',fontsize=11,fontweight='bold',color='#17324D',zorder=8,
                bbox=dict(boxstyle='round,pad=0.45',fc='white',ec='#B9C7CE',alpha=0.92,lw=0.8))
    handles=[Patch(facecolor='#2A7F7D',label='湘菜/湖鲜'),Patch(facecolor='#D97706',label='粉面早餐'),
             Patch(facecolor='#365A7A',label='烧烤/夜宵')]
    ax.legend(handles=handles,loc='lower left',frameon=True,fontsize=9,framealpha=0.95)
    ax.set_title('郴州美食地图：城区—东江湖—临武',fontsize=17,fontweight='bold',pad=12,color='#17324D')
    ax.text(8,(y1-y0+1)*256-8,'来源：高德榜单、携程美食页；底图 © 高德地图；仅课程研究',fontsize=8,color='#5E6B73',va='bottom')
    ax.set_xlim(0,(x1-x0+1)*256); ax.set_ylim((y1-y0+1)*256,0); ax.axis('off')
    out=OUTPUTS/'figures'; out.mkdir(parents=True,exist_ok=True)
    fig.subplots_adjust(0,0,1,1)
    fig.savefig(out/'map_region.png',dpi=220,facecolor='white',bbox_inches='tight',pad_inches=0.05)
    plt.close(fig)

if __name__=='__main__':
    draw_city(); draw_region(); print('maps done')
