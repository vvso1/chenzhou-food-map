# -*- coding: utf-8 -*-
"""从高德榜单和携程美食页抓取公开 POI 字段，仅用于课程研究。"""
import json, re, urllib.request, html, time
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "data" / "base_fetched.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CourseResearch/1.0"}

AMAP = {
    "hunan": "https://ranks.amap.com/recommend/hunan_restaurant-Chenzhou-family",
    "bbq_student": "https://ranks.amap.com/recommend/bbq_restaurant-Chenzhou-student",
    "bbq_white": "https://ranks.amap.com/recommend/bbq_restaurant-Chenzhou-white_collar",
}
SELECT = {
    "hunan": ["B0FFFZ9O5U","B0FFKE9C1C","B0J6J7AD06","B0FFM9K0CD","B0FFKKHUU6","B0FFFM3NG8","B0FFHU8H89","B0FFH69D1L","B0FFH66T31","B0FFHE4VCI"],
    "bbq_student": ["B0I2CLEAE1","B0K2N40NPX","B0FFGPNSFN","B0G35AU2LS","B0IBYZ8JK3","B0FFGWVVZ2"],
    "bbq_white": ["B0FFJVK4HX","B0GKPL0FFF","B0FFHM4Q74","B0HGX5YSDP"],
}
CTRIP = ["16209245","16629897","16214248","16212111"]

def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")

def parse_amap(page, key):
    h = fetch(AMAP[key]).replace('\\"','"').replace('\\\\','\\')
    pat = re.compile(r'"poi":\{"id":"([^"]+)","name":"([^"]+)","type":"([^"]*)","address":"([^"]*)","location":"([^"]*)","distance":"[^"]*","businessArea":"([^"]*)","cityName":"[^"]*","adName":"([^"]*)".*?"tag":"([^"]*)","bizExt":\{"cost":"([^"]*)","rating":"([^"]*)"', re.S)
    rows = {}
    for r in pat.findall(h):
        rows[r[0]] = r
    out=[]
    for sid in SELECT[key]:
        if sid not in rows:
            print('MISSING', key, sid); continue
        r=rows[sid]
        lng,lat=r[4].split(',')
        out.append({
            "name": r[1], "address": r[3], "coord_lng": float(lng), "coord_lat": float(lat),
            "district": r[6], "source_platform": "高德地图", "source_id": sid,
            "source_url": AMAP[key], "rating": r[9] or None, "avg_price": r[8] or None,
            "source_type": "ranking", "source_group": key
        })
    return out

def parse_ctrip(cid):
    url = f"https://you.ctrip.com/food/chenzhou336/{cid}-dianping.html"
    c = fetch(url)
    title = re.search(r'<h1[^>]*>(.*?)</h1>', c, re.S)
    title = html.unescape(re.sub('<[^>]+>','',title.group(1))).strip() if title else ''
    addr = re.search(r'地 址：</span><span[^>]*>(.*?)</span>', c, re.S)
    avg = re.search(r'人 均：</span><span[^>]*>¥<!-- -->(.*?)<span', c, re.S)
    phone = re.search(r'电 话：</span><span[^>]*>(.*?)</span>', c, re.S)
    score = re.search(r'class="scoreText">([\d.]+)<', c)
    gaode = re.search(r'"gaodeCoord":\{"lat":([\d.]+),"lon":([\d.]+)\}', c)
    if not gaode: gaode = re.search(r'"lat":([\d.]+),"lon":([\d.]+)', c)
    return {
        "name": title,
        "address": html.unescape(re.sub('<[^>]+>','',addr.group(1))).strip() if addr else '',
        "avg_price": avg.group(1) if avg else None,
        "phone": phone.group(1) if phone else '',
        "rating": score.group(1) if score else None,
        "coord_lng": float(gaode.group(2)) if gaode else None,
        "coord_lat": float(gaode.group(1)) if gaode else None,
        "source_platform": "携程", "source_id": cid, "source_url": url,
        "source_type": "food_page", "source_group": "ctrip"
    }

def main():
    data=[]
    for key in AMAP:
        data.extend(parse_amap(key, key))
        time.sleep(0.5)
    for cid in CTRIP:
        data.append(parse_ctrip(cid))
        time.sleep(0.5)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    print('wrote', OUT, 'records', len(data))
    for d in data:
        print(d['source_platform'], d['source_id'], d['name'], d['address'], d['avg_price'], d['rating'], d['coord_lng'], d['coord_lat'])

if __name__ == '__main__':
    main()
