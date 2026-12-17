# -*- coding: utf-8 -*-
"""把公开 POI 基础字段与人工标注的口味/风土字段合并，输出原始数据集。"""
import json, math, csv
from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
base = {d['source_id']: d for d in json.loads((BASE/'data/base_fetched.json').read_text(encoding='utf-8'))}

SPECS = [
 dict(id='CZ001', sid='B0FFFZ9O5U', short='稻谷熟了', cat='湘菜', tags=['鲜辣','酸香','家常','锅气'],
      dishes='稻谷酸菜鱼、红烧猪蹄、小炒驴肉、爆炒脆肚', local='郴州家常湘菜馆，以酸菜鱼、猪蹄和山野菜见长，适合家庭聚餐。',
      hook='一桌酸菜鱼和猪蹄，是郴州人待客的实在味。', localness=4, hype=2, spice=2, portion=3,
      time='午餐/晚餐', scene='家庭,本地人,聚餐', verify='待电话/到店复核'),
 dict(id='CZ002', sid='B0FFKE9C1C', short='顶家家', cat='湘菜', tags=['香辣','下饭','锅气','重口'],
      dishes='口味牛蛙、小炒黄牛肉、酸辣大肠、猪脚', local='本地老牌湘菜馆，口味牛蛙、小炒黄牛肉和酸辣大肠是常见点单组合。',
      hook='牛蛙和酸辣大肠的锅气，是郴州人下班的晚饭。', localness=4, hype=2, spice=3, portion=3,
      time='午餐/晚餐', scene='家庭,朋友,本地人', verify='待电话/到店复核'),
 dict(id='CZ003', sid='B0J6J7AD06', short='老渔村·印象郴州', cat='湖鲜湘菜', tags=['湖鲜','鲜甜','宴请','环境'],
      dishes='东江湖三文鱼、栖凤渡鱼粉、小炒黄牛肉、荷花宴', local='以郴州山水风物为主题，主打东江湖湖鲜、鱼粉和荷花宴，环境偏宴请。',
      hook='把东江湖的鱼、荷花和郴州菜摆进一桌宴席。', localness=3, hype=4, spice=2, portion=3,
      time='午餐/晚餐', scene='家庭,游客,宴请', verify='待电话/到店复核'),
 dict(id='CZ004', sid='B0FFM9K0CD', short='湘味如意里', cat='湘菜（临武）', tags=['香辣','腊味','家常','实惠'],
      dishes='辣椒炒肉、临武鸭、田螺煮牛排、水蒸蛋', local='临武县城家常湘菜，临武鸭、辣椒炒肉和田螺煮牛排体现湘南辣香。',
      hook='临武鸭的腊香和辣椒的鲜辣，是临武人的下饭底色。', localness=5, hype=1, spice=2, portion=3,
      time='午餐/晚餐', scene='家庭,本地人,平价', verify='待电话/到店复核'),
 dict(id='CZ005', sid='B0FFKKHUU6', short='南裕小牌档', cat='夜宵湘菜', tags=['香辣','夜宵','融合','下饭'],
      dishes='西红柿牛腩面、孜然鲈鱼、五圆猪脚、白糖糕', local='郴州夜宵小牌档，把本地小炒、卤味和面食混搭，适合朋友夜间聚餐。',
      hook='一桌从炒菜到甜酒冲蛋，装着郴州夜生活的松弛。', localness=4, hype=3, spice=3, portion=2,
      time='晚餐/夜宵', scene='朋友,夜宵,本地人', verify='待电话/到店复核'),
 dict(id='CZ006', sid='B0FFFM3NG8', short='高子烧鸡公', cat='烧鸡公', tags=['香辣','重口','锅气','分量足'],
      dishes='烧鸡公、老鸡汤、豆腐、咸蛋黄土豆丝', local='五里堆路老店，以烧鸡公和鸡汤为主，分量大、辣度高，市井气浓。',
      hook='一口铁锅、一只仔鸡，是郴州人最直接的待客方式。', localness=5, hype=2, spice=3, portion=3,
      time='午餐/晚餐', scene='朋友,家庭,本地人', verify='待电话/到店复核'),
 dict(id='CZ007', sid='B0FFHU8H89', short='东江湖华兰家柴火鱼', cat='柴火鱼', tags=['鲜甜','柴火香','湖鲜','紫苏'],
      dishes='东江湖柴火鱼、回头鱼、白豆腐、高粱粑粑', local='资兴东江湖边的柴火鱼店，用柴火铁锅煮鱼，突出鱼汤鲜甜和紫苏香。',
      hook='东江湖的鱼在柴火铁锅里慢慢煮，鲜味是等出来的。', localness=4, hype=4, spice=1, portion=3,
      time='午餐/晚餐', scene='游客,家庭,湖鲜', verify='待电话/到店复核'),
 dict(id='CZ008', sid='B0FFH69D1L', short='陈厨老味·老派郴州菜', cat='老派郴州菜', tags=['香辣','血鸭','腊味','老派'],
      dishes='临武血鸭、扣肉夹馍、酸菜鱼、千叶豆腐', local='临武老派郴州菜馆，临武血鸭、扣肉夹馍和酸菜鱼是地方味代表。',
      hook='临武血鸭的浓烈，是老派郴州菜最鲜明的记号。', localness=5, hype=2, spice=3, portion=2,
      time='午餐/晚餐', scene='本地人,家庭,尝鲜', verify='待电话/到店复核'),
 dict(id='CZ009', sid='B0FFH66T31', short='东乡土菜馆', cat='农家菜', tags=['鲜甜','农家','分量足','河鲜'],
      dishes='荷花鱼、汽锅鱼、爆火粉蒸肉、活鱼汤', local='资兴东江家常土菜馆，荷花鱼、汽锅鱼和粉蒸肉分量足，偏农家做法。',
      hook='一口汽锅鱼，把东江边的家常味端上桌。', localness=5, hype=2, spice=2, portion=3,
      time='午餐/晚餐', scene='家庭,本地人,农家', verify='待电话/到店复核'),
 dict(id='CZ010', sid='B0FFHE4VCI', short='饭菜真香', cat='家常湘菜', tags=['家常','香辣','实惠','下饭'],
      dishes='芹菜牛肉、黄焖鲤鱼、蒸菜、清炒时蔬', local='鲤鱼江的平价家常湘菜，芹菜牛肉、黄焖鲤鱼和蒸菜适合日常吃饭。',
      hook='没有花哨摆盘，只有一桌热饭和锅气。', localness=4, hype=1, spice=2, portion=3,
      time='午餐/晚餐', scene='本地人,平价,一人食', verify='待电话/到店复核'),
 dict(id='CZ011', sid='B0I2CLEAE1', short='阿福海鲜局', cat='海鲜烧烤', tags=['鲜甜','海鲜','香辣','夜宵'],
      dishes='海鲜粥、明虾、大闸蟹、跳跳蛙、牛肉串', local='南湖路夜宵店，海鲜粥、虾蟹和烧烤混搭，适合多人聚餐。',
      hook='郴州夜宵不只辣，还有一锅鲜甜的海鲜粥。', localness=3, hype=3, spice=2, portion=2,
      time='晚餐/夜宵', scene='朋友,夜宵,海鲜', verify='待电话/到店复核'),
 dict(id='CZ012', sid='B0K2N40NPX', short='阿泉烧烤', cat='烧烤', tags=['炭火','香辣','市井','夜宵'],
      dishes='坑山螺、牛肉串、烤脑花、炒粉', local='南湖路老烧烤，炭烤牛肉、坑山螺、烤脑花和炒粉是招牌。',
      hook='一炉炭火、几串牛肉，是郴州南湖路的夜。', localness=5, hype=2, spice=2, portion=2,
      time='夜宵', scene='朋友,夜宵,本地人', verify='待电话/到店复核'),
 dict(id='CZ013', sid='B0FFGPNSFN', short='千斤顶烧烤', cat='烧烤', tags=['炭火','香辣','平价','夜宵'],
      dishes='牛肉、黄喉、鸡蛋茄子、东江鱼、炒粉', local='香雪桥附近社区烧烤，牛肉、黄喉、茄子、东江鱼和炒粉，价格低。',
      hook='社区楼下的炭火，是学生和街坊的深夜食堂。', localness=5, hype=1, spice=2, portion=2,
      time='夜宵', scene='学生,朋友,平价', verify='待电话/到店复核'),
 dict(id='CZ014', sid='B0G35AU2LS', short='新疆吐鲁番羊肉串', cat='烧烤', tags=['孜然','羊肉','炭火','烧烤'],
      dishes='羊肉串、羊排、新疆炒米粉', local='南湖路新疆风味烧烤，羊肉串、羊排和炒米粉，孜然香突出。',
      hook='在湘南的夏夜，吃一串现切现烤的羊肉。', localness=3, hype=2, spice=1, portion=2,
      time='夜宵', scene='朋友,夜宵,羊肉', verify='待电话/到店复核'),
 dict(id='CZ015', sid='B0IBYZ8JK3', short='东道主烧烤', cat='烧烤', tags=['炭火','香辣','老店','夜宵'],
      dishes='烤串、炒粉、鸡翅、鸡爪', local='龙泉老烧烤店，原三完小店，烤串和炒粉，夜宵气氛浓。',
      hook='从三完小到安康花园，很多郴州人的夜宵记忆在这里。', localness=5, hype=2, spice=2, portion=2,
      time='夜宵', scene='朋友,本地人,夜宵', verify='待电话/到店复核'),
 dict(id='CZ016', sid='B0FFGWVVZ2', short='合作社烧烤铺', cat='烧烤', tags=['炭火','牛肉','自助','年轻'],
      dishes='菠萝牛肉、泡椒牛肉、荔枝牛肉、烤榴莲', local='自助烤串和露营风环境，牛肉串、菠萝牛肉和烤榴莲适合年轻人聚会。',
      hook='自己动手烤一串，把夜宵吃成一场小聚。', localness=3, hype=4, spice=2, portion=2,
      time='晚餐/夜宵', scene='朋友,年轻人,聚会', verify='待电话/到店复核'),
 dict(id='CZ017', sid='B0FFJVK4HX', short='壹点半烧烤', cat='烧烤', tags=['炭火','鲜货','牛肉','夜宵'],
      dishes='红柳牛肉串、五花肉、烤饼、花生米', local='涌泉小区鲜货自选烧烤，红柳牛肉、五花肉和烤饼，17点开市。',
      hook='鲜货自选、红柳穿串，是郴州夜宵的另一种讲究。', localness=4, hype=2, spice=2, portion=2,
      time='夜宵', scene='朋友,夜宵,鲜货', verify='待电话/到店复核'),
 dict(id='CZ018', sid='B0GKPL0FFF', short='青炉江湖烧烤', cat='烧烤', tags=['炭火','牛肉','麻辣','聚餐'],
      dishes='红柳霸王牛肉、麻辣爆汁牛肉、雪花牛肉', local='万宝国际城烧烤，主打牛肉，红柳牛肉、雪花牛肉和麻辣爆汁牛肉，人均偏高。',
      hook='把牛肉烤到爆汁，是这家店最自信的招牌。', localness=3, hype=4, spice=2, portion=2,
      time='晚餐/夜宵', scene='朋友,聚餐,牛肉', verify='待电话/到店复核'),
 dict(id='CZ019', sid='B0FFHM4Q74', short='品岁月疯狂烧烤', cat='烧烤', tags=['炭火','香辣','社区','夜宵'],
      dishes='排骨、掌中宝、油豆腐、鸭舌、四季豆', local='骆仙路社区烧烤，排骨、掌中宝、油豆腐和鸭舌，晚间常排队。',
      hook='小门店、大排档，排队的是郴州人熟悉的炭火味。', localness=4, hype=2, spice=2, portion=2,
      time='夜宵', scene='朋友,本地人,夜宵', verify='待电话/到店复核'),
 dict(id='CZ020', sid='B0HGX5YSDP', short='湘聚食尚小龙虾烧烤', cat='小龙虾烧烤', tags=['香辣','小龙虾','平价','夜宵'],
      dishes='小龙虾、烧烤、炒粉', local='南岭大道小龙虾烧烤，价格低，适合学生夜宵。',
      hook='一盆小龙虾、几串烧烤，是郴州夏夜的标配。', localness=4, hype=1, spice=2, portion=2,
      time='夜宵', scene='学生,朋友,平价', verify='待电话/到店复核'),
 dict(id='CZ021', sid='16209245', short='郴州人鱼粉王', cat='鱼粉/早餐', tags=['鲜辣','茶油','鱼汤','早餐'],
      dishes='茶油栖凤渡鱼粉、鲜鱼粉、鱼头粉、小肠粉', local='苏园路鱼粉店，茶油栖凤渡鱼粉、鲜鱼粉和鱼头粉，早餐时段本地人多。',
      hook='一碗红汤鱼粉，是郴州人一天的开始。', localness=5, hype=1, spice=2, portion=2,
      time='早餐/午餐', scene='一人食,早餐,本地人', verify='待电话复核（页面含电话）'),
 dict(id='CZ022', sid='16629897', short='白露塘杀猪粉', cat='杀猪粉/早餐', tags=['鲜','胡椒','猪杂','早餐'],
      dishes='招牌杀猪粉、猪血、猪肝、荷包蛋', local='五岭大道杀猪粉，猪血、猪肝、荷包蛋，汤鲜，早餐时段街坊多。',
      hook='一碗杀猪粉，猪血要嫩、汤要鲜，是郴州早餐的讲究。', localness=5, hype=1, spice=1, portion=3,
      time='早餐/午餐', scene='一人食,早餐,本地人', verify='待电话复核（页面含电话）'),
 dict(id='CZ023', sid='16214248', short='万家乐烧鸡公', cat='烧鸡公', tags=['香辣','烧鸡公','重口','分量足'],
      dishes='烧鸡公、鸡杂、豆腐、时蔬', local='五里堆路烧鸡公老店，鸡块火锅，辣，分量大，适合朋友聚餐。',
      hook='烧鸡公的辣是直接的，鸡块和豆腐吸满汤汁。', localness=5, hype=2, spice=3, portion=3,
      time='午餐/晚餐', scene='朋友,家庭,本地人', verify='待电话复核（页面含电话）'),
 dict(id='CZ024', sid='16212111', short='来家·郴州菜', cat='郴州菜', tags=['家常','香辣','环境','聚餐'],
      dishes='郴州本地菜、家常小炒、蒸菜', local='国庆北路商场内的郴州菜馆，本地菜和家常小炒，环境较好，适合聚餐。',
      hook='把郴州家常菜做成体面的待客席，是“来家”的意思。', localness=4, hype=3, spice=2, portion=2,
      time='午餐/晚餐', scene='家庭,游客,聚餐', verify='待电话复核（页面含电话）'),
]

def haversine(lng1,lat1,lng2=113.03,lat2=25.78):
    R=6371.0
    p1,p2=math.radians(lat1),math.radians(lat2)
    dp=math.radians(lat2-lat1); dl=math.radians(lng2-lng1)
    a=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return round(2*R*math.asin(math.sqrt(a)),1)

DISTRICT_FIX={'CZ021':'苏仙区','CZ022':'北湖区','CZ023':'北湖区','CZ024':'北湖区'}
rows=[]
for s in SPECS:
    b=base[s['sid']]
    price=float(b['avg_price']) if b['avg_price'] else None
    band='平价' if price is not None and price<30 else '中档' if price is not None and price<60 else '偏高'
    rows.append({
        'shop_id': s['id'], 'name': b['name'], 'short_name': s['short'], 'category': s['cat'],
        'district': DISTRICT_FIX.get(s['id'], b.get('district','') or ''), 'address': b['address'], 'avg_price': int(price) if price else '',
        'price_band': band, 'rating': b.get('rating',''), 'taste_tags': '|'.join(s['tags']),
        'signature_dishes': s['dishes'], 'local_context': s['local'], 'story_hook': s['hook'],
        'localness': s['localness'], 'touristification_risk': s['hype'], 'spice_level': s['spice'],
        'portion': s['portion'], 'best_time': s['time'], 'scene_tags': s['scene'],
        'coord_lng': b['coord_lng'], 'coord_lat': b['coord_lat'],
        'distance_to_center_km': haversine(b['coord_lng'],b['coord_lat']),
        'source_platform': b['source_platform'], 'source_id': b['source_id'], 'source_url': b['source_url'],
        'source_phone': b.get('phone',''), 'verification_status': s['verify'],
        'manual_verified': 'FALSE', 'collected_at': '2026-12-17', 'data_use': '课程研究'
    })

fields=list(rows[0].keys())
with (BASE/'data/shops_raw.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
print('wrote', len(rows), 'rows')
print('price range', min(r['avg_price'] for r in rows), max(r['avg_price'] for r in rows))
