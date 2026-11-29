"""Independent whole-record and unavailable-source gates for this private cohort."""
import copy
import unittest
import activated_pump_sacrifice_costs_recipes as model

class SacrificeCostGuards(unittest.TestCase):
    def setUp(self):
        self.pins=model.profiles()
        merged=self.pins["sources"]|self.pins["witnesses"]
        self.oracle={n:p["oracle"] for n,p in merged.items()}
        self.rows={n:p["registry"] for n,p in merged.items()}
        self.rows.update({n:p["registry"] for n,p in self.pins["tokens"].items()})

    def test_whole_record_and_exact_disjoint_reservation(self):
        self.assertEqual(len(self.pins["sources"]),20)
        model.validate_witnesses(self.oracle,self.rows)
        for name,pin in self.pins["sources"].items():
            shape=model.classify(pin["oracle"],pin["registry"]["csvid"])
            declaration=dict(family=model.FAMILY,version=2,params=shape,
                             oracle_text=pin["oracle"]["oracle_text"],variants=model.variants(shape))
            self.assertEqual(model.spec(declaration,pin["oracle"])["csvid"],shape["csvid"])
            for bad in (dict(declaration,version=True),dict(declaration,variants=declaration["variants"]*2)):
                with self.assertRaises(ValueError):model.spec(bad,pin["oracle"])
            changed=copy.deepcopy(pin["oracle"]);changed["oracle_text"]+=" altered"
            with self.assertRaises(ValueError):model.spec(declaration,changed)

    def test_full_witness_pins_and_source_identity_fail_closed(self):
        for group in ("sources","witnesses"):
            for name,pin in self.pins[group].items():
                oracle=dict(self.oracle);oracle[name]=dict(oracle[name],oracle_id="changed")
                with self.assertRaises(ValueError):model.validate_witnesses(oracle,self.rows)
        changed=copy.deepcopy(self.rows);changed["Goblin"]["csvid"]+=1
        with self.assertRaises(ValueError):model.validate_witnesses(self.oracle,changed)
        with self.assertRaises(ValueError):model.classify(dict(layout="transform"),99999)
if __name__=="__main__":unittest.main()
