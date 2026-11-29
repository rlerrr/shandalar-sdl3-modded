"""Whole pinned one-blocker creatures, actual counters and native declarations."""
from pathlib import Path
from functools import lru_cache
import json
from recipes import cost_from_oracle
from landwalk_suppression_combat_riders_recipes import Board as Ledger

FAMILY='single_blocker_counter_composition';PREFIX='SingleBlockerCounterCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
RHINO,KRUSHOK,BOAR,HYDRA=3099,14522,18890,18942
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
MODES={RHINO:('single_cap',),KRUSHOK:('counter_grant',),BOAR:('single_cap',),HYDRA:('cap_finalization','damage_growth')}
CONTROL=[(RHINO,'single_cap',0),(BOAR,'single_cap',1),(KRUSHOK,'counter_grant',0),(KRUSHOK,'counter_grant',1),(HYDRA,'cap_finalization',0),(HYDRA,'cap_finalization',1),(HYDRA,'damage_growth',0),(HYDRA,'damage_growth',1)]
WITNESSES={'Wall of Earth','Wall of Stone','Grizzly Bears','Burst of Strength','Twiddle','Shock'}
GAPS={c:[
 'Compact paid-effect controls only, not full matrix certification. Whole pinned normal source/actual printed cost/PT, real scheduled aging, actual native block selection/completion and damage. No counter, keyword, damage, flag or history setters.',
 'Rhino/Boar/Krushok use immediate native max-one admission. Hydra instead corrects overfull intermediate assignments in EVENT_DECLARE_BLOCKERS. Its raw second admission and particular clear-both repair are documented native transport contracts, not unique Oracle choices and never standalone known-failure candidates.',
 'Hydra final empty assignment is physically observed before ordinary unblocked-damage expectations. If a transport guard differs, do not certify consequential damage tails as a rules failure. The stronger abstract final-cardinality intent remains explicit, not replaced by an assertion that Oracle requires clearing both.',
 'Both supported seats for X, counter grant and declaration repair. Human/AI arbitrary multi-block damage allocation, inside-damage/LKI/terminal probes and wider source/control/removal/prevention/replay scopes remain held for calibrated full matrix.'
 ]for c in MODES}

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if c not in MODES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal one-blocker source required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],power=int(r['power']),toughness=int(r['toughness']),max_blockers=1,counter_grant=c==KRUSHOK,x_entry=c==HYDRA,damage_counters=c==HYDRA)
def variants(s):return [f'{mode}_{p}'for mode in MODES[s['csvid']]for p in(0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('whole exact one-blocker declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    pin=profiles()
    if set(pin)!={'sources','witnesses'}or set(pin['witnesses'])!=WITNESSES or {x['registry']['csvid']for x in pin['sources'].values()}!=set(MODES):raise ValueError('whole exact source/witness scope required')
    for group in('sources','witnesses'):
        for n,x in pin[group].items():
            if not exact(x['oracle'],oracle.get(n))or not exact(x['registry'],rows.get(n)):raise ValueError('whole pin changed: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])

class Board(Ledger):
    def build(self):
        self.shape=classify(self.oracle[self.name],self.id);self.protocol_steps=[]
        self.add('first','Wall of Earth',self.foe);self.add('second','Wall of Stone',self.foe)
        if self.id==KRUSHOK:
            self.add('ally','Grizzly Bears',self.owner);self.add('ally_first','Wall of Earth',self.foe);self.add('ally_second','Wall of Stone',self.foe)
            self.add('tap','Twiddle',self.owner,HAND);self.add('counter_spell','Burst of Strength',self.owner,HAND)
        if self.id==HYDRA and self.mode=='damage_growth':self.add('shock','Shock',self.owner,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
        self.counters={r:0 for r,e in self.entities.items()if 'power'in e}
    def stats(self,r):
        p,t=self.base[r];n=self.counters.get(r,0);return p+n,t+n
    def state(self):
        super().state()
        for r,n in self.counters.items():
            if self.cards[r][2]==FIELD:self.emit('assert_counter',r,counter_kind='plus1',value=n)
    def native_receipt(self,op,ref='',**kw):
        self.protocol_steps.append(dict(index=len(self.steps),op=op,ref=ref,reason='Hydra-specific current native intermediate/repair transport, not an independently required Oracle choice.'))
        self.emit(op,ref,**kw)
    def play_source(self):
        if self.id==HYDRA:
            # Numeric fee projection of actual chosen X, not a changed card record.
            fee=cost_from_oracle(dict(self.oracle[self.name],mana_cost=self.oracle[self.name]['mana_cost'].replace('{X}','{3}')))
            self.fund(self.owner,fee);self.emit('choose_x',player=self.owner,value=3);self.emit('cast','source',value=1)
            self.pools[self.owner]=[0]*6;self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.move('source',FIELD);self.counters['source']=3
        else:
            self.cast_start('source');self.resolve();self.move('source',FIELD)
        self.entities['source']['sick']=1;self.state()
    def counter_ally(self):
        self.cast_start('tap','ally');self.emit('choose_dialog',player=self.owner,value=0);self.resolve();self.move('tap',GRAVE);self.entities['ally']['tapped']=1;self.state()
        self.cast_start('counter_spell','ally');self.resolve();self.move('counter_spell',GRAVE);self.counters['ally']+=1;self.entities['ally']['tapped']=0;self.state()
    def combat(self):
        refs=('source','ally')if self.id==KRUSHOK else ('source',)
        self.emit('begin_attackers')
        for r in refs:self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        self.emit('block','first',other='source',value=1)
        overfull=self.id==HYDRA and self.mode=='cap_finalization'
        if overfull:self.native_receipt('block','second',other='source',value=1)
        elif self.id!=HYDRA:self.emit('block','second',other='source',value=0)
        if self.id==KRUSHOK:self.emit('block','ally_first',other='ally',value=1);self.emit('block','ally_second',other='ally',value=0)
        self.emit('advance_combat');self.resolve()
        if overfull:
            self.native_receipt('assert_card','first',prop='blocking_count',value=0);self.native_receipt('assert_card','second',prop='blocking_count',value=0);self.native_receipt('assert_card','source',prop='blocked',value=0)
        else:
            self.at('source','blocked',1);self.at('first','blocking_count',1);self.at('second','blocking_count',0)
        if self.id==KRUSHOK:self.at('ally','blocked',1);self.at('ally_first','blocking_count',1);self.at('ally_second','blocking_count',0)
        self.emit('combat_damage')
        if overfull:self.life[self.foe]-=self.stats('source')[0]
        else:self.entities['first']['damage']=self.stats('source')[0]
        if self.id==KRUSHOK:self.entities['ally_first']['damage']=self.stats('ally')[0]
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def growth_damage(self):
        self.cast_start('shock','source');self.resolve();self.move('shock',GRAVE);self.entities['source']['damage']+=2;self.counters['source']+=2;self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        self.play_source()
        if self.id==KRUSHOK:self.counter_ally()
        self.next_turn();self.next_turn();self.combat()
        if self.id==HYDRA and self.mode=='damage_growth':self.growth_damage()
        self.emit('assert_unused_choices',value=0)

# Actual-control Board remains unchanged for every captured mode/seat.
CONTROL_MODES={c:{m for cc,m,p in CONTROL if cc==c}for c in MODES}
MODES[RHINO]=MODES[BOAR]=('single_cap','unblocked','other_attacker','source_defends','reentry','countered','short_fee','replay')
MODES[KRUSHOK]=('counter_grant','unblocked','counterless_ally','foreign_counter','grant_removed','counter_reentry','source_defends','reentry','countered','short_fee','replay')
MODES[HYDRA]=('cap_finalization','damage_growth','unblocked','combat_damage','prevented_combat','lethal_damage','two_hits','damage_cleanup','reentry','countered','short_fee','replay','x_zero','other_damaged','source_defends')
WITNESSES.update({'Fog','Unsummon','Counterspell'})
MATRIX_GAPS=[
 'Whole pinned source/own printed fees and stats, actual own-main paid cast and scheduled aging. Hydra actual X0/1/3 payment and entry, live counters only; retired or hand-counter sentinel is never asserted.',
 'Actual completed legal declarations and single-block cap on both seats. Rhino/Boar other attacker is unrestricted; Krushok counterless/foreign recipients, permanent-counter retention, counter loss on real bounce/reentry and source departure are separate scope boundaries.',
 'Actual Burst of Strength counter+untap after real Twiddle tap, real source/recipient Unsummon and physical hand rebind, normal paid reentry with fresh damage/tap/sickness and reset counters. No counter, callback, keyword, damage or history setter.',
 'Hydra real surviving/combat/prevented/lethal/repeated damage, other-creature damage negative, permanent counter versus marked-damage cleanup, and new X1 object after old X3 growth/reentry. Simultaneous combat uses pre-damage power; growth is not retroactive damage.',
 'The exact captured Hydra cap-finalization cases retain their native-transport annotation. Intermediate admission and choice to clear both are not unique Oracle requirements; never baseline that policy or consequential tails without qualifying the actual final assignment.',
 'Human legal multi-block damage uses actual per-point targets. AI per-Wall marks are intentionally unobserved with0-power Walls0/6 and0/8, both surviving every legal2/3 damage distribution. No arbitrary AI allocation knowns.',
 'Actual countered source/required-G shortage/replay; arbitrary inside-damage priority, LKI snapshots, terminal exit and abstract blocker-choice drafts remain held. No unoffered-input or testing-boundary baselines.'
]

class MatrixBoard(Board):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.shape=classify(self.oracle[self.name],c);self.protocol_steps=[]
        self.scene=('counter_grant'if c==KRUSHOK else 'damage_growth'if c==HYDRA else 'single_cap')if self.mode=='replay'else self.mode;m=self.scene
        defending=p if m=='foreign_counter'else q
        self.add('first','Wall of Earth',defending);self.add('second','Wall of Stone',defending)
        need_ally=m in('other_attacker','counterless_ally','foreign_counter','grant_removed','counter_reentry','counter_grant','other_damaged')or(c==KRUSHOK and m=='reentry')
        if need_ally:self.add('ally','Grizzly Bears',q if m=='foreign_counter'else p)
        if c==KRUSHOK and m in('counter_grant','reentry'):
            self.add('ally_first','Wall of Earth',q);self.add('ally_second','Wall of Stone',q)
        if c==KRUSHOK and m in('counter_grant','foreign_counter','grant_removed','counter_reentry','reentry'):
            self.add('tap','Twiddle',p,HAND);self.add('counter_spell','Burst of Strength',p,HAND)
        if m in('reentry','grant_removed','counter_reentry'):self.add('bounce','Unsummon',p,HAND)
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        if m in('damage_growth','lethal_damage','two_hits','damage_cleanup','reentry','other_damaged')and c==HYDRA:
            self.add('shock','Shock',p,HAND)
            if m=='two_hits':self.add('shock2','Shock',p,HAND)
        if m in('combat_damage','prevented_combat'):self.rename('first','Grizzly Bears')
        if m=='prevented_combat':self.add('fog','Fog',p,HAND)
        if m=='source_defends':self.add('attacker','Grizzly Bears',q)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()};self.counters={r:0 for r,e in self.entities.items()if 'power'in e}
    def start_source(self,x=None,*,resolve=True):
        x=(0 if self.scene=='x_zero'else 1 if self.scene=='lethal_damage'else 3)if x is None else x
        if self.id==HYDRA:
            fee=cost_from_oracle(dict(self.oracle[self.name],mana_cost=self.oracle[self.name]['mana_cost'].replace('{X}','{'+str(x)+'}')))
            self.fund(self.owner,fee);self.emit('choose_x',player=self.owner,value=x);self.emit('cast','source',value=1);self.pools[self.owner]=[0]*6;self.observe_mana();self.emit('assert_stack',value=1)
        else:self.cast_start('source')
        if not resolve:return
        self.resolve();self.entities['source'].update(tapped=0,sick=1,damage=0);self.counters['source']=x if self.id==HYDRA else 0
        self.move('source',GRAVE if self.id==HYDRA and x==0 else FIELD);self.state()
        if self.id==HYDRA and x==0:self.at('source','in_play',0)
    def next_turn(self):
        for r,e in self.entities.items():
            if self.cards[r][2]==FIELD and 'power'in e:e['damage']=0
        super().next_turn()
    def age(self):self.next_turn();self.next_turn()
    def bounce(self,r):
        self.cast_start('bounce',r);self.resolve();self.move('bounce',GRAVE);self.move(r,HAND);self.counters[r]=0
        self.emit('bind_hand',r,player=self.cards[r][1],value=self.rows[self.cards[r][0]]['csvid']);self.at(r,'in_hand',1);self.state()
    def hit(self,r,amount):
        self.entities[r]['damage']+=amount
        if self.entities[r]['damage']>=self.stats(r)[1]:self.move(r,GRAVE)
        elif r=='source'and self.id==HYDRA and amount>0:self.counters[r]+=amount
    def shock(self,ref='shock',target='source'):
        self.cast_start(ref,target);self.resolve();self.move(ref,GRAVE);self.hit(target,2);self.state()
    def finish_damage(self):
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def unblocked(self):
        self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.resolve();self.at('source','blocked',0);self.emit('combat_damage');self.life[self.foe]-=self.stats('source')[0];self.finish_damage()
    def two_blocks(self,attacker='ally'):
        player=self.cards[attacker][1];power=self.stats(attacker)[0]
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.entities[attacker]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block','first',other=attacker,value=1);self.emit('block','second',other=attacker,value=1)
        self.emit('advance_combat');self.resolve();self.at(attacker,'blocked',1);self.at('first','blocking_count',1);self.at('second','blocking_count',1)
        if player==0:
            self.emit('choose_target','first',player=0)
            for _ in range(power-1):self.emit('choose_target','second',player=0)
        self.emit('combat_damage')
        if player==0:self.entities['first']['damage']=1;self.entities['second']['damage']=power-1
        else:self.entities['first'].pop('damage',None);self.entities['second'].pop('damage',None)
        self.finish_damage()
    def one_combat(self,attacker='source',blocker='first',*,prevent=False):
        ap=self.stats(attacker)[0];bp=self.stats(blocker)[0]
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.entities[attacker]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block',blocker,other=attacker,value=1);self.emit('advance_combat');self.resolve();self.at(attacker,'blocked',1)
        if prevent:self.cast_start('fog');self.resolve();self.move('fog',GRAVE);self.state()
        self.emit('combat_damage')
        if not prevent:self.hit(blocker,ap);self.hit(attacker,bp)
        self.finish_damage()
    def scenario(self):
        c,m=self.id,self.scene
        if m=='x_zero':return
        if m=='lethal_damage':self.shock();return
        if m=='other_damaged':self.shock(target='ally');return
        if m=='source_defends':self.next_turn();self.one_combat('attacker','source');return
        if c==KRUSHOK and m in('counter_grant','foreign_counter','grant_removed','counter_reentry','reentry'):self.counter_ally()
        if m=='foreign_counter':self.next_turn();self.two_blocks();return
        if m=='grant_removed':self.bounce('source');self.age();self.two_blocks();return
        if m=='counter_reentry':
            self.bounce('ally');self.cast_start('ally');self.resolve();self.move('ally',FIELD);self.entities['ally'].update(tapped=0,sick=1,damage=0);self.counters['ally']=0;self.state();self.age();self.two_blocks();return
        self.age()
        if m=='unblocked':self.unblocked();return
        if m in('other_attacker','counterless_ally'):self.two_blocks();return
        if m in('combat_damage','prevented_combat'):self.one_combat(prevent=m=='prevented_combat');return
        self.combat()
        if c==HYDRA and m in('damage_growth','two_hits','damage_cleanup','reentry'):self.shock()
        if m=='two_hits':self.shock('shock2')
        if m=='damage_cleanup':self.age()
        if m=='reentry':
            self.bounce('source');self.start_source(x=1 if c==HYDRA else None);self.age();self.combat()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        if self.scene=='short_fee':
            # Real required-green shortage; no X input is offered or queued.
            fee=cost_from_oracle(dict(self.oracle[self.name],mana_cost=self.oracle[self.name]['mana_cost'].replace('{X}','{3}')));pool=[sum(fee),0,0,0,0,0];self.fund(self.owner,pool);self.emit('cast','source',value=0);self.state();self.emit('assert_unused_choices',value=0);return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        if self.scene=='countered':
            self.start_source(resolve=False);self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('source',GRAVE);self.move('counter',GRAVE);self.state();self.emit('assert_unused_choices',value=0);return
        self.start_source();self.scenario();self.state()
        if self.mode=='replay':
            import copy
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)


def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=(Board if mode in CONTROL_MODES[cid]else MatrixBoard)(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=924,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid]if mode in CONTROL_MODES[cid]else MATRIX_GAPS)))
    return out
