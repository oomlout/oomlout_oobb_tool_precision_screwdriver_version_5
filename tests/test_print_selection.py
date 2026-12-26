import csv
import json
import unittest
from unittest.mock import patch
import fitz
import yaml
import catalogue
import working_pieces
import working_selection


class PrintSelection(unittest.TestCase):
    def test_make_all_populates_all_declarations(self):
        import action_make_all
        with patch("action_make_all.build") as build:
            action_make_all.main()
        self.assertTrue(build.call_args.kwargs["populate"])
        self.assertFalse(build.call_args.kwargs["native"])

    def test_all_choices(self):
        root=catalogue.ROOT
        records=catalogue.records()
        handles,caps=working_selection.options(records=records)
        with (root/"assembly/selection.csv").open(encoding="utf-8") as f:
            choices=list(csv.DictReader(f))
        self.assertEqual(len(choices),len(handles)*len(caps))
        self.assertEqual({(r["handle_project"],r["cap_project"]) for r in choices},
                         {(h["project"],c["project"]) for h in handles for c in caps})
        self.assertTrue({"0","00","000"}.issubset({c["size"] for c in caps if c["drive"]=="Phillips"}))
        for folder,record in records:
            if record.get("oobb_details"):
                config=yaml.safe_load((root/"config/part_details"/record["id"]/"working.yaml").read_bytes())
                self.assertTrue(all(record[k]==v for k,v in config.items()))
            if "diameter_bit_main" in record:
                rows=json.loads((folder/"pieces.json").read_bytes())
                for row,spec in zip(rows,working_pieces.specifications(),strict=True):
                    path=folder/row["folder"]
                    self.assertEqual((row["role"],row["index"]),(spec["role"],spec["index"]))
                    self.assertEqual(row["plate_sha256"],catalogue.sha(folder/"3dpr.stl"))
                    self.assertEqual(row["stl_sha256"],catalogue.sha(path/"3dpr.stl"))
                    self.assertEqual(yaml.safe_load((path/"piece.yaml").read_bytes()),row)

    def test_printed_links_on_parts_and_steps(self):
        folder=catalogue.ROOT/"assembly"
        data=json.loads((folder/"assembly_manifest.json").read_bytes())
        expected={data["parts"][key]["direct_url"] for key in data["printed_keys"]}
        self.assertEqual(len(expected),6)
        with fitz.open(folder/"assembly_instructions.pdf") as pdf:
            for numbers in ((2,),(3,4)):
                self.assertTrue(expected.issubset({l["uri"] for i in numbers for l in pdf[i].get_links()}))
