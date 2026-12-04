import json
import unittest
from core import FIELDS
from workshop import *

class WorkshopTests(unittest.TestCase):
    def setUp(self):
        self.d=DEVICES[0]
        self.vals=[self.d[k] for k in ("asset","model","revision","serial")]
        self.notes="Gerät: ORION M100; Arbeit: keine Messung durchgeführt; Messwerte: nicht erhoben"
        self.fields=dict.fromkeys(FIELDS,"")
        self.fields.update(geraet="ORION M100",durchgefuehrte_arbeit="keine Messung durchgeführt",messwerte="nicht erhoben")
    def evidence(self):return report_evidence(json.dumps(self.fields),self.notes)
    def test_exact_identity(self):self.assertEqual(resolve(*self.vals),self.d)
    def test_normalised_identity(self):self.assertEqual(resolve(*(x.lower()+" " for x in self.vals)),self.d)
    def test_wrong_id(self):self.assertIsNone(resolve("DEMO-999",*self.vals[1:]))
    def test_wrong_revision(self):self.assertIsNone(resolve(*self.vals[:2],"B",self.vals[3]))
    def test_wrong_serial(self):self.assertIsNone(resolve(*self.vals[:3],"SYN-0024"))
    def test_missing_field(self):self.assertIsNone(resolve(*self.vals[:3],""))
    def test_wrong_model(self):self.assertIsNone(resolve(self.vals[0],"LUMEN P200",*self.vals[2:]))
    def test_sources(self):self.assertEqual([x["id"] for x in sources(self.d)],["SYN-M100-A"])
    def test_no_identity_no_sources(self):self.assertEqual(sources(None),[])
    def test_label_parser(self):self.assertEqual(parse_label(label_text(self.d)),{k:self.d[k] for k in ("asset","model","revision","serial")})
    def test_duplicate_label(self):
        with self.assertRaises(ValueError):parse_label("Model: ABC\nModell: XYZ")
    def test_offsets(self):
        for row in self.evidence():
            if row["text"]:self.assertEqual(self.notes[row["start"]:row["end"]],row["text"])
    def test_missing_stays_missing(self):self.assertIsNone(self.evidence()[1]["start"])
    def test_negation(self):self.assertEqual(self.evidence()[2]["text"],"keine Messung durchgeführt")
    def test_fabricated_measurement(self):
        self.fields["messwerte"]="42 V"
        with self.assertRaises(ValueError):self.evidence()
    def test_fabricated_field(self):
        self.fields["freigabe"]="ja"
        with self.assertRaises(ValueError):self.evidence()
    def test_duplicate_span_flag(self):
        fields=dict.fromkeys(FIELDS,"");fields["meldung"]="Test"
        self.assertFalse(report_evidence(json.dumps(fields),"Test Test")[1]["unique"])
    def test_export_needs_review(self):
        with self.assertRaises(ValueError):export_draft(self.d,self.notes,self.evidence(),False)
    def test_export_needs_identity(self):
        with self.assertRaises(ValueError):export_draft(None,self.notes,self.evidence(),True)
    def test_export_draft_only(self):
        x=export_draft(self.d,self.notes,self.evidence(),True)
        self.assertEqual(x["release_status"],"NOT_ASSESSED")
        self.assertEqual(x["status"],"DRAFT_ONLY")
        self.assertEqual(x["notes"],self.notes)
        self.assertEqual(len(x["notes_sha256"]),64)
    def test_export_rejects_modified_span(self):
        e=self.evidence();e[0]["text"]="invented"
        with self.assertRaises(ValueError):export_draft(self.d,self.notes,e,True)
if __name__=="__main__":unittest.main()
