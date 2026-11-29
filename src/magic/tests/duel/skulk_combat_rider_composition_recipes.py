"""Whole pinned Skulk creatures through paid entry and actual combat."""
from pathlib import Path
from functools import lru_cache
import json
from landwalk_suppression_combat_riders_recipes import Board as Ledger

FAMILY='skulk_combat_rider_composition';PREFIX='SkulkCombatRiderCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
FARBOG,HOMUNCULUS,RATS,CUTTHROAT=15813,15824,15927,16228
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
MODES={FARBOG:('greater_power',),HOMUNCULUS:('greater_power',),RATS:('deathtouch',),CUTTHROAT:('greater_power',)}
CONTROL=[(FARBOG,'greater_power',0),(HOMUNCULUS,'greater_power',1),(RATS,'deathtouch',0),(CUTTHROAT,'greater_power',1)]
WITNESSES={'Hill Giant','Yoked Ox'}
GAPS={c:[
 'Early paid-effect control only, not full matrix certification. Whole exact printed source cost/stats and Skulk/rider clauses; actual legal own-main cast and scheduled-turn aging, real blocker admission and complete combat/life/zones.',
 'No native Skulk-bit getter, injected keyword/counter/history/attack flag or raw CAN_CAST affordability claim. Single eligible blocker avoids arbitrary AI allocation; static secondary bodies are printed-characteristic witnesses, not implemented primaries.',
 'Equal/lower/greater power on both seats, actual paid power changes/cleanup, defensive blocking, rider prevention/noncombat provenance and source counter/replay remain stronger original full-matrix intentions awaiting actual controls.',
 'Arbitrary inside-damage priority/LKI snapshots, terminal-loss wrappers and unsupported target chooser variants remain explicit holds. No speculative rules known from unoffered input or AI strategy.'
 ]for c in MODES}

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if c not in MODES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal Skulk source required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],power=int(r['power']),toughness=int(r['toughness']),skulk=True,lifelink='Lifelink'in r['keywords'],deathtouch='Deathtouch'in r['keywords'])
def variants(s):return [f'{mode}_{p}'for mode in MODES[s['csvid']]for p in(0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('whole exact Skulk declaration required')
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
        self.shape=classify(self.oracle[self.name],self.id)
        self.add('blocker','Yoked Ox'if self.id==RATS else 'Hill Giant',self.foe)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def play_source(self):
        self.cast_start('source');self.resolve();self.move('source',FIELD);self.entities['source']['sick']=1;self.state()
    def combat(self):
        ap,at=self.stats('source');bp,bt=self.stats('blocker');allowed=bp<=ap
        self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block','blocker',other='source',value=int(allowed))
        self.emit('advance_combat');self.resolve();self.at('source','blocked',int(allowed));self.emit('combat_damage')
        if allowed:
            if ap>=bt or(self.shape['deathtouch']and ap>0):self.move('blocker',GRAVE)
            else:self.entities['blocker']['damage']=ap
            self.entities['source']['damage']=bp
            if bp>=at:self.move('source',GRAVE)
        else:self.life[self.foe]-=ap
        if self.shape['lifelink']:self.life[self.owner]+=ap
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        self.play_source();self.next_turn();self.next_turn();self.combat();self.emit('assert_unused_choices',value=0)

# Full four-card matrix; calibrated default controls retain their original Board.
DEFAULT={c:mode for c,mode,p in CONTROL}
COMMON=('greater_power','equal_power','source_growth','blocker_growth','blocker_growth_after','prevented','noncombat','bite_target_bounced','bite_source_bounced','source_defends','other_attacker','replay','short_fee','countered')
for cid in MODES:MODES[cid]=COMMON+(('deathtouch',)if cid==RATS else ('lower_power',))
WITNESSES.update({'Grizzly Bears','Merfolk of the Pearl Trident','Giant Growth','Fog','Rabid Bite','Unsummon','Counterspell'})
MATRIX_GAPS=[
 'Whole exact source Oracle/registry, actual printed payment in legal own main and scheduled-turn aging. Vampire Cutthroat uses its own B1/1, not Farbog2B1/3, despite native callback reuse.',
 'Actual lower/equal/greater-power blocker admission on both seats, real paid Giant Growth on source/blocker before declaration, and blocker growth after completed declaration. Skulk is checked when blocking is declared; subsequent power growth does not retroactively undo a legal block.',
 'Real source-defending combat and another own attacker prove Skulk is an attacking-source restriction, not a defense or team grant. Single eligible blocker avoids arbitrary AI assignment preferences.',
 'All printed lifelink/Deathtouch through actual damage, including normal settled simultaneous lethal combat, real paid Fog0 damage, and paid Rabid Bite preserving the selected source creature as damage origin. Actual source/target Unsummon response causes no bite damage; real physical hand rebinds, no stale native-slot assumptions.',
 'Actual paid counter response, fee shortage with no real own mana provider, cleanup/restored PT and capture/AI-roundtrip/restore. No keyword/counter/damage/history injection or fabricated blockers.',
 'Arbitrary inside-damage priority/LKI snapshots, terminal-loss wrappers, unsupported optional chooser intent and AI multi-block allocation remain unexecuted holds; no AI-strategy or unused-choice knowns.'
]

class MatrixBoard(Board):
    def build(self):
        self.boost={};super().build();self.scene='blocker_growth_after'if self.mode=='replay'else self.mode;m=self.scene
        name='Hill Giant'
        if m in('equal_power','blocker_growth','blocker_growth_after'):name='Grizzly Bears'if self.shape['power']==2 else 'Merfolk of the Pearl Trident'
        elif m in('lower_power','prevented','noncombat','bite_target_bounced','bite_source_bounced'):name='Yoked Ox'
        self.rename('blocker',name)
        if m in('source_growth','blocker_growth','blocker_growth_after'):self.add('growth','Giant Growth',self.owner if m=='source_growth'else self.foe,HAND)
        if m=='prevented':self.add('fog','Fog',self.owner,HAND)
        if m in('noncombat','bite_target_bounced','bite_source_bounced'):self.add('bite','Rabid Bite',self.owner,HAND)
        if m in('bite_target_bounced','bite_source_bounced'):self.add('bounce','Unsummon',self.foe,HAND)
        if m=='other_attacker':self.add('ally','Grizzly Bears',self.owner)
        if m=='countered':self.add('counter','Counterspell',self.foe,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        p,t=self.base[r];n=self.boost.get(r,0);return p+n,t+n
    def next_turn(self):
        self.boost.clear();super().next_turn()
    def growth(self,r):
        self.cast_start('growth',r);self.resolve();self.move('growth',GRAVE);self.boost[r]=self.boost.get(r,0)+3;self.state()
    def deal(self,source,target,amount):
        if amount<=0:return
        if source=='source'and self.shape['lifelink']:self.life[self.owner]+=amount
        if target is None:self.life[1-self.cards[source][1]]-=amount;return
        self.entities[target]['damage']+=amount
        if self.entities[target]['damage']>=self.stats(target)[1]or(source=='source'and self.shape['deathtouch']):self.move(target,GRAVE)
    def fight(self,attacker='source',blocker='blocker',*,source_skulk=True,after_growth=False,prevented=False):
        ap,at=self.stats(attacker);bp,bt=self.stats(blocker);allowed=not source_skulk or bp<=ap
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.entities[attacker]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block',blocker,other=attacker,value=int(allowed))
        self.emit('advance_combat');self.resolve();self.at(attacker,'blocked',int(allowed))
        if after_growth:self.growth(blocker);self.at(attacker,'blocked',1)
        if prevented:self.cast_start('fog');self.resolve();self.move('fog',GRAVE);self.state()
        ap,at=self.stats(attacker);bp,bt=self.stats(blocker);self.emit('combat_damage')
        if not prevented:
            if allowed:self.deal(attacker,blocker,ap);self.deal(blocker,attacker,bp)
            else:self.deal(attacker,None,ap)
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def bite(self):
        from recipes import cost_from_oracle
        self.fund(self.owner,cost_from_oracle(self.oracle['Rabid Bite']))
        self.emit('choose_target','source',player=self.owner);self.emit('choose_target','blocker',player=self.owner);self.cast_start('bite',actual_pool=True)
        if self.scene in('bite_source_bounced','bite_target_bounced'):
            target='source'if self.scene=='bite_source_bounced'else 'blocker';self.emit('announce_spell','bite');self.cast_start('bounce',target,response=True);self.resolve(True)
            self.move('bounce',GRAVE);self.move('bite',GRAVE);self.move(target,HAND);self.boost.pop(target,None)
            self.emit('bind_hand',target,player=self.cards[target][1],value=self.rows[self.cards[target][0]]['csvid']);self.at(target,'in_hand',1)
        else:
            self.resolve();self.move('bite',GRAVE);self.deal('source','blocker',self.stats('source')[0])
        self.state()
    def scenario(self):
        m=self.scene
        if m in('noncombat','bite_source_bounced','bite_target_bounced'):self.bite();return
        if m=='source_defends':self.next_turn();self.fight('blocker','source',source_skulk=False);return
        self.next_turn();self.next_turn()
        if m=='source_growth':self.growth('source')
        if m=='blocker_growth':self.growth('blocker')
        if m=='other_attacker':self.fight('ally','blocker',source_skulk=False)
        else:self.fight(after_growth=m=='blocker_growth_after',prevented=m=='prevented')
        if m=='source_growth':self.next_turn();self.next_turn()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        if self.scene=='short_fee':
            from recipes import cost_from_oracle
            fee=cost_from_oracle(self.oracle[self.name]);fee[next(i for i,n in enumerate(fee)if n)]-=1;self.fund(self.owner,fee);self.emit('cast','source',value=0);self.state();self.emit('assert_unused_choices',value=0);return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        if self.scene=='countered':
            self.cast_start('source');self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('source',GRAVE);self.move('counter',GRAVE);self.state();self.emit('assert_unused_choices',value=0);return
        self.play_source();self.scenario();self.state()
        if self.mode=='replay':
            import copy
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)


def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=(Board if mode==DEFAULT[cid]else MatrixBoard)(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=923,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid]if mode==DEFAULT[cid]else MATRIX_GAPS)))
    return out
