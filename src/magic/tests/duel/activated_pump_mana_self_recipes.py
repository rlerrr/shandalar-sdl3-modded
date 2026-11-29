"""Whole pinned paid self-pump and printed rider composition."""
from collections import Counter
from contextlib import closing
from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path
import re
from generate_cases import OPS
from recipes import cost_from_oracle, step
from library_search_recipes import wave6_exact as exact
from upkeep_mandatory_payments_recipes import PaidBoard, ZERO, ZONES
from upkeep_damage_and_life_recipes import operations

FAMILY='activated_pump_mana_self'
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
PREFIX = 'ActivatedPumpManaSelfRecipe'
SEED = 9003
WEIRD, PAVEL, SOULEATER, LEECH, DRAGON = 12726, 739, 11617, 10330, 3817
MODES = {
    WEIRD: ('blue', 'red', 'repeat', 'lethal_shrink', 'wrong_color', 'combat', 'replay'),
    PAVEL: ('paid', 'repeat', 'missing_black', 'missing_red', 'combat', 'replay'),
    SOULEATER: ('red', 'life', 'repeat_life', 'one_life_denied', 'red_one_life', 'combat', 'replay'),
    LEECH: ('life', 'once_limit', 'next_turn', 'one_life_denied', 'opponent_turn', 'combat', 'replay'),
    DRAGON: ('pump', 'repeat', 'wrong_color', 'flying', 'echo_pay', 'echo_decline', 'echo_short', 'replay'),
}
CONTROLS = (
    (WEIRD, 'blue', 0), (WEIRD, 'lethal_shrink', 1),
    (PAVEL, 'paid', 0), (PAVEL, 'missing_red', 1),
    (SOULEATER, 'red', 0), (SOULEATER, 'life', 1),
    (LEECH, 'once_limit', 0), (LEECH, 'next_turn', 1),
    (DRAGON, 'echo_pay', 0), (DRAGON, 'flying', 1),
)
SOURCES = {
    WEIRD: 'return_to_ravnica.c', PAVEL: 'legends.c', SOULEATER: 'new_phyrexia.c',
    LEECH: 'alara_reborn.c', DRAGON: 'urza_saga.c',
}
DELTA = {WEIRD: (1, -1), PAVEL: (1, 0), SOULEATER: (1, 0), LEECH: (2, 2), DRAGON: (1, 0)}
GAPS = {
    WEIRD: ['Hybrid casting and activation use only one funded color at a time; simultaneous U/R menu choice is not exercised.'],
    PAVEL: ['The legendary supertype is pinned; a second same-name permanent and legend-rule selection are not exercised.'],
    SOULEATER: ['Paying exactly the final two life and terminal duel exit are not exercised; life1 denial and red payment at life1 are covered.'],
    LEECH: ['Paying exactly the final two life and terminal duel exit are not exercised; life1 denial is covered.'],
    DRAGON: ['Echo is paid with real lands or declined/short; control-change and bounce/recast rearming remain untested.'],
}


PILOTS=set(MODES)
class PilotBoard(PaidBoard):
    def __init__(self, *args):
        super().__init__(*args)
        self.boost = [0, 0]
        self.echo_lands = []
        if self.mode in ('combat', 'flying'):
            self.add('ground', 'Elvish Mystic', self.foe, 'battlefield')
        if self.csvid == DRAGON and self.mode in ('echo_pay', 'echo_decline', 'echo_short', 'flying'):
            names = ('Wastes', 'Wastes', 'Mountain', 'Mountain') if self.owner == 0 else ('Mountain',) * 4
            if self.mode == 'echo_short':
                names = names[1:]
            for n, name in enumerate(names):
                ref = f'echo_{n}'
                self.add(ref, name, self.owner, 'battlefield')
                self.echo_lands.append(ref)

    def stats(self):
        if self.objects['source']['zone'] == 'battlefield':
            self.observe('source', 'in_play', 1)
            for n, stat in enumerate(('power', 'toughness')):
                self.observe('source', stat, int(self.oracle[self.name][stat]) + self.boost[n])

    def cast_source(self):
        self.emit('turn', player=self.owner)
        self.fund(self.foe, ZERO)
        if self.csvid == WEIRD:
            # A single funded hybrid color offers a unique real payment, no menu.
            fee = [0, 0, 2, 0, 0, 0] if self.mode != 'red' else [0, 0, 0, 0, 2, 0]
        else:
            fee = self.cost('source')
        self.fund(self.owner, fee)
        self.emit('cast', ref='source', value=1)
        self.emit('assert_stack', value=1)
        self.mana('assert_mana', self.owner)
        self.resolve()
        self.move('source', 'battlefield')
        self.stats()
        self.state()

    def activate(self, *, fee=None, pay_life=0):
        fee = fee or [0] * 6
        self.fund(self.owner, fee)
        self.emit('require_can_activate', ref='source', value=1)
        if self.csvid == SOULEATER and self.life[self.owner] >= 2:
            # choose_a_number is an actual scripted number prompt for both seats.
            self.emit('choose_number', player=self.owner, value=int(pay_life > 0))
        self.emit('activate', ref='source', value=1)
        self.life[self.owner] -= pay_life
        self.emit('assert_stack', value=1)
        self.mana('assert_mana', self.owner)
        self.emit('assert_life', player=self.owner, value=self.life[self.owner])
        self.stats()  # Cost is immediate; P/T changes only on resolution.
        self.resolve()
        for n, amount in enumerate(DELTA[self.csvid]):
            self.boost[n] += amount
        if int(self.oracle[self.name]['toughness']) + self.boost[1] <= 0:
            self.move('source', 'graveyard')
        self.stats()
        self.state()

    def cleanup(self):
        self.emit('advance_turn')
        self.boost = [0, 0]
        self.emit('refresh')
        self.stats()
        self.state()

    def ready(self):
        self.emit('advance_turn')
        self.emit('untap_step', player=self.foe)
        self.emit('advance_turn')
        self.emit('untap_step', player=self.owner)
        self.emit('turn', player=self.owner)
        self.observe('source', 'sick', 0)

    def combat(self):
        self.emit('begin_attackers')
        self.emit('attack', ref='source', value=1)
        self.observe('source', 'attacking', 1)
        self.emit('finish_attackers')
        self.resolve()
        self.emit('begin_blockers')
        if self.csvid == DRAGON:
            self.emit('block', ref='ground', other='source', value=0)
        self.emit('advance_combat')
        self.observe('source', 'blocked', 0)
        self.emit('combat_damage')
        self.resolve()
        self.emit('end_combat')
        self.life[self.foe] -= int(self.oracle[self.name]['power']) + self.boost[0]
        self.state()

    def echo(self):
        self.emit('advance_turn')
        self.emit('untap_step', player=self.foe)
        self.emit('upkeep_step', player=self.foe)
        self.resolve()
        self.stats()
        self.state()
        self.emit('advance_turn')
        self.emit('untap_step', player=self.owner)
        paid = self.mode in ('echo_pay', 'flying')
        if self.mode != 'echo_short':
            self.emit('choose_dialog', player=self.owner, value=int(not paid))
        if paid and self.owner == 0:
            for ref in self.echo_lands:
                self.emit('choose_mana_source', ref=ref)
        self.emit('upkeep_step', player=self.owner)
        self.resolve()
        if not paid:
            self.move('source', 'graveyard')
        for ref in self.echo_lands:
            self.observe(ref, 'tapped', int(paid))
        self.stats()
        self.state()
        self.emit('turn', player=self.owner)
        if self.mode == 'echo_pay':
            # Echo is entry history, not an unconditional recurring payment.
            self.emit('advance_turn')
            self.emit('untap_step', player=self.foe)
            self.emit('upkeep_step', player=self.foe)
            self.resolve()
            self.emit('advance_turn')
            self.emit('untap_step', player=self.owner)
            self.emit('upkeep_step', player=self.owner)
            self.resolve()
            for ref in self.echo_lands:
                self.observe(ref, 'tapped', 0)
            self.stats()
            self.state()

    def run(self):
        self.cast_source()
        mode, csvid = self.mode, self.csvid
        if csvid == DRAGON and mode in ('echo_pay', 'echo_decline', 'echo_short', 'flying'):
            self.echo()
            if mode == 'flying':
                self.activate(fee=[0, 0, 0, 0, 1, 0])
                self.combat()
            return
        if mode == 'combat':
            self.ready()
        if mode in ('one_life_denied', 'red_one_life'):
            self.life[self.owner] = 1
            self.emit('set_life', player=self.owner, value=1)
        negative = mode in ('one_life_denied', 'wrong_color', 'missing_black', 'missing_red')
        if negative:
            fee = {'wrong_color': [0, 1, 0, 0, 0, 0],
                   'missing_black': [0, 0, 0, 0, 1, 0],
                   'missing_red': [0, 1, 0, 0, 0, 0],
                   'one_life_denied': [0] * 6}[mode]
            self.fund(self.owner, fee)
            self.emit('require_can_activate', ref='source', value=0)
            self.stats()
            self.state(fee)
            return
        if csvid == WEIRD:
            fee, life = ([0, 0, 0, 0, 1, 0] if mode == 'red' else [0, 0, 1, 0, 0, 0]), 0
        elif csvid == PAVEL:
            fee, life = [0, 1, 0, 0, 1, 0], 0
        elif csvid == SOULEATER:
            life = 0 if mode in ('red', 'red_one_life') else 2
            fee = [0, 0, 0, 0, int(not life), 0]
        elif csvid == LEECH:
            fee, life = [0] * 6, 2
            if mode == 'opponent_turn':
                self.cleanup()
        else:
            fee, life = [0, 0, 0, 0, 1, 0], 0
        start = len(self.steps)
        self.activate(fee=fee, pay_life=life)
        if mode == 'replay':
            tail = deepcopy(self.steps[start:])
            self.steps[start:] = [('capture', '', '', '', 0, 0, 0, 0, 0)] + tail + [
                ('record_state', '', '', '', 0, 0, 0, 0, 0),
                ('ai_roundtrip', '', '', '', 0, 0, 0, 0, 0),
                ('restore', '', '', '', 0, 0, 0, 0, 0)] + deepcopy(tail) + [
                ('assert_recorded_state', '', '', '', 0, 0, 0, 0, 0)]
        if mode in ('repeat', 'repeat_life', 'lethal_shrink'):
            for _ in range(3 if mode == 'lethal_shrink' else 1):
                self.activate(fee=fee, pay_life=life)
        if mode == 'once_limit':
            self.emit('require_can_activate', ref='source', value=0)
            self.state()
        if mode == 'next_turn':
            self.emit('require_can_activate', ref='source', value=0)
            self.cleanup()
            self.activate(pay_life=2)
        if mode == 'combat':
            self.combat()
        if self.objects['source']['zone'] == 'battlefield':
            self.cleanup()



class Board(PilotBoard):
    def __init__(self, *args):
        if args[0] in PILOTS:
            super().__init__(*args)
            return
        PaidBoard.__init__(self, *args)
        self.boost = [0, 0]
        self.base = [int(self.oracle[self.name].get(s,0)) for s in ('power','toughness')]
        self.energy = 0
        self.tokens = 0
        self.current = self.owner
        c,m,p,q = self.csvid,self.mode,self.owner,self.foe
        if c==3124:
            self.add('sac','Elvish Mystic',p,'battlefield')
            self.base=[1,1]
        if c==4796 and m in ('foe_seven','foe_six','own_seven'):
            for n in range(6 if m=='foe_six' else 7):
                self.add(f'land_{n}','Forest',p if m=='own_seven' else q,'battlefield')
        if c==8481 and m=='shadow_block':self.add('shadow','Dauthi Slayer',q,'battlefield')
        if c in (8481,8289) and m=='defender':self.add('held','Forest',p,'hand')
        if c==8289 and m=='hellbent':pass
        if c==9453 and m in ('own_warrior','foreign_warrior'):
            self.add('warrior','Goblin Bushwhacker',p if m=='own_warrior' else q,'graveyard')
        if c==14848 and m not in ('foreign_power','below'):
            self.add('power','Vengeful Firebrand',p,'battlefield')
            self.add('one_power','Goblin Tinkerer',p,'battlefield')
        if c==14848 and m in ('foreign_power','below'):
            self.add('power','Vengeful Firebrand',q if m=='foreign_power' else p,'battlefield')
        if c==11004 and m in ('swamp','foreign_swamp','forest'):
            self.add('land','Forest' if m=='forest' else 'Swamp',q if m=='foreign_swamp' else p,'battlefield')
        if c==5284:
            self.add('red_spell','Shock',q,'hand')
            self.add('black_spell','Murder',q,'hand')
            self.deck(q,('Forest',)*12)
        if c==13330 and m=='other_dragon':self.add('dragon','Furnace Whelp',p,'hand')
        if c==13330 and m=='foreign_dragon':self.add('dragon','Furnace Whelp',q,'hand')
        if c==16656 and m in ('team','trample'):
            self.add('team','Elvish Mystic',p,'battlefield')
            self.add('foreign','Elvish Mystic',q,'battlefield')
        if c==16706 and m=='improvise':
            for n in range(2):self.add(f'artifact_{n}','Darksteel Relic',p,'battlefield')
            self.add('foreign_artifact','Darksteel Relic',q,'battlefield')
        if c in (8175,10800,1178,18955,16656) and m in ('flying','untap_self','decline_untap','damage_rider','single_blocker','two_blockers','blue_blocker','green_blocker','trample'):
            self.add('guard','Furnace Whelp' if c==1178 else 'Darksteel Myr' if c==10800 else 'Elvish Mystic' if m!='blue_blocker' else 'Merfolk Looter',q,'battlefield')
        if m=='flying' and 'guard' not in self.objects:self.add('guard','Elvish Mystic',q,'battlefield')
        if c==1178 and m=='two_blockers':self.add('guard2','Furnace Whelp',q,'battlefield')
        if c==1178 and m=='block_two':
            self.add('attacker1','Furnace Whelp',q,'battlefield')
            self.add('attacker2','Furnace Whelp',q,'battlefield')
        if c==8270 and m=='hand_present':self.add('held','Forest',p,'hand')
        if c==18955 and m=='uncounterable':self.add('counter','Counterspell',q,'hand')
        if c==2002 and m=='banding':self.add('bandmate','Elvish Mystic',p,'battlefield')
        if c==8502 and m!='mana':self.add('residual_spell','Jump',p,'hand')

    def stats(self):
        if self.csvid in PILOTS:return super().stats()
        if self.objects['source']['zone']=='battlefield' and not (self.csvid==8502 and self.base==[0,0]):
            self.observe('source','in_play',1)
            for n,prop in enumerate(('power','toughness')):self.observe('source',prop,self.base[n]+self.boost[n])

    def state(self,owner_pool=ZERO):
        super().state(owner_pool)
        if self.csvid==16656:
            self.emit('assert_energy',player=self.owner,value=self.energy)
            self.emit('assert_energy',player=self.foe,value=0)
        if self.csvid==5284 and self.tokens:
            ident=self.rows['Hippo']['csvid']
            self.emit('assert_zone_multiplicity',player=self.foe,zone=1,index=ident,value=self.tokens)
            for prop,value in (('power',1),('toughness',1),('color',8),('token',1)):
                self.emit('assert_matching_permanents',player=self.foe,index=ident,prop=prop,value=value)

    def plain_spell(self,ref,*,target=None,response=False):
        seat=self.objects[ref]['player']
        self.pending_cast(ref,player=seat,target=target,response=response)
        self.resolve();self.move(ref,'graveyard')

    def cast_source(self):
        if self.csvid in PILOTS:return super().cast_source()
        c,m,p=self.csvid,self.mode,self.owner
        self.emit('turn',player=p)
        self.emit('present_ai_dialogs',value=1)
        self.fund(self.foe,ZERO)
        if c==11639:fee=[4,0,0,0,2 if m!='cast_life' else 0,0]
        elif c==4796 and m=='foe_seven':fee=[0,0,0,0,2,0]
        elif c==16706 and m=='improvise':fee=[2,0,0,0,2,0]
        else:fee=self.cost('source')
        self.fund(p,fee)
        if c==11639:self.emit('choose_number',player=p,value=2 if m=='cast_life' else 0)
        if c==14951:self.emit('choose_dialog',player=p,value=0 if m=='dash' else 1)
        if c==16706 and m=='improvise':
            self.emit('choose_dialog',player=p,value=0)
            for n in range(2):self.emit('choose_target',ref=f'artifact_{n}',player=p)
        self.emit('cast',ref='source',value=1)
        if c==11639 and m=='cast_life':self.life[p]-=4
        self.emit('assert_stack',value=1)
        self.mana('assert_mana',p)
        self.emit('assert_life',player=p,value=self.life[p])
        if c==3124 and p==0:self.emit('choose_target',ref='sac',player=p)
        if c==13330:self.emit('choose_player',player=p,value=self.foe)
        if c==18955 and m=='uncounterable':
            self.emit('announce_spell',ref='source')
            self.fund(self.foe,self.cost('counter'))
            self.emit('cast_response',ref='counter',value=1)
            self.emit('assert_stack',value=2)
            self.mana('assert_mana',self.foe)
        self.resolve()
        self.move('source','battlefield')
        if c==3124:self.move('sac','graveyard')
        if c==13330:self.life[self.foe]-=1
        if c==16656:self.energy=2 if m in ('team','trample') else 1
        if c==18955 and m=='uncounterable':self.move('counter','graveyard')
        if c==16706 and m=='improvise':
            for n in range(2):self.observe(f'artifact_{n}','tapped',1)
            self.observe('foreign_artifact','tapped',0)
        self.stats();self.state()
        if c==9149:
            for prop in ('subtype_Elf','subtype_Dragon','subtype_Sliver'):
                self.emit('assert_matching_permanents',player=p,index=c,prop=prop,value=1)

    def pump(self,*,fee=None,delta=None,life=0,menu=None,energy=False,chosen_player=False):
        fee=list(fee if fee is not None else parameters(self.oracle[self.name])['mana'])
        delta=delta or parameters(self.oracle[self.name])['delta']
        self.fund(self.owner,fee)
        self.emit('require_can_activate',ref='source',value=1)
        if menu is not None:self.emit('choose_dialog',player=self.owner,value=menu)
        if self.csvid==11639:self.emit('choose_number',player=self.owner,value=int(life>0))
        # The native unique-opponent cost selection is automatic in this two-seat fixture.
        self.emit('activate',ref='source',value=1)
        self.life[self.owner]-=life
        if energy:self.energy-=1
        self.emit('assert_stack',value=1)
        self.mana('assert_mana',self.owner)
        self.emit('assert_life',player=self.owner,value=self.life[self.owner])
        if energy:self.emit('assert_energy',player=self.owner,value=self.energy)
        self.stats()
        self.resolve()
        for n,v in enumerate(delta):self.boost[n]+=v
        if self.csvid==5284 and chosen_player:self.tokens+=1
        self.stats();self.state()

    def cleanup(self):
        self.emit('advance_turn')
        self.boost=[0,0]
        if self.csvid==8502:self.base=[0,0]
        self.emit('refresh');self.stats();self.state()

    def replay_tail(self,start):
        tail=deepcopy(self.steps[start:])
        self.steps[start:]=[('capture','','','',0,0,0,0,0)]+tail+[
            ('record_state','','','',0,0,0,0,0),('ai_roundtrip','','','',0,0,0,0,0),('restore','','','',0,0,0,0,0)]+deepcopy(tail)+[('assert_recorded_state','','','',0,0,0,0,0)]

    def attack(self,*,blocker=None,legal=False,damage=True,after_declare=None,before_damage=None,double=False,trample=False):
        self.emit('turn',player=self.owner)
        self.emit('begin_attackers');self.emit('attack',ref='source',value=1)
        self.emit('finish_attackers');self.resolve()
        if after_declare:after_declare()
        self.emit('begin_blockers')
        if blocker:self.emit('block',ref=blocker,other='source',value=int(legal))
        self.emit('advance_combat')
        if not damage:return
        if before_damage:before_damage()
        self.emit('combat_damage');self.resolve();self.emit('end_combat')
        power=self.base[0]+self.boost[0]
        if not legal:self.life[self.foe]-=power*(2 if double else 1)
        elif trample:
            self.life[self.foe]-=max(0,power-int(self.oracle[self.objects[blocker]['name']]['toughness']))
            self.move(blocker,'graveyard')
            self.observe('source','damage',int(self.oracle[self.objects[blocker]['name']]['power']))

    def scheduled_skip(self):
        self.emit('advance_scheduled_turn',value=self.foe)
        self.boost=[0,0]
        if self.csvid==8502:self.base=[0,0]
        self.stats();self.state()
        self.emit('advance_scheduled_turn',value=self.foe)
        self.emit('advance_scheduled_turn',value=self.owner)
        self.stats();self.state()

    def totem(self):
        p,m=self.owner,self.mode
        if m=='mana':
            if p==1:self.emit('choose_dialog',player=p,value=0)
            self.emit('activate',ref='source',value=1)
            self.emit('assert_stack',value=0);self.observe('source','tapped',1)
            self.state([0,0,1,0,0,0]);return
        # Overfund query by one blue to expose the native 1UU query while keeping
        # the actual printed 1U fee and the correct one-blue residual visible.
        self.fund(p,[1,0,2,0,0,0])
        self.emit('require_can_activate',ref='source',value=1)
        self.emit('choose_dialog',player=p,value=1)
        self.emit('activate',ref='source',value=1)
        self.emit('assert_stack',value=1)
        self.mana('assert_mana',p,[0,0,1,0,0,0]);self.resolve()
        self.base=[1,2];self.stats();self.observe('source','tapped',0)
        self.state([0,0,1,0,0,0])
        self.plain_spell('residual_spell',target='source')
        self.state()
        if m=='animate':return
        # A fresh animated creature cannot tap for mana; human sole-pump autochooses.
        self.pump(fee=ZERO,delta=[3,3],menu=2 if p==1 else None)
        if m=='skip':self.scheduled_skip()

    def special(self):
        c,m,p,q=self.csvid,self.mode,self.owner,self.foe
        if c in (2680,8502):
            if c==8502:self.totem();return
            if m=='opponent_turn':
                self.emit('advance_scheduled_turn',value=q)
            self.pump(fee=ZERO,delta=[3,3])
            if m in ('once','skip'):self.emit('require_can_activate',ref='source',value=0)
            if m=='skip':self.scheduled_skip()
            return
        if c==11004 and m in ('swamp','foreign_swamp','forest'):
            seat=self.objects['land']['player']
            self.emit('activate',ref='land',value=1)
            self.emit('assert_stack',value=0);self.observe('land','tapped',1)
            pools=[[0]*6,[0]*6];pools[seat][3 if m=='forest' else 1]=2 if m=='swamp' else 1
            self.receipts(pools);return
        if c==8481 and m=='defender':
            self.ready();self.emit('begin_attackers');self.emit('attack',ref='source',value=0);return
        if c==8481 and m=='shadow_block':
            self.emit('advance_turn');self.emit('untap_step',player=q);self.emit('turn',player=q)
            self.emit('begin_attackers');self.emit('attack',ref='shadow',value=1);self.emit('finish_attackers');self.resolve()
            self.emit('begin_blockers');self.emit('block',ref='source',other='shadow',value=1);self.emit('advance_combat')
            self.emit('combat_damage');self.resolve();self.emit('end_combat');self.observe('source','damage',2);self.state();return
        if c==9453 and m in ('own_warrior','foreign_warrior','fresh'):
            legal=m=='own_warrior';self.observe('source','sick',int(not legal))
            self.emit('begin_attackers');self.emit('attack',ref='source',value=int(legal))
            if legal:
                self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat')
                self.emit('combat_damage');self.resolve();self.emit('end_combat');self.life[q]-=5;self.state()
            return
        if c==8289 and m in ('hellbent','defender'):
            self.ready();self.pump();self.emit('begin_attackers');self.emit('attack',ref='source',value=int(m=='hellbent'));return
        if c==14848 and m in ('foreign_power','below'):
            self.fund(p,[4,0,0,1,0,0]);self.emit('require_can_activate',ref='source',value=0);self.state([4,0,0,1,0,0]);return
        if c==5284:
            if m in ('green','repeat','replay'):
                for _ in range(2 if m=='repeat' else 1):self.pump(fee=[0,0,0,1,0,0],delta=[1,1],menu=0,chosen_player=True)
                self.cleanup();return
            if m=='flying':self.ready()
            self.fund(p,[0,0,0,0,0,1] if m=='protection' else [0,0,1,0,0,0])
            self.emit('choose_dialog',player=p,value=1 if m=='protection' else 2)
            # Unique-opponent selection is implicit; preserve the later real draw dialog.
            self.emit('activate',ref='source',value=1);self.emit('assert_stack',value=1);self.mana('assert_mana',p)
            if m!='protection':self.emit('choose_dialog',player=q,value=0)
            self.resolve()
            if m=='protection':
                self.life[q]+=2
                for ref in ('red_spell','black_spell'):self.emit('can_target_creature',ref=ref,other='source',value=0)
            else:
                self.draw(q,1)
                self.attack(blocker='guard',legal=False)
            self.state();self.cleanup()
            if m=='protection':
                for ref in ('red_spell','black_spell'):self.emit('can_target_creature',ref=ref,other='source',value=1)
            return
        if c==8270:
            self.ready()
            start=len(self.steps)
            if m=='flying':
                self.pump(fee=[0,0,0,0,2,0],delta=[0,0],menu=0)
                self.attack(blocker='guard',legal=False,double=True)
            else:
                self.pump(fee=[0,0,0,0,1,0],delta=[1,0],menu=1)
                if m=='replay':self.replay_tail(start)
                self.attack(double=m!='hand_present')
            self.state();self.cleanup();return
        if c==2002:
            toughness=m=='toughness'
            start=len(self.steps)
            self.pump(fee=[0,0,0,0,0,2] if toughness else [1,0,0,0,0,1],delta=[0,2] if toughness else [1,0],menu=int(toughness))
            if m=='power_repeat':self.pump(fee=[1,0,0,0,0,1],delta=[1,0],menu=0)
            if m=='replay':self.replay_tail(start)
            self.cleanup();return
        if c==14951 and m=='dash':
            self.observe('source','sick',0);self.pump();self.attack();self.state()
            self.emit('advance_turn');self.move('source','hand');self.boost=[0,0];self.state();return
        if c==16656:
            if m=='deplete':
                self.pump(fee=ZERO,delta=[1,1],energy=True)
                self.emit('require_can_activate',ref='source',value=0);self.cleanup();return
            if m=='trample':
                self.ready();self.pump(fee=ZERO,delta=[1,1],energy=True)
                def gain():self.energy+=2;self.emit('assert_energy',player=p,value=self.energy)
                self.attack(blocker='guard',legal=True,trample=True,after_declare=gain)
                self.state();self.cleanup();return
            self.pump(fee=ZERO,delta=[1,1],energy=True);self.cleanup();return
        if c==1178 and m in ('single_blocker','two_blockers'):
            self.ready();self.pump()
            self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
            self.emit('block',ref='guard',other='source',value=int(m=='two_blockers'))
            if m=='two_blockers':self.emit('block',ref='guard2',other='source',value=1)
            self.emit('advance_combat')
            self.observe('source','blocked',int(m=='two_blockers'))
            return
        if c==1178 and m=='block_two':
            self.emit('advance_turn');self.emit('untap_step',player=q);self.emit('turn',player=q)
            self.emit('begin_attackers')
            for ref in ('attacker1','attacker2'):self.emit('attack',ref=ref,value=1)
            self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
            for ref in ('attacker1','attacker2'):self.emit('block',ref='source',other=ref,value=1)
            self.observe('source','blocking_count',2);return
        if c==895 and m in ('three','four'):
            for _ in range(3 if m=='three' else 4):self.pump()
            self.emit('advance_turn')
            self.boost=[0,0]
            if m=='four':self.move('source','graveyard')
            self.stats();self.state();return
        if c==2602 and m=='limit':
            for _ in range(3):self.pump(life=1)
            self.fund(p,[0,1,0,0,0,0]);self.emit('require_can_activate',ref='source',value=0);self.state([0,1,0,0,0,0]);return
        if c==13330 and m in ('other_dragon','foreign_dragon'):
            seat=self.objects['dragon']['player'];self.emit('turn',player=seat);self.pending_cast('dragon',player=seat)
            if m=='other_dragon':self.emit('choose_player',player=p,value=q)
            self.resolve();self.move('dragon','battlefield')
            if m=='other_dragon':self.life[q]-=2
            self.state();return
        if c==8175 and m in ('untap_self','decline_untap'):
            self.ready();self.pump()
            self.attack(before_damage=lambda:self.emit('choose_cancel_target' if m=='decline_untap' else 'choose_target',ref='' if m=='decline_untap' else 'source',player=p))
            self.observe('source','tapped',int(m=='decline_untap'));self.state();self.cleanup();return
        if c==10800 and m=='damage_rider':
            self.ready();self.pump()
            self.attack(before_damage=lambda:self.emit('choose_target',ref='guard',player=p))
            self.observe('guard','damage',self.base[0]+self.boost[0]);self.state();self.cleanup();return
        if c==18955 and m in ('blue_blocker','green_blocker'):
            self.ready();self.pump();self.attack(blocker='guard',legal=m=='green_blocker',damage=False);return
        return False

    def run(self):
        if self.csvid in PILOTS:return super().run()
        self.cast_source()
        if self.special() is not False:return
        c,m,p=self.csvid,self.mode,self.owner
        if m in ('foe_six','foe_seven','own_seven','cast_life','improvise','uncounterable'):return
        shape=parameters(self.oracle[self.name]);fee=shape['mana']
        if m=='wrong_color':
            if c==11639:
                # Deny both real payment alternatives, not merely red mana.
                self.life[p]=1;self.emit('set_life',player=p,value=1)
            wallet=[sum(fee),0,0,0,0,0]
            self.fund(p,wallet);self.emit('require_can_activate',ref='source',value=0);self.state(wallet);return
        if m in ('flying','combat'):self.ready()
        start=len(self.steps)
        self.pump(life=1 if c==2602 else 2 if c==11639 and m=='life' else 0,
                  fee=[0]*6 if c==11639 and m=='life' else None)
        if m=='replay':
            tail=deepcopy(self.steps[start:]);self.steps[start:]=[('capture','','','',0,0,0,0,0)]+tail+[
                ('record_state','','','',0,0,0,0,0),('ai_roundtrip','','','',0,0,0,0,0),('restore','','','',0,0,0,0,0)]+deepcopy(tail)+[('assert_recorded_state','','','',0,0,0,0,0)]
        if m=='repeat':self.pump(life=1 if c==2602 else 0)
        if m=='flying':self.attack(blocker='guard' if 'guard' in self.objects else None,legal=False);self.state()
        if c==7973 and m=='combat':
            self.attack();self.life[p]+=self.base[0]+self.boost[0];self.state()
        self.cleanup()


FOLLOWERS={
 8481:('pump','repeat','wrong_color','replay','defender','shadow_block'),
 4796:('pump','repeat','wrong_color','replay','foe_six','foe_seven','own_seven','flying'),
 8175:('pump','repeat','wrong_color','replay','untap_self','decline_untap'),
 2680:('pump','once','skip','opponent_turn'),8502:('mana','animate','pump','skip'),
 3124:('pump','repeat','wrong_color','replay','flying'),
 9149:('pump','repeat','wrong_color','replay'),
 11639:('pump','life','wrong_color','replay','cast_life','flying'),
 10800:('pump','repeat','wrong_color','replay','damage_rider'),
 895:('pump','repeat','wrong_color','replay','three','four','flying'),
 11004:('pump','repeat','wrong_color','replay','swamp','foreign_swamp','forest'),
 5284:('green','repeat','protection','flying'),
 8270:('pump','hand_present','flying','replay'),
 13330:('pump','repeat','wrong_color','replay','other_dragon','foreign_dragon'),
 2602:('pump','repeat','wrong_color','replay','limit'),
 8289:('pump','repeat','wrong_color','replay','hellbent','defender'),
 7973:('pump','repeat','wrong_color','replay','combat'),
 1178:('pump','repeat','wrong_color','replay','single_blocker','two_blockers','block_two'),
 9453:('pump','repeat','wrong_color','replay','own_warrior','foreign_warrior','fresh'),
 14848:('pump','repeat','wrong_color','replay','below','foreign_power'),
 2002:('power','toughness','power_repeat','replay'),
 14951:('pump','repeat','wrong_color','replay','dash'),
 16656:('pump','team','deplete','trample'),
 16706:('pump','repeat','wrong_color','replay','improvise','flying'),
 18955:('pump','repeat','wrong_color','replay','uncounterable','blue_blocker','green_blocker'),
}
MODES.update(FOLLOWERS)
GAPS.update({
 895:['Printed banding is pinned; grouped band declarations and assignment control have no current DSL operation. Flying and the third/fourth activation end-step distinction are exercised.'],
 2002:['Both printed activated modes are paid and resolved. Printed banding is pinned; grouped band declarations and assignment control have no current DSL operation.'],
 1178:['Menace final block declaration and two allowed defending assignments are exercised; multiple-blocker damage assignment is untested.'],
 5284:['Hippo identity, creator-derived1/1 green token characteristics are exercised; direct Hippo subtype is absent from the current read-only subtype aliases.'],
 8502:['Printed animation is1U; the positive calibration funds1UU and asserts the correct one-blue residual before spending it on real Jump. Exact two-mana global query availability remains untested.'],
 3124:['Real entry sacrifice and resulting1/1 are exercised with a single eligible creature. Multiple differently sized sacrifices and optional zero-sacrifice entry remain untested.'],
 9149:['Changeling is sampled through Elf, Dragon and Sliver subtype receipts, rather than enumerating every creature subtype.'],
})


def parameters(record):
    for line in record['oracle_text'].splitlines():
        m=re.search(r'^(.*?): (?:This creature|This permanent|Pavel Maliki) gets ([+-]\d+)/([+-]\d+) until end of turn',line)
        if not m:continue
        cost=m[1];mana=[0]*6
        for symbol in re.findall(r'\{([^}]+)\}',cost):
            if symbol in ('E',):continue
            if symbol=='R/P':mana[4]+=1
            elif symbol=='U/R':mana[2]+=1
            elif symbol.isdigit():mana[0]+=int(symbol)
            elif symbol in 'BUGRW':mana['CBUGRW'.index(symbol)]+=1
            else:raise ValueError('Unreviewed cost')
        return dict(delta=[int(m[2]),int(m[3])],mana=mana,printed_cost=cost)
    raise ValueError('Exact printed self pump required')


@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())


def classify(record,csvid):
    pin=profiles()['sources'].get(record.get('name'))
    if csvid not in MODES or not pin or pin['registry']['csvid']!=csvid or not exact(record,pin['oracle']):raise ValueError('Whole pinned self-pump primary required')
    return dict(csvid=csvid,pump=parameters(record))


def variants(shape):return [f'{mode}_{seat}' for mode in MODES[shape['csvid']] for seat in (0,1)]


def spec(declaration,record):
    pin=profiles()['sources'].get((record or {}).get('name'))
    if not pin:raise ValueError('Pinned primary required')
    shape=classify(record,pin['registry']['csvid']);chosen=declaration.get('variants')
    if (declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int or declaration['version']!=2
        or declaration.get('oracle_text')!=record['oracle_text'] or not exact(declaration.get('params'),shape)
        or not isinstance(chosen,list) or not chosen or any(type(v)is not str for v in chosen)
        or len(chosen)!=len(set(chosen)) or set(chosen)-set(variants(shape))):raise ValueError('Exact self-pump declaration required')
    return dict(shape,family=FAMILY)


def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses'} or {p['registry']['csvid'] for p in data['sources'].values()}!=set(MODES):raise ValueError('Exact source scope required')
    for role,group in data.items():
        for name,pin in group.items():
            row=rows.get(name,{})
            if not exact(pin,dict(oracle=oracle.get(name),registry=row)) or row.get('handler') in (None,'0','NULL','card_dummy'):raise ValueError(f'Changed source/witness {name}')
            if role=='sources' and (pin['oracle']['layout']!='normal' or row['kind']!='card'):raise ValueError('Normal primary required')


def label(csvid,mode,seat):return f'{PREFIX}_{csvid}_{mode}_{seat}'


def expand(name,csvid,declaration,shape,selected,rows,oracle):
    validate_witnesses(oracle,rows)
    if rows[name]['csvid']!=csvid or shape['csvid']!=csvid:raise ValueError('Exact identity required')
    ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};cases=[]
    for variant in selected:
        mode,seat=variant.rsplit('_',1);b=Board(csvid,name,mode,int(seat),rows,oracle);b.run()
        setup=[dict(name=ids[c],ref=r,player=p,zone=zones[z]) for r,p,z,c,s in b.setup]
        assert all(s==0 for *_,s in b.setup)
        gaps=GAPS.get(csvid,[])+profiles()['sources'][name].get('gaps',[])
        covered=declaration['oracle_text'].splitlines()
        if csvid in (895,2002):
            covered=[line for line in covered if 'banding' not in line.lower()]
            if csvid==895:covered.insert(0,'Flying')
        cases.append(dict(name=label(csvid,mode,int(seat)),card=name,fixture='empty_main',seed=SEED,setup=setup,steps=operations(b.steps),
           _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],
                        covered_clauses=covered,untested_components=gaps)))
    return cases
