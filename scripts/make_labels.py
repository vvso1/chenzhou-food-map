import csv
import pandas as pd

shops = pd.read_csv('data/shops_clean.csv')
ids = list(shops.shop_id)
labels = {
    'P1': {**{i: 1 for i in ids}, **{i: 2 for i in ['CZ021', 'CZ004', 'CZ008', 'CZ012']},
           **{i: 0 for i in ['CZ011', 'CZ014', 'CZ016', 'CZ018', 'CZ019']}},
    'P2': {**{i: 1 for i in ids}, **{i: 2 for i in ['CZ007', 'CZ009', 'CZ021', 'CZ022']},
           **{i: 0 for i in ['CZ011', 'CZ012', 'CZ014', 'CZ016', 'CZ018', 'CZ019']}},
    'P3': {**{i: 1 for i in ids}, **{i: 2 for i in ['CZ008', 'CZ004', 'CZ001', 'CZ002']},
           **{i: 0 for i in ['CZ011', 'CZ014', 'CZ016', 'CZ018', 'CZ019']}},
}
notes = {
    'CZ021': '早餐鱼粉，鲜辣茶油，人均低，本地记忆强',
    'CZ004': '临武鸭与腊味酸香，人均低',
    'CZ008': '临武血鸭，老派郴州菜',
    'CZ012': '炭火烧烤，本地老店，夜宵',
    'CZ007': '东江湖柴火鱼，汤鲜微辣',
    'CZ009': '东江农家鱼，分量足',
    'CZ022': '杀猪粉，汤鲜，街坊早餐',
    'CZ001': '老牌湘菜，酸香下饭',
    'CZ002': '锅气湘菜，香辣下饭',
    'CZ013': '社区炭火烧烤，价格低',
    'CZ006': '烧鸡公，辣度高，分量足',
    'CZ023': '烧鸡公老店，口味重',
    'CZ010': '平价家常湘菜',
    'CZ003': '湖鲜宴请，环境偏游客',
    'CZ024': '商场郴州菜，环境好',
}
rows = []
for p, mp in labels.items():
    for sid in ids:
        rows.append({
            'profile_id': p,
            'shop_id': sid,
            'relevance': mp[sid],
            'note': notes.get(sid, '') if mp[sid] >= 1 else '与画像口味/场景不匹配',
        })
with open('data/relevance_labels.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['profile_id', 'shop_id', 'relevance', 'note'])
    w.writeheader()
    w.writerows(rows)
print('wrote', len(rows))
