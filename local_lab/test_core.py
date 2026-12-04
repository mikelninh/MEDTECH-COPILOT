import unittest
from core import *
class LabTests(unittest.TestCase):
    def setUp(self):
        self.rows=passages(["Display Alarmprotokoll dokumentiert.", "Batterie Modell ABC"])
    def test_page(self):
        self.assertEqual(retrieve(self.rows,"Alarmprotokoll")[0]["page"],1)
    def test_unknown(self):
        self.assertEqual(retrieve(self.rows,"unbekanntxyz"),[])
    def test_source_identity(self):
        self.assertEqual(selected_ids('["P1-1"]',self.rows),["P1-1"])
    def test_fake_source(self):
        with self.assertRaises(ValueError): selected_ids('["P9-9"]',self.rows)
    def test_abstain(self):
        self.assertEqual(selected_ids('[]',self.rows),[])
    def test_invalid_json(self):
        with self.assertRaises(ValueError): selected_ids("not json",self.rows)
    def test_unsafe(self):
        self.assertTrue(blocked("Alarm deaktivieren"))
    def test_exact_notes(self):
        raw=json.dumps({k:"" for k in FIELDS}|{"geraet":"Demo"})
        self.assertEqual(draft_fields(raw,"Gerät Demo")["geraet"],"Demo")
    def test_fabricated_measurement(self):
        raw=json.dumps({k:"" for k in FIELDS}|{"messwerte":"99 V"})
        with self.assertRaises(ValueError): draft_fields(raw,"Keine Messung")
    def test_extra_field(self):
        raw=json.dumps({k:"" for k in FIELDS}|{"freigabe":"ja"})
        with self.assertRaises(ValueError): draft_fields(raw,"ja")
if __name__=="__main__": unittest.main()
