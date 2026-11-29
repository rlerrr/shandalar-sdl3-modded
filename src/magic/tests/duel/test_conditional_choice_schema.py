"""Normal discovery tests for the proposed overlay only; never imports a generated card suite."""
import importlib.util
from pathlib import Path
import copy
import unittest

def setUpModule():
    global candidate, native_options
    path = Path(__file__).resolve().with_name('generate_cases.py')
    # Only source validation is needed: execute the isolated appended validator
    # without importing live generators or loading/mutating card data.
    source = path.read_text(encoding='utf-8')
    suffix = source[source.index('CONDITIONAL_ROOT_OPS ='):]
    namespace = {}
    exec(compile(suffix, str(path), 'exec'), namespace)
    candidate = namespace['validate_conditional_sequence']
    native_options = namespace['conditional_dialog_options']

class ConditionalSchema(unittest.TestCase):
    def root(self):
        return {'op':'choose_dialog_if_offered','player':0,'prompt':' Cast\n Pass',
                'source_csvid':12482,'answer':'Cast','index':0}
    def frame(self, root=None):
        return [root or self.root(), {'op':'seal_conditional_choice'},
                {'op':'resolve'}, {'op':'finish_conditional_choice','value':1}]
    def validate(self, steps):
        candidate(steps, {106,1147,12482})
    def test_dialog_and_required_children(self):
        frame=self.frame();frame.insert(1,{'op':'choose_x','player':0,'value':1})
        frame.insert(2,{'op':'choose_player','player':0,'value':1})
        self.validate(frame)
    def test_zone_and_target_roots(self):
        for op in ('choose_zone_if_offered','choose_target_if_offered'):
            root={'op':op,'player':1,'prompt':'Select target creature.','value':106}
            if op.endswith('target_if_offered'): root['ref']='bear'
            self.validate(self.frame(root))
    def test_old_operations_need_no_frame(self):
        self.validate([{'op':'choose_zone_card','player':0,'value':106},{'op':'resolve'}])
    def test_bad_identity_actor_prompt_answer_and_fields(self):
        changes=[('player',-1),('player',True),('source_csvid',999999),('source_csvid',True),
                 ('prompt',''),('prompt','x'*128),('prompt','Cast\x00Pass'),
                 ('answer','Pass'),('answer','Cast\nPass'),('index',1),('index',True)]
        for key,value in changes:
            with self.subTest(key=key,value=value):
                root=self.root();root[key]=value
                with self.assertRaises(ValueError):self.validate(self.frame(root))
        root=self.root();root['unknown']=0
        with self.assertRaises(ValueError):self.validate(self.frame(root))
    def test_duplicate_dialog_answer_rejected(self):
        root=self.root();root['prompt']=' Cast\n Cast'
        with self.assertRaises(ValueError):self.validate(self.frame(root))
    def test_native_header_blank_marker_and_disabled_slots(self):
        examples=[('Heading\n Cast\n Pass','Cast',0),('Cast\n Cast\n Pass','Cast',0),
                  ('Heading\n\n Cast\n\nPass','Pass',1),('Heading\n\n Cast\n\n Pass',' Pass',1),
                  ('Heading\n >Cast\n Pass','Cast',0),
                  (' _Locked\n Cast\n Pass','Cast',1)]
        for prompt,answer,index in examples:
            with self.subTest(prompt=prompt):
                root=self.root();root.update(prompt=prompt,answer=answer,index=index)
                self.validate(self.frame(root))
        self.assertEqual(native_options('Heading\n\n Cast\n\nPass'),[('Cast',True),('Pass',True)])
        # Native skips spaces BEFORE blank newlines, not again after them.
        self.assertEqual(native_options('Heading\n\n Cast\n\n Pass'),[('Cast',True),(' Pass',True)])
        self.assertEqual(native_options(' _Locked\n Cast\n Pass'),[('_Locked',False),('Cast',True),('Pass',True)])
    def test_physical_line_header_blank_disabled_and_tab_mistakes_rejected(self):
        examples=[('Heading\n Cast\n Pass','Cast',1),('Heading\n\n Cast\n Pass','Cast',2),
                  (' _Cast\n Pass','_Cast',0),('Heading\n Pass','Heading',0),
                  ('\tCast\n Pass','Cast',0)]
        for prompt,answer,index in examples:
            root=self.root();root.update(prompt=prompt,answer=answer,index=index)
            with self.subTest(prompt=prompt):
                with self.assertRaises(ValueError):self.validate(self.frame(root))
    def test_declared_same_kind_followups_are_valid(self):
        frame=self.frame();frame.insert(1,{'op':'choose_dialog','player':0,'value':1})
        self.validate(frame)
        root={'op':'choose_target_if_offered','player':1,'prompt':'Select target creature.','value':106,'ref':'bear'}
        frame=self.frame(root);frame.insert(1,{'op':'choose_target','player':1,'ref':'giant'})
        self.validate(frame)
    def test_unclosed_nested_unsealed_and_extra_actions_rejected(self):
        frames=[self.frame()[:-1], self.frame()[1:], [self.root(),{'op':'resolve'}],
                [self.root(),self.root()], self.frame()[:3]+[{'op':'refresh'}]+self.frame()[3:],
                [self.root(),{'op':'set_life','player':0,'value':20}]+self.frame()[1:]]
        for frame in frames:
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):self.validate(frame)
    def test_absent_receipt_still_requires_real_action(self):
        for receipt in (-1,0,1):
            frame=self.frame();frame[-1]['value']=receipt;self.validate(frame)
            frame.pop(2)
            with self.assertRaises(ValueError):self.validate(frame)
        for receipt in (-2,2,True,None):
            frame=self.frame();frame[-1]['value']=receipt
            with self.subTest(receipt=receipt):
                with self.assertRaises(ValueError):self.validate(frame)

    def test_recipe_step_iterator_matches_list_in_emitted_archive(self):
        from contextlib import closing
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        import generate_cases
        from case_archive import CaseArchiveReader
        steps=[{'op':'assert_life','player':0,'value':20},
               {'op':'assert_life','player':1,'value':20}]
        class Stream:
            recipe_count=0
            def __init__(self, streamed):self.streamed=streamed
            def __len__(self):return 1
            def __iter__(self):
                yield dict(name='ConditionalIteratorRegression',card='Grizzly Bears',
                           fixture='empty_main',seed=9034,setup=[],
                           _source_file='iterator-regression.json',
                           steps=(iter(copy.deepcopy(steps)) if self.streamed else copy.deepcopy(steps)))
        data=Path(generate_cases.__file__).with_name('data')
        emitted=[]
        with TemporaryDirectory() as tmp:
            for streamed in (False,True):
                out=Path(tmp)/str(streamed)
                with patch.object(generate_cases,'CaseStream',return_value=Stream(streamed)):
                    generate_cases.build(data,out)
                with closing(CaseArchiveReader(out/'duel_cases.bin')) as reader:
                    body=reader.load(0)
                self.assertEqual(len(body[2]),2)
                emitted.append(body)
        self.assertEqual(emitted[0],emitted[1])

    def x_frame(self, value=0, player=0, action='cast'):
        return [dict(op='choose_x_if_offered',ref='source',player=player,source_csvid=106,prompt='Choose X',value=value),
                dict(op='choose_player',player=player,value=1-player),dict(op='seal_conditional_choice'),
                dict(op=action,ref='source',value=1),dict(op='finish_conditional_choice',value=-1)]
    def test_conditional_x_accepts_zero_positive_and_bounded_values_for_both_cast_paths(self):
        for value in (0,2,200000):
            for player in (0,1):
                for action in ('cast','cast_response'):self.validate(self.x_frame(value,player,action))
    def test_conditional_x_rejects_wrong_identity_prompt_value_and_action(self):
        for key,value in [('player',True),('player',2),('source_csvid',True),('source_csvid',999999),
                          ('value',True),('value',-1),('value',200001),('prompt','Choose X '),('ref','')]:
            frame=self.x_frame();frame[0][key]=value
            with self.subTest(key=key,value=value):
                with self.assertRaises(ValueError):self.validate(frame)
        for action in ('activate','resolve','combat_damage'):
            with self.assertRaises(ValueError):self.validate(self.x_frame(action=action))
        frame=self.x_frame();frame[3]['ref']='other'
        with self.assertRaises(ValueError):self.validate(frame)
        for field in ('ref','source_csvid','value'):
            frame=self.x_frame();del frame[0][field]
            with self.assertRaises(ValueError):self.validate(frame)
    def test_conditional_x_archive_keeps_x_separate_from_source_identity(self):
        from contextlib import closing
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        import generate_cases
        from case_archive import CaseArchiveReader
        steps=[dict(op='set_mana',player=p,color=c,value=2 if p==0 and c==0 else 1 if p==0 and c==4 else 0) for p in (0,1) for c in range(6)]
        frame=self.x_frame(2);frame[0]['source_csvid']=14246
        steps+=frame+[dict(op='require_spell_target_count',ref='source',value=1)]
        class Stream:
            recipe_count=0
            def __len__(self):return 1
            def __iter__(self):
                yield dict(name='ConditionalXArchive',card="Crater's Claws",fixture='empty_main',seed=9037,
                           setup=[dict(ref='source',name="Crater's Claws",player=0,zone='hand')],
                           steps=steps,_source_file='conditional-x-archive.json')
        with TemporaryDirectory() as tmp:
            with patch.object(generate_cases,'CaseStream',return_value=Stream()):
                generate_cases.build(Path(generate_cases.__file__).with_name('data'),Path(tmp))
            with closing(CaseArchiveReader(Path(tmp)/'duel_cases.bin')) as archive:body=archive.load(0)
        row=body[2][12]
        self.assertEqual(row,('choose_x_if_offered','source','','Choose X',0,2,0,14246,0))
        self.assertEqual(body[2][-1],('require_spell_target_count','source','','',0,1,0,0,0))

if __name__=='__main__':unittest.main()
