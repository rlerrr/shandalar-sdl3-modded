"""Whole pinned landwalk activations through real payment, combat and phases."""
from pathlib import Path
from functools import lru_cache
import json
from landwalk_suppression_combat_riders_recipes import Board as Ledger
FAMILY='activated_landwalk_rider_composition';PREFIX='ActivatedLandwalkRiderCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
MERFOLK,IVY,PONY,HAG,VELDRANE,SLUG,GUIDES=1817,7889,1637,322,2249,648,1867
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
CONTROL=[(MERFOLK,'self_mountainwalk',0),(IVY,'target_forestwalk',1),(PONY,'dwarf_mountainwalk',0),(HAG,'grant_forestwalk',0),(VELDRANE,'negative_power_forestwalk',1),(SLUG,'next_own_upkeep',0),(GUIDES,'snow_forest_owner_return',1)]
MODES={c:(mode,)for c,mode,p in CONTROL}
WITNESSES={'Dwarven Trader','Grizzly Bears','Kraken Hatchling','Mountain','Forest','Snow-Covered Forest'}
GAPS={c:[
 'Positive diagnostic control first, not full matrix certification. Whole pinned source/witness Oracle and registry, actual legal main casts/printed payments, scheduled maturity and real activation/target/combat. No landwalk/type/history/counter setter or manufactured callback.',
 'Remaining both-seat, target/land scope, real expiry/removal/reentry/payment/counter/replay boundaries remain matrix intentions pending actual control calibration. Actual paid actions and physical outcomes are evidence; AI policy, unoffered selectors and query-category assumptions are not known failures.',
 'No direct landwalk or independent chosen-land-type getter, multiplayer, arbitrary combat allocation, simultaneous-trigger ordering or priority inside a native callback is claimed.'
 ]for c in MODES}
GAPS[HAG]+=['Only actual funded Grant Forestwalk is consumed by this early control. Full printed free Remove forestwalk is pinned and remains a distinct required matrix branch. Global CAN can be true without GGGG because free removal is legal; no unfunded-grant CAN0 claim or internal info_slot rule expectation.']
GAPS[VELDRANE]+=['Actual1BB gives temporary-3/-0 and Forestwalk: source5/5 becomes2/5, deals2, cleanup restores5/5. No fabricated counters or direct keyword bit; repeated signed power and other land/seat contrasts await matrix.']
GAPS[SLUG]+=['Actual5 payment has no immediate landwalk, and opposing upkeep does not grant it. At next own upkeep the source native mandatory menu chooses Forestwalk via DIALOG index2; it is not a mana-color choice. Exact trigger-stack/priority/category and ordering remain unobserved. Other four basic land choices await matrix.']
GAPS[GUIDES]+=['Full Oracle says choose ANY land type. Supported actual basic/Snow choice here is Forest through Color Green3; this is not a basic-only rewrite. A legal nonbasic Desert/Gate choice remains an original unexecuted input/observer hold, never a known or guessed invalid color enum.','Real scheduled end gate witnesses mandatory original-owner hand return after actual snow-walk combat; hand is physically rebound. Exact intervening end-step priority is unobserved. Other supported basic choices and normal/wrong/owner-only snow contrasts await matrix.']

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,mode,p):return f'{PREFIX}_{c}_{mode}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if c not in MODES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal activated landwalk source required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],power=int(r['power']),toughness=int(r['toughness']),mechanism={MERFOLK:'U_self_mountainwalk',IVY:'tap_any_creature_forestwalk',PONY:'1R_tap_Dwarf_mountainwalk',HAG:'GGGG_tap_grant_or_free_tap_remove_forestwalk',VELDRANE:'1BB_self_negative3_power_forestwalk',SLUG:'5_next_own_upkeep_basic_land_type',GUIDES:'2R_tap_owned_creature_any_land_type_snow_walk_next_end_owner_return'}[c])
def variants(s):return[f'{mode}_{p}'for mode in MODES[s['csvid']]for p in(0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('whole exact activated landwalk declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses'}or set(p['witnesses'])!=WITNESSES or{x['registry']['csvid']for x in p['sources'].values()}!=set(MODES):raise ValueError('exact seven-source/witness scope required')
    for group in('sources','witnesses'):
        for n,x in p[group].items():
            if not exact(x['oracle'],oracle.get(n))or not exact(x['registry'],rows.get(n)):raise ValueError('whole pin changed: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])

class Board(Ledger):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.modified=False
        if c in(IVY,HAG,GUIDES):self.add('ally','Grizzly Bears',p,HAND)
        if c==PONY:self.add('ally','Dwarven Trader',p,HAND)
        self.add('ground','Kraken Hatchling',q)
        self.add('land','Mountain'if c in(MERFOLK,PONY)else'Snow-Covered Forest'if c==GUIDES else'Forest',q)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        a,b=self.base[r]
        return(a-3,b)if r=='source'and self.id==VELDRANE and self.modified else(a,b)
    def entry(self,r):
        assert self.cards[r][1]==self.active
        self.cast_start(r);self.resolve();self.move(r,FIELD);self.entities[r]['sick']=1;self.state()
    def activate_walk(self):
        c,p=self.id,self.owner
        fee={MERFOLK:(0,0,1,0,0,0),IVY:ZERO,PONY:(1,0,0,0,1,0),HAG:(0,0,0,4,0,0),VELDRANE:(1,2,0,0,0,0),SLUG:(5,0,0,0,0,0),GUIDES:(2,0,0,0,1,0)}[c]
        self.fund(p,fee);self.emit('require_can_activate','source',value=1)
        if c==HAG:self.emit('choose_activation_mode','source',player=p,mode_label='Grant Forestwalk',fallback_color=3,allow_auto_nonmana=False)
        if c in(IVY,PONY,HAG,GUIDES):self.emit('choose_target','ally',player=p)
        self.emit('activate','source',value=1)
        if c==HAG:self.emit('require_activation_mode',value=1)
        self.pools[p]=list(ZERO)
        if c in(IVY,PONY,HAG,GUIDES):self.entities['source']['tapped']=1
        self.observe_mana();self.emit('assert_stack',value=1)
        if c==GUIDES:self.emit('choose_color',player=p,value=3)
        self.resolve()
        if c==VELDRANE:self.modified=True
        self.state()
    def combat(self,*,blocked=False):
        r='ally'if'ally'in self.cards else'source';self.emit('begin_attackers');self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block','ground',other=r,value=int(blocked));self.emit('advance_combat');self.resolve();self.at(r,'blocked',int(blocked));self.emit('combat_damage')
        if blocked:self.entities['ground']['damage']=self.stats(r)[0]
        else:self.life[self.foe]-=self.stats(r)[0]
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def advance_with_upkeep(self,*,choose=False):
        self.fund(0,ZERO);self.fund(1,ZERO);self.emit('advance_scheduled_turn',value=1-self.active);self.active=1-self.active
        for r,(n,p,z)in self.cards.items():
            if z==FIELD:
                if 'damage'in self.entities[r]:self.entities[r]['damage']=0
                if p==self.active:
                    self.entities[r]['tapped']=0
                    if'sick'in self.entities[r]:self.entities[r]['sick']=0
        self.emit('untap_step',player=self.active)
        if choose:self.emit('choose_dialog',player=self.owner,value=2)
        self.emit('upkeep_step',player=self.active);self.resolve();self.emit('turn',player=self.active,value=0);self.state()
    def end_return(self):
        self.fund(0,ZERO);self.fund(1,ZERO);self.emit('advance_scheduled_turn',value=self.foe);self.active=self.foe
        self.move('ally',HAND)
        for r,(n,p,z)in self.cards.items():
            if z==FIELD:
                if'damage'in self.entities[r]:self.entities[r]['damage']=0
                if p==self.active:
                    self.entities[r]['tapped']=0
                    if'sick'in self.entities[r]:self.entities[r]['sick']=0
        self.emit('bind_hand','ally',player=self.owner,value=self.rows['Grizzly Bears']['csvid']);self.at('ally','in_hand',1)
        self.emit('untap_step',player=self.active);self.emit('turn',player=self.active,value=0);self.resolve();self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        self.entry('source')
        if'ally'in self.cards:self.entry('ally')
        self.next_turn();self.next_turn();self.activate_walk()
        if self.id==SLUG:
            self.combat(blocked=True);self.advance_with_upkeep();self.advance_with_upkeep(choose=True)
        self.combat()
        if self.id==GUIDES:self.end_return()
        if self.id==VELDRANE:
            self.emit('cleanup');self.modified=False;self.emit('refresh');self.resolve();self.state()
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=928,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out

# Calibrated original controls retain Board and their exact metadata.
PILOT_IDS=tuple(MODES)
COMMON=('baseline','wrong_land','attacker_land','typed_nonbasic','land_removed','expiry','tapped','fresh','reentry','short_fee','countered','replay')
for c in MODES:MODES[c]+=COMMON
for c in(IVY,PONY,HAG,GUIDES):MODES[c]+=('source_left',)
for c in(MERFOLK,IVY,PONY,HAG,VELDRANE,GUIDES):MODES[c]+=('after_block',)
for c in(IVY,HAG,GUIDES):MODES[c]+=('self_target',)
for c in(IVY,PONY,HAG):MODES[c]+=('opponent_target',)
for c in(IVY,PONY,GUIDES):MODES[c]+=('noncreature_probe',)
for c in(MERFOLK,PONY,VELDRANE,SLUG,GUIDES):MODES[c]+=('short_activation',)
MODES[PONY]+=('wrong_type',)
MODES[HAG]+=('remove_intrinsic','remove_expiry','remove_granted','remove_preserve_swamp')
MODES[VELDRANE]+=('repeat_negative',)
MODES[SLUG]+=('slug_swamp','slug_island','slug_mountain','slug_plains','two_payments','activate_other_turn')
MODES[GUIDES]+=('snow_swamp','snow_island','snow_mountain','snow_plains','ordinary_land','wrong_snow','no_attack_return','opponent_end','foreign_probe')
WITNESSES.update({'Twiddle','Unsummon','Boomerang','Murder','Counterspell','Shanodin Dryads','Bog Wraith','Plains','Island','Swamp','Tropical Island','Volcanic Island','Snow-Covered Swamp','Snow-Covered Island','Snow-Covered Mountain','Snow-Covered Plains'})
BASICS=('Swamp','Island','Forest','Mountain','Plains')
DUALS={'Swamp':'Underground Sea','Island':'Tropical Island','Forest':'Tropical Island','Mountain':'Volcanic Island','Plains':'Savannah'}
MATRIX_GAPS=[
 'Whole pinned normal source/witness records; actual legal main source/target casts, real paid activation/tap costs, typed target probes only where native definitions are observed, physical land and complete combat/turn histories. No injected keywords, Snow/type/history/counters or callback triggers.',
 'Both seats; matching/wrong/attacker-only/typed lands, expiry/removal/reentry, source leaves after settled target effect, actual free/paid Hag modes and other-player target scope, Slug delayed five-way own upkeep, Guides five supported Snow choices and next-end original-owner hand return.',
 'Guides Oracle remains ANY land type. Legal arbitrary nonbasic Desert/Gate choice stays an original input/observer hold, not a basic-only rewrite, invalid-color or unused-input known. Basic/Snow examples do not certify the unavailable nonbasic choice.',
 'Hag global CAN can be true without GGGG because Remove is free; no unfunded paid-mode query assumption. Named actual mode admission and exact payment/effect are evidence, not internal info_slot. Transaction target probe -1 is unavailable, never illegal0.',
 'No independent landwalk/legacy/choice getter, multiplayer, arbitrary AI assignment, trigger category/counterability or inside-callback priority. Pending activation response drafts remain held unless an actual offered legal route is independently qualified; Counterspell only counters the normal source spell.',
 'Removing a defending matching land changes later block legality. Gaining landwalk after a completed block does not undo the block. A returned/recast card is a fresh object with its actual identity rebound; original-owner hand destination is independent from provider survival.'
]

class MatrixBoard(Board):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene=MODES[c][0]if self.mode=='replay'else self.mode;m=self.scene
        self.modified=False;self.pumps=0;self.granted=set();self.suppressed=set();self.return_pending=False
        self.attack_player=q if m=='opponent_target'else p;self.defender=1-self.attack_player
        self.target='source'if c in(MERFOLK,VELDRANE,SLUG)or m=='self_target'else'ally'
        target_owner=q if m in('opponent_target','foreign_probe')else p
        if self.target=='ally':self.add('ally','Dwarven Trader'if c==PONY else'Shanodin Dryads'if m in('remove_intrinsic','remove_expiry')else'Bog Wraith'if m in('remove_granted','remove_preserve_swamp')else'Grizzly Bears',target_owner,HAND)
        if m=='wrong_type':self.rename('ally','Grizzly Bears')
        self.add('ground','Kraken Hatchling',self.defender)
        self.chosen='Mountain'if c in(MERFOLK,PONY)else'Forest'
        if m in('slug_swamp','slug_island','slug_mountain','slug_plains','snow_swamp','snow_island','snow_mountain','snow_plains'):self.chosen=m.split('_',1)[1].capitalize()
        land=('Snow-Covered '+self.chosen)if c==GUIDES else self.chosen
        if m=='wrong_land':land='Mountain'if self.chosen!='Mountain'else'Forest'
        if m=='ordinary_land':land=self.chosen
        if m=='wrong_snow':land='Snow-Covered Mountain'
        if m=='typed_nonbasic':land=DUALS[self.chosen]
        self.add('land',land,p if m in('attacker_land','noncreature_probe')else self.defender)
        if m=='remove_preserve_swamp':self.add('second_land','Swamp',self.defender)
        if m in('tapped','self_target','remove_granted','remove_preserve_swamp'):self.add('twiddle0','Twiddle',p,HAND)
        if m=='tapped'and c in(MERFOLK,VELDRANE):self.add('twiddle1','Twiddle',p,HAND)
        if m=='land_removed':self.add('return_land','Boomerang',p,HAND)
        if m=='reentry':self.add('return_target','Unsummon',p,HAND)
        if m=='source_left':self.add('kill_source','Murder',p,HAND)
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        for e in self.entities.values():
            if'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        a,b=self.base[r];return(a-3*self.pumps,b)if r=='source'and self.id==VELDRANE else(a,b)
    def reset_temporary(self):self.granted=set();self.suppressed=set();self.pumps=0
    def next_turn(self):
        self.fund(0,ZERO);self.fund(1,ZERO);self.emit('advance_scheduled_turn',value=1-self.active);self.active=1-self.active
        self.reset_temporary()
        if self.return_pending:
            if self.cards[self.target][2]==FIELD:
                r=self.target;self.move(r,HAND);self.emit('bind_hand',r,player=self.owners[r],value=self.rows[self.cards[r][0]]['csvid']);self.at(r,'in_hand',1)
            self.return_pending=False
        for r,(n,p,z)in self.cards.items():
            if z==FIELD:
                if'damage'in self.entities[r]:self.entities[r]['damage']=0
                if p==self.active:
                    self.entities[r]['tapped']=0
                    if'sick'in self.entities[r]:self.entities[r]['sick']=0
        self.emit('untap_step',player=self.active);self.emit('turn',player=self.active,value=0);self.resolve();self.state()
    def upkeep_next(self,*,choices=0):
        # This gate must not call turn(MAIN1) between prepared untap and upkeep.
        self.fund(0,ZERO);self.fund(1,ZERO);self.emit('advance_scheduled_turn',value=1-self.active);self.active=1-self.active;self.reset_temporary()
        for r,(n,p,z)in self.cards.items():
            if z==FIELD:
                if'damage'in self.entities[r]:self.entities[r]['damage']=0
                if p==self.active:
                    self.entities[r]['tapped']=0
                    if'sick'in self.entities[r]:self.entities[r]['sick']=0
        self.emit('untap_step',player=self.active)
        for i in range(choices):self.emit('choose_dialog',player=self.owner,value=BASICS.index(self.chosen))
        self.emit('upkeep_step',player=self.active);self.resolve()
        if choices:self.granted.add((self.chosen,False))
        self.emit('turn',player=self.active,value=0);self.state()
    def fee(self,remove=False):
        return ZERO if remove else{MERFOLK:(0,0,1,0,0,0),IVY:ZERO,4085:ZERO,PONY:(1,0,0,0,1,0),HAG:(0,0,0,4,0,0),VELDRANE:(1,2,0,0,0,0),SLUG:(5,0,0,0,0,0),GUIDES:(2,0,0,0,1,0)}[self.id]
    def action(self,*,remove=False,allowed=True):
        c,p=self.id,self.owner;fee=self.fee(remove);self.fund(p,fee);self.emit('require_can_activate','source',value=int(allowed))
        if allowed:
            if c==HAG:self.emit('choose_activation_mode','source',player=p,mode_label='Remove forestwalk'if remove else'Grant Forestwalk',fallback_color=3,allow_auto_nonmana=False)
            if c in(IVY,PONY,HAG,GUIDES,4085):self.emit('choose_target',self.target,player=p)
        self.emit('activate','source',value=int(allowed))
        if not allowed:self.state();return
        if c==HAG:self.emit('require_activation_mode',value=1)
        self.pools[p]=list(ZERO)
        if c in(IVY,PONY,HAG,GUIDES,4085):self.entities['source']['tapped']=1
        self.observe_mana();self.emit('assert_stack',value=1)
        if c==GUIDES:self.emit('choose_color',player=p,value=BASICS.index(self.chosen)+1)
        self.resolve()
        if c==VELDRANE:self.pumps+=1
        if c!=SLUG:
            if remove:self.suppressed.add('Forest')
            else:self.granted.add((self.chosen,c==GUIDES))
        if c==GUIDES:self.return_pending=True
        self.state()
    def twiddle(self,ref,*,untap=False):
        self.cast_start(ref,'source');self.emit('choose_dialog',player=self.owner,value=int(untap));self.resolve();self.move(ref,GRAVE);self.entities['source']['tapped']=int(not untap);self.state()
    def walks(self):
        result=set(self.granted);record=self.oracle[self.cards[self.target][0]]
        for land in BASICS:
            if land.lower()+'walk'in[k.lower()for k in record.get('keywords',[])]:result.add((land,False))
        return{w for w in result if not(w[0]in self.suppressed and not w[1])}
    def evades(self):
        for land,snow in self.walks():
            for n,p,z in self.cards.values():
                t=self.oracle[n]['type_line']
                if p==self.defender and z==FIELD and'Land'in t and land in t and(not snow or'Snow'in t):return True
        return False
    def hit(self,*,after=False,fresh=False):
        r=self.target;p=self.attack_player;accepted=not fresh
        self.emit('begin_attackers');self.emit('attack',r,value=int(accepted))
        if accepted:self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.at(r,'attacking',int(accepted));self.emit('begin_blockers');blocked=accepted and not self.evades()
        if accepted:self.emit('block','ground',other=r,value=int(blocked))
        self.emit('advance_combat');self.resolve();self.at(r,'blocked',int(blocked))
        if after:self.action()
        self.emit('combat_damage')
        if accepted:
            if blocked:
                power=self.stats(r)[0]
                if power>=self.stats('ground')[1]:self.move('ground',GRAVE)
                else:self.entities['ground']['damage']=max(0,power)
            else:self.life[self.defender]-=max(0,self.stats(r)[0])
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def prepare(self):
        self.entry('source')
        if'ally'in self.cards:
            if self.cards['ally'][1]==self.owner:self.entry('ally')
            else:
                self.next_turn();self.entry('ally');self.next_turn()
                if self.scene=='opponent_target':self.next_turn()
                return
        if self.scene!='fresh':self.next_turn();self.next_turn()
    def scenario(self):
        c,m,p=self.id,self.scene,self.owner
        if m=='short_fee':
            from recipes import cost_from_oracle
            fee=cost_from_oracle(self.oracle[self.name]);fee[next(i for i in range(5,0,-1)if fee[i])]-=1;self.fund(p,fee);self.emit('cast','source',value=0);self.state();return
        if m=='countered':
            self.cast_start('source');self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('source',GRAVE);self.move('counter',GRAVE);self.state();return
        self.prepare()
        if m in('noncreature_probe','foreign_probe'):
            self.fund(p,self.fee());self.emit('probe_activation_target','source',other='land'if m=='noncreature_probe'else'ally',index=-1,value=0);self.state();return
        if m=='wrong_type':self.action(allowed=False);return
        if m=='short_activation':
            fee=list(self.fee());fee[next(i for i in range(5,-1,-1)if fee[i])]-=1;self.fund(p,fee);self.emit('can_activate','source',value=0);self.emit('activate','source',value=0);self.state();return
        if m=='tapped':self.twiddle('twiddle0')
        tapcost=c in(IVY,PONY,HAG,GUIDES,4085)
        if m in('fresh','tapped')and tapcost:self.action(allowed=False);return
        if m=='baseline':self.hit();return
        if m=='after_block':
            self.hit(after=True)
            if c==GUIDES:self.next_turn()
            return
        if m in('activate_other_turn','opponent_end'):self.next_turn()
        remove=m in('remove_intrinsic','remove_expiry')
        if m in('remove_granted','remove_preserve_swamp'):
            self.action();self.twiddle('twiddle0',untap=True);self.action(remove=True)
        else:self.action(remove=remove)
        if m=='two_payments':self.action()
        if m=='repeat_negative':self.action()
        if m=='source_left':
            self.cast_start('kill_source','source');self.resolve();self.move('kill_source',GRAVE);self.move('source',GRAVE);self.state()
        if m=='land_removed':
            self.cast_start('return_land','land');self.resolve();self.move('return_land',GRAVE);self.move('land',HAND);self.state()
        if m=='reentry':
            r=self.target;self.cast_start('return_target',r);self.resolve();self.move('return_target',GRAVE);self.move(r,HAND);self.return_pending=False;self.emit('bind_hand',r,player=self.owners[r],value=self.rows[self.cards[r][0]]['csvid']);self.reset_temporary();self.entry(r)
            self.next_turn();self.next_turn();self.hit();return
        if c==SLUG:
            if m=='activate_other_turn':self.upkeep_next(choices=1)
            else:self.upkeep_next();self.upkeep_next(choices=2 if m=='two_payments'else 1)
        if m=='tapped'and c in(MERFOLK,VELDRANE):self.twiddle('twiddle1',untap=True)
        if m=='self_target':self.twiddle('twiddle0',untap=True)
        if m in('no_attack_return','opponent_end'):self.next_turn();return
        if m=='expiry'and c!=SLUG:
            if c==GUIDES:
                self.next_turn();self.next_turn();r=self.target;self.entry(r);self.next_turn();self.next_turn()
            else:self.next_turn();self.next_turn()
            self.hit();return
        self.hit(fresh=m=='fresh'and c!=SLUG)
        if c==GUIDES:self.next_turn()
        if m=='expiry'and c==SLUG:
            self.upkeep_next();self.upkeep_next();self.hit()
        if m=='remove_expiry':self.next_turn();self.next_turn();self.hit()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        import copy
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        self.scenario()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);control=mode==next(mode for c,mode,owner in CONTROL if c==cid);b=(Board if control else MatrixBoard)(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=928,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid]if control else MATRIX_GAPS)))
    return out

# Same full Oracle text/callback as Ivy; only actual source scalars differ.
ELF=4085
MODES[ELF]=tuple(MODES[IVY])
FOLLOW_CONTROL=[(ELF,'target_forestwalk',0)]
GAPS[ELF]=list(GAPS[IVY])+['Exact Weatherseed Elf scalar follower: G1/1 Elf, no Ivy2G1/2 substitution. One actual positive control first; remaining complete any-creature/T/Forest/expiry/removal scopes wait for root calibration.']
_pilot_classify=classify
def classify(r,c):
    if c!=ELF:return _pilot_classify(r,c)
    pin=profiles()['sources'].get(r.get('name'))
    if not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal Weatherseed Elf required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],power=int(r['power']),toughness=int(r['toughness']),mechanism='tap_any_creature_forestwalk')

class ElfBoard(Board):
    def build(self):
        self.modified=False;self.add('ally','Grizzly Bears',self.owner,HAND);self.add('ground','Kraken Hatchling',self.foe);self.add('land','Forest',self.foe)
        for e in self.entities.values():
            if'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def activate_walk(self):
        p=self.owner;self.fund(p,ZERO);self.emit('require_can_activate','source',value=1);self.emit('choose_target','ally',player=p);self.emit('activate','source',value=1);self.entities['source']['tapped']=1;self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.state()

_pilot_expand=expand
def expand(name,cid,d,shape,selected,rows,oracle):
    if cid!=ELF:return _pilot_expand(name,cid,d,shape,selected,rows,oracle)
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);control=mode=='target_forestwalk';b=(ElfBoard if control else MatrixBoard)(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=928,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid]if control else MATRIX_GAPS)))
    return out
