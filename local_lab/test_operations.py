import unittest
from operations import *
class OperationsTests(unittest.TestCase):
    def test_valid(self):self.assertTrue(validate())
    def test_active(self):self.assertEqual(len(active()),7)
    def test_attention(self):self.assertEqual([x["id"] for x in attention()],["W-101","W-102","W-103"])
    def test_calendar(self):self.assertEqual([x["id"] for x in inspections(days=7)],["W-103","W-104"])
    def test_calendar_30(self):self.assertEqual(len(inspections()),3)
    def test_availability(self):self.assertEqual(dict(availability()),{"unavailable":1,"unknown":1,"recorded_available":1})
    def test_unassigned(self):self.assertEqual(len(unassigned()),2)
    def test_workload(self):self.assertEqual(sum(p["open"] for p in workload())+len(unassigned()),len(active()))
    def test_patterns(self):self.assertEqual([(x["asset"],x["count"]) for x in patterns()],[("DEMO-017",3),("DEMO-024",2)])
    def test_future_excluded(self):self.assertEqual(patterns(date(2026,11,13)),[])
    def test_assign(self):
        new=assign(TASKS,"W-105","T01")
        self.assertEqual(len(unassigned(new)),1)
        self.assertEqual(len(unassigned()),2)
    def test_unknown_owner(self):
        with self.assertRaises(ValueError):assign(TASKS,"W-105","T99")
    def test_done_immutable(self):
        with self.assertRaises(ValueError):assign(TASKS,"W-106","T01")
    def test_handover(self):
        draft=handover(TASKS)
        self.assertIn("W-101",draft);self.assertNotIn("W-106",draft);self.assertIn("Keine Gerätefreigabe",draft)
    def test_handover_person(self):
        draft=handover(TASKS,owner="T02")
        self.assertIn("W-101",draft);self.assertNotIn("W-102",draft)
    def test_duplicate(self):
        with self.assertRaises(ValueError):validate(TASKS+[TASKS[0]])
if __name__=="__main__":unittest.main()
