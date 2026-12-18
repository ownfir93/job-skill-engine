import unittest
from signals import normalize, rank

class TestSignals(unittest.TestCase):
    def test_sources_normalize(self):
        cases = [
            ('greenhouse', {'jobs':[{'id':1,'title':'CRM','content':'<b>Automation</b>'}]}),
            ('lever', [{'id':1,'text':'CRM','description':'Automation'}]),
            ('ashby', {'jobs':[{'id':1,'title':'CRM','descriptionPlain':'Automation','isRemote':True}]})
        ]
        rows = []
        for source,data in cases:
            row = next(normalize(source,'demo','Acme',data))
            self.assertEqual(row.evidence,'Automation')
            self.assertEqual(row.source,source)
            rows.append(row)
        self.assertEqual(len({row.id for row in rows}),3)
        self.assertEqual(rows[-1].location,'Remote')
    def test_rank_is_explainable_and_deduplicated(self):
        rows = list(normalize('greenhouse','demo','Acme',{'jobs':[
            {'id':1,'title':'Revenue Systems','content':'CRM'},
            {'id':2,'title':'Designer','content':'Design'}
        ]}))
        ranked = rank(rows + rows, {'crm':5,'revenue systems':3})
        self.assertEqual(len(ranked),2)
        self.assertEqual(ranked[0]['score'],8)
        self.assertEqual(ranked[0]['matched_signals'],['crm','revenue systems'])
        self.assertEqual(ranked[1]['score'],0)
if __name__ == '__main__':
    unittest.main()
