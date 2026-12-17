import unittest
from prospector import connect,save,exclude
from crm import initialize,create_campaign,add_lead,update_status,due

class CRMTests(unittest.TestCase):
    def setUp(self):
        self.db=connect(":memory:")
        self.addCleanup(self.db.close)
        initialize(self.db)
        save(self.db,[{"siren":"123456789","name":"Test"}])
        self.c=create_campaign(self.db,"Campagne A")
    def test_isolation(self):
        other=create_campaign(self.db,"Campagne B")
        add_lead(self.db,self.c,"123456789")
        add_lead(self.db,other,"123456789")
        update_status(self.db,self.c,"123456789","contacté","2026-01-01")
        self.assertEqual(len(due(self.db,"2026-01-02")),1)
    def test_exclusion(self):
        add_lead(self.db,self.c,"123456789")
        exclude(self.db,"123456789")
        self.assertEqual(add_lead(self.db,self.c,"123456789"),0)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM campaign_leads").fetchone()[0],0)
