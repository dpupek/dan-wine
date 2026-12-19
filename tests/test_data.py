import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from tools.validate import ROOT, validate, validators, read
from jsonschema import ValidationError

class DataTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        # Synthetic fixtures deliberately do not depend on the growing journal.
        shutil.copytree(ROOT / "schemas", self.root / "schemas")
        shutil.copyfile(ROOT / "config.json", self.root / "config.json")
        profile = {
            "schema_version": 1, "profile_id": "dan", "updated_on": "2026-12-18",
            "preferred": ["Synthetic preference"], "avoid": [], "style_hypotheses": [],
            "weights": {"finish_tartness":40, "body_structure":25, "fruit_spice":20,
                        "oak_balance":10, "style":5},
            "weight_status": "initial_heuristic"}
        pref = self.root / "preferences/dan.json"
        pref.parent.mkdir(parents=True)
        pref.write_text(json.dumps(profile), encoding="utf-8")
        self.path = self.root / "tastings/2026/12.json"
        self.path.parent.mkdir(parents=True)
        self.record = {
            "schema_version": 1, "id": "87654321-4321-4321-8123-123456789abc",
            "recorded_on": "2026-12-18", "reported_on": None, "tasted_on": None,
            "wine": {"producer": "Synthetic Winery", "label": "Fixture Red",
                     "vintage": None, "varieties": [], "region": None, "identity_notes": None},
            "outcome": "liked", "notes": "Synthetic test observation.",
            "sensory": {**{key: None for key in ("body", "structure", "finish",
                "perceived_tartness", "oak", "fruit", "spice", "astringency",
                "alcohol_heat", "sweetness")}, "descriptors": []},
            "would_purchase_again": None, "flight_id": None,
            "source": {"kind": "user_report", "reference": "Synthetic fixture",
                       "text_kind": "verbatim", "identity_basis": "user_report"}}
        self.data = {"schema_version": 1, "recorded_month": "2026-12",
                     "records": [self.record]}
        self.save()
    def save(self):
        self.path.write_text(json.dumps(self.data), encoding="utf-8")
    def test_valid_fixture(self):
        self.assertEqual(validate(self.root)["tasting"], 1)
    def test_duplicate_id(self):
        self.data["records"].append(copy.deepcopy(self.record))
        self.save()
        with self.assertRaisesRegex(ValueError, "Duplicate record ID"):
            validate(self.root)
    def test_wrong_month(self):
        self.record["recorded_on"] = "2027-01-01"
        self.save()
        with self.assertRaisesRegex(ValueError, "wrong month"):
            validate(self.root)
    def test_rating_not_in_schema(self):
        self.record["rating"] = 95
        self.save()
        with self.assertRaises(ValidationError):
            validate(self.root)
    def test_bad_date(self):
        self.record["recorded_on"] = "2026-12-99"
        self.save()
        with self.assertRaises(ValidationError):
            validate(self.root)
    def test_report_date_before_ingest_is_valid(self):
        self.record["reported_on"] = "2025-11-02"
        self.save()
        self.assertEqual(validate(self.root)["tasting"], 1)
    def test_future_report_date_is_invalid(self):
        self.record["reported_on"] = "2026-12-19"
        self.save()
        with self.assertRaisesRegex(ValueError, "reported_on after recording"):
            validate(self.root)
    def test_bad_weight_total(self):
        p = self.root / "preferences/dan.json"
        profile = read(p)
        profile["weights"]["style"] = 6
        p.write_text(json.dumps(profile))
        with self.assertRaisesRegex(ValueError, "total 100"):
            validate(self.root)
    def test_repeat_tasting_distinct_uuid(self):
        repeat = copy.deepcopy(self.record)
        repeat["id"] = "12345678-1234-4123-8123-123456789abc"
        self.data["records"].append(repeat)
        self.save()
        self.assertEqual(validate(self.root)["tasting"],len(self.data["records"]))
    def evidence(self):
        return {"schema_version":1,"id":"12345678-1234-4123-8123-123456789abc",
                "recorded_on":"2026-12-18","wine":copy.deepcopy(self.record["wine"]),
                "applicability":"vintage_unspecified","metric":"mlf_percent",
                "value":50,"unit":"%","source":{"url":"https://example.com/synthetic",
                "publisher":"Synthetic test","retrieved_on":"2026-12-18",
                "kind":"producer_technical_sheet","summary":"Synthetic fixture only."}}
    def test_evidence_types_and_source(self):
        v = validators(self.root)["evidence"]
        e = self.evidence()
        v.validate(e)
        e["value"] = 101
        with self.assertRaises(ValidationError): v.validate(e)
        e["value"] = 50
        e["unit"] = None
        with self.assertRaises(ValidationError): v.validate(e)
        e["unit"] = "%"
        del e["source"]
        with self.assertRaises(ValidationError): v.validate(e)
    def test_exact_vintage_cannot_be_unknown(self):
        e = self.evidence()
        e["applicability"] = "exact_vintage"
        with self.assertRaises(ValidationError): validators(self.root)["evidence"].validate(e)
        e["wine"]["vintage"] = 2023
        validators(self.root)["evidence"].validate(e)
    def test_duplicate_json_key(self):
        self.path.write_text('{"schema_version":1,"schema_version":1}')
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            validate(self.root)

if __name__ == "__main__":
    unittest.main()
