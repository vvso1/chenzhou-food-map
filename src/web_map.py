# -*- coding: utf-8 -*-
"""生成单文件交互地图（Leaflet 内联，高德瓦片）。"""
import json
from pathlib import Path
import pandas as pd
from .config import DATA, OUTPUTS, BASE

LEAFLET_JS = (BASE/'docs'/'assets'/'leaflet.js').read_text(encoding='utf-8')
LEAFLET_CSS = (BASE/'docs'/'assets'/'leaflet.css').read_text(encoding='utf-8')

def build():
    shops = pd.read_csv(DATA/'shops_clean.csv')
    routes = json.loads((DATA/'routes.json').read_text(encoding='utf-8'))['routes']
    profiles = json.loads((DATA/'profiles.json').read_text(encoding='utf-8'))['profiles']
    recs = json.loads((OUTPUTS/'recommendations.json').read_text(encoding='utf-8'))
    fields=['shop_id','name','short_name','category','district','address','avg_price','rating','taste_tags',
            'signature_dishes','local_context','story_hook','localness','touristification_risk','spice_level',
            'best_time','scene_tags','coord_lng','coord_lat','source_platform','source_url','source_phone',
            'verification_status','manual_verified']
    shop_data = shops[fields].to_dict(orient='records')
    rec_data={}
    for pid, payload in recs.items():
        rec_data[pid]=[{
            'shop_id': r['shop_id'], 'name': r['name'], 'score': r['score'],
            'explanation': r['explanation']
        } for r in payload['results']['hybrid_mmr']]
    profile_data={p['id']:p for p in profiles}
    data = {
        'shops': shop_data, 'routes': routes,
        'profiles': profile_data, 'recommendations': rec_data
    }
    html = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>郴州家乡美食地图 · 个性化推荐</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>__LEAFLET_CSS__</style>
<style>
:root{--ink:#1f2d35;--navy:#17324d;--teal:#2a7f7d;--sand:#c9a66b;--bg:#f6f7f4;--muted:#5e6b73;}
*{box-sizing:border-box} body{margin:0;font-family:"Microsoft YaHei","PingFang SC",sans-serif;color:var(--ink);background:var(--bg);}
#app{display:flex;height:100vh;overflow:hidden}
#sidebar{width:360px;background:#fff;border-right:1px solid #dde4e7;padding:18px 18px 16px;overflow-y:auto;z-index:500}
h1{font-size:22px;margin:0 0 4px;color:var(--navy);letter-spacing:.5px}
.sub{font-size:12px;color:var(--muted);line-height:1.6;margin-bottom:14px}
.section{margin-top:14px}
.section h2{font-size:13px;color:var(--navy);margin:0 0 8px;border-left:4px solid var(--teal);padding-left:8px}
select{width:100%;padding:8px;border:1px solid #cfd9de;border-radius:6px;background:#fbfcfb;color:var(--ink);font-size:13px}
.profile-desc{font-size:12px;color:var(--muted);line-height:1.65;margin:8px 0 0;background:#f7faf9;padding:9px 10px;border-radius:6px}
#top5{list-style:none;padding:0;margin:8px 0 0}
#top5 li{display:flex;gap:8px;align-items:flex-start;padding:8px 0;border-bottom:1px dashed #e3e9ec;cursor:pointer}
#top5 li:hover{background:#f8fbfa}
.rank{width:22px;height:22px;border-radius:50%;background:var(--teal);color:#fff;font-size:12px;display:flex;align-items:center;justify-content:center;flex:0 0 22px;font-weight:700}
.tname{font-size:13px;font-weight:700;color:var(--ink)}
.tmeta{font-size:11px;color:var(--muted);margin-top:2px}
.filters{display:flex;flex-wrap:wrap;gap:6px}
.filters label{font-size:11px;background:#f3f6f5;border:1px solid #dce5e2;border-radius:999px;padding:4px 8px;cursor:pointer}
.filters input{margin-right:4px;vertical-align:-1px}
.routes label{display:flex;align-items:center;gap:6px;font-size:12px;margin:6px 0;cursor:pointer}
.legend{font-size:11px;color:var(--muted);line-height:1.8}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px}
.note{font-size:10.5px;color:var(--muted);line-height:1.6;background:#faf7ef;border:1px solid #eadfca;padding:8px;border-radius:6px}
#map{flex:1;height:100vh}
.leaflet-popup-content{width:260px;font-size:12px;line-height:1.65}
.pop-name{font-size:15px;font-weight:700;color:var(--navy);margin-bottom:2px}
.pop-tag{display:inline-block;font-size:10px;background:#e8f3ee;color:#1f665c;padding:1px 6px;border-radius:999px;margin:2px 2px 2px 0}
.pop-row{margin-top:4px;color:#37474f}
.pop-src{font-size:10px;word-break:break-all;color:#5e6b73}
.pop-warn{background:#fff3e6;color:#8a4b16;padding:5px 6px;border-radius:4px;margin-top:6px;font-size:10.5px}
.route-badge{background:#b64232;color:#fff;border:2px solid #fff;border-radius:50%;width:26px;height:26px;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:700;box-shadow:0 1px 4px rgba(0,0,0,.3);}
.leaflet-control-attribution{font-size:10px!important}
@media(max-width:800px){#app{flex-direction:column}#sidebar{width:100%;height:45vh;border-right:none;border-bottom:1px solid #dde4e7}#map{height:55vh}}
</style>
</head>
<body>
<div id="app">
  <div id="sidebar">
    <h1>郴州 · 家乡美食地图</h1>
    <div class="sub">基于本地开源模型 <b>BGE-small-zh</b> 与 <b>Qwen2.5-0.5B-Instruct</b> 的个人口味推荐。点位来自高德榜单、携程美食页等公开资料，仅课程研究使用。</div>
    <div class="section">
      <h2>选择你的口味画像</h2>
      <select id="profileSelect"></select>
      <div class="profile-desc" id="profileDesc"></div>
    </div>
    <div class="section">
      <h2>Top 5 推荐</h2>
      <ol id="top5"></ol>
    </div>
    <div class="section">
      <h2>筛选品类</h2>
      <div class="filters">
        <label><input type="checkbox" class="cat-filter" value="湘菜/湖鲜" checked>湘菜/湖鲜</label>
        <label><input type="checkbox" class="cat-filter" value="粉面早餐" checked>粉面早餐</label>
        <label><input type="checkbox" class="cat-filter" value="烧烤/夜宵" checked>烧烤/夜宵</label>
      </div>
    </div>
    <div class="section routes">
      <h2>路线图层</h2>
      <label><input type="checkbox" class="route-toggle" value="R1" checked>城区一日寻味线</label>
      <label><input type="checkbox" class="route-toggle" value="R2" checked>东江湖湖鲜线</label>
      <label><input type="checkbox" class="route-toggle" value="R3">临武寻鸭线</label>
    </div>
    <div class="section legend">
      <div><span class="dot" style="background:#2a7f7d"></span>湘菜 / 湖鲜 / 农家菜</div>
      <div><span class="dot" style="background:#d97706"></span>鱼粉 / 杀猪粉早餐</div>
      <div><span class="dot" style="background:#365a7a"></span>烧烤 / 夜宵</div>
      <div><span class="dot" style="background:#d4a017"></span>当前画像 Top5 高亮</div>
    </div>
    <div class="section note">
      地址、价格与营业状态为公开平台字段，<b>尚未逐店电话/到店确认</b>。提交前请按 <code>data/verification_log.csv</code> 复核；模型推荐仅作口味探索，不构成消费承诺。
      <div style="margin-top:6px"><a href="figures/culture_cards.png" target="_blank">打开郴州四味文化卡</a></div>
    </div>
  </div>
  <div id="map"></div>
</div>
<script>__LEAFLET_JS__</script>
<script>
const DATA = __DATA__;
const CATCOLOR = {'湘菜/湖鲜':'#2a7f7d','粉面早餐':'#d97706','烧烤/夜宵':'#365a7a'};
function groupOf(cat){
  if(cat.includes('鱼粉')||cat.includes('杀猪粉')) return '粉面早餐';
  if(cat.includes('烧烤')||cat.includes('夜宵')||cat.includes('小龙虾')) return '烧烤/夜宵';
  return '湘菜/湖鲜';
}
const map = L.map('map',{zoomControl:true, minZoom:8}).setView([25.782,113.030],13);
L.tileLayer('https://webrd0{s}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}',{
  subdomains:'1234', maxZoom:18, attribution:'底图 © 高德地图 | 数据：公开平台，仅课程研究'
}).addTo(map);
const shopLayer = L.layerGroup().addTo(map);
const markers = {};
function popupHtml(s){
  const tags = (s.taste_tags||'').split('|').map(t=>`<span class="pop-tag">${t}</span>`).join('');
  const phone = s.source_phone && s.source_phone !== 'nan' ? `<div class="pop-row">电话：${s.source_phone}</div>` : '';
  return `<div class="pop-name">${s.name}</div>
    <div><span class="pop-tag">${s.category}</span>${tags}</div>
    <div class="pop-row">人均 ¥${s.avg_price} · 评分 ${s.rating} · ${s.district}</div>
    <div class="pop-row">地址：${s.address}</div>
    <div class="pop-row">招牌：${s.signature_dishes}</div>
    <div class="pop-row">${s.local_context}</div>
    ${phone}
    <div class="pop-row">营业时段：${s.best_time} · 场景：${s.scene_tags}</div>
    <div class="pop-src">来源：${s.source_platform} · <a href="${s.source_url}" target="_blank">原始页面</a></div>
    <div class="pop-warn">${s.verification_status} · 价格为平台展示，可能随菜品/时段变化</div>`;
}
DATA.shops.forEach(s=>{
  const color = CATCOLOR[groupOf(s.category)] || '#2a7f7d';
  const m = L.circleMarker([s.coord_lat,s.coord_lng],{radius:8,color:'#fff',weight:1.5,fillColor:color,fillOpacity:0.95})
    .bindPopup(popupHtml(s)).bindTooltip(s.short_name,{direction:'top',offset:[0,-8]});
  m._shop = s; markers[s.shop_id]=m; shopLayer.addLayer(m);
});
const routeLayers = {};
DATA.routes.forEach(r=>{
  const group = L.layerGroup();
  const latlngs=[];
  r.stops.forEach(st=>{
    const lat = st.type==='food' ? DATA.shops.find(s=>s.shop_id===st.shop_id).coord_lat : st.lat;
    const lng = st.type==='food' ? DATA.shops.find(s=>s.shop_id===st.shop_id).coord_lng : st.lng;
    latlngs.push([lat,lng]);
    const icon = L.divIcon({className:'',html:`<div class="route-badge">${st.order}</div>`,iconSize:[26,26],iconAnchor:[13,13]});
    L.marker([lat,lng],{icon}).bindPopup(`<div class="pop-name">${st.name}</div><div>${st.time} · ${st.note}</div>`).addTo(group);
  });
  L.polyline(latlngs,{color:'#b64232',weight:3,opacity:.82,lineJoin:'round'}).addTo(group);
  routeLayers[r.id]=group;
  if(document.querySelector(`.route-toggle[value="${r.id}"]`).checked) group.addTo(map);
});
const profileSelect=document.getElementById('profileSelect');
Object.values(DATA.profiles).forEach(p=>{
  const opt=document.createElement('option'); opt.value=p.id; opt.textContent=`${p.id} · ${p.name}`; profileSelect.appendChild(opt);
});
function renderProfile(){
  const pid=profileSelect.value, p=DATA.profiles[pid];
  document.getElementById('profileDesc').innerHTML=`“${p.free_text}”<br><b>预算：</b>¥${p.budget} · <b>辣度：</b>${p.spice}/3 · <b>本地性权重：</b>${p.localness_weight}`;
  const ol=document.getElementById('top5'); ol.innerHTML='';
  Object.values(markers).forEach(m=>m.setStyle({weight:1.5,color:'#fff',radius:8}));
  DATA.recommendations[pid].forEach((r,i)=>{
    const s=DATA.shops.find(x=>x.shop_id===r.shop_id);
    const li=document.createElement('li');
    li.innerHTML=`<div class="rank">${i+1}</div><div><div class="tname">${s.short_name}</div><div class="tmeta">¥${s.avg_price} · ${s.category} · 匹配分 ${r.score.toFixed(2)}</div></div>`;
    li.onclick=()=>{map.setView([s.coord_lat,s.coord_lng],15); markers[s.shop_id].openPopup();};
    ol.appendChild(li);
    if(markers[r.shop_id]) markers[r.shop_id].setStyle({weight:4,color:'#d4a017',radius:11});
  });
}
profileSelect.addEventListener('change',renderProfile);
document.querySelectorAll('.cat-filter').forEach(cb=>cb.addEventListener('change',()=>{
  const active=[...document.querySelectorAll('.cat-filter:checked')].map(x=>x.value);
  Object.values(markers).forEach(m=>{ if(active.includes(groupOf(m._shop.category))) shopLayer.addLayer(m); else shopLayer.removeLayer(m); });
}));
document.querySelectorAll('.route-toggle').forEach(cb=>cb.addEventListener('change',()=>{
  const g=routeLayers[cb.value]; if(cb.checked) map.addLayer(g); else map.removeLayer(g);
}));
renderProfile();
</script>
</body>
</html>'''
    html = html.replace('__LEAFLET_CSS__', LEAFLET_CSS).replace('__LEAFLET_JS__', LEAFLET_JS)
    html = html.replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',',':')))
    out = OUTPUTS/'food_map.html'
    out.write_text(html, encoding='utf-8')
    print('wrote', out, len(html))

if __name__=='__main__':
    build()
