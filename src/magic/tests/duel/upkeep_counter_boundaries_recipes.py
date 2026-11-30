"""Paid counter thresholds, controller boundaries and complete printed upkeep riders."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import card,cost_from_oracle,step
from counter_condition_recurrence_recipes import exact
from upkeep_followup_counters_recipes import PaidBoard
FAMILY='upkeep_counter_boundaries'
PROFILE=Path(__file__).with_name('data')/'upkeep_counter_boundaries_wave9_profiles.json'
BEAST='__no_token__'

COCOON,QUEST,RECANT,STACK=11161,10812,3866,3908
FAMILY,PREFIX='upkeep_counter_boundaries','UpkeepCounterBoundariesRecipe'
MODES={COCOON:('own_upkeeps','foreign_host','attack_sacrifice','block_sacrifice','removed','countered'),
       QUEST:('reveal_once','noncreature','owner_end','foe_end','short_threshold','decline_reveal','countered'),
       RECANT:('zero','one','two_split','one_of_two','no_mana','removed_target','countered'),
       STACK:('zero_decline','foe_one','owner_one','two','fewer','countered')}


PILOT_IDS=frozenset((11161,10812,3866,3908))
FOLLOWERS={6766: ('cycle', 'already_islands', 'countered'), 762: ('mana_cap', 'tapped_start', 'prevention', 'countered'), 2338: ('paid', 'unaffordable', 'countered'), 3875: ('zero', 'one', 'two_split', 'one_of_two', 'no_mana', 'countered'), 4582: ('growth', 'combat', 'countered'), 3893: ('zero', 'one', 'two_split', 'one_of_two', 'no_mana', 'countered'), 6794: ('own_damage', 'foreign_damage', 'countered'), 4781: ('one_cycle', 'lifecycle', 'countered'), 1838: ('cycle', 'other_controller', 'countered'), 2133: ('zero', 'one', 'two', 'countered'), 3930: ('zero', 'one', 'two', 'player', 'countered'), 3317: ('zero', 'one', 'two', 'endstep', 'countered'), 1840: ('pump', 'countered'), 2247: ('untap', 'countered'), 3938: ('growth', 'combat', 'countered'), 11549: ('own', 'foreign', 'repeat', 'countered'), 3950: ('zero', 'one', 'two_split', 'one_of_two', 'regeneration', 'no_mana', 'countered'), 838: ('zero', 'one', 'endstep', 'player', 'countered'), 3953: ('zero', 'one', 'two', 'foreign', 'countered'), 2156: ('unblocked', 'combat', 'countered'), 16384: ('growth', 'combat', 'countered'), 16840: ('zero', 'one', 'offturn', 'countered'), 17780: ('own_counter', 'foreign_only', 'countered'), 17874: ('roll_low', 'roll_high', 'opposing_upkeep', 'countered'), 18013: ('roll_reset', 'roll_mid', 'roll_high', 'roll_blank', 'opposing_upkeep', 'countered'), 19749: ('normal', 'threshold', 'spectacle', 'combat', 'combat_flying', 'countered')}
MODES.update(FOLLOWERS)
GAPS={3908: ['Actual source-controller AI may choose to sacrifice Smokestack. Exact revised AI branches retain this legal choice; human cases cover two-soot scaling. Alternate simultaneous-trigger order remains uncovered.'], 10812: ['All four Kraken/Leviathan/Octopus/Serpent filter alternatives and direct visibility are not introspected; actual Kraken entry and wrong-family hand retention are covered. AI reveal decline is hardcoded unavailable.'], 17874: ['Seat1 die result cannot be independently identified from the inactive-player network packet. Seat1 has opposing-upkeep and countered controls; seat0 lifecycle uses independently traced RNG, never inferred from P/T.'], 18013: ['Seat1 die result is not assumed symmetric; only opposing-upkeep/countered controls there. Actual human outcomes use independently calculated seeded RNG.'], 762: ['Dream totals are measured by seven real colorless mana payments/exhaustion and refill; no named dream observer.'], 1840: ['Native combined Aura activation is used; independent recipient activation enumeration is not claimed.'], 2338: ['Wage totals measured by actual first upkeep fee and exact control transfer, not a named wage observer.'], 4781: ['Uses legal remove-fade-before-tapping ordering; alternate simultaneous-trigger ordering is not separately exposed by this legacy callback.']}
EXCLUDED_VARIANTS={(10812,'decline_reveal',1)} | {(c,m,1) for c in (17874,18013) for m in MODES[c] if m not in ('opposing_upkeep','countered')}
WITNESSES=frozenset(('Arcbound Worker', 'Armor Thrull', 'Chromatic Star', 'Counterspell', 'Darksteel Gargoyle', 'Darksteel Relic', 'Elvish Mystic', 'Fervor', 'Forest', 'Giant Growth', 'Giant Spider', 'Grizzly Bears', 'Hunger of the Howlpack', 'Island', 'Kraken Hatchling', 'Lightning Bolt', 'Memnite', 'Millstone', 'Mountain', 'Murder', 'Naturalize', 'Tidal Influence', 'Twiddle', 'Uthden Troll', 'Walking Corpse'))
def seed_for(csvid,mode):
    if csvid in (17874,18013):
        return {'roll_low':2,'roll_reset':2,'roll_high':48,'roll_blank':97}.get(mode,9002)
    return 9002

@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())


def classify(record,csvid):
    if (csvid not in MODES or record.get('layout')!='normal' or record.get('card_faces')
            or record.get('selected_face')):
        raise ValueError('normal whole upkeep primary required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'])


def variants(shape):
    csvid=shape['csvid']
    return [f'{mode}_{seat}' for seat in (0,1) for mode in MODES[csvid]
            if (csvid,mode,seat) not in EXCLUDED_VARIANTS]


def validate_variants(shape,chosen):
    if (type(chosen) is not list or not chosen or any(type(v) is not str for v in chosen)
            or len(set(chosen))!=len(chosen) or set(chosen)-set(variants(shape))):
        raise ValueError('unique supported upkeep variants required')


def spec(declaration,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):
        raise ValueError('complete pinned upkeep source required')
    shape=classify(record,pin['registry']['csvid'])
    if (declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int
            or declaration['version']!=2 or not exact(declaration.get('params'),shape)
            or declaration.get('oracle_text')!=record['oracle_text']):
        raise ValueError('exact typed upkeep declaration required')
    validate_variants(shape,declaration.get('variants'))
    return dict(shape,family=FAMILY)


def validate_witnesses(oracle,rows):
    pins=profiles()
    if (set(pins)!={'sources','witnesses'} or set(pins['witnesses'])!=WITNESSES
            or {p['registry']['csvid'] for p in pins['sources'].values()}!=MODES.keys()):
        raise ValueError('complete primary and witness set required')
    for group,entries in pins.items():
        for name,pin in entries.items():
            row=rows.get(name,{})
            if (not exact(oracle.get(name),pin['oracle']) or not exact(row,pin['registry'])
                    or row.get('kind')!='card' or row.get('handler') in (None,'0','NULL')
                    or oracle[name].get('layout')!=('token' if name==BEAST else 'normal')):
                raise ValueError('upkeep Oracle or registry changed: '+name)
            if group=='sources':
                if row['handler']=='card_dummy':
                    raise ValueError('implemented upkeep primary required')
                classify(oracle[name],row['csvid'])


def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_variants(shape,chosen)
    validate_witnesses(oracle,rows)
    if shape['csvid']!=csvid or profiles()['sources'][name]['registry']['csvid']!=csvid:
        raise ValueError('exact source identity required')
    cases=[]
    for variant in chosen:
        mode,seat=variant.rsplit('_',1)
        board=Board(rows[name],int(seat),mode,rows,oracle)
        board.run()
        cases.append(dict(name=f'UpkeepCounterBoundariesRecipe_{csvid}_{variant}',card=name,fixture='empty_main',
                          seed=seed_for(csvid,mode),setup=board.setup,steps=board.steps,
                          _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],
                                       oracle_text=declaration['oracle_text'],untested_components=list(GAPS.get(csvid,())))))
    return cases


class PilotBoard(PaidBoard):
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        if self.id==COCOON:
            self.add('host','Grizzly Bears',q if m=='foreign_host' else p)
            self.add('other','Giant Spider',q)
            if m=='block_sacrifice': self.add('attacker','Grizzly Bears',q)
            if m=='removed': self.add('removal','Naturalize',q,'hand')
        elif self.id==QUEST:
            self.add('eligible','Kraken Hatchling',p,'hand')
            self.add('wrong_type','Grizzly Bears',p,'hand')
            for n in range(4):
                self.add('top_'+str(n),'Forest' if m=='noncreature' else 'Grizzly Bears',p,'library')
        elif self.id==RECANT:
            self.add('own','Grizzly Bears',p)
            self.add('away','Giant Spider',q)
            self.add('untouched','Forest',q)
            if m=='removed_target': self.add('removal','Murder',q,'hand')
        else:
            own=3 if m=='two' else 2
            away=3 if m=='two' else 2 if m=='fewer' else 1
            for seat,count in ((p,own),(q,away)):
                for n in range(count): self.add(f'fuel_{seat}_{n}','Memnite',seat)

    def go(self,seat,*,decisions=None):
        assert seat==1-self.active
        self.emit('advance_turn')
        self.emit('untap_step',player=seat)
        if decisions: decisions()
        self.emit('upkeep_step',player=seat)
        self.choices()
        self.emit('assert_stack')
        self.emit('turn',player=seat)
        self.active=seat

    def upkeep(self,*,accept=False,reveal=True):
        self.go(self.foe)
        def decisions():
            if accept and self.owner==0: self.emit('choose_trigger','source',player=self.owner)
            if self.id==QUEST and self.owner==0:
                self.emit('choose_dialog',player=0,value=int(not reveal) if self.mode!='noncreature' else 0)
        self.go(self.owner,decisions=decisions)

    def replay(self,action):
        before=deepcopy((self.objects,self.life,self.active))
        self.emit('capture')
        action()
        self.emit('record_state')
        self.emit('restore')
        self.emit('ai_roundtrip')
        self.objects,self.life,self.active=deepcopy(before)
        action()
        self.emit('assert_recorded_state')

    def countered(self):
        self.pending('source',target='host' if self.id==COCOON else None)
        self.emit('announce_spell','source')
        self.pending('counter',response=True)
        self.settle(response=True)
        self.move('source','graveyard')
        self.move('counter','graveyard')
        self.go(self.foe)
        self.go(self.owner)
        if self.id==COCOON: self.growth(0)
        if self.id==QUEST:
            self.emit('cleanup')
            self.choices()
        self.receipt()

    def growth(self,n):
        self.count('host',n)
        self.stats('host',n)

    def fight(self,*,block=False):
        attacker='attacker' if block else 'host'
        self.emit('begin_attackers')
        self.emit('attack',attacker,value=1)
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        if block: self.emit('block','host',attacker,value=1)
        self.settle()
        self.move('source','graveyard')
        if not block: self.emit('assert_zone_multiplicity',player=self.owner,zone=3,index=self.id,value=1)
        self.growth(1)
        self.emit('advance_combat')
        if block: self.emit('assert_zone_multiplicity',player=self.owner,zone=3,index=self.id,value=1)
        self.emit('combat_damage')
        self.settle()
        if block:
            self.move('attacker','graveyard')
            self.observe('host','damage',2)
        else: self.life[self.owner if self.active==self.foe else self.foe]-=3
        self.emit('end_combat_step')
        self.settle()
        self.receipt()

    def cocoon(self):
        self.cast('source','battlefield',target='host')
        self.growth(0)
        self.go(self.foe)
        self.growth(0)
        self.go(self.owner)
        self.growth(1)
        if self.mode=='attack_sacrifice': self.fight()
        elif self.mode=='block_sacrifice':
            self.go(self.foe)
            self.fight(block=True)
        elif self.mode=='removed':
            self.cast('removal','graveyard',target='source')
            self.move('source','graveyard')
            self.go(self.foe)
            self.go(self.owner)
            self.growth(1)
            self.receipt()
        else:
            self.go(self.foe)
            self.growth(1)
            self.go(self.owner)
            self.growth(2)
            self.receipt()

    def quest_end(self):
        if self.owner==0: self.emit('choose_trigger','source',player=0)
        self.emit('choose_zone_card',player=self.owner,value=self.rows['Kraken Hatchling']['csvid'])
        self.emit('cleanup')
        self.emit('refresh')
        self.choices()
        self.move('eligible','battlefield')
        self.stats('eligible')
        self.observe('eligible','sick',1)
        self.count('source',3,'quest')
        self.receipt()

    def quest(self):
        self.cast('source','battlefield')
        self.count('source',0,'quest')
        limit=3 if self.mode in ('owner_end','foe_end') else 2 if self.mode=='short_threshold' else 1
        for n in range(limit):
            self.upkeep(accept=True,reveal=self.mode!='decline_reveal')
            expected=0 if self.mode in ('noncreature','decline_reveal') else n+1
            self.count('source',expected,'quest')
            self.emit('assert_zone_card',player=self.owner,zone=2,index=0,
                      value=self.rows['Forest' if self.mode=='noncreature' else 'Grizzly Bears']['csvid'])
            self.receipt()
        if limit==3:
            if self.mode=='foe_end':
                # advance_turn executes the owner's actual end-step wrapper first.
                # Decline its legal optional placement before testing the foe's end step.
                if self.owner==0: self.emit('choose_trigger','source',player=0)
                self.emit('choose_zone',player=self.owner,value=-1)
                self.go(self.foe)
                self.count('source',3,'quest')
                self.receipt()
            self.replay(self.quest_end)
        elif self.mode=='short_threshold':
            self.emit('cleanup')
            self.choices()
            self.count('source',2,'quest')
            self.receipt()

    def recant_activation(self,selected):
        self.pool(self.owner,[0,0,1,0,0,0],fund=True)
        self.emit('can_activate','source',value=1)
        for ref in selected: self.emit('choose_target',ref,player=self.owner)
        if self.mode=='one_of_two': self.emit('choose_cancel_target',player=self.owner)
        self.emit('activate','source',value=1)
        self.choices()
        self.pool(self.owner)
        self.move('source','graveyard')
        self.emit('assert_stack',value=1)
        if self.mode=='removed_target':
            self.pool(self.foe,cost_from_oracle(self.oracle['Murder']),fund=True)
            self.emit('choose_target','away',player=self.foe)
            self.emit('cast','removal',value=1)
            self.emit('assert_stack',value=2)
            self.settle()
            self.move('removal','graveyard')
            self.move('away','graveyard')
        self.settle()
        for ref in selected:
            if not(self.mode=='removed_target' and ref=='away'): self.move(ref,'hand')
        self.receipt()

    def recantation(self):
        self.cast('source','battlefield')
        level=0 if self.mode in ('zero','no_mana') else 1 if self.mode=='one' else 2
        for _ in range(level): self.upkeep(accept=True)
        if self.mode=='no_mana':
            self.emit('can_activate','source',value=0)
            self.receipt()
            return
        selected=[] if level==0 else ['away'] if self.mode in ('one','one_of_two') else ['own','away']
        if self.mode=='two_split': self.replay(lambda:self.recant_activation(selected))
        else: self.recant_activation(selected)

    def stack_upkeep(self,seat,soot,*,add=False):
        remaining=[ref for ref,obj in self.objects.items() if ref.startswith('fuel_') and obj['player']==seat and obj['zone']=='battlefield']
        victims=remaining[:min(soot,len(remaining))]
        def decisions():
            # Production AI sacrifice selection is automatic; do not force an unoffered target.
            if seat==0:
                for ref in victims: self.emit('choose_target',ref,player=seat)
            if seat==self.owner: self.emit('choose_dialog',player=seat,value=0 if add else 1)
        self.go(seat,decisions=decisions)
        if seat==self.owner==1 and soot:
            self.move('source','graveyard')
        else:
            for ref in victims: self.move(ref,'graveyard')
        self.receipt()

    def smokestack(self):
        self.cast('source','battlefield')
        self.stack_upkeep(self.foe,0)
        self.stack_upkeep(self.owner,0,add=self.mode!='zero_decline')
        if self.mode=='zero_decline':
            self.stack_upkeep(self.foe,0)
            return
        self.stack_upkeep(self.foe,1)
        if self.mode=='foe_one': return
        higher=self.mode in ('two','fewer')
        self.stack_upkeep(self.owner,1,add=higher)
        if self.objects['source']['zone']=='graveyard': return
        if higher:
            self.stack_upkeep(self.foe,2)
            if self.mode=='two': self.stack_upkeep(self.owner,2)

    def run(self):
        self.emit('turn',player=self.owner)
        self.emit('present_ai_dialogs',value=1)
        for seat in (0,1): self.pool(seat,fund=True)
        self.receipt()
        if self.mode=='countered': self.countered()
        else: {COCOON:self.cocoon,QUEST:self.quest,RECANT:self.recantation,STACK:self.smokestack}[self.id]()


class ExpandedBoard(PilotBoard):
    def cast(self,ref,zone,*,target=None):
        if self.objects[ref]['name']=='Twiddle':
            self.pending(ref,target=target)
            self.emit('choose_dialog',player=self.objects[ref]['player'],value=0)
            self.settle()
            self.move(ref,zone)
        else: super().cast(ref,zone,target=target)

    def emit(self,op,*args,**kwargs):
        if op=='choose_mana_source':
            self.steps.append(step(op,ref=args[0]))
        else: super().emit(op,*args,**kwargs)

    def witnesses(self):
        if self.id in PILOT_IDS:
            return super().witnesses()
        p,q,m=self.owner,self.foe,self.mode
        if self.id in (3875,3893,3950):
            typ={3875:('Forest','Mountain'),3893:('Millstone','Fervor'),3950:('Grizzly Bears','Giant Spider')}[self.id]
            self.add('own',typ[0],p)
            self.add('away',typ[1],q)
            self.add('untouched','Walking Corpse' if self.id==3950 else 'Grizzly Bears',q)
            if self.id==3950 and m=='regeneration': self.add('regen','Uthden Troll',q)
        elif self.id==6766:
            self.add('home','Island' if m=='already_islands' else 'Forest',p)
            self.add('away','Island' if m=='already_islands' else 'Mountain',q)
            if m=='removed': self.add('removal','Naturalize',p,'hand')
            self.add('spend_type','Twiddle',q,'hand')
        elif self.id==762:
            self.add('spender','Darksteel Gargoyle',p,'hand')
            self.add('small','Chromatic Star',p,'hand')
            if m=='prevention': self.add('burn','Lightning Bolt',q,'hand')
            if m=='tapped_start': self.add('tap','Twiddle',p,'hand')
        elif self.id==2338:
            if m=='paid':
                self.add('pay_0','Island',p)
                self.add('pay_1','Island',p)
            self.add('blocker','Giant Spider',q)
            self.add('nonflier','Grizzly Bears',q)
        elif self.id in (4582,3938,2156,16384,19749):
            self.add('blocker','Kraken Hatchling' if self.id in (3938,2156) else 'Grizzly Bears',q)
            if self.id==19749:
                for n in range(4): self.add('burn'+str(n),'Lightning Bolt',p,'hand')
                self.add('flying_blocker','Giant Spider',q)
                if m=='combat': self.add('pump','Giant Growth',p,'hand')
        elif self.id==6794:
            self.add('burn','Lightning Bolt',q,'hand')
        elif self.id==4781:
            for seat in (p,q):
                for n in range(4): self.add(f'fuel_{seat}_{n}','Memnite',seat)
        elif self.id==1838:
            self.add('home','Kraken Hatchling',p)
            self.add('away','Kraken Hatchling',q)
            self.add('other','Grizzly Bears',q)
            if m=='other_controller': self.add('prior',self.name,q)
        elif self.id in (2133,3317,838,3930):
            self.add('home','Grizzly Bears',p)
            self.add('away','Giant Spider',q)
            if self.id==838 and m not in ('zero','countered'): self.add('tap','Twiddle',p,'hand')
        elif self.id==1840:
            self.add('land','Forest',p)
            self.add('thrull','Armor Thrull',p)
            self.add('attacker','Grizzly Bears',p)
            self.add('other','Giant Spider',p)
        elif self.id==2247:
            self.add('land','Forest',p)
            self.add('foreign','Mountain',q)
            self.add('tap','Twiddle',p,'hand')
        elif self.id==11549:
            self.add('home','Darksteel Relic',p)
            self.add('away','Millstone',q)
        elif self.id==3953:
            self.add('host','Grizzly Bears',p)
            self.add('away','Giant Spider',q)
        elif self.id==16840:
            self.add('free','Memnite',p,'hand')
            self.add('second','Memnite',p,'hand')
            self.add('one','Elvish Mystic',p,'hand')
            self.add('instant','Twiddle',p,'hand')
            self.add('target','Forest',p)
            self.add('too_big','Grizzly Bears',p,'hand')
        elif self.id==17780:
            self.add('countered_permanent','Arcbound Worker',q if m=='foreign_only' else p,'hand')
        elif self.id==18013 and m=='roll_reset':
            self.add('counter_seed','Hunger of the Howlpack',p,'hand')

    def go(self,seat,*,decisions=None,leave=False):
        super().go(seat,decisions=decisions)
        # The wrapper leaves genuine UPKEEP; only avoid the optional MAIN1 selection.
        # Overridden below by direct implementation when a caller needs that boundary.

    def visit(self,seat,*,decisions=None,leave=False):
        assert seat==1-self.active
        self.emit('advance_turn')
        self.emit('untap_step',player=seat)
        if decisions: decisions()
        self.emit('upkeep_step',player=seat)
        self.choices()
        self.emit('assert_stack')
        if not leave: self.emit('turn',player=seat)
        self.active=seat

    def own_visit(self,*,accept=False,target=None):
        self.visit(self.foe)
        def choices():
            if accept and self.owner==0: self.emit('choose_trigger','source',player=0)
            if target: self.emit('choose_target',target,player=self.owner)
        self.visit(self.owner,decisions=choices)

    def activate_paid(self,fee=None,*,target=None,dialog=None,player_target=None):
        if fee is not None: self.pool(self.owner,fee,fund=True)
        self.emit('can_activate','source',value=1)
        if dialog is not None: self.emit('choose_dialog',player=self.owner,value=dialog)
        if target: self.emit('choose_target',target,player=self.owner)
        if player_target is not None: self.emit('choose_player',player=self.owner,value=player_target)
        self.emit('activate','source',value=1)
        self.choices()
        self.settle()

    def burn(self,ref,recipient):
        seat=self.objects[ref]['player']
        self.pool(seat,cost_from_oracle(self.oracle[self.objects[ref]['name']]),fund=True)
        self.emit('choose_player',player=seat,value=recipient)
        self.emit('cast',ref,value=1)
        self.settle()
        self.move(ref,'graveyard')
        self.life[recipient]-=3

    def battle(self,*,ref='source',blocker='blocker',blocked=True,can_block=True,hit=0,die=False,blocker_dies=False):
        self.emit('begin_attackers')
        self.emit('attack',ref,value=1)
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        if blocked: self.emit('block',blocker,ref,value=int(can_block))
        self.emit('advance_combat')
        self.emit('combat_damage')
        self.settle()
        self.life[self.foe]-=hit
        if blocker_dies: self.move(blocker,'graveyard')
        self.emit('end_combat_step')
        self.settle()
        if die: self.move(ref,'graveyard')

    def verse_destroy(self):
        self.cast('source','battlefield')
        level=0 if self.mode in ('zero','no_mana') else 1 if self.mode in ('one','regeneration') else 2
        for _ in range(level): self.own_visit(accept=True)
        fee=[0]*6
        fee[{3875:4,3893:5,3950:1}[self.id]]=1
        if self.id==3950: fee[0]=1
        if self.mode=='no_mana':
            self.emit('can_activate','source',value=0)
            self.receipt()
            return
        self.pool(self.owner,fee,fund=True)
        chosen=[] if level==0 else ['away'] if self.mode in ('one','one_of_two') else ['own','away']
        if self.mode=='regeneration':
            chosen=['regen']
            self.pool(self.foe,[0,0,0,0,1,0],fund=True)
        for ref in chosen: self.emit('choose_target',ref,player=self.owner)
        if self.mode=='one_of_two': self.emit('choose_cancel_target',player=self.owner)
        self.emit('activate','source',value=1)
        if self.mode=='regeneration':
            self.emit('choose_regeneration','regen')
        self.emit('resolve')
        self.emit('refresh')
        if self.mode=='regeneration':
            self.emit('assert_unused_choices',value=1)
            self.emit('assert_choices_consumed')
            self.pool(self.foe,[0,0,0,0,1,0])
            # The legal regeneration attempt remains unoffered; preserve actual paid mana.
            mana=[[0]*6,[0]*6]
            mana[self.foe][4]=1
        else: self.choices()
        self.move('source','graveyard')
        for ref in chosen: self.move(ref,'graveyard')
        self.receipt(mana=mana if self.mode=='regeneration' else None)

    def creature_upkeeps(self):
        if self.id==19749 and self.mode=='spectacle':
            self.burn('burn0',self.foe)
            self.pool(self.owner,[1,2,0,0,0,0],fund=True)
            self.emit('cast','source',value=1)
            self.settle()
            self.emit('require_card','source',prop='in_play',value=1)
            self.move('source','battlefield')
        else: self.cast('source','battlefield')
        start={4582:0,3938:1,2156:6,16384:0,19749:0}[self.id]
        self.count('source',start)
        self.stats('source',start)
        if self.id==19749 and self.mode=='threshold':
            for n in range(4): self.burn('burn'+str(n),self.owner)
        if self.mode=='combat' and self.id==2156:
            self.own_visit()
            self.count('source',5)
            self.battle(blocker_dies=True)
            self.own_visit()
            self.count('source',6)
            self.own_visit()
            self.count('source',5)
            self.stats('source',5)
            self.receipt()
            return
        self.own_visit(accept=self.id in (4582,3938))
        growth=-1 if self.id==2156 else 1
        if self.id==16384: self.life[self.owner]-=1
        if self.id==19749:
            self.life=[n-1 for n in self.life]
            growth=int(self.life[self.owner]<=10)
        total=start+growth
        self.count('source',total)
        self.stats('source',total)
        if self.mode=='combat':
            if self.id==4582: self.battle(hit=3,blocker_dies=True)
            elif self.id==3938: self.battle(die=True)
            elif self.id==16384:
                self.visit(self.foe)
                self.emit('begin_attackers')
                self.emit('attack','blocker',value=1)
                self.emit('finish_attackers')
                self.emit('begin_blockers')
                self.emit('block','source','blocker',value=0)
                self.emit('advance_combat')
                self.emit('combat_damage')
                self.settle()
                self.life[self.owner]-=2
                self.emit('end_combat_step')
                self.settle()
            elif self.id==19749:
                self.cast('pump','graveyard',target='source')
                self.battle(blocker='flying_blocker',hit=3,blocker_dies=True)
        if self.mode=='combat_flying' and self.id==19749:
            self.battle(can_block=False,hit=4)
        self.receipt()

    def infuser(self):
        self.cast('source','battlefield')
        selected='away' if self.mode=='foreign' else 'home'
        self.own_visit(accept=True,target=selected)
        self.count(selected,1,'charge')
        self.count('home' if selected=='away' else 'away',0,'charge')
        if self.mode=='repeat':
            self.own_visit(accept=True,target=selected)
            self.count(selected,2,'charge')
        self.receipt()

    def wardance(self):
        self.cast('source','battlefield')
        count=0 if self.mode=='zero' else 2 if self.mode=='two' else 1
        for _ in range(count): self.own_visit(accept=True)
        target='away' if self.mode=='foreign' else 'host'
        self.activate_paid(target=target)
        self.move('source','graveyard')
        self.stats(target,count)
        self.receipt()
        self.emit('cleanup')
        self.emit('refresh')
        self.stats(target)
        self.receipt()

    def droplet(self):
        self.cast('source','battlefield')
        recipient=self.foe if self.mode=='foreign_damage' else self.owner
        self.burn('burn',recipient)
        charge=3 if recipient==self.owner else 0
        self.count('source',charge,'charge')
        for seat in (self.foe,self.owner,self.foe):
            def accept():
                if charge and self.owner==0: self.emit('choose_trigger','source',player=0)
            self.visit(seat,decisions=accept)
            if charge:
                charge-=1
                self.life[self.owner]+=1
            self.count('source',charge,'charge')
            self.receipt()

    def artillery(self):
        self.cast('source','battlefield')
        if self.id==838 and self.mode!='zero': self.cast('tap','graveyard',target='source')
        level=0 if self.mode=='zero' else 2 if self.mode=='two' else 1
        for n in range(level):
            if n and self.id==3317: self.life[self.owner]-=n
            self.own_visit(accept=self.id==3930)
        if self.id==838 and self.mode=='endstep':
            self.emit('cleanup')
            self.settle()
            self.life[self.owner]-=level
            self.move('source','graveyard')
            self.receipt()
            return
        if self.id==3317 and self.mode=='endstep':
            self.emit('cleanup')
            self.settle()
            self.life[self.owner]-=level
            self.receipt()
            return
        fee={2133:[1,0,0,0,0,0],3317:[1,0,0,0,0,0],838:[level*2,0,0,0,0,0],3930:[2,0,0,0,1,0]}[self.id]
        self.activate_paid(fee,target=None if self.id==2133 or self.mode=='player' else 'away',
                           player_target=self.foe if self.mode=='player' else None)
        if self.id in (2133,3930): self.move('source','graveyard')
        if self.id==2133:
            self.life=[n-level for n in self.life]
            if level>=2: self.move('home','graveyard')
            else: self.observe('home','damage',level)
            self.observe('away','damage',level)
        elif self.mode=='player': self.life[self.foe]-=level
        else: self.observe('away','damage',level)
        if self.id in (838,3317): self.observe('source','tapped',1)
        self.receipt()

    def tangle(self):
        self.cast('source','battlefield')
        self.count('source',4,'fade')
        left=4
        def visit(seat):
            nonlocal left
            if seat==self.owner: left-=1
            choices=[f'fuel_{seat}_{i}' for i in range(max(0,left))]
            def decide():
                for ref in choices: self.emit('choose_target',ref,player=seat)
            self.visit(seat,decisions=decide)
            for ref in choices: self.observe(ref,'tapped',1)
            if left>=0: self.count('source',left,'fade')
            else: self.move('source','graveyard')
            self.receipt()
        visit(self.foe)
        visit(self.owner)
        if self.mode=='lifecycle':
            for _ in range(4):
                visit(self.foe)
                visit(self.owner)

    def tide(self):
        if self.mode=='other_controller':
            self.emit('can_cast','source',value=0)
            self.receipt()
            return
        self.cast('source','battlefield')
        for counter in (1,2,3,0):
            if counter!=1: self.own_visit()
            shift=-2 if counter==1 else 2 if counter==3 else 0
            self.observe('home','power',shift)
            self.observe('away','power',shift)
            self.stats('other')
            self.receipt()

    def caravan(self):
        self.cast('source','battlefield')
        self.own_visit()
        self.emit('can_activate','source',value=0)
        self.own_visit()
        self.cast('tap','graveyard',target='land')
        self.observe('land','tapped',1)
        self.visit(self.foe,leave=True)
        self.activate_paid(target='land')
        self.observe('land','tapped',0)
        self.emit('can_activate','source',value=0)
        self.receipt()

    def gate(self):
        self.cast('source','battlefield',target='land')
        self.activate_paid(dialog=0,target='thrull' if self.owner==0 else None)
        self.move('thrull','graveyard')
        self.count('source',3,'time')
        self.own_visit()
        self.count('source',2,'time')
        self.emit('begin_attackers')
        self.emit('attack','attacker',value=1)
        self.emit('finish_attackers')
        self.activate_paid(dialog=1)
        self.observe('land','tapped',1)
        self.observe('attacker','power',4)
        self.observe('attacker','toughness',1)
        self.stats('other')
        self.emit('begin_blockers')
        self.emit('advance_combat')
        self.emit('combat_damage')
        self.settle()
        self.life[self.foe]-=4
        self.emit('end_combat_step')
        self.settle()
        self.emit('cleanup')
        self.emit('refresh')
        self.stats('attacker')
        self.receipt()

    def skycaptain(self):
        self.cast('source','battlefield')
        self.visit(self.foe)
        if self.mode=='paid':
            def pay():
                self.emit('choose_dialog',player=self.owner,value=0)
                if self.owner==0:
                    self.emit('choose_mana_source','pay_0')
                    self.emit('choose_mana_source','pay_1')
            self.visit(self.owner,decisions=pay)
            self.emit('begin_attackers')
            self.emit('attack','source',value=1)
            self.emit('finish_attackers')
            self.emit('begin_blockers')
            self.emit('block','nonflier','source',value=0)
            self.emit('block','blocker','source',value=1)
            self.emit('advance_combat')
            self.emit('combat_damage')
            self.settle()
            self.observe('blocker','damage',3)
            self.observe('source','damage',2)
            self.emit('end_combat_step')
            self.settle()
            self.receipt()
        else:
            self.visit(self.owner)
            self.move('source','battlefield')
            self.objects['source']['player']=self.foe
            self.emit('bind_permanent','transferred',player=self.foe,value=self.id,index=-1)
            self.emit('assert_card','transferred',prop='power',value=3)
            self.receipt()

    def foretold(self):
        self.cast('source','battlefield')
        if self.mode!='zero': self.own_visit()
        self.count('source',0 if self.mode=='zero' else 1,'time')
        chosen='free' if self.mode=='zero' else 'instant' if self.mode=='offturn' else 'one'
        if self.mode=='offturn': self.visit(self.foe)
        self.emit('can_activate','source',value=1)
        self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[chosen]['name']]['csvid'])
        if self.mode=='offturn':
            self.emit('choose_target','target',player=self.owner)
            self.emit('choose_dialog',player=self.owner,value=0)
        self.emit('activate','source',value=1)
        self.settle()
        self.move(chosen,'graveyard' if self.mode=='offturn' else 'battlefield')
        if self.mode=='offturn': self.observe('target','tapped',1)
        if self.mode!='offturn': self.stats(chosen)
        self.emit('can_activate','source',value=0)
        self.receipt()

    def heifer(self):
        ref='countered_permanent'
        if self.mode=='foreign_only': self.visit(self.foe)
        self.cast(ref,'battlefield')
        self.count(ref,1)
        if self.mode=='foreign_only': self.visit(self.owner)
        self.cast('source','battlefield')
        self.visit(self.foe)
        def decide():
            if self.mode!='foreign_only':
                self.emit('choose_target',ref,player=self.owner)
                self.emit('choose_dialog',player=self.owner,value=0)
        self.visit(self.owner,decisions=decide)
        if self.mode=='foreign_only': self.move('source','graveyard')
        else:
            self.move(ref,'graveyard')
        self.receipt()

    def fountain(self):
        self.cast('source','battlefield')
        for seat,ref in ((self.foe,'away'),(self.owner,'home')):
            self.visit(seat,decisions=(lambda ref=ref,seat=seat:self.emit('choose_target',ref,player=seat)) if self.mode!='already_islands' else None)
            if seat==self.foe:
                self.emit('activate','away',value=1)
                self.pool(self.foe,[0,0,1,0,0,0])
                self.emit('choose_target','away',player=self.foe)
                self.emit('cast','spend_type',value=1)
                self.emit('choose_dialog',player=self.foe,value=1)
                self.settle()
                self.move('spend_type','graveyard')
        self.emit('cleanup')
        self.settle()
        self.emit('activate','home',value=1)
        self.emit('assert_stack')
        vals=[[0]*6,[0]*6]
        vals[self.owner][2 if self.mode=='already_islands' else 3]=1
        self.receipt(mana=vals)

    def rasputin(self):
        self.cast('source','battlefield')
        self.stats('source')
        if self.mode=='prevention':
            self.pending('burn',target='source')
            if self.owner==0: self.emit('choose_priority',player=0,value=-2)
            for _ in range(3):
                self.emit('choose_priority',player=self.owner,ref='source',value=0)
                self.emit('choose_damage_target','source',player=self.owner)
            self.settle()
            self.move('burn','graveyard')
            self.stats('source')
            self.observe('source','damage',0)
            self.receipt()
            return
        for n in range(7):
            self.emit('can_activate','source',value=1)
            self.emit('activate','source',value=1)
            self.emit('assert_stack')
            self.emit('assert_mana',player=self.owner,value=n+1)
        self.emit('can_activate','source',value=0)
        self.emit('cast','spender',value=1)
        self.settle()
        self.move('spender','battlefield')
        if self.mode=='tapped_start': self.cast('tap','graveyard',target='source')
        self.own_visit()
        self.emit('can_activate','source',value=int(self.mode!='tapped_start'))
        if self.mode!='tapped_start':
            self.emit('activate','source',value=1)
            self.emit('assert_mana',player=self.owner,value=1)
            self.emit('cast','small',value=1)
            self.settle()
            self.move('small','battlefield')
        self.receipt()

    def dice_card(self):
        self.cast('source','battlefield')
        self.stats('source')
        if self.mode=='opposing_upkeep':
            self.visit(self.foe)
            self.stats('source')
            if self.id==18013: self.count('source',0)
            self.receipt()
            return
        if self.id==17874:
            die=1 if self.mode=='roll_low' else 6
            for n in range(die+1):
                self.own_visit()
                if n<die: self.stats('source')
                else: self.move('source','graveyard')
                self.receipt()
            return
        initial=0
        if self.mode=='roll_reset':
            self.cast('counter_seed','graveyard',target='source')
            initial=1
            self.count('source',1)
        expected={'roll_reset':0,'roll_mid':1,'roll_high':2,'roll_blank':0}[self.mode]
        self.own_visit()
        self.count('source',expected)
        self.stats('source',expected)
        self.receipt()

    def run(self):
        if self.id in PILOT_IDS: return super().run()
        self.emit('turn',player=self.owner)
        self.emit('present_ai_dialogs',value=1)
        for seat in (0,1): self.pool(seat,fund=True)
        self.receipt()
        if self.mode=='countered':
            if self.id==1840:
                self.pending('source',target='land')
                self.emit('announce_spell','source')
                self.pending('counter',response=True)
                self.settle(response=True)
                self.move('source','graveyard')
                self.move('counter','graveyard')
                self.receipt()
            else:
                self.pending('source')
                self.emit('announce_spell','source')
                self.pending('counter',response=True)
                self.settle(response=True)
                self.move('source','graveyard')
                self.move('counter','graveyard')
                self.receipt()
            return
        methods={3875:self.verse_destroy,3893:self.verse_destroy,3950:self.verse_destroy,
            4582:self.creature_upkeeps,3938:self.creature_upkeeps,2156:self.creature_upkeeps,16384:self.creature_upkeeps,
            19749:self.creature_upkeeps,11549:self.infuser,3953:self.wardance,6794:self.droplet,
            2133:self.artillery,3317:self.artillery,838:self.artillery,3930:self.artillery,4781:self.tangle,
            1838:self.tide,2247:self.caravan,1840:self.gate,2338:self.skycaptain,16840:self.foretold,
            17780:self.heifer,6766:self.fountain,762:self.rasputin,17874:self.dice_card,18013:self.dice_card}
        methods[self.id]()

Board=ExpandedBoard
