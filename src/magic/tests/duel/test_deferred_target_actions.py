"""Strict identity-target inputs and real generated archive transport."""
from contextlib import closing
import unittest
from unittest.mock import patch

import generate_cases as gen
from case_archive import CaseArchiveReader
import test_internal_effect_actions as fixtures


def decision(**changes):
    return dict(op='choose_target_card',player=0,index=0,value=6744)|changes


class DeferredTargetActionTests(unittest.TestCase):
    def test_registered_future_identity_and_seats(self):
        self.assertIn('choose_target_card',gen.OPS)
        for chooser in (0,1):
            for owner in (0,1):
                step=decision(player=chooser,index=owner)
                before=dict(step)
                gen.validate_deferred_target_choice(step,{6744})
                self.assertEqual(step,before)

    def test_exact_fields(self):
        good=decision()
        for missing in good:
            with self.subTest(missing=missing),self.assertRaises(ValueError):
                gen.validate_deferred_target_choice({k:v for k,v in good.items() if k!=missing},{6744})
        for extra in ('ref','other','zone','owner','property','color'):
            with self.subTest(extra=extra),self.assertRaises(ValueError):
                gen.validate_deferred_target_choice(good|{extra:0},{6744})

    def test_seats_are_strict_integer_players(self):
        for field in ('player','index'):
            for value in (-1,2,True,False,0.0,'0',None):
                with self.subTest(field=field,value=value),self.assertRaises(ValueError):
                    gen.validate_deferred_target_choice(decision(**{field:value}),{6744})

    def test_only_registered_integer_card_ids(self):
        for value in (-1,999999,True,False,6744.0,'6744',None):
            with self.subTest(value=value),self.assertRaises(ValueError):
                gen.validate_deferred_target_choice(decision(value=value),{0,1,6744})
        with self.assertRaises(ValueError):
            gen.validate_deferred_target_choice(decision(),{106})

    def test_generated_transport_needs_no_predicted_live_ref(self):
        helper=fixtures.InternalEffectActionTests()
        try:
            steps=[decision(player=1,index=0),decision(player=0,index=1,value=106)]
            with patch.object(gen,'validate_deferred_target_choice',wraps=gen.validate_deferred_target_choice) as validate:
                output=helper.compile(steps)
            self.assertEqual(validate.call_count,2)
            with closing(CaseArchiveReader(output/'duel_cases.bin')) as archive:
                header,cards,decoded=archive.load(0)
            self.assertEqual(decoded,[
                ('choose_target_card','','','',1,6744,0,0,0),
                ('choose_target_card','','','',0,106,0,1,0)])
        finally:
            helper.doCleanups()

    def test_generator_rejects_an_extra_bound_reference(self):
        helper=fixtures.InternalEffectActionTests()
        try:
            with self.assertRaises(ValueError):
                helper.compile([decision(ref='provider')])
        finally:
            helper.doCleanups()


if __name__=='__main__':
    unittest.main()
