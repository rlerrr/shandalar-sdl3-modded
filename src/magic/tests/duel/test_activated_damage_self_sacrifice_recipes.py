"""Whole-Oracle, identity and explicit human-choice gates for this cohort."""
import copy,unittest
import activated_damage_self_sacrifice_recipes as model
class SelfSacrificeGuards(unittest.TestCase):
 def setUp(self):
  self.pins=model.profiles();merged=self.pins["sources"]|self.pins["witnesses"]
  self.oracle={n:p["oracle"] for n,p in merged.items()}
  self.rows={n:p["registry"] for n,p in merged.items()}
 def test_whole_records_and_versioned_reservation(self):
  self.assertEqual(len(self.pins["sources"]),18);model.validate_witnesses(self.oracle,self.rows)
  for name,pin in self.pins["sources"].items():
   shape=model.classify(pin["oracle"],pin["registry"]["csvid"])
   declaration=dict(family=model.FAMILY,version=2,params=shape,oracle_text=pin["oracle"]["oracle_text"],
                    variants=model.variants(shape))
   self.assertEqual(model.spec(declaration,pin["oracle"])["csvid"],shape["csvid"])
   for bad in (dict(declaration,version=True),dict(declaration,variants=declaration["variants"]*2)):
    with self.assertRaises(ValueError):model.spec(bad,pin["oracle"])
   changed=copy.deepcopy(pin["oracle"]);changed["oracle_text"]+=" changed"
   with self.assertRaises(ValueError):model.spec(declaration,changed)
 def test_witness_changes_and_partial_ai_choice_fail_closed(self):
  for group in ("sources","witnesses"):
   for name,pin in self.pins[group].items():
    changed=dict(self.oracle);changed[name]=dict(changed[name],oracle_id="changed")
    with self.assertRaises(ValueError):model.validate_witnesses(changed,self.rows)
  mine=next(p for p in self.pins["sources"].values() if p["registry"]["csvid"]==11611)
  variants=model.variants(model.classify(mine["oracle"],11611))
  self.assertIn("partial_human_0",variants);self.assertNotIn("partial_human_1",variants)
  with self.assertRaises(ValueError):model.classify(dict(layout="transform"),99999)
if __name__=="__main__":unittest.main()
