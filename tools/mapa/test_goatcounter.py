import unittest
from datetime import date
from goatcounter import collect

class Geography(unittest.TestCase):
    def snapshots(self,data):
        def read(p,args):
            self.assertIn('2025-11-18',args['start'])
            self.assertIn('2026-11-18',args['end'])
            return {'stats':data[p],'more':False}
        return collect(read,{'US':'US','NO':'NO','JP':'JP'},{'michigan':'US-MI','US-MI':'US-MI'},date(2026,11,18))
    def test_only_public_geography(self):
        val=self.snapshots({'locations':[{'id':'US','name':'United States','count':3},{'id':'NO','name':'Norway','count':2},{'id':'JP','name':'Japan','count':0}],
                'locations/US':[{'name':'Michigan','count':1},{'name':'(unknown)','count':2}]})
        self.assertEqual(val,{'period_start':'2025-11-18','period_end':'2026-11-18','countries':['NO','US'],'us_states':['US-MI'],'us_unknown':True})
    def test_empty_detail_not_guessed(self):
        val=self.snapshots({'locations':[{'id':'US','name':'United States','count':1}],'locations/US':[]})
        self.assertTrue(val['us_unknown']); self.assertEqual(val['us_states'],[])
    def test_bad_region_rejected(self):
        with self.assertRaises(ValueError):
            self.snapshots({'locations':[{'id':'US','name':'United States','count':1}],'locations/US':[{'name':'No known state','count':1}]})
    def test_incomplete_pagination_rejected(self):
        with self.assertRaises(ValueError):
            collect(lambda *_:{'stats':[],'more':True},{},{},date(2026,11,18))

if __name__=='__main__':unittest.main()
