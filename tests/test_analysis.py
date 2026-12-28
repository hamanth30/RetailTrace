import csv
import unittest
from collections import Counter

from scripts import analyze_data as a


class Analysis(unittest.TestCase):
    def test_months(self):
        for pair,label in [((None,2),'Prior absent'),((0,4),'Zero baseline'),
                           ((3,0),'Decline'),((None,None),'Both absent'),
                           ((-2,1),'Review adjustment'),((4,None),'Current absent')]:
            self.assertEqual(a.comparison(*pair),label)

    def test_missing_and_zero(self):
        self.assertEqual(a.score(None,50,10,100,100)[-1],'Review')
        self.assertEqual(a.score(1,2,None,100,100)[-1],'Review')
        row = a.score(50,0,30,100,100)
        self.assertIsNone(row[0])
        self.assertEqual(row[3:], [1,100,'High'])

    def test_geography(self):
        self.assertEqual(a.distance(10,78,10,78),0)
        self.assertAlmostEqual(a.distance(0,0,0,1),111195,delta=1)

    def test_dates(self):
        dates = a.parse('Visit Date',a.pd.Series(['05/06/2026','2026-06-05','31/02/2026']))
        self.assertEqual(dates[0],dates[1])
        self.assertTrue(a.pd.isna(dates[2]))

    def test_snapshot(self):
        before = a.fingerprint()
        paths = [a.ROOT/'data/raw'/f'{n}.csv' for n in a.FILES]
        frames = [a.pd.read_csv(p,dtype='string',keep_default_na=False) for p in paths]
        self.assertEqual(list(map(len,frames)),[820,2142,5904,12])
        with paths[1].open(newline='',encoding='utf-8-sig') as f:
            rows = list(csv.DictReader(f))
        counts = Counter(r[a.O] for r in rows if int(r['Value'])>0)
        self.assertEqual(sum(n==6 for n in counts.values()),223)
        report,detail = a.analyze(frames)
        self.assertIn('All months positive 223, intermittent (some but fewer than all positive) 269',report)
        self.assertEqual(detail.assignment.value_counts().to_dict(),{'Inferred':774,'Ambiguous':46})
        self.assertEqual(detail.band.value_counts().to_dict(),{'Review':541,'Medium':45,'Low':234})
        self.assertEqual(detail.index[0],'OA0595')
        for key,points in [('OA0595',72.25),('OA0207',44.07),('OA0101',54.29)]:
            self.assertEqual(detail.at[key,'points'],points)
        self.assertEqual(a.fingerprint(),before)
        self.assertEqual((a.ROOT/'docs/DATA_DICTIONARY.md').read_text(encoding='utf-8'),a.profile(frames))
        self.assertEqual((a.ROOT/'docs/DATA_ANALYSIS.md').read_text(encoding='utf-8').split('\n## Input SHA')[0],report)

