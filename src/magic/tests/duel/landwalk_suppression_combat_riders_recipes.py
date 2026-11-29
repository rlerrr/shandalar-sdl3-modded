"""Whole pinned landwalk suppression, tested through paid entry and real blocks."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from recipes import cost_from_oracle
from inspired_untap_reward_composition_recipes import Board as PaidBoard

FAMILY='landwalk_suppression_combat_riders';PREFIX='LandwalkSuppressionCombatRidersRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
CREVASSE,DEADFALL,GOSTA,MAGNUS,URDRAGO,STAFF=602,610,656,718,832,2117
MODEL={CREVASSE:('mountainwalk',),DEADFALL:('forestwalk',),GOSTA:('islandwalk',),MAGNUS:('plainswalk','forestwalk'),URDRAGO:('swampwalk',),STAFF:('all_landwalk',)}
FIRST={GOSTA,MAGNUS,URDRAGO}
WALKERS={CREVASSE:('Goblin Mountaineer','Mountain'),DEADFALL:('Shanodin Dryads','Forest'),GOSTA:('Merfolk Spy','Island'),MAGNUS:('Zodiac Rooster','Plains'),URDRAGO:('Bog Wraith','Swamp'),STAFF:('Dryad Sophisticate','Ancient Tomb')}
WITNESSES={n for pair in WALKERS.values()for n in pair}|{'Grizzly Bears','Hill Giant'}
MODES={c:('matching_land',)for c in MODEL}
CONTROL=[(CREVASSE,'matching_land',0),(DEADFALL,'matching_land',1),(GOSTA,'matching_land',0),(MAGNUS,'matching_land',1),(URDRAGO,'matching_land',0),(STAFF,'matching_land',1)]
GAPS={c:[
 'Early paid-effect control only, not full pilot certification. Whole exact source Oracle and registry; actual matching defending land, aged intrinsic walker and real ground-block declaration. No landwalk mask/keyword/state/history injection.',
 'Secondary static witnesses with card_dummy callbacks certify only printed intrinsic P/T and keyword behavior consumed by core combat; they are not enrolled as implemented primaries. No raw CAN_CAST affordability assumptions.',
 'Remaining bilateral source-controller/attacker mirrors, wrong-walk/no-land/flying contrasts, real source removal/blanking, all Staff walks/nonstandard types, both Magnus walks, replay and cost guards await measured pilot calibration. No hypothetical API or AI-policy knowns.',
 'No arbitrary pause inside first-strike damage, exotic un-card snow/plainswalk witness, multiplayer, or direct keyword/player_bits getter is claimed.'
 ]for c in MODEL}

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if c not in MODEL or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal suppression source required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],walk_types=list(MODEL[c]),first_strike=c in FIRST)
def variants(s):return [f'{m}_{p}'for m in MODES[s['csvid']]for p in (0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole suppression declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    pin=profiles()
    if set(pin)!={'sources','witnesses'}or set(pin['witnesses'])!=WITNESSES or {x['registry']['csvid']for x in pin['sources'].values()}!=set(MODEL):raise ValueError('whole source/witness scope changed')
    for group in ('sources','witnesses'):
        for name,x in pin[group].items():
            if not exact(x['oracle'],oracle.get(name))or not exact(x['registry'],rows.get(name)):raise ValueError('whole pin changed: '+name)
            if group=='sources':classify(oracle[name],rows[name]['csvid'])

class Board(PaidBoard):
    def build(self):
        p,q=self.owner,self.foe;walker,land=WALKERS[self.id]
        self.add('walker',walker,p);self.add('blocker','Grizzly Bears',q);self.add('matching_land',land,q)
        if self.id in FIRST:self.add('first_blocker','Hill Giant',q)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):return self.base[r]
    def observes_printed_id(self,p,z,n):return True
    def state(self):
        self.emit('assert_stack',value=0);self.observe_mana();names=sorted({n for n,p,z in self.cards.values()})
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p])
            for z in range(5):
                counts=Counter(n for n,s,where in self.cards.values()if s==p and where==z);self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n in names:
                    if self.observes_printed_id(p,z,n):self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
        for r,e in self.entities.items():
            if self.cards[r][2]!=FIELD:continue
            self.at(r,'in_play',1)
            if 'power'in e:a,b=self.stats(r);self.at(r,'power',a);self.at(r,'toughness',b)
            for prop in ('tapped','sick','damage'):
                if prop in e:self.at(r,prop,e[prop])
    def play_source(self):
        self.cast_start('source');self.resolve();self.move('source',FIELD)
        if self.id in FIRST:self.entities['source']['sick']=1
        self.state()
    def fight(self,attacker,blocker,*,first=False,fresh_reject=False):
        self.emit('begin_attackers')
        if fresh_reject:self.emit('attack','source',value=0)
        self.emit('attack',attacker,value=1);self.entities[attacker]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block',blocker,other=attacker,value=1)
        self.emit('advance_combat');self.resolve();self.at(attacker,'blocked',1);self.emit('combat_damage')
        ap,at=self.stats(attacker);bp,bt=self.stats(blocker)
        if ap>=bt:self.move(blocker,GRAVE)
        else:self.entities[blocker]['damage']=ap
        if not(first and ap>=bt):
            self.entities[attacker]['damage']=bp
            if bp>=at:self.move(attacker,GRAVE)
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def next_turn(self):
        self.fund(0,ZERO);self.fund(1,ZERO);self.emit('advance_scheduled_turn',value=1-self.active);self.active=1-self.active
        for r,(n,p,z)in self.cards.items():
            if z==FIELD:
                if 'damage'in self.entities[r]:self.entities[r]['damage']=0
                if p==self.active:
                    self.entities[r]['tapped']=0
                    if 'sick'in self.entities[r]:self.entities[r]['sick']=0
        self.emit('untap_step',player=self.active);self.emit('turn',player=self.active,value=0);self.resolve();self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        self.play_source();self.fight('walker','blocker',fresh_reject=self.id in FIRST)
        if self.id in FIRST:
            self.next_turn();self.next_turn();self.fight('source','first_blocker',first=True)
        self.emit('assert_unused_choices',value=0)

# Expanded pilot matrix; the original six matching_land cases still use Board.
WALKS={'mountainwalk':('Goblin Mountaineer','Mountain','Volcanic Island'),'forestwalk':('Shanodin Dryads','Forest','Tropical Island'),'islandwalk':('Merfolk Spy','Island','Tropical Island'),'plainswalk':('Zodiac Rooster','Plains','Savannah'),'swampwalk':('Bog Wraith','Swamp','Underground Sea')}
WRONG={CREVASSE:'forestwalk',DEADFALL:'islandwalk',GOSTA:'swampwalk',MAGNUS:'mountainwalk',URDRAGO:'forestwalk'}
COMMON=('matching_land','baseline_no_source','source_opposes','attacker_land','typed_nonbasic','flying','source_removed','removed_after_block','source_blank','next_turn','replay','short_fee','countered','multiple_walks')
for cid in MODEL:
    MODES[cid]=COMMON+(()if cid==STAFF else ('wrong_walk',))+ (('source_attack','source_block','source_tapped')if cid in FIRST else ('source_tapped',)if cid==STAFF else ())
MODES[MAGNUS]+= ('forest_matching',)
MODES[STAFF]+=tuple('staff_'+w for w in WALKS)+('legendary_walk',)
WITNESSES.update({'Volcanic Island','Tropical Island','Savannah','Underground Sea','Scryb Sprites','Disenchant','Murder','Song of the Dryads','Counterspell','Twiddle','Stalker Hag','Livonya Silone','Pendelhaven'})
MATRIX_GAPS=[
 'Actual paid legal source entry and real bilateral landwalk suppression through single-block declarations/completed combat; both source-owner seats and independently opposing attacker. Full exact printed source/witness records, no synthetic state/landwalk/mask/history.',
 'Static secondary walkers with card_dummy are intrinsic printed-characteristic witnesses only, never claimed implemented primaries. Merfolk Spy player-hit cases have an actually empty defending hand, so its unrelated random reveal has no object. Stalker Hag has two printed intrinsic walks; an unsuppressed matching walk must still evade.',
 'Actual typed nonbasic defending lands, wrong-walk/no-defending-land/Flying contrasts, paid destruction and source-to-Forest Aura, real next turns and replay. Removing suppression after a completed legal block does not undo that block.',
 'Staff all five basic walks plus actual nonbasic and legendary walks. Magnus distinct Plainswalk and Forestwalk. Printed First strike is real fresh-source rejection, aged source attack and fresh-source defense; no direct keyword/mask getters or pause inside first-strike damage.',
 'Exotic un-card snow/plainswalk witnesses, multiplayer, unsupported inside-callback priority and exact AI multi-block allocation remain explicit unexecuted intents. No callback/keyword setter or AI-choice baseline.'
]

class MatrixBoard(Board):
    def observes_printed_id(self,p,z,n):
        # This API counts current internal CSVID, not the physical card name.
        # Keep all physical ledgers/aggregate zones/ref receipts unchanged.
        return not(getattr(self,'source_is_forest',False)and p==self.owner and z==FIELD and n in(self.name,'Forest'))
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene='multiple_walks'if self.mode=='replay'else self.mode;m=self.scene
        self.attack_player=q if m in ('source_opposes','source_block')else p;self.defend_player=1-self.attack_player
        walker,land=WALKERS[c]
        if m=='wrong_walk':walker,land,_=WALKS[WRONG[c]]
        if m=='forest_matching':walker,land,_=WALKS['forestwalk']
        if m.startswith('staff_'):walker,land,_=WALKS[m.removeprefix('staff_')]
        if m=='typed_nonbasic':land='Volcanic Island'if c==STAFF else WALKS[MODEL[c][0]][2]
        if m=='flying':walker='Scryb Sprites'
        if m=='legendary_walk':walker,land='Livonya Silone','Pendelhaven'
        if m=='multiple_walks':walker,land='Stalker Hag','Forest'
        self.add('walker',walker,self.attack_player);self.add('blocker','Grizzly Bears',self.defend_player)
        self.add('matching_land',land,self.attack_player if m=='attacker_land'else self.defend_player)
        if m=='multiple_walks':self.add('second_land','Swamp',self.defend_player)
        if m in ('source_attack','source_block'):self.add('combat_witness','Hill Giant',q)
        if m in ('source_removed','removed_after_block'):self.add('removal','Murder'if c in FIRST else 'Disenchant',p,HAND)
        if m=='source_blank':self.add('blank','Song of the Dryads',p,HAND)
        if m=='source_tapped':self.add('tap_spell','Twiddle',p,HAND)
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def remove_source(self):
        self.cast_start('removal','source');self.resolve();self.move('removal',GRAVE);self.move('source',GRAVE);self.state()
    def block_fight(self,attacker='walker',blocker='blocker',*,allowed=True,remove_after=False):
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.entities[attacker]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block',blocker,other=attacker,value=int(allowed))
        self.emit('advance_combat');self.resolve();self.at(attacker,'blocked',int(allowed))
        if remove_after:self.remove_source()
        self.emit('combat_damage');ap,at=self.stats(attacker)
        if not allowed:self.life[1-self.cards[attacker][1]]-=ap
        else:
            bp,bt=self.stats(blocker);af='First strike'in self.oracle[self.cards[attacker][0]]['keywords'];bf='First strike'in self.oracle[self.cards[blocker][0]]['keywords']
            attacker_hits=not(bf and not af and bp>=at);blocker_hits=not(af and not bf and ap>=bt)
            if attacker_hits:
                if ap>=bt:self.move(blocker,GRAVE)
                else:self.entities[blocker]['damage']=ap
            if blocker_hits:
                if bp>=at:self.move(attacker,GRAVE)
                else:self.entities[attacker]['damage']=bp
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def scenario(self):
        m=self.scene;c=self.id
        if m=='source_opposes':self.next_turn()
        elif m=='next_turn':self.next_turn();self.next_turn()
        elif m=='source_removed':self.remove_source()
        elif m=='source_blank':
            self.cast_start('blank','source');self.resolve();self.move('blank',FIELD);self.entities['source']=dict(tapped=0);self.source_is_forest=True;self.at('source','color',0);self.state()
        elif m=='source_tapped':
            self.cast_start('tap_spell','source');self.emit('choose_dialog',player=self.owner,value=0);self.resolve();self.move('tap_spell',GRAVE);self.entities['source']['tapped']=1;self.state()
        elif m=='source_attack':self.next_turn();self.next_turn();self.block_fight('source','combat_witness');return
        elif m=='source_block':self.next_turn();self.block_fight('combat_witness','source');return
        allowed=m not in ('baseline_no_source','wrong_walk','flying','source_removed','source_blank','countered')
        if m=='multiple_walks':allowed=c==STAFF
        self.block_fight(allowed=allowed,remove_after=m=='removed_after_block')
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.scene=='short_fee':
            fee=cost_from_oracle(self.oracle[self.name]);fee[next(i for i,n in enumerate(fee)if n)]-=1;self.fund(self.owner,fee);self.emit('cast','source',value=0);self.state();self.emit('assert_unused_choices',value=0);return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        if self.scene=='countered':
            self.cast_start('source');self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('source',GRAVE);self.move('counter',GRAVE);self.state()
        elif self.scene not in ('baseline_no_source','attacker_land'):self.play_source()
        self.scenario();self.state()
        if self.mode=='replay':
            import copy
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)


# Exact scalar followers, using the calibrated paid-entry/block contract.
PILOT_IDS=(CREVASSE,DEADFALL,GOSTA,MAGNUS,URDRAGO,STAFF)
WALL,QUAGMIRE,UNDERTOW=659,753,828
FOLLOWERS=(WALL,QUAGMIRE,UNDERTOW)
MODEL.update({WALL:('plainswalk',),QUAGMIRE:('swampwalk',),UNDERTOW:('islandwalk',)})
WALKERS.update({WALL:('Zodiac Rooster','Plains'),QUAGMIRE:('Bog Wraith','Swamp'),UNDERTOW:('Merfolk Spy','Island')})
WRONG.update({WALL:'forestwalk',QUAGMIRE:'forestwalk',UNDERTOW:'swampwalk'})
FOLLOW_CONTROL=[(WALL,'matching_land',0),(QUAGMIRE,'matching_land',1),(UNDERTOW,'matching_land',0)]
for cid in FOLLOWERS:
    MODES[cid]=COMMON+('wrong_walk',)
    GAPS[cid]=list(GAPS[CREVASSE])


def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=(Board if mode=='matching_land'else MatrixBoard)(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=922,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid]if mode=='matching_land'else MATRIX_GAPS)))
    return out
