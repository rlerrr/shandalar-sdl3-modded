"""Whole-card immediate spellcast transactions with real costs and native choices."""
import copy
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path
from counted_battlefield_damage_recipes import Game,types

FAMILY='spellcast_resource_transactions'
PREFIX='SpellcastResourceTransactionsRecipe'
PROFILE=Path(__file__).with_name('data')/'spellcast_resource_transactions_wave9_profiles.json'
PILOT_IDS={4667,6630,8198,11329,6811,6506,5716,19670}
ROLES={4667:'aether',6630:'chalice',8198:'dove',11329:'quandary',6811:'prison',6506:'decree',5716:'standstill',19670:'lavinia'}
MODES={4667:('pay','opponent_pay','sacrifice_creature','sacrifice_artifact','noncreature','replay','source_countered'),
 6630:('match','opponent_match','mismatch','zero','uncounterable','replay','source_countered'),
 8198:('own','opponent','creature','zero','uncounterable','flying','replay','source_countered'),
 11329:('lose','discard','empty','own_spell','replay','source_countered'),
 6811:('color','mv','both','neither','own_color','replay','source_countered'),
 6506:('opponent_counter','own_spell','third','creature','replay','source_countered'),
 5716:('own','opponent','creature','no_repeat','replay','source_countered'),
 19670:('paid','zero_creature','zero_noncreature','forbidden_noncreature','allowed_equal','creature_over','own_exempt','replay','source_countered')}
ROLES.update({5475:'gain_shrine',5500:'discard_shrine',5512:'tax_shrine',5551:'damage_shrine',5633:'token_shrine',8352:'balance',10897:'curse',7036:'desecration',3380:'hesitation',10290:'illusory',681:'eye',685:'invoke',11622:'isolation',3500:'herd',3509:'breach',732:'void',3844:'oppression',746:'presence',4877:'study',13213:'ruric',4191:'skitter',3905:'skitter',2111:'barrier',8139:'enforcer',3045:'straw',14896:'kolaghan',15210:'scab',12654:'ash',8666:'skitter',16148:'lunar'})
EXPANSION_GAPS=['A response to an individually stacked cast trigger is not fabricated; tests use actual cast announcement and normal drains.', 'Optional human reveal/draw declines are tested only on source controller0; no AI preference is a rules expectation.', 'Creature combat riders use real fresh or aged attack/block events, and renown uses actual combat damage; no state/counter seeding.']
EXTRA_WITNESSES={'Donate','Think Twice','Shock','Seal of Fire','Wind Drake','Silvercoat Lion',"Urza's Armor","Ajani, Caller of the Pride"}
WITNESSES={'Grizzly Bears','Memnite','Darksteel Relic',"Traveler's Amulet",'Mind Stone','Scragnoth',
 'Abrupt Decay','Divination','Counterspell','Giant Growth','Forest','Island','Mountain','Plains',
 'Raging Goblin','Elvish Mystic','Hill Giant','Centaur Courser'}
VANILLA={'Silvercoat Lion','Wind Drake','Squirrel','Grizzly Bears','Memnite','Darksteel Relic','Forest','Island','Mountain','Plains','Hill Giant','Centaur Courser'}
TOKEN={'name':'Bird','csvid':18696,'power':1,'toughness':1,'color':36,'flying':True}
INTERNAL={'name':'Rules Engine','csvid':24922,'handler':'manalinkeh_card_rules_engine'}
DECK=('Forest','Island','Mountain','Plains','Forest','Island','Mountain','Plains')
GAPS=['Separate response after a cast trigger is on the stack and before its effect is not a fabricated fixture boundary.',
      'Choice-plan observations alone are never a rules failure; independent cost, zone, hand, life and token receipts are authoritative.',
      'Decree cycling is piloted on the human actor only. AI Rules Engine settings and the automatic hand menu are not assumed to expose a scripted choice.',
      'Nonzero Chalice X selections are human-only; automatic AI X preferences are not Oracle obligations. The AI source has a forced-affordable X0 control; both spell casters are exercised against the human source.',
      'Thought Prison human outer-decline checks only the optional effect; an earlier mandatory target announcement is not exposed by that late selector.',
      'Multiplayer and a controller change during a pending transaction are outside this pilot.']

@lru_cache(maxsize=1)
def profiles(): return json.loads(PROFILE.read_text(encoding='utf8'))

def classify(record,csvid=None):
    pin=profiles()['sources'].get(record.get('name'),{});cid=pin.get('registry',{}).get('csvid')
    if (cid not in ROLES or csvid not in (None,cid) or pin.get('oracle')!=record
            or record.get('layout')!='normal' or record.get('card_faces')):
        raise ValueError('whole exact pinned spellcast transaction source required')
    return dict(csvid=cid,role=ROLES[cid],printed_mana_cost=record['mana_cost'])

def variants(params):
    if params['csvid'] not in PILOT_IDS:
        modes=EXPANSION_MODES[params['role']]
        out=[f'{m}_{p}' for m in modes for p in (0,1)]
        if params['role'] in ('balance','study'):out.append('decline_0')
        return out
    out=([m+'_0' for m in MODES[6630]]+['zero_1'] if params['role']=='chalice' else
         [f'{m}_{p}' for m in MODES[params['csvid']] for p in (0,1)])
    if params['role']=='prison':out.append('decline_imprint_0')
    if params['role']=='decree':out += [m+'_0' for m in ('cycle_draw','cycle_counter','cycle_pass','cycle_unfunded')]
    return out

def check_variants(params,selected):
    if (type(selected)is not list or not selected or len(set(selected))!=len(selected)
            or any(type(v)is not str for v in selected) or set(selected)-set(variants(params))):
        raise ValueError('distinct reviewed actual transaction variants required')

def spec(declaration,record):
    params=classify(record)
    if (declaration.get('family')!=FAMILY or type(declaration.get('version'))is not int
            or declaration['version']!=2 or declaration.get('params')!=params
            or declaration.get('oracle_text')!=record['oracle_text']):
        raise ValueError('whole Oracle and exact typed transaction declaration required')
    check_variants(params,declaration.get('variants'));return dict(params,family=FAMILY)

def validate_witnesses(oracle,rows):
    pins=profiles();excluded={r['csvid'] for r in json.loads((PROFILE.parent/'unimplemented.json').read_text(encoding='utf8'))['cases'].values()}
    if len(pins['sources'])!=38 or set(pins['witnesses'])!=WITNESSES|EXTRA_WITNESSES or set(pins['tokens'])!={'Bird','Squirrel'}:
        raise ValueError('complete eight sources and exact transaction witnesses required')
    for group in ('sources','witnesses','tokens'):
        for name,pin in pins[group].items():
            row,record=rows.get(name,{}),oracle.get(name,{})
            if (pin!=dict(oracle=record,registry=row) or row.get('kind')!='card' or row['csvid'] in excluded
                    or record.get('layout')!=('token' if group=='tokens' else 'normal')
                    or row.get('handler') in (None,'NULL','0') or row.get('handler')=='card_dummy' and name not in VANILLA):
                raise ValueError('changed implemented transaction source/witness: '+name)
            if group=='sources':classify(record,row['csvid'])
    from generate_cases import registry
    internal=next(r for r in registry() if r['csvid']==INTERNAL['csvid'])
    if (pins['internals']['Rules Engine']!=internal or internal['handler']!=INTERNAL['handler']
            or pins['tokens']['Bird']['registry']['csvid']!=TOKEN['csvid']):
        raise ValueError('actual native internal hand provider and Bird identity required')


class Board(Game):
    def __init__(self,name,params,mode,owner,rows,oracle):
        self.name,self.role=name,params['role'];self.active=owner
        self.life=[20,20];self.charge=0;self.depletion=0;self.token_refs={0:[],1:[]};self.imprinted=False
        self.caster=1-owner if mode in ('opponent_pay','sacrifice_artifact','opponent_match','opponent','opponent_counter','third','creature') else owner
        if self.role in ('quandary','prison','lavinia'):
            self.caster=owner if mode in ('own_spell','own_color','own_exempt') else 1-owner
        if self.role=='decree' and mode not in ('own_spell','source_countered'):self.caster=1-owner
        self.x=0 if mode=='zero' else 5 if mode=='uncounterable' and self.role=='chalice' else 2
        super().__init__(name,params,mode,owner,rows,oracle)

    def build(self):
        r,m,p,f,c=self.role,self.mode,self.owner,self.foe,self.caster
        for who in (0,1):
            deck=(('Darksteel Relic',) if self.x==0 else ('Scragnoth',) if self.x==5 else ('Grizzly Bears',))*6 if r=='chalice' else DECK
            for i,n in enumerate(deck):self.add(n,f'deck_{who}_{i}',who,'library')
        witness='Grizzly Bears'
        if r=='aether':
            witness="Traveler's Amulet" if m=='noncreature' else 'Grizzly Bears'
            self.add("Traveler's Amulet" if m=='sacrifice_artifact' else 'Memnite','fodder',c,tapped=True)
        elif r=='chalice':
            witness={'mismatch':"Traveler's Amulet",'zero':'Darksteel Relic','uncounterable':'Scragnoth'}.get(m,'Grizzly Bears')
        elif r=='dove':
            witness={'creature':'Grizzly Bears','zero':'Darksteel Relic','uncounterable':'Abrupt Decay'}.get(m,'Mind Stone')
            if m=='uncounterable':self.add("Traveler's Amulet",'removal_target',1-c)
            if m=='flying':self.add('Centaur Courser','blocker',1-c)
        elif r=='quandary':
            witness="Traveler's Amulet"
            if m!='empty':self.add('Forest','discardable',c,'hand')
        elif r=='prison':
            witness={'mv':'Raging Goblin','both':'Elvish Mystic','neither':'Hill Giant'}.get(m,'Grizzly Bears')
            if m!='source_countered':
                self.add('Giant Growth','imprint',f,'hand');self.add('Forest','imprint_land',f,'hand')
        elif r=='standstill':witness='Grizzly Bears' if m=='creature' else "Traveler's Amulet"
        elif r=='lavinia':
            witness={'zero_creature':'Memnite','zero_noncreature':'Darksteel Relic',
                     'forbidden_noncreature':'Divination','allowed_equal':'Divination','own_exempt':'Divination','creature_over':'Scragnoth'}.get(m,"Traveler's Amulet")
            lands=2 if m=='forbidden_noncreature' else 3 if m=='allowed_equal' else 0 if m in ('zero_creature','zero_noncreature','creature_over','own_exempt') else 1
            for i in range(lands):self.add('Forest',f'land_{i}',c)
        self.add(witness,'witness',c,'hand')
        if m=='source_countered':self.add('Counterspell','counter',f,'hand')
        if m in ('no_repeat','third'):
            self.add(witness,'second',c,'hand')
            if m=='third':self.add(witness,'third',c,'hand')

    def draw(self,p,n=1):
        for _ in range(n):
            ref=next(k for k,v in self.cards.items() if v['player']==p and v['zone']=='library')
            self.cards[ref]['zone']='hand'

    def fixed_cost(self,name):
        if self.oracle[name]['mana_cost']=='{0}':return [0]*6
        from recipes import cost_from_oracle
        return cost_from_oracle(self.oracle[name])

    def actual_cast(self,ref,*,cost=None,funding=None,allowed=True,response=False,plan=()):
        c=self.cards[ref];p=c['player'];cost=self.fixed_cost(c['name']) if cost is None else list(cost)
        pool=cost if funding is None else list(funding);self.fund(p,pool)
        for action in plan:self.steps.append(dict(action))
        self.emit('cast_response' if response else 'cast',ref=ref,value=int(allowed))
        self.emit('assert_unused_choices',value=0)
        self.emit('assert_stack',value=(2 if response else 1) if allowed else 0)
        if allowed:
            self.pools[p]=[a-b for a,b in zip(pool,cost)];c['zone']='stack'
            if min(self.pools[p])<0:raise ValueError('unfunded legal actual cast')
        self.observe_mana()

    def receipts(self):
        self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.observe_mana()
        qty=Counter((c['player'],c['zone'],self.rows[c['name']]['csvid']) for c in self.cards.values())
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p])
            for z in ('hand','battlefield','graveyard','exile','library'):
                self.emit('assert_zone',player=p,zone=z,value=sum(n for (who,zone,_),n in qty.items() if (who,zone)==(p,z)))
            deck=[c['name'] for c in self.cards.values() if c['player']==p and c['zone']=='library']
            for i,n in enumerate(deck):self.emit('assert_zone_card',player=p,zone='library',index=i,value=self.rows[n]['csvid'])
        for (p,z,cid),n in sorted(qty.items()):self.emit('assert_zone_multiplicity',player=p,zone=z,index=cid,value=n)
        for ref,c in self.cards.items():
            if c['zone']!='battlefield':continue
            self.emit('assert_card',ref=ref,property='in_play',value=1)
            self.emit('assert_card',ref=ref,property='tapped',value=int(c['tapped']))
            if 'Creature' in types(self.oracle[c['name']]):
                record=self.oracle[c['name']]
                for prop,v in (('power',TOKEN['power'] if c.get('generated') else int(record['power'])),
                               ('toughness',TOKEN['toughness'] if c.get('generated') else int(record['toughness'])),('damage',c['damage'])):
                    self.emit('assert_card',ref=ref,property=prop,value=v)
        if self.cards['source']['zone']=='battlefield':
            if self.role=='chalice':self.emit('assert_counter',ref='source',counter_kind='charge',value=self.charge)
            if self.role=='decree':self.emit('assert_counter',ref='source',counter_kind='depletion',value=self.depletion)
        for p in (0,1):
            if self.token_refs[p]:
                for prop,value in (('token',1),('artifact',0),('subtype_Bird',1),('color',36)):
                    self.emit('assert_matching_permanents',player=p,index=TOKEN['csvid'],property=prop,value=value)

    def advance(self):
        for p in (0,1):self.fund(p,[0]*6)
        self.emit('advance_turn');self.active=1-self.active
        self.emit('untap_step',player=self.active);self.emit('turn',player=self.active,value=0)
        for c in self.cards.values():
            c['damage']=0
            if c['zone']=='battlefield' and c['player']==self.active:c['tapped']=False

    def initialize(self):
        self.emit('turn',player=self.owner,value=0)
        for p in (0,1):self.fund(p,[0]*6)
        self.receipts()

    def source(self):
        self.initialize();r,m,p=self.role,self.mode,self.owner
        plan=[]
        if r=='chalice':
            cost=[self.x*2,0,0,0,0,0]
            if p==0:plan=[dict(op='choose_x',player=p,value=self.x)]
        elif r=='dove':cost=[3,0,0,0,0,3]
        else:cost=self.fixed_cost(self.name)
        self.actual_cast('source',cost=cost,plan=plan)
        if m=='source_countered':
            self.emit('announce_spell',ref='source');self.actual_cast('counter',response=True)
            self.emit('resolve_response');self.cards['source']['zone']=self.cards['counter']['zone']='graveyard';self.receipts();return False
        if r=='prison' and m!='decline_imprint':
            if p==0:self.emit('choose_trigger',ref='source',player=p)
            self.emit('choose_player',player=p,value=self.foe)
            self.emit('choose_zone_card',player=p,value=self.rows['Giant Growth']['csvid'])
        self.emit('resolve');self.cards['source']['zone']='battlefield'
        if r=='chalice':self.charge=self.x
        if r=='prison' and m!='decline_imprint':self.cards['imprint']['zone']='exile';self.imprinted=True
        self.receipts();return True

    def tokens(self,p,amount):
        for _ in range(amount):
            ordinal=len(self.token_refs[p]);ref=f'bird_{p}_{ordinal}'
            self.cards[ref]=dict(name='Bird',player=p,zone='battlefield',tapped=False,damage=0,generated=True)
            self.token_refs[p].append(ref)
            self.emit('bind_permanent_copy',ref=ref,player=p,index=ordinal,value=TOKEN['csvid'])

    def transaction(self,ref='witness'):
        from recipes import step
        r,m,p,c=self.role,self.mode,self.owner,self.cards[ref]['player'];name=self.cards[ref]['name'];rec=self.oracle[name]
        ts=types(rec);is_creature='Creature' in ts;is_enchant='Enchantment' in ts
        price=self.fixed_cost(name);fee=1 if r=='aether' and m in ('pay','opponent_pay','replay') else 0
        funding=list(price);funding[0]+=fee
        allowed=not(r=='lavinia' and m=='forbidden_noncreature')
        target=[step('choose_target',ref='removal_target',player=c)] if name=='Abrupt Decay' else []
        self.actual_cast(ref,cost=price,funding=funding,allowed=allowed,plan=target)
        if not allowed:
            # Empty resolve is legal. If native erroneously allows the cast,
            # it drains that real spell so independent hand/mana/draw receipts
            # record the rules failure without a pending-spell precondition.
            self.emit('resolve');self.receipts();return
        live=self.cards['source']['zone']=='battlefield'
        triggers=live and ({'aether':is_creature,'chalice':rec['cmc']==self.charge,
            'dove':not is_creature,'quandary':c!=p,'prison':self.imprinted and ('G' in rec['colors'] or rec['cmc']==1),
            'decree':c!=p,'standstill':True,'lavinia':c!=p and sum(price)==0}[r])
        if triggers and r=='aether' and not fee and c==0:
            self.emit('choose_target',ref='fodder',player=c)
        if triggers and r=='quandary':
            self.emit('choose_dialog',player=c,value=int(m=='discard'))
            if m=='discard':self.emit('discard_policy',value=1)
        self.emit('announce_spell',ref=ref)
        countered=triggers and r in ('chalice','dove','decree','lavinia') and name not in ('Scragnoth','Abrupt Decay')
        if triggers:
            if r=='aether':
                if fee:self.pools[c][0]-=1
                else:self.cards['fodder']['zone']='graveyard'
            elif r=='dove':self.tokens(c,int(rec['cmc']))
            elif r=='quandary':
                if m=='discard':self.cards['discardable']['zone']='graveyard'
                else:self.life[c]-=5
            elif r=='prison':self.life[c]-=2
            elif r=='decree':
                self.depletion+=1
                if self.depletion>=3:self.cards['source']['zone']='graveyard'
            elif r=='standstill':self.cards['source']['zone']='graveyard';self.draw(1-c,3)
        self.emit('assert_unused_choices',value=0)
        self.emit('assert_stack',value=int(not countered))
        self.emit('resolve')
        if countered:self.cards[ref]['zone']='graveyard'
        elif name=='Abrupt Decay':
            self.cards['removal_target']['zone']='graveyard';self.cards[ref]['zone']='graveyard'
        elif name=='Divination':self.draw(c,2);self.cards[ref]['zone']='graveyard'
        else:self.cards[ref]['zone']='battlefield'
        self.receipts()

    def cycle(self):
        self.initialize();p=self.owner;m=self.mode
        if m in ('cycle_counter','cycle_pass'):
            if self.active!=self.caster:self.advance()
            self.actual_cast('witness');self.emit('announce_spell',ref='witness')
        budget=[3 if m=='cycle_unfunded' else 4,0,2,0,0,0]
        self.fund(p,budget)
        if m=='cycle_unfunded':
            self.emit('can_activate_hand',ref='source',value=0);self.receipts();return
        if m=='cycle_draw':
            self.emit('require_can_activate_hand',ref='source',value=1)
            self.emit('choose_dialog',player=p,value=1)
            self.emit('activate_hand',ref='source',value=1)
        else:
            # Actual automatically-created native Rules Engine, not a seeded
            # proxy. The real response wrapper supplies the parent context;
            # its real offered menu invokes the Decree's hand callback.
            self.emit('bind_internal_effect',ref='hand_proxy',player=p,value=24922)
            self.emit('choose_dialog',player=p,value=1)
            self.emit('choose_dialog',player=p,value=int(m=='cycle_pass'))
            self.emit('activate_response',ref='hand_proxy',value=1)
        self.emit('assert_unused_choices',value=0);self.pools[p]=[0]*6;self.cards['source']['zone']='graveyard'
        self.emit('resolve_response' if m!='cycle_draw' else 'resolve');self.draw(p)
        if m in ('cycle_counter','cycle_pass'):
            self.cards['witness']['zone']='graveyard' if m=='cycle_counter' else 'battlefield'
        self.receipts()

    def flying(self):
        self.advance();self.advance();ref=self.token_refs[self.caster][0]
        self.emit('begin_attackers');self.emit('attack',ref=ref,value=1);self.cards[ref]['tapped']=True
        self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block',ref='blocker',other=ref,value=0)
        self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.emit('end_combat_step',value=0)
        self.life[1-self.caster]-=1;self.receipts()


def play(w):
    if w.mode.startswith('cycle_'):w.cycle();return None
    if not w.source():return None
    if w.caster!=w.active:w.advance()
    cut=len(w.steps) if w.mode=='replay' else None
    w.transaction()
    if w.mode in ('no_repeat','third'):w.transaction('second')
    if w.mode=='third':w.transaction('third')
    if w.mode=='flying':w.flying()
    return cut

def expand(name,csvid,declaration,params,selected,rows,oracle):
    from recipes import step
    check_variants(params,selected);validate_witnesses(oracle,rows)
    if csvid!=params['csvid']:raise ValueError('exact source CSVID required')
    cases=[]
    for variant in selected:
        mode,actor=variant.rsplit('_',1)
        if csvid in PILOT_IDS:w=Board(name,params,mode,int(actor),rows,oracle);cut=play(w)
        else:w=ExpansionBoard(name,params,mode,int(actor),rows,oracle);cut=w.run()
        seq=w.steps
        if cut is not None:
            tail=seq[cut:];seq=seq[:cut]+[step('capture')]+copy.deepcopy(tail)+[step('record_state'),step('ai_roundtrip'),step('restore')]+copy.deepcopy(tail)+[step('assert_recorded_state')]
        cases.append(dict(name=f'{PREFIX}_{csvid}_{variant}',card=name,fixture='empty_main',seed=9008,
            setup=w.setup,steps=seq,_recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],
              oracle_text=declaration['oracle_text'],covered_clauses=oracle[name]['oracle_text'].split('\n'),
              untested_components=GAPS if csvid in PILOT_IDS else GAPS+EXPANSION_GAPS,source_ai_x_rule='Only forced affordable X0 is tested for the AI; nonzero X uses actual human choose_x. No AI preference is an Oracle expectation.' if params['role']=='chalice' else None)))
    return cases

# Frozen pilot branches above remain unchanged. New whole-record compositions.
EXPANSION_MODES={
 'gain_shrine':('zero','own_one','opponent_two','unrelated','replay','source_countered'),
 'discard_shrine':('zero','own_one','opponent_two','unrelated','empty','replay','source_countered'),
 'tax_shrine':('zero','own_one','opponent_two','pay','uncounterable','replay','source_countered'),
 'damage_shrine':('zero','own_one','opponent_two','damage_guard','replay','source_countered'),
 'token_shrine':('zero','own_one','opponent_two','token_combat','replay','source_countered'),
 'balance':('match','mismatch','own_spell','uncounterable','empty_library','replay','source_countered'),
 'curse':('match','own_spell','mismatch','colorless','replay','source_countered'),
 'desecration':('own_spell','opponent','self_only','fear_ground','fear_artifact','replay','source_countered'),
 'hesitation':('own_spell','opponent','uncounterable','no_repeat','replay','source_countered'),
 'illusory':('own_spell','opponent','noncreature','flying','replay','source_countered'),
 'eye':('own_spell','opponent','pay','noninstant','replay','source_countered'),
 'invoke':('opponent','pay','shared','colorless','own_spell','noncreature','replay','source_countered'),
 'isolation':('opponent','pay','own_spell','noncreature','damage_guard','replay','source_countered'),
 'herd':('own_spell','opponent','noncreature','replay','source_countered'),
 'breach':('own_spell','opponent','no_land','borrowed_land','replay','source_countered'),
 'void':('own_spell','opponent','pay','uncounterable','replay','source_countered'),
 'oppression':('own_spell','opponent','empty','noncreature','replay','source_countered'),
 'presence':('own_spell','opponent','nonenchantment','replay','source_countered'),
 'study':('opponent','pay','own_spell','replay','source_countered'),
 'ruric':('own_spell','opponent','creature','damage_guard','required_vigilance','reach','replay','source_countered'),
 'skitter':('own_spell','opponent','noncreature','combat','replay','source_countered'),
 'barrier':('opponent','pay','own_spell','noncreature','damage_guard','replay','source_countered'),
 'enforcer':('opponent','pay','own_spell','artifact_cost','replay','source_countered'),
 'straw':('opponent','own_spell','noncreature','combat','replay','source_countered'),
 'kolaghan':('opponent','own_spell','wrong_grave','noncreature','planeswalker','haste_team','flying','replay','source_countered'),
 'scab':('not_renowned','renowned','creature','own_spell','renown_once','replay','source_countered'),
 'ash':('grave_own','grave_opponent','hand','first_strike','fresh_haste','replay','source_countered'),
 'lunar':('opponent','own_spell','uncounterable','no_repeat','replay','source_countered')}
SHRINES={'gain_shrine','discard_shrine','tax_shrine','damage_shrine','token_shrine'}
COMBAT={'fear_ground','fear_artifact','flying','combat','required_vigilance','reach','haste_team','first_strike','fresh_haste','renown_once'}

class ExpansionBoard(Board):
    def __init__(self,name,params,mode,owner,rows,oracle):
        self.name,self.role,self.active=name,params['role'],owner
        self.life=[20,20];self.token_refs={0:[],1:[]};self.bonus=0;self.renowned=False
        self.caster=owner if mode in ('own_spell','own_one','grave_own','hand','fresh_haste','first_strike') else 1-owner
        if mode=='replay':self.caster=1-owner
        Game.__init__(self,name,params,mode,owner,rows,oracle)

    def build(self):
        r,m,p,c=self.role,self.mode,self.owner,self.caster
        for who in (0,1):
            names=() if r=='balance' and m=='empty_library' and who==p else ('Grizzly Bears',)+DECK[1:] if r=='balance' and m!='mismatch' and who==p else DECK
            for i,n in enumerate(names):self.add(n,f'deck_{who}_{i}',who,'library')
        witness='Grizzly Bears'
        if r in ('eye','ash'):witness='Think Twice'
        if r=='presence':witness='Mind Stone' if m=='nonenchantment' else 'Seal of Fire'
        if r in ('void','hesitation','lunar','balance','tax_shrine') and m=='uncounterable':witness='Scragnoth'
        if m in ('noncreature','noninstant') or (r in ('study','ruric') and m!='creature'):witness="Traveler's Amulet"
        if r=='scab':witness='Grizzly Bears' if m=='creature' else "Traveler's Amulet"
        if r=='curse':witness='Hill Giant' if m=='mismatch' else 'Darksteel Relic' if m=='colorless' else 'Grizzly Bears'
        if r=='kolaghan' and m=='planeswalker':witness='Ajani, Caller of the Pride'
        if r=='invoke':
            if m=='colorless':witness='Memnite'
            self.add('Grizzly Bears' if m=='shared' else 'Silvercoat Lion','color_creature',p)
        if r in ('desecration','enforcer') and m!='self_only':self.add("Traveler's Amulet" if m=='artifact_cost' else 'Memnite','fodder',p if r=='desecration' else c,tapped=True)
        if r=='breach' and m!='no_land':
            self.add('Forest','land',p if m=='borrowed_land' else c,tapped=True)
            if m=='borrowed_land':self.add('Donate','donate',p,'hand')
        if r in ('discard_shrine','oppression') and m!='empty':
            for i in range(3 if r=='discard_shrine' else 1):self.add('Forest',f'discard_{i}',c,'hand')
        if r in SHRINES:
            n=0 if m=='zero' else 1 if m=='own_one' else 2
            for i in range(n):self.add('Hill Giant' if m=='unrelated' else witness,f'grave_match_{i}',i%2,'graveyard')
        if r=='kolaghan':
            self.add(witness,'name_match',p if m=='wrong_grave' else self.foe,'graveyard')
        if m=='damage_guard':self.add("Urza's Armor",'armor',c)
        if r=='ash' and m!='hand' and m not in COMBAT and m!='source_countered':
            self.add(witness,'witness',c,'graveyard')
        else:self.add(witness,'witness',c,'hand')
        if m in ('no_repeat',):self.add(witness,'second',c,'hand')
        if m=='source_countered':self.add('Counterspell','counter',self.foe,'hand')
        if m in COMBAT or m in ('renowned','creature') and r=='scab':
            if m=='haste_team':self.add('Grizzly Bears','ally',p,'hand')
            if m in ('fear_ground','flying','combat','first_strike'):self.add('Grizzly Bears' if m=='first_strike' else 'Centaur Courser','blocker',self.foe)
            if m=='fear_artifact':self.add('Memnite','blocker',self.foe)
            if m=='reach':self.add('Wind Drake','flyer',self.foe)

    def receipts(self):
        self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.emit('refresh');self.observe_mana()
        qty=Counter((v['player'],v['zone'],self.rows[v['name']]['csvid']) for v in self.cards.values())
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p])
            for z in ('hand','battlefield','graveyard','exile','library'):
                self.emit('assert_zone',player=p,zone=z,value=sum(n for (a,b,_),n in qty.items() if (a,b)==(p,z)))
            for i,v in enumerate(v for v in self.cards.values() if v['player']==p and v['zone']=='library'):
                self.emit('assert_zone_card',player=p,zone='library',index=i,value=self.rows[v['name']]['csvid'])
        for (p,z,cid),n in sorted(qty.items()):self.emit('assert_zone_multiplicity',player=p,zone=z,index=cid,value=n)
        for ref,v in self.cards.items():
            if v['zone']!='battlefield':continue
            for prop,val in (('in_play',1),('tapped',int(v['tapped']))):self.emit('assert_card',ref=ref,property=prop,value=val)
            if 'Creature' in types(self.oracle[v['name']]):
                plus=self.bonus if ref=='source' else 0
                power=1 if v.get('generated') else int(self.oracle[v['name']]['power'])
                tough=1 if v.get('generated') else int(self.oracle[v['name']]['toughness'])
                for prop,val in (('power',power+plus),('toughness',tough+plus),('damage',v['damage'])):self.emit('assert_card',ref=ref,property=prop,value=val)
        if self.role=='scab' and self.cards['source']['zone']=='battlefield':self.emit('assert_counter',ref='source',counter_kind='plus1',value=self.bonus)
        for p,refs in self.token_refs.items():
            if refs:
                for prop,val in (('token',1),('artifact',0),('subtype_Squirrel',1),('color',8)):
                    self.emit('assert_matching_permanents',player=p,index=self.rows['Squirrel']['csvid'],property=prop,value=val)

    def source(self):
        self.initialize()
        if self.role=='breach' and self.mode=='borrowed_land':
            self.actual_cast('donate',plan=[dict(op='choose_player',player=self.owner,value=self.caster),dict(op='choose_target',ref='land',player=self.owner)])
            self.emit('resolve');self.cards['donate']['zone']='graveyard';self.cards['land']['player']=self.caster
            self.emit('bind_permanent_copy',ref='land',player=self.caster,index=0,value=self.rows['Forest']['csvid']);self.receipts()
        self.actual_cast('source')
        if self.mode=='source_countered':
            self.emit('announce_spell',ref='source');self.actual_cast('counter',response=True)
            self.emit('resolve_response');self.cards['source']['zone']=self.cards['counter']['zone']='graveyard';self.receipts();return False
        if self.role=='curse':
            self.emit('present_ai_dialogs',value=1);self.emit('choose_color',player=self.owner,value=3)
        self.emit('resolve');self.cards['source']['zone']='battlefield'
        if self.role=='curse':self.emit('present_ai_dialogs',value=0)
        self.receipts();return True

    def matching_graves(self,name):return sum(v['name']==name and v['zone']=='graveyard' for v in self.cards.values())

    def squirrels(self,p,qty):
        for _ in range(qty):
            i=len(self.token_refs[p]);ref=f'squirrel_{p}_{i}'
            self.cards[ref]=dict(name='Squirrel',player=p,zone='battlefield',tapped=False,damage=0,generated=True)
            self.token_refs[p].append(ref)
            self.emit('bind_permanent_copy',ref=ref,player=p,index=i,value=self.rows['Squirrel']['csvid'])

    def transaction(self,ref='witness'):
        r,m,p,c=self.role,self.mode,self.owner,self.cards[ref]['player'];name=self.cards[ref]['name'];record=self.oracle[name]
        creature='Creature' in types(record);enchantment='Enchantment' in types(record);instant='Instant' in types(record)
        live=self.cards['source']['zone']=='battlefield';same=self.matching_graves(name)
        triggers=live and (
            r in SHRINES or r in ('curse','breach','oppression','desecration','hesitation','void')
            or r in ('balance','study','lunar','enforcer') and c!=p
            or r in ('illusory','herd') and c==p
            or r=='skitter' and c==p and creature
            or r=='straw' and c!=p and creature
            or r=='eye' and instant
            or r=='invoke' and c!=p and creature and not(m=='shared')
            or r in ('barrier','isolation') and c!=p and creature
            or r=='presence' and enchantment
            or r in ('ruric','scab') and not creature and (r=='ruric' or c!=p and self.renowned)
            or r=='kolaghan' and c!=p and ('Creature' in types(record) or 'Planeswalker' in types(record)) and any(v['player']==c and v['zone']=='graveyard' and v['name']==name for v in self.cards.values())
            or r=='ash' and self.cards[ref]['zone']=='graveyard')
        if r=='curse':triggers=live and 'G' in record.get('colors',[])
        if r=='balance':triggers=triggers and any(v['player']==p and v['zone']=='library' for v in self.cards.values()) and m!='decline'
        if r=='study':triggers=triggers and m!='decline'
        fee=0
        if triggers and m=='pay':fee= same if r=='tax_shrine' else int(record['cmc']) if r in ('eye','invoke') else 2 if r in ('barrier','isolation') else 3 if r=='void' else 1
        grave=self.cards[ref]['zone']=='graveyard'
        if grave:
            self.fund(c,[2,0,1,0,0,0]);self.emit('prepare_graveyard_abilities');self.emit('require_can_cast_graveyard',ref=ref,value=1)
            self.emit('cast_graveyard',ref=ref,value=1);self.emit('assert_unused_choices',value=0);self.pools[c]=[0]*6;self.cards[ref]['zone']='exile'
            if triggers:self.life[c]-=3
            self.draw(c);self.emit('resolve');self.receipts();return
        price=self.fixed_cost(name);funding=list(price);funding[0]+=fee
        # Presence is implemented at EVENT_CAST_SPELL; do not invent a still-pending
        # parent after a premature native counter. Ordinary receipts retain Oracle.
        self.actual_cast(ref,cost=price,funding=funding)
        if triggers:
            if r in ('balance','study') and p==0:self.emit('choose_trigger_source',ref='source',player=p)
            if r=='balance' and p==0:self.emit('choose_dialog',player=p,value=0)
            if r in ('study','barrier','isolation') and c==0 and not fee:self.emit('choose_cancel_mana',player=c)
            if r in ('barrier','isolation') and fee:self.emit('choose_dialog',player=c,value=0)
            if r=='breach' and 'land' in self.cards:self.emit('choose_target',ref='land',player=c)
            if r in ('desecration','enforcer') and not fee:
                payer=p if r=='desecration' else c
                if payer==0:self.emit('choose_target',ref='fodder' if 'fodder' in self.cards else 'source',player=payer)
            if r in ('discard_shrine','oppression'):self.emit('discard_policy',value=1)
        if r!='presence' or not triggers:self.emit('announce_spell',ref=ref)
        countered=triggers and (r in ('hesitation','lunar','void','eye','invoke','presence') and not fee
                    or r=='tax_shrine' and same>0 and not fee
                    or r=='balance' and m!='mismatch') and name!='Scragnoth' and not(r=='invoke' and record['cmc']==0)
        if triggers:
            if r in ('tax_shrine','void','eye','invoke','barrier','isolation','enforcer','study') and fee:self.pools[c][0]-=fee
            if r=='gain_shrine':self.life[c]+=same
            if r=='damage_shrine':self.life[c]-=max(0,2*same-int(m=='damage_guard'))
            if r in ('discard_shrine','oppression'):
                amount=same if r=='discard_shrine' else 1
                for k,v in list(self.cards.items()):
                    if amount and v['player']==c and v['zone']=='hand':v['zone']='graveyard';amount-=1
            if r=='token_shrine':self.squirrels(c,same)
            if r=='curse':self.life[c]-=1
            if r in ('illusory','skitter','straw','hesitation','lunar'):self.cards['source']['zone']='graveyard'
            if r=='herd':self.cards['source']['zone']='hand'
            if r in ('desecration','enforcer') and not fee:self.cards['fodder' if 'fodder' in self.cards else 'source']['zone']='graveyard'
            if r=='breach' and 'land' in self.cards:
                self.cards['land']['zone']='hand'
                if m=='borrowed_land':self.cards['land']['player']=p
            if r in ('barrier','isolation') and not fee:self.life[c]-=2-int(r=='barrier' and m=='damage_guard')
            if r=='study' and not fee:self.draw(p)
            if r=='ruric':self.life[c]-=6-int(m=='damage_guard')
            if r=='scab':self.life[c]-=2
            if r=='kolaghan':self.life[c]-=10
        self.emit('assert_unused_choices',value=0)
        if r!='presence':self.emit('assert_stack',value=int(not countered))
        self.emit('resolve')
        if countered:self.cards[ref]['zone']='graveyard'
        elif 'Instant' in types(record) or 'Sorcery' in types(record):
            if name=='Think Twice':self.draw(c)
            self.cards[ref]['zone']='graveyard'
        else:self.cards[ref]['zone']='battlefield'
        if r in ('discard_shrine','oppression'):self.emit('discard_policy',value=0)
        self.receipts()

    def battle(self,ref='source',*,fresh=False,defend=False,block=False,denied=False,first=False):
        p=self.owner;attacker=self.foe if defend else p
        if not fresh:
            self.advance();self.advance()
            if defend:self.advance()
        if self.active!=attacker:raise ValueError('actual combat turn required')
        self.emit('begin_required_attackers' if self.role=='ruric' and not defend else 'begin_attackers')
        if self.role=='ruric' and not defend:self.emit('can_finish_attackers',value=0)
        attack='flyer' if defend else ref
        self.emit('attack',ref=attack,value=1)
        self.cards[attack]['tapped']=False if attack=='source' and self.role=='ruric' else True
        self.emit('finish_attackers');self.emit('resolve');self.emit('begin_blockers')
        if defend:self.emit('block',ref='source',other='flyer',value=1)
        elif block:self.emit('block',ref='blocker',other=attack,value=int(not denied))
        self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.emit('end_combat_step',value=0)
        a=self.cards[attack];power=int(self.oracle[a['name']]['power'])+(self.bonus if attack=='source' else 0)
        if defend:
            self.cards['flyer']['zone']='graveyard';self.cards['source']['damage']=2
        elif block and not denied:
            victim=self.cards['blocker'];vp=int(self.oracle[victim['name']]['power']);vt=int(self.oracle[victim['name']]['toughness'])
            if power>=vt:victim['zone']='graveyard'
            else:victim['damage']=power
            if not first:
                tough=int(self.oracle[a['name']]['toughness'])+self.bonus
                if vp>=tough:a['zone']='graveyard'
                else:a['damage']=vp
        else:
            self.life[self.foe]-=power
            if self.role=='scab' and not self.renowned:self.bonus=1;self.renowned=True
        self.receipts()

    def run(self):
        if not self.source():return None
        m,r=self.mode,self.role
        if m in COMBAT:
            if m=='haste_team':
                self.actual_cast('ally');self.emit('resolve');self.cards['ally']['zone']='battlefield';self.receipts();self.battle('ally',fresh=True);return
            if m=='reach':self.battle(defend=True);return
            self.battle(fresh=m in ('fresh_haste','first_strike','renown_once') or r in ('kolaghan','scab'),block=m in ('fear_ground','fear_artifact','flying','combat','first_strike'),denied=m in ('fear_ground','flying') or m=='combat' and 'Flying' in self.oracle[self.name].get('keywords',[]),first=m=='first_strike')
            if m=='renown_once':
                self.advance();self.advance();self.battle(fresh=True)
            return None
        if r=='scab' and m in ('renowned','creature','own_spell','replay'):
            self.battle(fresh=True)
        if self.active!=self.caster:self.advance()
        cut=len(self.steps) if m=='replay' else None
        self.transaction()
        if m=='no_repeat':self.transaction('second')
        if m=='token_combat':
            # Squirrels are generated, bound after the actual cast trigger, then age.
            ref=self.token_refs[self.caster][0];self.advance();self.advance()
            self.emit('begin_attackers');self.emit('attack',ref=ref,value=1);self.cards[ref]['tapped']=True
            self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.emit('end_combat_step',value=0);self.life[1-self.caster]-=1;self.receipts()
        return cut
