"""Real Aura entry, recipient tap costs and resolved granted nonmana abilities."""
from functools import lru_cache
from pathlib import Path
from copy import deepcopy
import json
from counter_condition_recurrence_recipes import exact
from aura_damage_and_lifecycle_riders_recipes import Board as AuraBoard
from activated_pump_discard_counter_costs_recipes import ZERO
FAMILY='aura_granted_tap_receipts'
PROFILE=Path(__file__).with_name('data')/'aura_granted_tap_receipts_wave9_profiles.json'
TAR,CLAIM,PULPIT,STORM,INTENT,FURY,SKY,CONNECTIONS=5504,13680,12922,13696,12418,12791,13066,12861
TIN=13082
LANDS=(TAR,PULPIT,FURY,SKY,CONNECTIONS,TIN)
COMMON=('paid','foreign_attachment','remove_aura','host_leaves','countered','source_short','replay','already_tapped','untap_repeat')
MODES={TAR:(*COMMON,'self_player','prevented_life_loss'),CLAIM:(*COMMON,'fee_empty','fee_wrong','fee_short','fresh_sick'),PULPIT:(*COMMON,'own_creature','target_leaves'),
 STORM:(*COMMON,'fee_empty','fee_wrong','no_card','fresh_sick'),INTENT:(*COMMON,'expiry','other_blocker','remove_after_resolution','target_leaves','fresh_sick'),
 FURY:(*COMMON,'expiry','other_creature','remove_after_resolution','target_leaves'),SKY:(*COMMON,'expiry','reach_blocker','flying_blocker','target_leaves','opponent_turn','stack_timing'),CONNECTIONS:COMMON}
MODES[TIN]=(*COMMON,'no_card')
MODELS={TAR:'land_tap_player_lose3',CLAIM:'creature_1B_tap_player_lose2',PULPIT:'land_tap_target_creature_tapped',STORM:'creature_R_tap_discard_draw1',
 INTENT:'creature_tap_target_cannot_block_until_eot',FURY:'land_tap_target_haste_until_eot',SKY:'land_tap_target_Flying_until_eot_sorcery_speed',CONNECTIONS:'land_tap_pay1life_draw1'}
MODELS[TIN]='land_tap_discard_draw1'
FEES={CLAIM:(1,1,0,0,0,0),STORM:(0,0,0,0,1,0)}
WITNESSES=frozenset(('Boomerang', 'Counterspell', 'Forest', 'Giant Growth', 'Giant Spider', 'Grizzly Bears', 'Hill Giant', 'Island', 'Mind Control', 'Mountain', 'Naturalize', 'Plains', 'Shock', 'Spined Wurm', 'Squire', 'Suntail Hawk', 'Swamp', 'Twiddle', "Urza's Armor"))
GAPS=(
 'Foreign attachment/admission is separate from foreign execution. Actual nonmana provider flags lack EA_MANA_SOURCE0x1000, so host/provider bridge cannot execute with a different recipient actor. No fake actor, fabricated activated legacy or foreign-execution known is used.',
 'A funded Enchantment-only require_can_cast guard may precede foreign attachment target input. It qualifies source admission, not general global legality; if it fails, the attachment/payment/activation tail is unexecuted. Ordinary Creature/Artifact raw admission queries are not used.',
 'Positive activation require_can_activate runs with real host readiness and full fee before any target intent. A failure certifies admission only; the unexecuted cost/effect/replay tail is not claimed. Variants test distinct costs/history/effects rather than inferred success.',
 'Skygames timing uses real own-main positive, actual opponent turn and actual pending Shock. Native source-admission query is observed without forcing a wrong-phase target or claiming a direct mode0 off-turn sorcery-cast test.',
 'Tap costs use actual host state and genuine cast/turn/untap history. Real paid Twiddle taps a land host before source-short tests, preventing its otherwise available mana from silently completing the fee.',
 'Player life loss is not damage. Underworld life costs are bounded positive nonterminal costs; no synthetic life0 or terminal unaffordability assertion. Homogeneous Forest resources avoid AI discard identity preferences.',
 'Temporary effects are exercised before any intervening turn; real turn/untap expires them. Haste expiry uses actual Mind Control and real Twiddle on the new controller before an actual attack denial, not an uninterpreted sickness flag.',
 'Actual target departure while an activation is pending uses an ordinary paid Instant above it and normal LIFO resolve. No spell-only response/announcement API is applied to an activation parent.',
 'No multiplayer, arbitrary response-priority permutations, unoffered AI strategies, direct recipient-grant UI discovery, protocol/unused-choice/budget knowns or synthetic counter/history/tap/control/callback setters.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal granted-tap Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=MODELS[csvid])
def variants(shape):return[f'{m}_{p}'for p in(0,1)for m in MODES[shape['csvid']]]
def validate_variants(shape,chosen):
    if type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape)):raise ValueError('distinct supported variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact typed declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses'}or set(data['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in data['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in data.items():
        for n,v in pins.items():
            if not exact(oracle.get(n),v['oracle'])or not exact(rows.get(n),v['registry']):raise ValueError('Oracle/registry changed:'+n)
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card'or rows[n]['handler']in(None,'NULL','0'):raise ValueError('normal implemented card required')
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source identity required')
    result=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        result.append(dict(name=f'AuraGrantedTapReceiptsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9018,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS))))
    return result

class Board(AuraBoard):
    def __init__(self,*a):self.effect=None;self.effect_target=None;super().__init__(*a)
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode;hp=q if m=='foreign_attachment'else p
        self.add('host','Forest'if self.id in LANDS else'Hill Giant',hp,'hand'if m=='fresh_sick'else'battlefield')
        auxiliary_player=hp if self.id==INTENT and m=='foreign_attachment'else p
        self.add('other','Grizzly Bears',auxiliary_player)
        self.add('unit','Spined Wurm'if self.id==FURY else'Grizzly Bears'if self.id==INTENT else'Hill Giant',auxiliary_player,'hand'if self.id==FURY else'battlefield')
        self.add('away','Giant Spider'if m=='reach_blocker'else'Suntail Hawk'if m=='flying_blocker'else'Squire',q)
        if self.id==INTENT:self.add('blocker2','Hill Giant',q)
        if self.id==FURY and m=='other_creature':self.add('fresh_other','Hill Giant',p,'hand')
        if self.id in(STORM,TIN)and m!='no_card':self.add('fodder','Forest',p,'hand')
        if m in('already_tapped','source_short'):self.add('tap','Twiddle',p,'hand')
        if m in('remove_aura','remove_after_resolution'):self.add('removal','Naturalize',p,'hand')
        if m=='remove_aura'and self.id in LANDS:self.add('growth','Giant Growth',p,'hand')
        if m=='host_leaves':self.add('bounce','Boomerang',p,'hand')
        if m=='target_leaves':self.add('target_bounce','Boomerang',p,'hand')
        if m=='prevented_life_loss':self.add('armor',"Urza's Armor",q,'hand')
        if self.id==FURY and m=='expiry':self.add('steal','Mind Control',q,'hand');self.add('steal_untap','Twiddle',q,'hand')
        if m=='stack_timing':self.add('instant','Shock',p,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def bonus(self,r):
        shift=self.plus.get(r,0)-self.minus.get(r,0);return[x+shift for x in self.temp.get(r,[0,0])]
    def attach_source(self):
        if self.mode=='foreign_attachment':
            self.pool(self.owner,self.price('source'),fund=True)
            self.emit('require_can_cast','source',value=1)
        self.cast('source','battlefield');self.attached='host'
        self.emit('require_card','source',prop='in_play',value=1);self.emit('require_card','source',prop='csvid',value=self.id);self.state()
    def go(self,p,**kw):
        super().go(p,**kw);self.effect=None;self.effect_target=None
    def replay(self,action):
        self.emit('capture');self.emit('record_state')
        names=('objects','life','mana','tapped','attached','minus','plus','marks','temp','armor','plate','equipment','caltrops','player_armor','damage_history','active','effect','effect_target')
        saved=deepcopy([getattr(self,n)for n in names]);action();self.emit('restore');self.emit('assert_recorded_state')
        for n,v in zip(names,deepcopy(saved)):setattr(self,n,v)
        action()
    def twiddle_ref(self,spell,target,untap=False):
        self.pending(spell,target=target);self.emit('choose_dialog',player=self.objects[spell]['player'],value=int(untap));self.settle();self.move(spell,'graveyard');self.tapped[target]=not untap;self.state()
    def fee(self):return list(FEES.get(self.id,ZERO))
    def pay_fee(self):self.pool(self.owner,self.fee(),fund=True)
    def target(self):
        if self.id in(TAR,CLAIM):return self.owner if self.mode=='self_player'else self.foe
        if self.id in(PULPIT,INTENT):return'unit'if self.mode=='own_creature'else'away'
        if self.id in(FURY,SKY):return'unit'
        return None
    def discard(self):
        refs=[r for r,o in self.objects.items()if o['zone']=='hand'and o['player']==self.owner]
        assert refs and all(self.objects[r]['name']=='Forest'for r in refs),'discard must have no arbitrary AI identity'
        self.move(refs[0],'graveyard')
    def draw(self):
        ref=next(r for r,o in self.objects.items()if o['zone']=='library'and o['player']==self.owner);self.move(ref,'hand')
    def effect_resolve(self,target,valid=True):
        if not valid:return
        if self.id in(TAR,CLAIM):self.life[target]-=3 if self.id==TAR else 2
        elif self.id==PULPIT:self.tapped[target]=True
        elif self.id in(STORM,TIN,CONNECTIONS):self.draw()
        else:self.effect={INTENT:'cannot_block',FURY:'haste',SKY:'Flying'}[self.id];self.effect_target=target
    def activate_grant(self,*,target_leaves=False):
        self.pay_fee();self.emit('require_can_activate','source',value=1)
        target=self.target()
        if isinstance(target,int):self.emit('choose_player',player=self.owner,value=target)
        elif target:self.emit('choose_target',target,player=self.owner)
        self.emit('activate','source',value=1);self.mana[self.owner]=ZERO.copy();self.tapped['host']=True
        if self.id in(STORM,TIN):self.discard()
        if self.id==CONNECTIONS:self.life[self.owner]-=1
        self.choices();self.emit('assert_stack',value=1);self.pool(self.owner)
        self.observe('host','tapped',1);self.observe('source','tapped',0)
        self.emit('assert_life',player=self.owner,value=self.life[self.owner])
        for p in(0,1):
            for z,n in(('hand',0),('library',2),('graveyard',3)):
                self.emit('assert_zone',player=p,zone=n,value=sum(o['zone']==z and o['player']==p for o in self.objects.values()))
        if target_leaves:
            assert isinstance(target,str)
            self.pool(self.owner,self.price('target_bounce'),fund=True);self.emit('choose_target',target,player=self.owner)
            self.emit('cast','target_bounce',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(self.owner)
            self.settle();self.move('target_bounce','graveyard');self.remove_from_field(target,'hand')
        else:self.settle()
        self.effect_resolve(target,not target_leaves);self.state()
    def ready(self):
        if self.objects['host']['zone']=='hand':self.cast('host','battlefield')
        if self.id==FURY:
            self.cast('unit','battlefield')
            if'fresh_other'in self.objects:self.cast('fresh_other','battlefield')
        elif self.mode!='fresh_sick':self.age_for(self.owner)
    def flying(self,r):return'Flying'in self.oracle[self.objects[r]['name']]['keywords']or(self.effect=='Flying'and self.effect_target==r)
    def combat(self,*,expired=False):
        p=self.owner;unit='unit';blocker='away';haste=self.effect=='haste'and self.effect_target==unit
        if self.id==FURY:
            self.emit('begin_attackers')
            if self.mode=='other_creature':self.emit('attack','fresh_other',value=0)
            self.emit('attack',unit,value=1);self.tapped[unit]=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
            self.emit('advance_combat');self.choices();self.emit('combat_damage');self.emit('resolve');self.choices();self.packet(self.foe,self.stat(unit,'power'),unit,combat=True)
        else:
            self.emit('begin_attackers');self.emit('attack',unit,value=1);self.tapped[unit]=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
            illegal=self.id==INTENT and self.effect=='cannot_block'and self.effect_target==blocker
            legal=not illegal and not(self.flying(unit)and not(self.flying(blocker)or'Reach'in self.oracle[self.objects[blocker]['name']]['keywords']))
            self.emit('block',blocker,other=unit,value=int(legal))
            if self.mode=='other_blocker':blocker='blocker2';legal=True;self.emit('block',blocker,other=unit,value=1)
            self.emit('advance_combat');self.choices();self.observe(unit,'blocked',int(legal));self.emit('combat_damage');self.emit('resolve');self.choices()
            if legal:self.packet(blocker,self.stat(unit,'power'),unit,combat=True);self.packet(unit,self.stat(blocker,'power'),blocker,combat=True)
            else:self.packet(self.foe,self.stat(unit,'power'),unit,combat=True)
        self.deaths();self.damage_receipts();self.emit('end_combat');self.state()
    def once(self):
        self.activate_grant(target_leaves=self.mode=='target_leaves')
        if self.mode=='target_leaves':return
        if self.id in(INTENT,FURY,SKY):
            if self.mode=='remove_after_resolution':self.remove_aura()
            if self.mode=='expiry'and self.id!=FURY:self.go(self.foe);self.go(self.owner)
            self.combat()
    def haste_expiry(self):
        self.once();self.go(self.foe)
        self.cast('steal','battlefield',target='unit');self.objects['unit']['player']=self.foe
        self.emit('bind_permanent','unit',player=self.foe,value=self.rows['Spined Wurm']['csvid'])
        self.twiddle_ref('steal_untap','unit',True)
        self.emit('begin_attackers');self.emit('attack','unit',value=0);self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('advance_combat');self.choices()
        self.emit('combat_damage');self.emit('resolve');self.choices();self.emit('end_combat');self.state()
    def normal_land_after_removal(self):
        self.emit('activate','host',value=1);self.tapped['host']=True;self.mana[self.owner][3]=1;self.choices();self.emit('assert_stack',value=0);self.pool(self.owner)
        self.emit('choose_target','other',player=self.owner);self.emit('cast','growth',value=1);self.mana[self.owner][3]=0;self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle()
        self.move('growth','graveyard');self.temp['other']=[3,3];self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.emit('discard_policy',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        m=self.mode
        if m=='source_short':
            if self.id in LANDS:self.twiddle_ref('tap','host')
            funds=self.price('source');funds[next(i for i,n in enumerate(funds)if n)]-=1
            self.pool(self.owner,funds,fund=True);self.emit('cast','source',value=0);self.choices();self.state();return
        if m=='countered':self.countered();self.state();return
        if m=='fresh_sick':self.cast('host','battlefield')
        self.attach_source()
        if m=='foreign_attachment':return
        if m=='remove_aura':
            self.remove_aura()
            if self.id in LANDS:self.normal_land_after_removal()
            return
        if m=='host_leaves':self.cast('bounce','graveyard',target='host');self.remove_from_field('host','hand');self.state();return
        if m=='fresh_sick':self.pay_fee();self.emit('can_activate','source',value=0);self.state();return
        self.ready()
        if m=='already_tapped':self.twiddle_ref('tap','host');self.pay_fee();self.emit('can_activate','source',value=0);self.state();return
        if m in('fee_empty','fee_wrong','fee_short','no_card'):
            funds=self.fee()
            if m=='fee_empty':funds=ZERO.copy()
            elif m=='fee_wrong':funds=ZERO.copy();funds[2]=sum(self.fee())
            elif m=='fee_short':funds[0]-=1
            self.pool(self.owner,funds,fund=True);self.emit('can_activate','source',value=0);self.state();return
        if m=='opponent_turn':self.go(self.foe);self.pay_fee();self.emit('can_activate','source',value=0);self.state();return
        if m=='stack_timing':
            self.pending('instant',target='away');self.emit('can_activate','source',value=0);self.settle();self.move('instant','graveyard');self.packet('away',2,'instant');self.deaths();self.state();return
        if m=='prevented_life_loss':self.go(self.foe);self.cast('armor','battlefield');self.go(self.owner)
        if m=='replay':self.replay(self.once)
        elif self.id==FURY and m=='expiry':self.haste_expiry()
        else:
            self.once()
            if m=='untap_repeat':self.go(self.foe);self.go(self.owner);self.once()
