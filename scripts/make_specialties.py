import csv
rows=[
 dict(id='SP01',name='栖凤渡鱼粉',region='苏仙区栖凤渡镇',type='早餐/主食',flavor='鲜辣、茶油香、鱼汤鲜',ingredients='河鲢鱼、茶油、五爪朝天红椒、干切粉',background='发源于栖凤渡古镇，是郴州最有代表性的早餐记忆；鱼汤、茶油和红椒构成鲜辣底色。',source='湖南省人民政府门户网站《地方名小吃：栖凤渡鱼粉》'),
 dict(id='SP02',name='烧鸡公',region='郴州城区',type='主菜',flavor='香辣、肉汁浓、锅气足',ingredients='土雄鸡、仔姜、土茶油、干米椒',background='选用两年以上土雄鸡，清炖、爆炒、微焖结合，是郴州人待客的硬菜。',source='新湖南《来郴州，不能错过这些“网红”美食》'),
 dict(id='SP03',name='东江鱼',region='资兴市东江湖',type='湖鲜',flavor='鲜甜、肉嫩、少腥',ingredients='东江湖冷水鱼',background='东江湖水质清澈，湖鱼以鲜甜见长，柴火鱼、鱼汤和鱼粉都常用。',source='公开资料与本地餐饮菜单'),
 dict(id='SP04',name='临武鸭',region='临武县',type='腊味/主菜',flavor='腊香、香辣、肉质紧',ingredients='临武麻鸭',background='临武县传统养殖的麻鸭，腊制或爆炒后香辣下饭，是湘南腊味代表。',source='公开资料与本地餐饮菜单'),
 dict(id='SP05',name='桂阳血鸭',region='桂阳县',type='主菜',flavor='香辣、鲜嫩、油重抱芡',ingredients='鸭肉、鸭血、辣椒',background='又称血浆鸭，褐黑呈亮、黑里透红，佐酒下饭均宜。',source='新湖南《来郴州，不能错过这些“网红”美食》'),
 dict(id='SP06',name='桂阳坛子肉',region='桂阳县',type='腊味/主菜',flavor='腊香、咸鲜、油润',ingredients='五花肉、坛子腌制',background='用坛子腌制保存的湘南腊味，蒸食或爆炒都带浓郁坛香。',source='郴州“郴品郴味”公开资料'),
 dict(id='SP07',name='嘉禾血灌肠',region='嘉禾县',type='小吃/主菜',flavor='香辣、糯、肠香',ingredients='猪血、糯米、肠衣',background='又名“凉扣”，是嘉禾地方特色，常作为年节和待客菜。',source='新湖南《来郴州，不能错过这些“网红”美食》'),
 dict(id='SP08',name='临武沙田牛巴',region='临武县',type='零食/下酒',flavor='香辣、嚼劲、炭香',ingredients='高山黄牛肉、山木炭',background='选用农家高山放养黄牛肉，传统炭火烤制，肉质细而耐嚼。',source='新湖南《来郴州，不能错过这些“网红”美食》'),
 dict(id='SP09',name='安仁抖辣椒',region='安仁县',type='下饭小菜',flavor='香辣、辣中带香',ingredients='本地辣椒、豆豉、蒜',background='安仁家常菜，辣而不张扬，是米饭和粉面的常见搭档。',source='新湖南《来郴州，不能错过这些“网红”美食》'),
 dict(id='SP10',name='桂东黄菌',region='桂东县',type='山珍',flavor='鲜香、脆嫩',ingredients='高海拔黄菌',background='产于高海拔山岭，肉质肥厚细嫩，是郴州东部的山珍。',source='新湖南《来郴州，不能错过这些“网红”美食》'),
 dict(id='SP11',name='宜章芋荷鸭',region='宜章县',type='主菜',flavor='鲜辣、油润、芋荷酸香',ingredients='鸭肉、芋荷、辣椒',background='宜章特色菜，鸭香与芋荷的酸香结合，鲜辣下饭。',source='新湖南《来郴州，不能错过这些“网红”美食》'),
 dict(id='SP12',name='资兴米粉鹅',region='资兴市',type='主菜',flavor='鲜香、粉滑、鹅肉紧实',ingredients='土鹅、米粉、香料',background='资兴传统菜，鹅肉与米粉同烧，米粉吸汁、鹅肉鲜香。',source='新湖南《来郴州，不能错过这些“网红”美食》'),
]
with open('data/specialties.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('wrote',len(rows))
