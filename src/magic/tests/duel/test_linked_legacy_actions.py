"""Strict linked-legacy schema/transport guards; no engine execution.

Run this private text file directly with Python after the root validator lands,
then copy it into the duel test suite if desired. Existing granted/attached
legacy records retain their four-field, registered-CSVID encoding.
"""
from contextlib import closing, redirect_stdout
from io import StringIO
from itertools import product
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = next(p for p in Path(__file__).resolve().parents
            if (p/'src/magic/tests/duel/generate_cases.py').is_file())
DUEL = ROOT/'src/magic/tests/duel'
sys.path.insert(0,str(DUEL))
import generate_cases as gen
from case_archive import CaseArchiveReader, CaseArchiveWriter

LINKED = ('can_activate_linked_legacy','activate_linked_legacy','choose_linked_regeneration')
ATTACHED = ('can_activate_granted_legacy','activate_granted_legacy')
FIELDS = {'op','ref','player','index','value'}


def action(op=LINKED[0],**changes):
    return dict(op=op,ref='provider',player=0,index=0,value=1)|changes


def raw_step(step):
    return (step['op'],step['ref'],'','',step.get('player',0),step['value'],0,step['index'],0)


class LinkedLegacyActionSchemaTests(unittest.TestCase):
    def validate(self,step):
        return gen.validate_linked_legacy_action(step)

    def test_valid_boundaries_preserve_exact_named_fields(self):
        self.assertEqual(gen.LINKED_LEGACY_ACTIONS,set(LINKED))
        self.assertTrue(set(LINKED)<=gen.OPS)
        self.assertTrue(set(LINKED)<=gen.REF_OPS)
        for op,actor,slot,value in product(LINKED,(0,1),(0,18),(0,1)):
            step=action(op,player=actor,index=slot,value=value)
            with self.subTest(step=step):
                self.assertEqual(set(step),FIELDS)
                original=dict(step)
                self.validate(step)
                self.assertEqual(step,original)

    def test_missing_and_extra_fields_are_rejected(self):
        for op in LINKED:
            good=action(op)
            for missing in FIELDS:
                bad={k:v for k,v in good.items() if k!=missing}
                with self.subTest(op=op,missing=missing),self.assertRaises(ValueError):self.validate(bad)
            for extra in ('other','zone','color','property','counter_kind','owner'):
                with self.subTest(op=op,extra=extra),self.assertRaises(ValueError):self.validate(good|{extra:0})

    def test_actors_are_exact_zero_or_one_integers(self):
        for op,bad in product(LINKED,(-1,2,True,False,0.0,1.0,'0','1',None)):
            with self.subTest(op=op,actor=bad),self.assertRaises(ValueError):self.validate(action(op,player=bad))

    def test_link_slots_are_exact_zero_through_eighteen_integers(self):
        for op,bad in product(LINKED,(-1,19,2147483647,True,False,0.0,18.0,'0','18',None)):
            with self.subTest(op=op,index=bad),self.assertRaises(ValueError):self.validate(action(op,index=bad))

    def test_receipts_reject_python_boolean_and_numeric_lookalikes(self):
        for op,bad in product(LINKED,(-1,2,True,False,0.0,1.0,'0','1',None)):
            with self.subTest(op=op,value=bad),self.assertRaises(ValueError):self.validate(action(op,value=bad))

    def test_provider_and_operation_are_explicit(self):
        for op,bad in product(LINKED,('',None,False,0,[])):
            with self.subTest(op=op,ref=bad),self.assertRaises(ValueError):self.validate(action(op,ref=bad))
        for bad in (*ATTACHED,'activate_linked','',None,False):
            with self.subTest(op=bad),self.assertRaises(ValueError):self.validate(action(bad))

    def test_raw_archive_roundtrip_keeps_independent_actor_and_link_slot(self):
        steps=[action(op,player=actor,index=slot,value=value)
               for op,actor,slot,value in product(LINKED,(0,1),(0,18),(0,1))]
        for step in steps:self.validate(step)
        # Actor1 on a provider controlled by0 is intentional: the linked legacy
        # can grant an activation to a different player. Runtime verifies links.
        metadata=('LinkedLegacyTransport','Grizzly Bears','transport-only','Schema transport only.','empty_main',123)
        cards=[('provider',0,1,106,0)]
        expected=[raw_step(step) for step in steps]
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
            path=Path(temp)/'raw.bin'
            archive=CaseArchiveWriter(path)
            archive.add(metadata,cards,expected)
            archive.finish()
            with closing(CaseArchiveReader(path)) as decoded:
                self.assertEqual(decoded.names,['LinkedLegacyTransport'])
                self.assertEqual(decoded.load(0),(metadata,cards,expected))


class AttachedLegacyCompatibilityTests(unittest.TestCase):
    def test_original_four_field_schema_and_registered_source_id(self):
        for op,value in product(ATTACHED,(0,1)):
            step=dict(op=op,ref='provider',index=106,value=value)
            gen.validate_granted_legacy_action(step,{106})
            with self.assertRaises(ValueError):gen.validate_granted_legacy_action(step|dict(player=0),{106})
            with self.assertRaises(ValueError):gen.validate_granted_legacy_action(step|dict(index=18),{106})
            for field in ('index','value'):
                with self.subTest(op=op,field=field),self.assertRaises(ValueError):
                    gen.validate_granted_legacy_action(step|{field:True},{106,1})


class LinkedLegacyGenerationTests(unittest.TestCase):
    def compile(self,steps):
        temp=tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(temp.cleanup)
        root=Path(temp.name);data=root/'data';output=root/'generated'
        path=data/'cases/cards/001/provider.json'
        path.parent.mkdir(parents=True)
        oracle=json.loads((DUEL/'data/oracle.json').read_bytes())
        record=oracle['cards']['Grizzly Bears']
        def write(name,value):(data/name).write_text(json.dumps(value),encoding='utf8')
        write('oracle.json',dict(version=1,source=oracle['source'],cards={'Grizzly Bears':record}))
        write('oracle_aliases.json',dict(version=1,aliases={},custom_cards={}))
        write('fixtures.json',dict(version=1,fixtures=dict(empty_main=dict(cards=[],mana=[[0]*6,[0]*6]))))
        write('unimplemented.json',dict(version=1,cases={}))
        path.write_text(json.dumps(dict(version=1,card='Grizzly Bears',csvid=106,cases=[
            dict(name='LinkedLegacyGenerated',fixture='empty_main',seed=123,
                 setup=[dict(name='Grizzly Bears',ref='provider',player=0,zone='battlefield')],steps=steps)])),encoding='utf8')
        with redirect_stdout(StringIO()):gen.build(data,output,csvids=[106])
        return output

    def test_normal_loading_validates_then_preserves_both_encodings(self):
        linked=[action(op,player=actor,index=slot,value=value)
                for op,actor,slot,value in product(LINKED,(0,1),(0,18),(0,1))]
        attached=[dict(op=op,ref='provider',index=106,value=1) for op in ATTACHED]
        with patch.object(gen,'validate_linked_legacy_action',wraps=gen.validate_linked_legacy_action) as validate:
            output=self.compile(linked+attached)
        self.assertEqual(validate.call_count,len(linked))
        with closing(CaseArchiveReader(output/'duel_cases.bin')) as decoded:
            header,cards,steps=decoded.load(0)
            self.assertEqual(cards,[('provider',0,1,106,0)])
            self.assertEqual(steps,[raw_step(step) for step in linked+attached])
            self.assertEqual(header[0],'LinkedLegacyGenerated')
        manifest=json.loads((output/'manifest.json').read_bytes())['cases']
        self.assertEqual(len(manifest),1)
        self.assertEqual(manifest[0]['filter'],'Behavior.LinkedLegacyGenerated')

    def test_normal_loading_rejects_bad_fields_and_unknown_provider_reference(self):
        invalid=[{k:v for k,v in action().items() if k!='player'},action(other='provider'),
                 action(player=True),action(index=19),action(index=False),action(value=True),action(ref='missing')]
        for bad in invalid:
            message='Invalid action in LinkedLegacyGenerated' if bad.get('ref')=='missing' else 'linked legacy actions require'
            with self.subTest(step=bad):
                with patch.object(gen,'validate_linked_legacy_action',wraps=gen.validate_linked_legacy_action) as validate:
                    with self.assertRaisesRegex(ValueError,message):self.compile([bad])
                validate.assert_called_once_with(bad)


if __name__=='__main__':unittest.main()
