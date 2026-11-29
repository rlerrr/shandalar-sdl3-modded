"""Real paid entry rewards, with exact Oracle records and combat receipts."""
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json

from activated_pump_discard_counter_costs_recipes import PaidBoard
from counter_condition_recurrence_recipes import exact
from recipes import card, cost_from_oracle, step

FAMILY = 'entry_stat_counter_rewards'
PROFILE = Path(__file__).with_name('data') / 'entry_stat_counter_rewards_wave9_profiles.json'
AKOUM, CRUSADE, LAMBHOLT, IVY, JUNIPER, KARSTODERM, SIGIL, MIMIC = 10719,12326,12329,12985,8392,6905,10342,15590
COMMON = ('source_only','own_entry','opposing_entry','nonmatching','two_entries','countered','unfunded','wrong_color','replay')
EXTRA = {
    AKOUM: ('fresh_haste','expiry','self_decline','friendly_decline'),
    CRUSADE: ('source_gone',),
    LAMBHOLT: ('block_lower','block_equal','block_greater','block_source_gone','power_shift'),
    IVY: ('opposing_target','new_target'),
    JUNIPER: ('source_gone',),
    KARSTODERM: ('five_artifacts','artifact_creature'),
    SIGIL: ('one_two','two_one','anthem_gate'),
    MIMIC: ('decline','expiry','new_base'),
}
HUMAN_ONLY = {(AKOUM,'self_decline'),(AKOUM,'friendly_decline'),(MIMIC,'decline')}
GAPS = (
    'Entry wrappers resolve triggers inline; post-trigger-creation response priority and simultaneous entrant ordering are not exercised.',
    'Optional AI refusal is not forced; decline controls use the actual human path. Scripted targets are supplied only to real legal selectors.',
    'This pilot uses sequential paid entries; token-entry and multiple-source compositions remain for calibrated expansion.',
)
WITNESSES = frozenset(('Bloodfire Kavu', 'Chatter of the Squirrel', 'Cliffside Lookout', 'Counterspell', 'Darksteel Relic', 'Disenchant', 'Elvish Mystic', 'Giant Growth', 'Giant Spider', 'Glorious Anthem', 'Grizzly Bears', 'Hill Giant', 'Memnite', "Mons's Goblin Raiders", 'Murder', 'Obsianus Golem', 'Rumbling Baloth', 'Savannah Lions', 'Spined Wurm', 'Squire', 'Squirrel', "Ulamog's Crusher", 'Walking Corpse'))
ZERO = [0]*6
ZONE_NAMES = {0:'hand',1:'battlefield',2:'library',3:'graveyard',4:'exile'}


@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_text(encoding='utf8'))


def classify(record, csvid):
    if (type(csvid) is not int or csvid not in EXTRA or record.get('layout')!='normal'
            or record.get('card_faces') or record.get('selected_face')):
        raise ValueError('reviewed normal whole entry-reward primary required')
    return dict(csvid=csvid, printed_cost=record['mana_cost'])


def variants(shape):
    cid=shape['csvid']
    common=tuple(m for m in COMMON if not (cid==MIMIC and m=='wrong_color'))
    return [f'{mode}_{seat}' for seat in (0,1) for mode in common+EXTRA[cid]
            if seat==0 or (cid,mode) not in HUMAN_ONLY]


def validate_variants(shape, chosen):
    if (type(chosen) is not list or not chosen or any(type(v) is not str for v in chosen)
            or len(set(chosen))!=len(chosen) or set(chosen)-set(variants(shape))):
        raise ValueError('distinct reviewed entry-reward variants required')


def spec(declaration, record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):
        raise ValueError('full pinned source Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if (declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int
            or declaration['version']!=2 or not exact(declaration.get('params'),shape)
            or declaration.get('oracle_text')!=record['oracle_text']):
        raise ValueError('exact family/version/typed parameters and full Oracle required')
    validate_variants(shape,declaration.get('variants'))
    return dict(shape,family=FAMILY)


def validate_witnesses(oracle, rows):
    data=profiles()
    if (set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES
            or {pin['registry']['csvid'] for pin in data['sources'].values()}!=set(EXTRA)):
        raise ValueError('exact pilot source/witness population required')
    for group, entries in data.items():
        for name,pin in entries.items():
            row=rows.get(name,{})
            if (not exact(oracle.get(name),pin['oracle']) or not exact(row,pin['registry'])
                    or row.get('kind')!='card' or row.get('handler') in (None,'NULL','0')
                    or oracle[name].get('layout')!='normal'):
                raise ValueError('entry-reward Oracle/registry changed: '+name)
            if group=='sources':
                if row['handler']=='card_dummy':
                    raise ValueError('implemented primary required')
                classify(oracle[name],row['csvid'])


def expand(name, csvid, declaration, shape, chosen, rows, oracle):
    validate_witnesses(oracle,rows)
    validate_variants(shape,chosen)
    if type(csvid) is not int or csvid!=shape['csvid'] or profiles()['sources'][name]['registry']['csvid']!=csvid:
        raise ValueError('exact source identity required')
    cases=[]
    for variant in chosen:
        mode,seat=variant.rsplit('_',1)
        board=Board(rows[name],int(seat),mode,rows,oracle)
        board.run()
        cases.append(dict(name=f'EntryStatCounterRewardsRecipe_{csvid}_{variant}',card=name,
                          fixture='empty_main',seed=9007,setup=board.setup,steps=board.steps,
                          _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],
                                       oracle_text=declaration['oracle_text'],untested_components=list(GAPS))))
    return cases


class Board(PaidBoard):
    def add(self, ref, name, seat, zone='battlefield'):
        super().add(ref,name,seat,zone)
        self.objects[ref].update(counters=0,temp=[0,0],base=None)

    def emit(self, op, ref='', other='', prop='', *, player=None, value=None, zone=None, index=None, color=None):
        # Preserve exact production schemas; never serialize irrelevant defaults.
        values={k:v for k,v in (('player',player),('value',value),('index',index),('color',color)) if v is not None}
        if ref: values['ref']=ref
        if other: values['other']=other
        if prop: values['counter_kind' if op=='assert_counter' else 'property']=prop
        if zone is not None: values['zone']=ZONE_NAMES.get(zone,zone)
        self.steps.append(step(op,**values))

    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        self.add('home','Cliffside Lookout' if self.id==AKOUM else 'Grizzly Bears',p)
        self.add('away','Grizzly Bears',q)
        name={AKOUM:'Cliffside Lookout',CRUSADE:'Grizzly Bears',LAMBHOLT:'Grizzly Bears',
              IVY:'Grizzly Bears',JUNIPER:'Grizzly Bears',KARSTODERM:'Darksteel Relic',
              SIGIL:"Mons's Goblin Raiders",MIMIC:'Obsianus Golem'}[self.id]
        if m=='nonmatching':
            name={AKOUM:'Grizzly Bears',CRUSADE:'Darksteel Relic',LAMBHOLT:'Darksteel Relic',
                  IVY:"Mons's Goblin Raiders",JUNIPER:'Darksteel Relic',KARSTODERM:'Grizzly Bears',
                  SIGIL:'Grizzly Bears',MIMIC:'Spined Wurm'}[self.id]
        if m=='artifact_creature': name='Memnite'
        if m=='nonartifact': name='Grizzly Bears'
        if m=='one_two': name='Squire'
        if m=='two_one': name='Savannah Lions'
        if m=='new_target': name='Elvish Mystic'
        self.add('first',name,q if m=='opposing_entry' else p,'hand')
        if m in ('two_entries','source_gone','new_base','five_artifacts'):
            self.add('second',"Ulamog's Crusher" if m=='new_base' else name,p,'hand')
        if m=='five_artifacts':
            for i in range(3,6): self.add(f'artifact{i}',name,p,'hand')
        if m in ('source_gone','block_source_gone'):
            self.add('removal','Disenchant' if self.id==CRUSADE else 'Murder',q,'hand')
        if m.startswith('block_') or m=='power_shift':
            self.add('blocker',"Mons's Goblin Raiders" if m in ('block_lower','block_source_gone') else
                     'Hill Giant' if m=='block_greater' else 'Grizzly Bears',q)
        if m=='power_shift' or m=='new_base': self.add('growth','Giant Growth',p,'hand')
        if m=='anthem_gate': self.add('anthem','Glorious Anthem',p,'hand')

    def in_play(self, ref):
        return self.objects[ref]['zone']=='battlefield'

    def is_creature(self, ref):
        return 'Creature' in self.oracle[self.objects[ref]['name']]['type_line']

    def ally(self, ref):
        record=self.oracle[self.objects[ref]['name']]
        return 'Ally' in record['type_line'].partition(' — ')[2].split() or 'Changeling' in record.get('keywords',())

    def pt(self, ref):
        obj=self.objects[ref];record=self.oracle[obj['name']]
        base=obj['base'] or [int(record['power']),int(record['toughness'])]
        anthem=int('anthem' in self.objects and self.in_play('anthem') and obj['player']==self.owner)
        return [base[i]+obj['counters']+obj['temp'][i]+anthem for i in (0,1)]

    def observe_board(self):
        self.emit('refresh')
        for ref,obj in self.objects.items():
            if self.in_play(ref) and self.is_creature(ref):
                for prop,value in zip(('power','toughness'),self.pt(ref)): self.observe(ref,prop,value)
                self.count(ref,obj['counters'])
        self.receipt()

    def valid_entry(self, ref):
        obj=self.objects[ref];record=self.oracle[obj['name']]
        if not self.in_play('source') and ref!='source': return False
        if self.id==KARSTODERM: return 'Artifact' in record['type_line']
        if ref=='source' and self.id!=AKOUM: return False
        if obj['player']!=self.owner or not self.is_creature(ref): return False
        if self.id==AKOUM: return self.ally(ref)
        if self.id==IVY: return 'G' in record['colors']
        if self.id==SIGIL: return self.pt(ref)==[1,1]
        if self.id==MIMIC: return record['colors']==[]
        return True

    def counter_to(self, ref, n=1):
        self.objects[ref]['counters']+=n

    def queue_entry(self, ref, take, target):
        if not self.valid_entry(ref) or not take: return
        if self.id in (AKOUM,MIMIC) and self.owner==0:
            self.emit('choose_trigger' if ref=='source' else 'choose_trigger_source','source',player=0)
        if self.id==IVY:
            if target==ref:
                self.emit('choose_target_card',player=self.owner,index=self.objects[target]['player'],
                          value=self.rows[self.objects[target]['name']]['csvid'])
            else: self.emit('choose_target',target,player=self.owner)

    def apply_entry(self, ref, take, target):
        valid=self.valid_entry(ref)
        self.move(ref,'battlefield')
        if ref=='source' and self.id==KARSTODERM: self.counter_to(ref,5)
        if not valid or not take:return
        if self.id==AKOUM:
            for key,obj in self.objects.items():
                if self.in_play(key) and obj['player']==self.owner and self.is_creature(key) and self.ally(key): obj['temp'][0]+=1
        elif self.id==CRUSADE:
            for key,obj in self.objects.items():
                if self.in_play(key) and obj['player']==self.owner and self.is_creature(key): self.counter_to(key)
        elif self.id==LAMBHOLT: self.counter_to('source')
        elif self.id==IVY: self.counter_to(target)
        elif self.id==JUNIPER:
            self.counter_to(ref);self.counter_to('source')
        elif self.id==KARSTODERM:
            self.counter_to('source',-1)
            if self.objects['source']['counters']==0:self.move('source','graveyard')
        elif self.id==SIGIL:self.counter_to(ref,2)
        elif self.id==MIMIC:self.objects['source']['base']=self.pt(ref)

    def enter(self, ref, *, take=True, target='source'):
        self.pending(ref)
        self.queue_entry(ref,take,target)
        self.emit('resolve')
        self.apply_entry(ref,take,target)
        self.choices();self.emit('assert_stack',value=0)
        self.observe_board()

    def pending(self, ref, *, response=False, target=None):
        # The shared positive-cost helper excludes printed {0}; execute the
        # same ordinary cast with an explicitly empty pool for those witnesses.
        if self.oracle[self.objects[ref]['name']]['mana_cost']!='{0}':
            return super().pending(ref,response=response,target=target)
        self.pool(self.objects[ref]['player'],ZERO,fund=True)
        if target:self.emit('choose_target',target,player=self.objects[ref]['player'])
        self.emit('cast_response' if response else 'cast',ref,value=1)
        self.choices();self.emit('assert_stack',value=2 if response else 1)
        self.pool(self.objects[ref]['player'])

    def clear_temporary(self):
        for obj in self.objects.values():obj.update(temp=[0,0],base=None)

    def go(self, seat, **kwargs):
        super().go(seat,**kwargs)
        self.clear_temporary()

    def expire(self):
        self.emit('cleanup');self.clear_temporary();self.choices();self.observe_board()

    def remove_source(self):
        self.cast('removal','graveyard',target='source')
        self.move('source','graveyard');self.observe_board()

    def attack_fresh(self):
        self.emit('begin_attackers');self.emit('attack','source',value=1);self.emit('finish_attackers')
        self.observe('source','attacking',1);self.observe('source','tapped',1)
        self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle()
        self.life[self.foe]-=self.pt('source')[0]
        self.emit('end_combat_step',value=0);self.settle();self.observe_board()

    def combat_block(self):
        mode=self.mode
        allowed=mode in ('block_equal','block_greater','block_source_gone')
        self.emit('begin_attackers');self.emit('attack','home',value=1);self.emit('finish_attackers');self.emit('begin_blockers')
        self.emit('block','blocker','home',value=int(allowed))
        self.observe('blocker','blocking_count',int(allowed))
        self.emit('advance_combat');self.emit('combat_damage');self.settle()
        if allowed:
            ap,at=self.pt('home');bp,bt=self.pt('blocker')
            if ap>=bt:self.move('blocker','graveyard')
            else:self.observe('blocker','damage',ap)
            if bp>=at:self.move('home','graveyard')
            else:self.observe('home','damage',bp)
        else:self.life[self.foe]-=self.pt('home')[0]
        self.emit('end_combat_step',value=0);self.settle();self.observe_board()

    def insufficient(self):
        cost=cost_from_oracle(self.oracle[self.name])
        fee=ZERO if self.mode=='unfunded' else [sum(cost),0,0,0,0,0]
        self.pool(self.owner,fee,fund=True)
        self.emit('cast','source',value=0)
        self.choices();self.emit('assert_stack',value=0)
        self.pool(self.owner,fee);self.observe('source','in_hand',1);self.observe('source','in_play',0)

    def run(self):
        p,q,m=self.owner,self.foe,self.mode
        self.emit('turn',player=p,value=0)
        self.emit('present_ai_dialogs',value=1)
        for seat in (0,1):self.pool(seat,fund=True)
        self.observe_board()
        if m in ('unfunded','wrong_color'):
            self.insufficient();return
        if m=='countered':
            self.countered();self.observe_board();return
        self.enter('source',take=m!='self_decline')
        if m in ('source_only','self_decline'):return
        if m=='fresh_haste':self.attack_fresh();return
        if m=='power_shift':
            self.cast('growth','graveyard',target='source');self.objects['source']['temp']=[3,3];self.observe_board();self.combat_block();return
        if m=='anthem_gate':
            self.cast('anthem','battlefield');self.observe_board()
        if m=='opposing_entry':self.go(q)
        target='away' if m=='opposing_target' else 'first' if m=='new_target' else 'source'
        if m=='replay':
            self.emit('capture');self.emit('record_state');saved=deepcopy(self.objects)
            self.enter('first',target=target)
            self.emit('restore');self.emit('assert_recorded_state');self.objects=deepcopy(saved)
        self.enter('first',take=m not in ('friendly_decline','decline'),target=target)
        if m in ('source_gone','block_source_gone'):self.remove_source()
        if m in ('two_entries','source_gone'):self.enter('second')
        if m=='five_artifacts':
            for ref in ('second','artifact3','artifact4','artifact5'):self.enter(ref)
        if m=='new_base':
            self.cast('growth','graveyard',target='first');self.objects['first']['temp']=[3,3];self.observe_board()
            self.enter('second');self.expire()
        if m=='expiry':self.expire()
        if m.startswith('block_'):self.combat_block()


# Additive expansion: the calibrated eight-card Board is dispatched unchanged.
PILOT_IDS=frozenset(EXTRA)
SELF_PUMP={13132:(3,3),12948:(1,0),9975:(2,2),12575:(1,1),8575:(2,2),12408:(1,0),6824:(4,4),16505:(2,0)}
ENTRANT_PUMP={7491:(2,0),13320:(2,0),8639:(3,3)}
TEAM_PUMP={12383:(1,1),15245:(1,1)}
SOURCE_COUNTERS={11900:'Human',6129:'Elf',5025:'Kavu',9162:'power'}
TARGET_EFFECT={13319:'counter',14599:'shrink',14861:'pump'}
ARTIFACT_ENTRY=frozenset((9975,6824,16505))
FLYING=frozenset((9975,12575,14861))
TRAMPLE=frozenset((12408,16505))
HASTE_ENTRANT=frozenset((7491,13320))
OPTIONAL_SOURCE=frozenset((9162,10014))
FOLLOW_COMMON=('source_only','own_entry','opposing_entry','nonmatching','two_entries','countered','countered_entry','unfunded','replay')
FOLLOWER_EXTRAS={id:[] for id in (13132,11900,6129,12948,9975,12383,12575,9162,8575,7491,5025,12408,10014,6420,13319,13320,8639,6824,14599,14668,14861,15245,16505)}
for _id in SELF_PUMP.keys()|ENTRANT_PUMP.keys()|TEAM_PUMP.keys()|{6420,14599,14861}:FOLLOWER_EXTRAS[_id].append('expiry')
for _id in FLYING:FOLLOWER_EXTRAS[_id].extend(('flying_ground','flying_reach'))
for _id in TRAMPLE:FOLLOWER_EXTRAS[_id].append('trample')
for _id in HASTE_ENTRANT:FOLLOWER_EXTRAS[_id].append('fresh_haste')
for _id in OPTIONAL_SOURCE:FOLLOWER_EXTRAS[_id].append('decline');HUMAN_ONLY.add((_id,'decline'))
for _id in ENTRANT_PUMP.keys()|TEAM_PUMP.keys():FOLLOWER_EXTRAS[_id].append('source_gone')
FOLLOWER_EXTRAS[9162].append('anthem_scale')
FOLLOWER_EXTRAS[10014].append('anthem_threshold')
FOLLOWER_EXTRAS[5025].extend(('trample_own','trample_opponent','trample_after_removal'))
FOLLOWER_EXTRAS[13319].extend(('opposing_target','decline'))
FOLLOWER_EXTRAS[14599].extend(('lethal','no_enemy'))
FOLLOWER_EXTRAS[14861].extend(('opposing_target','new_target'))
FOLLOWER_EXTRAS[14668].extend(('tie','token_excluded','weak_later'))
EXTRA.update({cid:tuple(modes) for cid,modes in FOLLOWER_EXTRAS.items()})
_pilot_variants=variants
def variants(shape):
    cid=shape['csvid']
    if cid in PILOT_IDS:return _pilot_variants(shape)
    return [f'{mode}_{seat}' for seat in (0,1) for mode in FOLLOW_COMMON+EXTRA[cid]
            if seat==0 or (cid,mode) not in HUMAN_ONLY]

_pilot_validate=validate_witnesses
def validate_witnesses(oracle,rows):
    data=profiles()
    if (set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES
            or {pin['registry']['csvid'] for pin in data['sources'].values()}!=set(EXTRA)):
        raise ValueError('exact expanded source/witness population required')
    for group,entries in data.items():
        for name,pin in entries.items():
            row=rows.get(name,{})
            if (not exact(oracle.get(name),pin['oracle']) or not exact(row,pin['registry'])
                    or row.get('handler') in (None,'NULL','0')
                    or oracle[name].get('layout')!=('token' if name=='Squirrel' else 'normal')):
                raise ValueError('expanded entry Oracle/registry changed: '+name)
            if group=='sources':
                if row.get('kind')!='card' or row['handler']=='card_dummy':raise ValueError('implemented primary required')
                classify(oracle[name],row['csvid'])
            elif row.get('kind') not in ('card','token'):raise ValueError('normal or printed token witness required')

PilotBoard=Board
class ExpandedBoard(PilotBoard):
    def witnesses(self):
        if self.id in PILOT_IDS:return super().witnesses()
        p,q,m=self.owner,self.foe,self.mode
        home='Bloodfire Kavu' if self.id==5025 else "Mons's Goblin Raiders" if self.id==14668 and m!='tie' else 'Giant Spider' if self.id==6420 else 'Grizzly Bears'
        self.add('home',home,p)
        if m!='no_enemy':self.add('away','Bloodfire Kavu' if self.id==5025 else 'Hill Giant' if self.id==6420 else 'Grizzly Bears',q)
        name={11900:'Squire',6129:'Elvish Mystic',5025:'Bloodfire Kavu',9162:'Spined Wurm',12948:"Mons's Goblin Raiders",
              10014:'Spined Wurm',6420:'Walking Corpse',13319:'Glorious Anthem'}.get(self.id,'Darksteel Relic' if self.id in ARTIFACT_ENTRY else 'Grizzly Bears')
        if m=='nonmatching':name='Grizzly Bears' if self.id in (11900,6129,5025,12948,6420) or self.id in ARTIFACT_ENTRY else 'Rumbling Baloth' if self.id==10014 else 'Darksteel Relic'
        if m=='anthem_threshold':name='Rumbling Baloth'
        if m=='new_target':name='Squire'
        if m!='token_excluded':self.add('first',name,q if m=='opposing_entry' else p,'hand')
        if m=='two_entries':self.add('second',name,p,'hand')
        if m=='countered_entry':self.add('counter','Counterspell',q,'hand')
        if m in ('anthem_scale','anthem_threshold'):self.add('anthem','Glorious Anthem',p,'hand')
        if m=='source_gone' or m=='trample_after_removal':
            self.add('removal','Disenchant' if self.id in (7491,15245) else 'Murder',q,'hand')
        if m in ('flying_ground','flying_reach','trample','trample_own','trample_opponent','trample_after_removal'):
            self.add('blocker','Giant Spider' if m=='flying_reach' else 'Grizzly Bears' if m=='flying_ground' else "Mons's Goblin Raiders",p if m=='trample_opponent' else q)
        if m=='lethal':self.add('victim',"Mons's Goblin Raiders",q)
        if m=='weak_later':self.add('weak','Savannah Lions',p,'hand')
        if m=='token_excluded':self.add('sprout','Chatter of the Squirrel',p,'hand')

    def is_subtype(self,ref,subtype):
        r=self.oracle[self.objects[ref]['name']]
        return subtype in r['type_line'].partition(' — ')[2].split() or 'Changeling' in r.get('keywords',())

    def pt(self,ref):
        if self.id in PILOT_IDS:return super().pt(ref)
        obj=self.objects[ref];record=self.oracle[obj['name']]
        base=obj['base'] or [int(record['power']),int(record['toughness'])]
        anthem=sum(x['zone']=='battlefield' and x['player']==obj['player'] and x['name']=='Glorious Anthem' for x in self.objects.values())
        return [base[i]+obj['counters']+obj['temp'][i]+anthem for i in (0,1)]

    def valid_entry(self,ref):
        if self.id in PILOT_IDS:return super().valid_entry(ref)
        o=self.objects[ref];record=self.oracle[o['name']]
        if not self.in_play('source') and ref!='source':return False
        if self.id==13319:return o['player']==self.owner and 'Enchantment' in record['type_line']
        if self.id in ARTIFACT_ENTRY:
            return 'Artifact' in record['type_line'] and (self.id==6824 or o['player']==self.owner) and ref!='source'
        if not self.is_creature(ref):return False
        if self.id==6420:return self.is_subtype(ref,'Zombie')
        if ref=='source':return False
        if self.id not in (6129,5025,9162) and o['player']!=self.owner:return False
        if self.id in SOURCE_COUNTERS and SOURCE_COUNTERS[self.id]!='power':return self.is_subtype(ref,SOURCE_COUNTERS[self.id])
        if self.id==12948:return 'R' in record['colors']
        if self.id==10014:return self.pt(ref)[0]>=5
        if self.id==14668:return not o.get('token',False)
        return True

    def target_for(self,ref):
        if self.id==13319:return 'away' if self.mode=='opposing_target' else 'home'
        if self.id==14599:return 'victim' if self.mode=='lethal' else 'away' if 'away' in self.objects else None
        if self.id==14861:return 'away' if self.mode=='opposing_target' else ref if self.mode=='new_target' else 'source'
        if self.id==14668:
            possible=[r for r,o in self.objects.items() if (self.in_play(r) or r==ref) and o['player']==self.owner and self.is_creature(r)]
            minimum=min(self.pt(r)[1] for r in possible)
            eligible=[r for r in possible if self.pt(r)[1]==minimum]
            # Prefer the fixed home creature only when it really is a minimum.
            return 'home' if 'home' in eligible else eligible[0]
        return 'source'

    def queue_entry(self,ref,take,target):
        if self.id in PILOT_IDS:return super().queue_entry(ref,take,target)
        if not self.valid_entry(ref):return
        if self.id in OPTIONAL_SOURCE and self.owner==0 and take:self.emit('choose_trigger_source','source',player=0)
        if self.id==13319:
            # Constellation's mandatory wrapper exposes a cancellable selector;
            # the printed choice is to put the counter, not an invented trigger.
            self.emit('choose_target' if take else 'choose_optional_target',target,player=self.owner)
        elif self.id in (14599,14861) and target:
            if target==ref:self.emit('choose_target_card',player=self.owner,index=self.objects[target]['player'],value=self.rows[self.objects[target]['name']]['csvid'])
            else:self.emit('choose_target',target,player=self.owner)
        elif self.id==14668:
            possible=[r for r,o in self.objects.items() if (self.in_play(r) or r==ref) and o['player']==self.owner and self.is_creature(r)]
            minimum=min(self.pt(r)[1] for r in possible)
            if sum(self.pt(r)[1]==minimum for r in possible)>1:self.emit('choose_target',target,player=self.owner)

    def apply_entry(self,ref,take,target):
        if self.id in PILOT_IDS:return super().apply_entry(ref,take,target)
        valid=self.valid_entry(ref);self.move(ref,'battlefield')
        if not valid or not take:return
        if self.id in SELF_PUMP:
            for i in (0,1):self.objects['source']['temp'][i]+=SELF_PUMP[self.id][i]
        elif self.id in ENTRANT_PUMP:
            for i in (0,1):self.objects[ref]['temp'][i]+=ENTRANT_PUMP[self.id][i]
        elif self.id in TEAM_PUMP:
            for r,o in self.objects.items():
                if self.in_play(r) and o['player']==self.owner and self.is_creature(r):
                    for i in (0,1):o['temp'][i]+=TEAM_PUMP[self.id][i]
        elif self.id in SOURCE_COUNTERS:self.counter_to('source',self.pt(ref)[0] if self.id==9162 else 1)
        elif self.id==10014:self.counter_to(ref,2)
        elif self.id in (13319,14668):self.counter_to(target)
        elif self.id in (14599,14861) and target:
            for i,delta in enumerate((-1,-1) if self.id==14599 else (2,0)):self.objects[target]['temp'][i]+=delta
        elif self.id==6420:
            for r,o in self.objects.items():
                if self.in_play(r) and self.is_creature(r) and not self.is_subtype(r,'Zombie'):
                    o['temp'][0]-=1;o['temp'][1]-=1
        for r,o in self.objects.items():
            if self.in_play(r) and self.is_creature(r) and self.pt(r)[1]<=0:self.move(r,'graveyard')

    def enter(self,ref,*,take=True,target=None):
        if self.id in PILOT_IDS:return super().enter(ref,take=take,target='source' if target is None else target)
        return super().enter(ref,take=take,target=self.target_for(ref) if target is None else target)

    def damage_combat(self,attacker,blocker=None,*,allowed=False,trample=False):
        ap,at=self.pt(attacker);attacking_player=self.objects[attacker]['player'];defender=1-attacking_player
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.emit('finish_attackers');self.emit('begin_blockers')
        if blocker:
            self.emit('block',blocker,attacker,value=int(allowed));self.observe(blocker,'blocking_count',int(allowed))
        self.emit('advance_combat');self.emit('combat_damage');self.settle()
        if blocker and allowed:
            bp,bt=self.pt(blocker)
            if trample:self.life[defender]-=max(0,ap-bt)
            if ap>=bt:self.move(blocker,'graveyard')
            else:self.observe(blocker,'damage',ap)
            if bp>=at:self.move(attacker,'graveyard')
            else:self.observe(attacker,'damage',bp)
        else:self.life[defender]-=ap
        self.emit('end_combat_step',value=0);self.settle();self.observe_board()

    def counter_entry(self):
        self.pending('first');self.emit('announce_spell','first');self.pending('counter',response=True)
        self.settle(response=True);self.move('first','graveyard');self.move('counter','graveyard');self.observe_board()

    def token_entry(self):
        self.cast('sprout','graveyard')
        # Bind only the token actually created by the resolved paid Chatter of the Squirrel.
        self.objects['token']=dict(name='Squirrel',player=self.owner,zone='battlefield',counters=0,temp=[0,0],base=None,token=True)
        cid=self.rows['Squirrel']['csvid'];self.emit('bind_permanent_copy','token',player=self.owner,index=0,value=cid)
        for prop,val in (('token',1),('power',1),('toughness',1),('color',8),('subtype_Squirrel',1)):
            self.emit('assert_matching_permanents',prop=prop,player=self.owner,index=cid,value=val)
        self.observe_board()

    def run(self):
        if self.id in PILOT_IDS:return super().run()
        p,q,m=self.owner,self.foe,self.mode
        self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for seat in (0,1):self.pool(seat,fund=True)
        self.observe_board()
        if m=='unfunded':self.insufficient();return
        if m=='countered':self.countered();self.observe_board();return
        self.enter('source',take=not(self.id==13319 and m=='decline'))
        if m=='source_only':return
        if m=='countered_entry':self.counter_entry();return
        if m=='token_excluded':self.token_entry();return
        if m in ('flying_ground','flying_reach','trample'):
            self.go(q);self.go(p)
        if m in ('anthem_scale','anthem_threshold'):self.cast('anthem','battlefield');self.observe_board()
        if m=='opposing_entry':self.go(q)
        if m=='replay':
            self.emit('capture');self.emit('record_state');saved=deepcopy(self.objects)
            self.enter('first')
            self.emit('restore');self.emit('assert_recorded_state');self.objects=deepcopy(saved)
        self.enter('first',take=m!='decline')
        if m=='two_entries':self.enter('second')
        if m=='weak_later':self.enter('weak')
        if m=='source_gone':self.remove_source();self.expire()
        if m=='expiry':self.expire()
        if m in ('flying_ground','flying_reach','trample'):
            self.damage_combat('source','blocker',allowed=m!='flying_ground',trample=m=='trample')
        if m=='fresh_haste':self.damage_combat('first')
        if m in ('trample_own','trample_opponent','trample_after_removal'):
            if m=='trample_after_removal':self.remove_source()
            if m=='trample_opponent':self.go(q)
            self.damage_combat('away' if m=='trample_opponent' else 'home','blocker',allowed=True,trample=m!='trample_after_removal')
        if self.id==13319 and m=='decline':self.emit('assert_forced_target_choices',value=0)

Board=ExpandedBoard

FOLLOWER_GAPS=(GAPS[0],
    'AI optional-trigger refusal is not forced; human trigger declines and real offered target-selector cancellation are separate controls.',
    'Multiple-source composition is not exercised; the single actual token entry is Anafenza nontoken exclusion, with no simultaneous trigger-order claim.')
_pilot_expand=expand
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    cases=_pilot_expand(name,csvid,declaration,shape,chosen,rows,oracle)
    if csvid not in PILOT_IDS:
        for case in cases:case['_recipe']['untested_components']=list(FOLLOWER_GAPS)
    return cases
