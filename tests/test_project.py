# -*- coding: utf-8 -*-
"""最小回归测试：数据、标签、向量、推荐、幻觉输出。"""
import json, unittest
from pathlib import Path
import numpy as np
import pandas as pd

BASE=Path(__file__).resolve().parents[1]
class TestProject(unittest.TestCase):
    def test_shops(self):
        d=pd.read_csv(BASE/'data/shops_clean.csv')
        self.assertEqual(len(d),24)
        self.assertTrue(d.shop_id.is_unique)
        self.assertTrue(d.avg_price.between(5,200).all())
        self.assertTrue(d.rating.between(3,5).all())
        self.assertEqual(d.manual_verified.sum(),0)
    def test_labels(self):
        d=pd.read_csv(BASE/'data/relevance_labels.csv')
        self.assertEqual(len(d),72)
        self.assertEqual(set(d.profile_id),{'P1','P2','P3'})
        self.assertTrue(d.relevance.isin([0,1,2]).all())
    def test_embeddings(self):
        e=np.load(BASE/'outputs/embeddings/shop_embeddings.npy')
        self.assertEqual(e.shape,(24,512))
        self.assertAlmostEqual(float(np.linalg.norm(e[0])),1.0,places=3)
    def test_recommend(self):
        from src.recommend import load_profiles, rank
        recs=rank(load_profiles()['P1'],'hybrid_mmr',5)
        self.assertEqual(len(recs),5)
        self.assertEqual(len({r['shop_id'] for r in recs}),5)
        self.assertTrue(all('score' in r for r in recs))
    def test_hallucination(self):
        s=json.loads((BASE/'outputs/hallucination_summary.json').read_text(encoding='utf-8'))
        self.assertEqual(s['n'],14)
        self.assertGreater(s['rag_accuracy'],s['llm_only_accuracy'])

if __name__=='__main__':
    unittest.main()
