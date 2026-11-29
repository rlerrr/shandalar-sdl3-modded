"""Real discard/exile/counter payments, temporary pumps and all printed riders."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import card,cost_from_oracle,step
from counter_condition_recurrence_recipes import exact
FAMILY='activated_pump_discard_counter_costs'
PROFILE=Path(__file__).with_name('data')/'activated_pump_discard_counter_costs_wave9_profiles.json'
BEAST='__no_token__'
COUNTER='Counterspell'
ZONES={'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
ZONE_NAMES={n:z for z,n in ZONES.items()}
ZERO=[0]*6

HOUNDS,QUILL,NECRATOG,RETRIBUTION=3580,9850,3016,14349
MODES={HOUNDS:('one','two','spell_only','opposing_hand','cancel','combat','countered'),
       QUILL:('black','green','repeat','self_cost','foreign_only','wrong_color','no_mana','countered'),
       NECRATOG:('top_only','skip_spells','two','own_empty','opposing_only','combat','countered'),
       RETRIBUTION:('one','split','zero','no_mana','target_gone','countered')}


PILOT_IDS=frozenset((3580,9850,3016,14349))
FOLLOWERS={4406: ('x_zero', 'x_three', 'foreign_target', 'sick', 'no_discard', 'countered'), 486: ('one_card', 'foreign_target', 'no_hand', 'short', 'target_gone', 'countered'), 7057: ('artifact', 'artifact_creature', 'two', 'no_artifact', 'opposing_hand', 'countered'), 736: ('no_death', 'one_turn', 'two_turns', 'flying', 'countered'), 13198: ('cast', 'bloodrush', 'paid_return', 'short_return', 'not_attacking', 'opponent_attack', 'countered', 'decline_return'), 8468: ('own_card', 'foreign_card', 'unlinked_exile', 'combat', 'source_dies', 'countered'), 16203: ('team', 'offturn_reset', 'no_hand', 'combat', 'countered')}
MODES.update(FOLLOWERS)
HUMAN_ONLY={(13198,'decline_return')}
GAPS={13198: ['The automatic AI return preference is not forced to decline; human decline and real insufficient-payment contrasts are distinct.'], 486: ['Random discard identity is deliberately made independent of RNG with exactly one legal hand card; no distribution inference is claimed.'], 736: ['Carrion count is independently measured by two real end-step/death visits, legal activation availability and exhaustion; no named carrion observer.'], 14349: ['AI X=0 is only a true legality/unchanged-state probe. Real offered effect/cost selection order is preserved; no unsupported selector is forced.']}
WITNESSES=frozenset(('Arcbound Worker', 'Counterspell', 'Elvish Mystic', 'Forest', 'Giant Growth', 'Giant Spider', 'Grizzly Bears', 'Hill Giant', 'Hunger of the Howlpack', 'Lightning Bolt', 'Memnite', 'Millstone', 'Murder', 'Skinrender', 'Vampire Hounds'))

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
            if seat==0 or (csvid,mode) not in HUMAN_ONLY]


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
        cases.append(dict(name=f'ActivatedPumpDiscardCounterCostsRecipe_{csvid}_{variant}',card=name,fixture='empty_main',
                          seed=9003,setup=board.setup,steps=board.steps,
                          _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],
                                       oracle_text=declaration['oracle_text'],untested_components=list(GAPS.get(csvid,())))))
    return cases


class PaidBoard:
    def __init__(self,record,owner,mode,rows,oracle):
        self.id,self.name = record['csvid'],record['name']
        self.owner,self.foe,self.mode = owner,1-owner,mode
        self.rows,self.oracle = rows,oracle
        self.setup,self.steps,self.objects = [],[],{}
        self.active = owner
        self.life = [20,20]
        self.add('source',self.name,owner,'hand')
        if self.mode == 'countered':
            self.add('counter',COUNTER,self.foe,'hand')
        self.witnesses()

    def add(self,ref,name,seat,zone='battlefield'):
        assert ref not in self.objects
        self.setup.append(card(name,ref,seat,zone))
        self.objects[ref] = dict(name=name,player=seat,zone=zone)

    def emit(self,op,ref='',other='',prop='',*,player=0,value=0,zone=0,index=0,color=0):
        if op in ('untap_step','upkeep_step'):
            self.steps.append(step(op,player=player));return
        if op in ('end_combat_step','advance_scheduled_turn'):
            self.steps.append(step(op,value=value));return
        if op=='activate_response':
            self.steps.append(step(op,ref=ref,value=value));return
        if op=='assert_counter':
            self.steps.append(step(op,ref=ref,counter_kind=prop,value=value));return
        vals=dict(player=player,value=value,index=index,color=color)
        if ref: vals['ref']=ref
        if other: vals['other']=other
        if prop: vals['property']=prop
        if op.startswith('assert_zone'): vals['zone']=ZONE_NAMES[zone]
        self.steps.append(step(op,**vals))

    def observe(self,ref,prop,value):
        self.emit('assert_card',ref,prop=prop,value=value)

    def count(self,ref,value,kind='plus1'):
        self.emit('assert_counter',ref,prop=kind,value=value)

    def stats(self,ref,boost=0):
        record = self.oracle[self.objects[ref]['name']]
        for stat in ('power','toughness'):
            self.observe(ref,stat,int(record[stat])+boost)

    def move(self,ref,zone):
        self.objects[ref]['zone'] = zone

    def pool(self,seat,vals=ZERO,*,fund=False):
        for color,value in enumerate(vals):
            self.emit('set_mana' if fund else 'assert_mana',player=seat,value=value,color=color)
        if fund:
            self.emit('refresh')

    def choices(self):
        self.emit('assert_unused_choices',value=0)
        self.emit('assert_choices_consumed')

    def receipt(self):
        self.emit('assert_stack')
        for seat in (0,1):
            self.emit('assert_life',player=seat,value=self.life[seat])
            self.pool(seat)
            for zone,num in ZONES.items():
                counts = Counter(item['name'] for item in self.objects.values()
                                 if item['zone']==zone and item['player']==seat)
                self.emit('assert_zone',player=seat,zone=num,value=counts.total())
                for name,count in sorted(counts.items()):
                    self.emit('assert_zone_multiplicity',player=seat,zone=num,index=self.rows[name]['csvid'],value=count)

    def pending(self,ref,*,response=False,target=None):
        item = self.objects[ref]
        self.pool(item['player'],cost_from_oracle(self.oracle[item['name']]),fund=True)
        if target:
            self.emit('choose_target',target,player=item['player'])
        self.emit('cast_response' if response else 'cast',ref,value=1)
        self.choices()
        self.emit('assert_stack',value=2 if response else 1)
        self.pool(item['player'])

    def settle(self,*,response=False):
        self.emit('resolve_response' if response else 'resolve')
        self.emit('refresh')
        self.choices()
        self.emit('assert_stack')

    def cast(self,ref,zone,*,target=None):
        self.pending(ref,target=target)
        self.settle()
        self.move(ref,zone)

    def countered(self):
        self.pending('source')
        self.emit('announce_spell','source')
        self.pending('counter',response=True)
        self.settle(response=True)
        self.move('source','graveyard')
        self.move('counter','graveyard')
        self.go(self.foe)
        self.go(self.owner)
        self.receipt()

    def go(self,seat,*,target=None,dialog=None):
        assert seat==1-self.active
        self.emit('advance_turn')
        self.emit('untap_step',player=seat)
        if target:
            self.emit('choose_target',target,player=seat)
        if dialog is not None:
            self.emit('choose_dialog',player=seat,value=dialog)
        self.emit('upkeep_step',player=seat)
        self.choices()
        self.emit('assert_stack')
        self.emit('turn',player=seat)
        self.active = seat


class PilotBoard(PaidBoard):
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        self.minus={}
        if self.id==HOUNDS:
            self.add('noncreature','Lightning Bolt',p,'hand')
            if m not in ('spell_only','opposing_hand'): self.add('first','Grizzly Bears',p,'hand')
            if m=='two': self.add('second','Giant Spider',p,'hand')
            if m=='opposing_hand': self.add('foreign','Grizzly Bears',q,'hand')
        elif self.id==QUILL:
            self.add('fuel','Giant Spider',q if m=='foreign_only' else p)
            self.add('counter_maker','Skinrender',p,'hand')
            if m=='self_cost': self.add('pump','Giant Growth',p,'hand')
        elif self.id==NECRATOG:
            if m in ('top_only','combat'): self.add('bottom','Grizzly Bears',p,'graveyard')
            if m in ('skip_spells','two'):
                self.add('bottom','Grizzly Bears',p,'graveyard')
                self.add('intervening','Lightning Bolt',p,'graveyard')
                self.add('top_creature','Giant Spider',p,'graveyard')
                self.add('top_noncreature','Forest',p,'graveyard')
            if m=='own_empty': self.add('intervening','Lightning Bolt',p,'graveyard')
            self.add('foreign','Hill Giant',q,'graveyard')
        else:
            self.add('donor_a','Grizzly Bears',p)
            self.add('donor_b','Giant Spider',p)
            self.add('target','Arcbound Worker',q,'hand')
            for n in range(2): self.add('target_growth_'+str(n),'Hunger of the Howlpack',p,'hand')
            count=0 if m=='zero' and p==1 else 1 if m in ('one','zero') else 3
            for n in range(count): self.add('cost_growth_'+str(n),'Hunger of the Howlpack',p,'hand')
            if m=='target_gone': self.add('removal','Murder',q,'hand')

    def receipt(self,*,mana=None):
        self.emit('assert_stack')
        for seat in (0,1):
            self.emit('assert_life',player=seat,value=self.life[seat])
            self.pool(seat,ZERO if mana is None else mana[seat])
            for zone,num in ZONES.items():
                counts=Counter(o['name'] for o in self.objects.values() if o['zone']==zone and o['player']==seat)
                self.emit('assert_zone',player=seat,zone=num,value=counts.total())
                for name,count in sorted(counts.items()):
                    self.emit('assert_zone_multiplicity',player=seat,zone=num,index=self.rows[name]['csvid'],value=count)

    def pending(self,ref,*,response=False,target=None):
        if self.id!=QUILL or ref!='source': return super().pending(ref,response=response,target=target)
        fee=[2,0,0,0,0,0]
        fee[3 if self.mode=='green' else 1]=1
        self.pool(self.owner,fee,fund=True)
        self.emit('cast_response' if response else 'cast',ref,value=1)
        self.choices()
        self.emit('assert_stack',value=2 if response else 1)
        self.pool(self.owner)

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

    def cleanup_size(self,ref='source',boost=0):
        self.emit('cleanup')
        self.emit('refresh')
        self.stats(ref,boost)
        self.receipt()

    def attack_hit(self,damage):
        self.emit('begin_attackers')
        self.emit('attack','source',value=1)
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        self.emit('advance_combat')
        self.emit('combat_damage')
        self.settle()
        self.life[self.foe]-=damage
        self.emit('end_combat_step')
        self.settle()
        self.receipt()

    def discard_one(self,ref,boost):
        self.emit('can_activate','source',value=1)
        self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[ref]['name']]['csvid'])
        self.emit('activate','source',value=1)
        self.choices()
        self.emit('assert_stack',value=1)
        self.move(ref,'graveyard')
        self.emit('assert_zone_multiplicity',player=self.owner,zone=3,index=self.rows[self.objects[ref]['name']]['csvid'],value=1)
        self.stats('source',boost-2)
        self.settle()
        self.stats('source',boost)
        self.receipt()

    def hounds(self):
        self.cast('source','battlefield')
        self.stats('source')
        if self.mode in ('spell_only','opposing_hand'):
            self.emit('can_activate','source',value=0)
            self.receipt()
            return
        if self.mode=='cancel':
            self.emit('record_state')
            self.emit('can_activate','source',value=1)
            self.emit('choose_zone',player=self.owner,value=-1)
            self.emit('activate','source',value=0)
            self.choices()
            self.receipt()
            self.emit('assert_recorded_state')
            return
        if self.mode=='combat':
            self.go(self.foe);self.go(self.owner)
        if self.mode=='two':
            def twice():
                self.discard_one('first',2)
                self.discard_one('second',4)
            self.replay(twice)
        else: self.discard_one('first',2)
        if self.mode=='combat': self.attack_hit(4)
        self.cleanup_size()

    def quill_seed(self):
        selected='source' if self.mode=='self_cost' else 'fuel'
        if self.mode=='self_cost': self.cast('pump','graveyard',target='source')
        self.pending('counter_maker')
        self.emit('choose_target',selected,player=self.owner)
        self.settle()
        self.move('counter_maker','battlefield')
        self.minus[selected]=3
        self.count(selected,3,'minus1')
        self.stats(selected,0 if selected=='source' else -3)
        return selected

    def quill(self):
        self.cast('source','battlefield')
        self.stats('source')
        selected=self.quill_seed()
        color=3 if self.mode=='green' else 1
        if self.mode in ('foreign_only','wrong_color','no_mana'):
            fee=[0]*6
            if self.mode!='no_mana': fee[2 if self.mode=='wrong_color' else color]=1
            self.pool(self.owner,fee,fund=True)
            self.emit('can_activate','source',value=0)
            self.count(selected,3,'minus1')
            self.stats('source')
            mana=[[0]*6,[0]*6];mana[self.owner]=fee
            self.receipt(mana=mana)
            return
        times=3 if self.mode in ('repeat','self_cost') else 1
        for n in range(times):
            fee=[0]*6;fee[color]=1
            self.pool(self.owner,fee,fund=True)
            self.emit('can_activate','source',value=1)
            self.emit('choose_target',selected,player=self.owner)
            self.emit('activate','source',value=1)
            self.choices();self.pool(self.owner)
            self.emit('assert_stack',value=1)
            self.minus[selected]-=1
            remaining=self.minus[selected]
            self.count(selected,remaining,'minus1')
            before_boost=(3-remaining if selected=='source' else 0)+n*3
            self.stats('source',before_boost)
            if selected!='source': self.stats(selected,-remaining)
            self.settle()
            self.stats('source',before_boost+3)
            self.receipt()
        self.cleanup_size()

    def grave_order(self):
        for seat in (0,1):
            cards=[o['name'] for o in self.objects.values() if o['player']==seat and o['zone']=='graveyard']
            for index,name in enumerate(cards):
                self.emit('assert_zone_card',player=seat,zone=3,index=index,value=self.rows[name]['csvid'])

    def exile_one(self,ref,boost):
        self.emit('can_activate','source',value=1)
        self.emit('activate','source',value=1)
        self.choices()
        self.emit('assert_stack',value=1)
        self.move(ref,'exile')
        self.emit('assert_zone_multiplicity',player=self.owner,zone=4,index=self.rows[self.objects[ref]['name']]['csvid'],value=1)
        self.grave_order()
        self.stats('source',boost-2)
        self.settle()
        self.stats('source',boost)
        self.receipt()

    def necratog(self):
        self.cast('source','battlefield')
        self.stats('source')
        self.grave_order()
        if self.mode in ('own_empty','opposing_only'):
            self.emit('can_activate','source',value=0)
            self.receipt()
            return
        if self.mode=='combat': self.go(self.foe);self.go(self.owner)
        if self.mode in ('skip_spells','two'): self.exile_one('top_creature',2)
        else: self.exile_one('bottom',2)
        if self.mode=='two': self.exile_one('bottom',4)
        if self.mode=='combat': self.attack_hit(3)
        self.cleanup_size()

    def retribution_seed(self):
        self.go(self.foe)
        self.cast('target','battlefield')
        self.count('target',1)
        self.go(self.owner)
        self.cast('source','battlefield')
        for n in range(2): self.cast('target_growth_'+str(n),'graveyard',target='target')
        self.count('target',3)
        self.stats('target',3)
        amount=0 if self.mode=='zero' and self.owner==1 else 1 if self.mode in ('one','zero') else 3
        counts={'donor_a':0,'donor_b':0}
        for n in range(amount):
            ref='donor_a' if n==0 else 'donor_b'
            self.cast('cost_growth_'+str(n),'graveyard',target=ref)
            counts[ref]+=1
        for ref,count in counts.items(): self.count(ref,count);self.stats(ref,count)
        return counts

    def retribution(self):
        counts=self.retribution_seed()
        if self.mode=='no_mana':
            self.emit('can_activate','source',value=0)
            self.receipt()
            return
        self.pool(self.owner,[0,1,0,0,0,0],fund=True)
        if self.mode=='zero' and self.owner==1:
            self.emit('record_state')
            self.emit('can_activate','source',value=1)
            self.emit('assert_recorded_state')
            self.receipt(mana=[[0,0,0,0,0,0],[0,1,0,0,0,0]])
            return
        self.emit('can_activate','source',value=1)
        spent=0 if self.mode=='zero' else sum(counts.values())
        # The implemented AI path chooses the actual effect target first.
        # Both seats then select real legal cost resources; no AI identity is inferred.
        if self.owner==1: self.emit('choose_target','target',player=self.owner)
        if spent:
            for ref,count in counts.items():
                for _ in range(count): self.emit('choose_target',ref,player=self.owner)
        elif self.owner==0: self.emit('choose_cancel_target',player=self.owner)
        if self.owner==0: self.emit('choose_target','target',player=self.owner)
        self.emit('activate','source',value=1)
        self.choices();self.pool(self.owner)
        self.emit('assert_stack',value=1)
        for ref,count in counts.items():
            left=count if spent==0 else 0
            self.count(ref,left);self.stats(ref,left)
        if self.mode=='target_gone':
            self.pool(self.foe,cost_from_oracle(self.oracle['Murder']),fund=True)
            self.emit('choose_target','target',player=self.foe)
            self.emit('cast','removal',value=1)
            self.emit('assert_stack',value=2)
            self.settle()
            self.move('target','graveyard');self.move('removal','graveyard')
        else:
            self.settle()
            if spent==3: self.move('target','graveyard')
            else:
                self.count('target',3)
                self.stats('target',3-spent)
        self.receipt()
        if self.objects['target']['zone']=='battlefield': self.cleanup_size('target',3)

    def run(self):
        self.emit('turn',player=self.owner)
        self.emit('present_ai_dialogs',value=1)
        for seat in (0,1): self.pool(seat,fund=True)
        self.receipt()
        if self.mode=='countered': self.countered()
        else: {HOUNDS:self.hounds,QUILL:self.quill,NECRATOG:self.necratog,RETRIBUTION:self.retribution}[self.id]()


class ExpandedBoard(PilotBoard):
    def witnesses(self):
        if self.id in PILOT_IDS: return super().witnesses()
        p,q,m=self.owner,self.foe,self.mode
        self.minus={}
        if self.id==7057:
            self.add('noncreature','Lightning Bolt',p,'hand')
            if m not in ('no_artifact','opposing_hand'): self.add('first','Memnite' if m=='artifact_creature' else 'Millstone',p,'hand')
            if m=='two': self.add('second','Memnite',p,'hand')
            if m=='no_artifact': self.add('nonartifact','Grizzly Bears',p,'hand')
            if m=='opposing_hand': self.add('foreign','Millstone',q,'hand')
        elif self.id in (4406,486):
            self.add('home','Grizzly Bears',p)
            self.add('away','Giant Spider',q)
            if m not in ('no_hand','no_discard'): self.add('discarded','Forest',p,'hand')
            if m=='target_gone': self.add('removal','Murder',q,'hand')
        elif self.id==736:
            self.add('first','Elvish Mystic',p)
            self.add('second','Elvish Mystic',q)
            self.add('burn_first','Lightning Bolt',p,'hand')
            self.add('burn_second','Lightning Bolt',p,'hand')
            self.add('nonflier','Grizzly Bears',q)
        elif self.id==13198:
            self.add('attacker','Grizzly Bears',p)
            if m=='paid_return': self.add('second_attacker','Grizzly Bears',p)
            if m=='opponent_attack': self.add('away_attacker','Grizzly Bears',q)
        elif self.id==8468:
            self.add('home','Grizzly Bears',p)
            self.add('away','Giant Spider',q)
            self.add('burn','Lightning Bolt',p,'hand')
            self.add('removal','Murder',q if m=='source_dies' else p,'hand')
            if m=='unlinked_exile': self.add('unlinked','Hill Giant',p,'exile')
        elif self.id==16203:
            self.add('friendly_vampire','Vampire Hounds',p)
            self.add('enemy_vampire','Vampire Hounds',q)
            self.add('nonvampire','Grizzly Bears',p)
            if m!='no_hand': self.add('first','Forest',p,'hand')
            if m=='offturn_reset': self.add('second','Forest',p,'hand')

    def paid_activation(self,fee,*,target=None,x=None,discard=None,random=False):
        self.pool(self.owner,fee,fund=True)
        self.emit('can_activate','source',value=1)
        if x is not None and (x>0 or self.owner==0): self.emit('choose_x',player=self.owner,value=x)
        if target: self.emit('choose_target',target,player=self.owner)
        if discard and not random and self.owner==0:
            self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[discard]['name']]['csvid'])
        self.emit('activate','source',value=1)
        self.choices();self.pool(self.owner)
        self.emit('assert_stack',value=1)
        if discard:
            self.move(discard,'graveyard')
            self.emit('assert_zone_multiplicity',player=self.owner,zone=3,index=self.rows[self.objects[discard]['name']]['csvid'],
                value=sum(o['zone']=='graveyard' and o['player']==self.owner and o['name']==self.objects[discard]['name'] for o in self.objects.values()))

    def fleshgrafter(self):
        self.cast('source','battlefield')
        self.stats('source')
        if self.mode in ('no_artifact','opposing_hand'):
            self.emit('can_activate','source',value=0);self.receipt();return
        self.discard_one('first',2)
        if self.mode=='two': self.discard_one('second',4)
        self.cleanup_size()

    def witch(self):
        self.cast('source','battlefield')
        self.stats('source')
        if self.mode!='sick': self.go(self.foe);self.go(self.owner)
        x=0 if self.mode=='x_zero' else 3
        fee=[x,1,0,0,0,0]
        if self.mode in ('sick','no_discard'):
            self.pool(self.owner,fee,fund=True)
            self.emit('can_activate','source',value=0)
            mana=[[0]*6,[0]*6];mana[self.owner]=fee
            self.receipt(mana=mana);return
        target='away' if self.mode=='foreign_target' else 'home'
        self.paid_activation(fee,target=target,x=x,discard='discarded')
        self.observe('source','tapped',1)
        self.settle()
        self.observe(target,'power',int(self.oracle[self.objects[target]['name']]['power'])+x)
        self.observe(target,'toughness',int(self.oracle[self.objects[target]['name']]['toughness']))
        self.receipt()
        self.emit('cleanup');self.emit('refresh');self.stats(target);self.receipt()

    def helm(self):
        self.cast('source','battlefield')
        fee=[2 if self.mode=='short' else 3,0,0,0,0,0]
        if self.mode in ('no_hand','short'):
            self.pool(self.owner,fee,fund=True)
            self.emit('can_activate','source',value=0)
            mana=[[0]*6,[0]*6];mana[self.owner]=fee
            self.receipt(mana=mana);return
        target='away' if self.mode=='foreign_target' else 'home'
        self.paid_activation(fee,target=target,discard='discarded',random=True)
        if self.mode=='target_gone':
            self.pool(self.foe,cost_from_oracle(self.oracle['Murder']),fund=True)
            self.emit('choose_target',target,player=self.foe)
            self.emit('cast','removal',value=1)
            self.emit('assert_stack',value=2)
            self.settle();self.move(target,'graveyard');self.move('removal','graveyard')
            self.receipt();return
        self.settle();self.stats(target,2);self.receipt()
        self.emit('cleanup');self.emit('refresh');self.stats(target);self.receipt()

    def paid_burn(self,spell,target):
        self.cast(spell,'graveyard',target=target)
        self.move(target,'graveyard')

    def vultures(self):
        self.cast('source','battlefield')
        self.emit('can_activate','source',value=0)
        if self.mode=='no_death':
            self.go(self.foe)
            self.emit('can_activate','source',value=0);self.receipt();return
        self.paid_burn('burn_first','first')
        self.go(self.foe)  # Exactly one true owner end step, then a real new turn.
        self.emit('can_activate','source',value=0)
        if self.mode=='one_turn': self.receipt();return
        self.paid_burn('burn_second','second')
        self.go(self.owner)  # The opposing end step awards the second real carrion counter.
        self.emit('can_activate','source',value=1)
        self.emit('activate','source',value=1)
        self.choices();self.emit('assert_stack',value=1);self.settle()
        self.stats('source',1)
        self.emit('can_activate','source',value=0)
        if self.mode=='flying':
            self.emit('begin_attackers');self.emit('attack','source',value=1);self.emit('finish_attackers')
            self.emit('begin_blockers');self.emit('block','nonflier','source',value=0)
            self.emit('advance_combat');self.emit('combat_damage');self.settle()
            self.life[self.foe]-=2
            self.emit('end_combat_step');self.settle()
        self.receipt();self.cleanup_size()

    def condemned_activation(self,ref):
        self.paid_activation([0]*6,discard=ref)
        self.settle()
        for who in ('source','friendly_vampire'): self.stats(who,1)
        self.stats('enemy_vampire');self.stats('nonvampire')
        self.emit('can_activate','source',value=0)
        self.receipt()

    def condemned(self):
        self.cast('source','battlefield')
        if self.mode=='no_hand': self.emit('can_activate','source',value=0);self.receipt();return
        if self.mode=='combat': self.go(self.foe);self.go(self.owner)
        self.condemned_activation('first')
        if self.mode=='offturn_reset':
            self.go(self.foe)
            self.stats('source');self.stats('friendly_vampire')
            self.emit('can_activate','source',value=1)
            self.condemned_activation('second')
        if self.mode=='combat': self.attack_hit(3)
        self.cleanup_size()
        self.stats('friendly_vampire');self.stats('enemy_vampire');self.stats('nonvampire')

    def maw(self):
        self.cast('source','battlefield');self.stats('source')
        if self.mode=='unlinked_exile': self.emit('can_activate','source',value=0);self.receipt();return
        if self.mode=='source_dies':
            self.cast('removal','graveyard',target='source');self.move('source','graveyard');self.receipt();return
        if self.mode=='combat': self.go(self.foe);self.go(self.owner)
        target='away' if self.mode=='foreign_card' else 'home'
        self.cast('removal' if target=='away' else 'burn','graveyard',target=target)
        self.move(target,'exile')
        owner=self.objects[target]['player']
        self.emit('assert_zone_multiplicity',player=owner,zone=4,index=self.rows[self.objects[target]['name']]['csvid'],value=1)
        self.emit('can_activate','source',value=1)
        if self.owner==0:
            self.emit('choose_zone_card',player=0,value=self.rows[self.objects[target]['name']]['csvid'])
        self.emit('activate','source',value=1)
        self.choices();self.emit('assert_stack',value=1)
        self.move(target,'graveyard')
        self.emit('assert_zone_multiplicity',player=owner,zone=3,index=self.rows[self.objects[target]['name']]['csvid'],value=1)
        self.settle();self.stats('source',2);self.receipt()
        if self.mode=='combat':
            self.emit('begin_attackers');self.emit('attack','source',value=1);self.emit('finish_attackers')
            self.emit('begin_blockers');self.emit('block','away','source',value=1)
            self.emit('advance_combat');self.emit('combat_damage');self.settle()
            self.move('away','exile');self.life[self.foe]-=2
            self.emit('end_combat_step');self.settle()
            self.receipt()
        self.cleanup_size()

    def pyrewild(self):
        if self.mode=='cast': self.cast('source','battlefield');self.stats('source');self.receipt();return
        fee=[1,0,0,0,1,0]
        if self.mode=='not_attacking':
            self.pool(self.owner,fee,fund=True)
            self.emit('can_activate_hand','source',value=0)
            self.emit('activate_hand','source',value=0)
            mana=[[0]*6,[0]*6];mana[self.owner]=fee
            self.receipt(mana=mana);return
        opposite=self.mode=='opponent_attack'
        if opposite: self.go(self.foe)
        attacker='away_attacker' if opposite else 'attacker'
        self.emit('begin_attackers');self.emit('attack',attacker,value=1)
        if self.mode=='paid_return': self.emit('attack','second_attacker',value=1)
        self.emit('finish_attackers')
        self.pool(self.owner,fee,fund=True)
        self.emit('require_can_activate_hand','source',value=1)
        self.emit('choose_dialog',player=self.owner,value=1)
        self.emit('choose_target',attacker,player=self.owner)
        self.emit('activate_hand','source',value=1)
        self.choices();self.pool(self.owner);self.emit('assert_stack',value=1)
        self.move('source','graveyard')
        self.emit('assert_zone_multiplicity',player=self.owner,zone=3,index=self.id,value=1)
        self.settle()
        self.observe(attacker,'power',5);self.observe(attacker,'toughness',3)
        self.emit('begin_blockers');self.emit('advance_combat')
        returning=self.mode=='paid_return'
        available=3 if returning or self.mode in ('decline_return','opponent_attack') else 2 if self.mode=='short_return' else 0
        self.pool(self.owner,[available,0,0,0,0,0],fund=True)
        if self.owner==0 and (returning or self.mode=='decline_return'):
            self.emit('choose_dialog',player=0,value=int(self.mode=='decline_return'))
        self.emit('combat_damage');self.settle()
        damaged=self.owner if opposite else self.foe
        self.life[damaged]-=7 if returning else 5
        if returning: self.move('source','hand')
        mana=[[0]*6,[0]*6]
        mana[self.owner][0]=0 if returning else available
        self.receipt(mana=mana)
        if not available or returning:
            self.emit('end_combat_step');self.settle()
            self.emit('cleanup');self.emit('refresh');self.stats(attacker);self.receipt()

    def run(self):
        if self.id in PILOT_IDS: return super().run()
        self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1)
        for seat in (0,1): self.pool(seat,fund=True)
        self.emit('reset_death_history')
        self.receipt()
        if self.mode=='countered': self.countered();return
        {7057:self.fleshgrafter,4406:self.witch,486:self.helm,736:self.vultures,
         13198:self.pyrewild,8468:self.maw,16203:self.condemned}[self.id]()

Board=ExpandedBoard
