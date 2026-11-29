"""Pinned source and witness validation for the optional upkeep cohort."""
import copy
import unittest
import upkeep_choices_and_recursion_recipes as model


class ChoicesAndRecursionGuards(unittest.TestCase):
    def setUp(self):
        self.pins = model.profiles()
        merged = self.pins["sources"] | self.pins["witnesses"]
        self.oracle = {name: entry["oracle"] for name, entry in merged.items()}
        self.rows = {name: entry["registry"] for name, entry in merged.items()}

    def test_complete_pins_and_declarations(self):
        model.validate_witnesses(self.oracle, self.rows)
        self.assertEqual(len(self.pins["sources"]), 15)
        for name, pin in self.pins["sources"].items():
            record = pin["oracle"]
            shape = model.classify(record, pin["registry"]["csvid"])
            selected = model.variants(shape)
            declaration = dict(family=model.FAMILY, version=2, params=shape,
                               oracle_text=record["oracle_text"], variants=selected)
            self.assertEqual(model.spec(declaration, record)["csvid"], shape["csvid"])
            for changed in (dict(declaration, version=True), dict(declaration, variants=selected + selected[:1])):
                with self.assertRaises(ValueError):
                    model.spec(changed, record)
            with self.assertRaises(ValueError):
                model.spec(declaration, dict(record, oracle_text=record["oracle_text"] + "changed"))

    def test_changed_source_or_witness_fails_closed(self):
        for group in ("sources", "witnesses"):
            for name in self.pins[group]:
                altered = dict(self.oracle)
                altered[name] = dict(altered[name], oracle_id="changed")
                with self.assertRaises(ValueError):
                    model.validate_witnesses(altered, self.rows)
                altered_rows = copy.deepcopy(self.rows)
                altered_rows[name]["csvid"] += 1
                with self.assertRaises(ValueError):
                    model.validate_witnesses(self.oracle, altered_rows)
