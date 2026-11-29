"""Whole pinned Morbid/Revolt cards using actual paid battlefield departures."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import copy
import json
from combat_trigger_rider_composition_recipes import Board as Ledger
from recipes import cost_from_oracle

FAMILY='battlefield_departure_history_riders'
PREFIX='BattlefieldDepartureHistoryRidersRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
BOAR,PRIEST,SLEUTH,GEARS,DECOMMISSION,PUSH,AERONAUT,RECRUIT=11947,12076,12128,16680,16688,16699,16758,16801
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5)
ZONES=('hand','battlefield','library','graveyard','exile')
ZERO=(0,)*6
MODES={
 BOAR:('own_death','foe_death','no_departure','own_bounce','own_exile','artifact_death','prior_turn','pending_death','trample','reanimate','replay','short_mana','countered'),
 PRIEST:('own_death','foe_death','no_departure','own_bounce','one_helper','tapped_helper','fresh_source','fresh_helpers','flying','replay','short_mana'),
 SLEUTH:('own_death','foe_death','no_departure','own_bounce','empty_grave','noncreature_grave','foe_grave','homogeneous_pool','replay','short_mana','countered'),
 GEARS:('own_death','foe_death','no_departure','own_bounce','own_exile','artifact_death','prior_turn','reentry','replay','short_mana','countered'),
 DECOMMISSION:('own_artifact','enemy_artifact','own_bounce','own_death','foe_death','no_departure','indestructible','enchantment','prior_turn','replay','short_mana','countered','target_removed'),
 PUSH:('mv_two','mv_zero','mv_four_revolt','indestructible','target_removed','replay','short_mana','countered'),
 AERONAUT:('own_death','foe_death','no_departure','own_bounce','own_exile','prior_turn','flying','mortal_blocker','replay','short_mana','countered'),
 RECRUIT:('own_death','own_bounce','foe_death','no_departure','prior_turn','opponent_end','two_turns','double_hit','first_strike_kill','replay','short_mana','countered')}
DEFAULT={BOAR:'own_death',PRIEST:'own_death',SLEUTH:'own_death',GEARS:'own_death',DECOMMISSION:'own_artifact',PUSH:'mv_four_revolt',AERONAUT:'mortal_blocker',RECRUIT:'own_bounce'}
WITNESSES={'Grizzly Bears','Phyrexian Walker','Hill Giant','Darksteel Myr','Darksteel Relic',"Accorder's Shield",'Seal of Cleansing',
 'Doom Blade','Unsummon','Disperse','Disenchant','Swords to Plowshares','Counterspell','Zombify','Twiddle','Forest','Giant Spider'}
TOKENS={'Demon':dict(csvid=18714,power=5,toughness=5,color=2,artifact=0,token=1),
        'Servo':dict(csvid=18816,power=1,toughness=1,color=0,artifact=1,token=1)}
GAPS={c:['Two actual seats, complete actual departure/cast/combat histories and no history/counter/token setters. '
 'Queries retain their documented native availability contracts; no preliminary query is treated as final target/payment legality. '
 'Multiplayer, automatic-trigger stack category and synthetic callback/phase shortcuts are unobserved.'] for c in MODES}
GAPS[BOAR]+=['Real normal entry, pending-response death and paid Zombify entry keep the printed entry-time condition. Trample uses a returned blocker after completed declaration to avoid optional damage-allocation strategy.']
GAPS[PRIEST]+=['Source actually pays its tap symbol and two distinct other own untapped creatures are picked by the native cost selector. Fresh helpers are allowed. Runtime Demon identity/5/5/black/token and real Flying are observed; direct Demon subtype alias is unavailable and untested. Negative global availability queries are paired with ordinary action rejection where supported, not target-specific legality claims.']
GAPS[SLEUTH]+=['No selector forces a random identity. Unique eligible or homogeneous multiple copies make exact identity receipts independent of native/AI preference. Distinct-identity statistical distribution is explicitly untested; original desired random-pool observation is held. Preexisting grave cards never manufacture current-turn death history.']
GAPS[GEARS]+=['The printed Servo trigger is mandatory. Human default/no optional response must still create it; AI no-action is never inferred as a selected optional action. Native token identity is registry plus this actual whole producer Oracle, not fabricated token Oracle.']
GAPS[DECOMMISSION]+=['Destroying a controlled target artifact can establish Revolt during this resolution. Indestructible and departed targets preserve their real outcomes and suppress gain when appropriate; no fake earlier departure is substituted.']
GAPS[PUSH]+=['Printed target scope is ANY creature, with conditional destruction by mana value. Native admission incorrectly restricts target CMC. Original unrestricted-target/no-op cast drafts above the threshold are explicitly held instead of forcing an illegal native selector, narrowing Oracle, or using a preliminary query as final rules proof. Supported actual casts cover MV0/2 and Revolt MV4.']
GAPS[AERONAUT]+=['Actual3B Flying Aetherborn2/2 versus3/3 is retained despite Narnam callback alias. Real Reach-blocker nonlethal damage contrasts the unprinted deathtouch lead; no source-only known or raw private keyword expectation.']
GAPS[RECRUIT]+=['Actual cleanup_phase/end_turn_phase wrapper observes the own end boundary, permanent counters and real Double strike damage. Exact priority/intervening-if ordering inside that coupled boundary is unobserved; the wrapper is invoked only once per actual turn.']

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if not pin or c not in MODES or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):
        raise ValueError('whole pinned normal Morbid/Revolt primary required')
    return dict(csvid=c,mana_cost=r['mana_cost'],gate='morbid' if c in (BOAR,PRIEST,SLEUTH) else 'revolt',printed_type=r['type_line'])
def variants(s):return [f'{mode}_{p}' for mode in MODES[s['csvid']] for p in (0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid']) if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:
        raise ValueError('exact whole-card declaration required')
    v=d.get('variants')
    if not isinstance(v,list) or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses','native_tokens'} or set(p['witnesses'])!=WITNESSES or {v['registry']['csvid'] for v in p['sources'].values()}!=set(MODES):
        raise ValueError('exact primary/witness scope required')
    for group in ('sources','witnesses'):
        for n,pin in p[group].items():
            if not exact(pin['oracle'],oracle.get(n)) or not exact(pin['registry'],rows.get(n)):raise ValueError('changed whole pin: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])
    for n,producer in [('Demon','Skirsdag High Priest'),('Servo','Countless Gears Renegade')]:
        t=p['native_tokens'].get(n,{})
        if not exact(t.get('registry'),rows[n]) or t.get('derived_expectations')!=TOKENS[n] or not exact(t.get('producer_oracle'),oracle[producer]):
            raise ValueError('native token identity/whole actual producer required')
    if set(p['native_tokens'])!=set(TOKENS):raise ValueError('exact native tokens required')

class Board(Ledger):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.died=False;self.revolt=[False,False];self.ended=False;self.counters=0;self.created=[]
        self.attackers=[];self.blocks={};self.pending=[];self.temp={};self.tokens={};self.loyalty={}
        foe_victim=m in ('foe_death','empty_grave','noncreature_grave','foe_grave')
        self.add('victim','Grizzly Bears',q if foe_victim else p)
        self.add('artifact',"Accorder's Shield",p)
        self.add('enemy','Grizzly Bears',q)
        if c==PUSH:
            self.rename('enemy','Phyrexian Walker' if m=='mv_zero' else 'Darksteel Myr' if m=='indestructible' else 'Hill Giant' if m in ('mv_four_revolt','replay') else 'Grizzly Bears')
        if c==AERONAUT:self.rename('enemy','Giant Spider' if m in ('mortal_blocker','replay') else 'Phyrexian Walker')
        if c==BOAR and m=='trample':self.rename('enemy','Phyrexian Walker')
        self.add('death_spell','Doom Blade',p,HAND);self.add('bounce_spell','Unsummon',p,HAND)
        self.add('artifact_spell','Disenchant',p,HAND);self.add('exile_spell','Swords to Plowshares',p,HAND)
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        if c==BOAR and m=='reanimate':
            self.setup=[(r,s,GRAVE if r=='source' else z,i,f) for r,s,z,i,f in self.setup];self.cards['source'][2]=GRAVE
            self.add('revive','Zombify',p,HAND)
        if c==PRIEST:
            self.add('helper1','Grizzly Bears',p,HAND if m=='fresh_helpers' else FIELD)
            if m!='one_helper':self.add('helper2','Grizzly Bears',p,HAND if m=='fresh_helpers' else FIELD)
            self.add('tap_helper','Twiddle',p,HAND)
        if c==SLEUTH:
            if m in ('foe_death','no_departure','own_bounce','short_mana','countered'):self.add('eligible','Grizzly Bears',p,GRAVE)
            if m=='homogeneous_pool':
                self.add('eligible0','Grizzly Bears',p,GRAVE);self.add('eligible1','Grizzly Bears',p,GRAVE)
            if m=='noncreature_grave':self.add('old_land','Forest',p,GRAVE)
            if m=='foe_grave':self.add('foreign_old','Hill Giant',q,GRAVE)
        if c==GEARS and m=='reentry':self.add('return_source','Unsummon',p,HAND)
        if c==DECOMMISSION:
            self.add('destroy_target','Darksteel Relic' if m=='indestructible' else 'Seal of Cleansing' if m=='enchantment' else "Accorder's Shield",
                     p if m in ('own_artifact','enchantment','indestructible') or self.mode=='replay' else q)
            if m=='target_removed':self.add('remove_target','Disperse',p,HAND)
        if c==PUSH and m=='target_removed':self.add('remove_target','Unsummon',p,HAND)
        for e in self.entities.values():
            if 'power' in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def stats(self,r):
        a,b=self.base[r];n=self.counters if r=='source' else 0
        return a+n,b+n
    def resolve(self,response=False):
        self.emit('resolve_response' if response else 'resolve');self.emit('refresh');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0)
    def state(self):
        self.emit('assert_stack',value=0);self.observe_mana()
        names=sorted({n for n,p,z in self.cards.values()})
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p])
            for z in range(5):
                counts=Counter(n for n,s,zone in self.cards.values() if s==p and zone==z)
                self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
        for r,e in self.entities.items():
            if self.cards[r][2]!=FIELD:continue
            self.at(r,'in_play',1)
            if 'power' in e:
                a,b=self.stats(r);self.at(r,'power',a);self.at(r,'toughness',b)
            for prop in ('tapped','sick','damage'):
                if prop in e:self.at(r,prop,e[prop])
        if self.cards['source'][2]==FIELD and self.id in (BOAR,AERONAUT,RECRUIT):self.emit('assert_counter','source',counter_kind='plus1',value=self.counters)
        for r in self.created:
            if self.cards[r][2]!=FIELD:continue
            n=self.cards[r][0];t=TOKENS[n]
            self.at(r,'csvid',t['csvid'])
            for prop in ('token','color','artifact'):
                self.emit('assert_matching_permanents',player=self.owner,index=t['csvid'],prop=prop,value=t[prop])
            if n=='Servo':self.emit('assert_matching_permanents',player=self.owner,index=t['csvid'],prop='subtype_Servo',value=1)
    def mark_departure(self,r,destination):
        assert self.cards[r][2]==FIELD
        n,p,z=self.cards[r];self.revolt[p]=True
        if destination==GRAVE and 'Creature' in self.oracle[n]['type_line']:self.died=True
        self.move(r,destination)
    def cast_start(self,r,target=None,*,response=False,choices=None):
        n,p,z=self.cards[r];assert z==HAND
        fee=cost_from_oracle(self.oracle[n]);self.fund(p,fee)
        if target is not None:self.emit('choose_target',target,player=p)
        if choices:choices()
        self.emit('cast_response' if response else 'cast',r,value=1);self.pools[p]=list(ZERO);self.observe_mana()
        self.emit('assert_stack',value=2 if response else 1)
    def spell(self,r,target=None,*,response=False,choices=None):
        n,p,z=self.cards[r];self.cast_start(r,target,response=response,choices=choices);self.resolve(response)
        self.move(r,FIELD if 'Creature' in self.oracle[n]['type_line'] else GRAVE)
        if 'Creature' in self.oracle[n]['type_line']:self.entities[r]['sick']=int('Haste' not in self.oracle[n].get('keywords',[]))
        if n in ('Doom Blade','Disenchant'):
            if self.cards[target][0] not in ('Darksteel Relic','Darksteel Myr'):self.mark_departure(target,GRAVE)
        elif n in ('Unsummon','Disperse'):self.mark_departure(target,HAND)
        elif n=='Swords to Plowshares':
            gain=max(0,self.stats(target)[0]);who=self.cards[target][1];self.mark_departure(target,EXILE);self.life[who]+=gain
        elif n=='Twiddle':self.entities[target]['tapped']=1
    def begin(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        self.fund(0,ZERO);self.fund(1,ZERO)
    def end_boundary(self):
        assert not self.ended,'Never dispatch the same end boundary twice.'
        self.emit('cleanup');self.emit('refresh');self.ended=True
        if self.id==RECRUIT and self.active==self.owner and self.revolt[self.owner] and self.cards['source'][2]==FIELD:self.counters+=1
        for e in self.entities.values():
            if 'damage' in e:e['damage']=0
        self.state()
    def next_turn(self):
        self.fund(0,ZERO);self.fund(1,ZERO)
        assert not self.ended,'advance_turn already dispatches cleanup/end_turn.'
        if self.id==RECRUIT and self.active==self.owner and self.revolt[self.owner] and self.cards['source'][2]==FIELD:self.counters+=1
        for e in self.entities.values():
            if 'damage' in e:e['damage']=0
        if self.id==BOAR and self.scene=='prior_turn':
            self.emit('advance_scheduled_turn',value=1-self.active);self.active=1-self.active
            for r,(n,p,z) in self.cards.items():
                if p==self.active and z==FIELD and 'sick' in self.entities[r]:self.entities[r]['sick']=0
        else:self.advance()
        self.ended=False;self.died=False;self.revolt=[False,False]
        self.emit('untap_step',player=self.active)
        for r,(n,p,z) in self.cards.items():
            if p==self.active and z==FIELD:self.entities[r]['tapped']=0
        self.emit('turn',player=self.active,value=0);self.state()
    def age(self):self.next_turn();self.next_turn()
    def establish(self):
        c,m=self.id,self.scene
        if c==PUSH and m=='indestructible':self.spell('bounce_spell','victim');self.state();return
        if m in ('no_departure','short_mana','countered','pending_death','mv_two','mv_zero','enemy_artifact','own_artifact','indestructible','enchantment','opponent_end'):return
        if c==PUSH:
            if m in ('mv_four_revolt','replay'):self.spell('bounce_spell','victim')
            return
        if m=='prior_turn' and c==BOAR:self.spell('death_spell','victim')
        elif m in ('own_bounce','prior_turn','reentry','target_removed') or c==RECRUIT and m in ('double_hit','first_strike_kill'):
            self.spell('bounce_spell','victim')
        elif m=='own_exile':self.spell('exile_spell','victim')
        elif m=='artifact_death':self.spell('artifact_spell','artifact')
        else:self.spell('death_spell','victim')
        if m=='prior_turn':self.age()
        self.state()
    def create_token(self,n):
        t=TOKENS[n];ordinal=sum(self.cards[r][0]==n for r in self.created);r=f'token{len(self.created)}'
        self.cards[r]=[n,self.owner,FIELD];self.owners[r]=self.owner
        self.entities[r]=dict(power=t['power'],toughness=t['toughness'],tapped=0,sick=1,damage=0);self.base[r]=(t['power'],t['toughness']);self.created.append(r)
        self.emit('bind_permanent_copy',r,player=self.owner,value=t['csvid'],index=ordinal)
    def apply_primary(self,target=None):
        c,p=self.id,self.owner
        self.move('source',GRAVE if c in (DECOMMISSION,PUSH) else FIELD)
        if c not in (DECOMMISSION,PUSH):self.entities['source']['sick']=1
        if c==BOAR:self.counters=2 if self.died else 0
        elif c==AERONAUT:self.counters=1 if self.revolt[p] else 0
        elif c==GEARS and self.revolt[p]:self.create_token('Servo')
        elif c==SLEUTH and self.died:
            eligible=[r for r,(n,s,z) in self.cards.items() if s==p and z==GRAVE and 'Creature' in self.oracle[n]['type_line']]
            if eligible:self.move(eligible[0],HAND)
        elif c==DECOMMISSION:
            if self.cards[target][2]==FIELD:
                if self.cards[target][0]!='Darksteel Relic':self.mark_departure(target,GRAVE)
                if self.revolt[p]:self.life[p]+=3
        elif c==PUSH and self.cards[target][2]==FIELD:
            limit=4 if self.revolt[p] else 2
            if self.oracle[self.cards[target][0]]['cmc']<=limit and self.cards[target][0]!='Darksteel Myr':self.mark_departure(target,GRAVE)
    def play_primary(self):
        c,p,q,m=self.id,self.owner,self.foe,self.scene
        if m=='short_mana':
            fee=list(cost_from_oracle(self.oracle[self.name]));fee[next(i for i,v in enumerate(fee) if v)]-=1
            self.fund(p,fee);self.emit('cast','source',value=0);self.state();return False
        if c==BOAR and m=='reanimate':
            self.spell('revive',choices=lambda:self.emit('choose_zone_card',player=p,value=c))
            self.apply_primary();self.emit('bind_permanent','source',player=p,value=c);self.state();return True
        target='destroy_target' if c==DECOMMISSION else 'enemy' if c==PUSH else None
        self.cast_start('source',target)
        if m=='countered':
            self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True)
            self.move('counter',GRAVE);self.move('source',GRAVE);self.state();return False
        if m in ('pending_death','target_removed'):
            self.emit('announce_spell','source')
            if m=='pending_death':self.spell('death_spell','victim',response=True)
            else:self.spell('remove_target',target,response=True)
        else:self.resolve()
        self.apply_primary(target);self.state();return True
    def combat(self,r,*,blocker=None,reject=False,return_blocker=False,double=False,trample=False):
        self.emit('begin_attackers');self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        if blocker:self.emit('block',blocker,other=r,value=int(not reject))
        self.emit('advance_combat');self.resolve();self.at(r,'blocked',int(bool(blocker and not reject)))
        if return_blocker:self.spell('bounce_spell',blocker)
        self.emit('combat_damage');power,tough=self.stats(r)
        if not blocker or reject or return_blocker and trample:self.life[self.foe]-=max(0,power)*(2 if double else 1)
        elif not return_blocker:
            bp,bt=self.stats(blocker)
            if double and max(0,power)>=bt:self.mark_departure(blocker,GRAVE)
            else:
                self.entities[blocker]['damage']+=max(0,power)*(2 if double else 1)
                self.entities[r]['damage']+=max(0,bp)
                if self.entities[blocker]['damage']>=bt:self.mark_departure(blocker,GRAVE)
                if self.entities[r]['damage']>=tough:self.mark_departure(r,GRAVE)
        self.emit('refresh');self.emit('end_combat');self.resolve();self.state()
    def priest_ability(self):
        m,p=self.scene,self.owner
        if m=='fresh_helpers':self.spell('helper1');self.spell('helper2')
        if m=='tapped_helper':
            self.cast_start('tap_helper','helper1');self.emit('choose_dialog',player=p,value=0);self.resolve();self.move('tap_helper',GRAVE);self.entities['helper1']['tapped']=1
        allowed=m not in ('no_departure','own_bounce','one_helper','tapped_helper','fresh_source')
        self.emit('require_can_activate','source',value=int(allowed))
        if not allowed:self.emit('activate','source',value=0);self.state();return
        self.emit('choose_target','helper1',player=p);self.emit('choose_target','helper2',player=p);self.emit('activate','source',value=1)
        for r in ('source','helper1','helper2'):self.entities[r]['tapped']=1;self.at(r,'tapped',1)
        self.emit('assert_stack',value=1);self.observe_mana();self.resolve();self.create_token('Demon');self.state()
        if m=='flying':self.age();self.combat(self.created[0],blocker='enemy',reject=True)
    def recruit_end(self):
        m=self.scene
        if m=='opponent_end':self.next_turn();self.spell('bounce_spell','victim');self.end_boundary();return
        if m=='two_turns':self.age();self.spell('artifact_spell','artifact');self.end_boundary()
        elif m in ('double_hit','first_strike_kill'):
            self.age();self.combat('source',blocker='enemy' if m=='first_strike_kill' else None,double=True)
        else:self.end_boundary()
    def run(self):
        self.begin()
        if self.id==PRIEST:
            if not self.play_primary():return
            if self.scene!='fresh_source':self.age()
            self.establish()
            if self.mode=='replay':self.emit('capture');cut=len(self.steps)
            self.priest_ability()
        else:
            self.establish()
            if self.mode=='replay':self.emit('capture');cut=len(self.steps)
            if self.play_primary():
                if self.id==BOAR and self.scene=='trample':self.age();self.combat('source',blocker='enemy',return_blocker=True,trample=True)
                if self.id==AERONAUT and self.scene in ('flying','mortal_blocker'):
                    self.age();self.combat('source',blocker='enemy',reject=self.scene=='flying')
                if self.id==RECRUIT:self.recruit_end()
                if self.id==GEARS and self.scene=='reentry':
                    self.spell('return_source','source');self.emit('bind_hand','source',player=self.owner,value=self.id);self.state();self.play_primary()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};result=[]
    for v in selected:
        mode,seat=v.rsplit('_',1);b=Board(rows[name],mode,int(seat),rows,oracle);b.run()
        setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z]) for r,p,z,i,f in b.setup]
        assert all(f==0 for r,p,z,i,f in b.setup)
        result.append(dict(name=label(cid,mode,seat),card=name,fixture='empty_main',seed=914,setup=setup,steps=b.steps,
                           _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return result

# Additive followers: calibrated pilot renderer, homes and metadata stay exact.
PilotBoard,pilot_classify,pilot_expand,pilot_validate=Board,classify,expand,validate_witnesses
PILOT_MODES=copy.deepcopy(MODES)
GRAVETILLER,HENGE,BANSHEE,SPIDER,ULVENWALD,WAKEDANCER=12193,11986,12031,12080,12283,12289
HARPOONER,LIBERATOR,CAVALRY,NARNAM,SILKWEAVER,REBEL=16687,16714,16743,16756,16798,16820
FOLLOW_MODES={
 GRAVETILLER:('own_death','foe_death','no_departure','own_bounce','prior_turn','pending_death','trample','reanimate','replay','short_mana','countered'),
 HENGE:('own_death','foe_death','no_departure','own_bounce','prior_turn','reentry','replay','short_mana','countered'),
 BANSHEE:('survive','own_creature','self_target','lethal','indestructible','no_departure','foe_death','prior_turn','replay','short_mana','countered'),
 SPIDER:('own_death','foe_death','no_departure','own_bounce','prior_turn','reach','reanimate','replay','short_mana','countered'),
 ULVENWALD:('own_target','enemy_target','self_target','foe_death','no_departure','own_bounce','prior_turn','cleanup','replay','short_mana','countered'),
 WAKEDANCER:('own_death','foe_death','no_departure','own_bounce','prior_turn','reentry','replay','short_mana','countered'),
 HARPOONER:('own_bounce','own_death','artifact_death','no_departure','foe_death','untapped_enemy','indestructible','reentry','replay','short_mana','countered'),
 LIBERATOR:('own_bounce','own_death','foe_death','no_departure','own_exile','prior_turn','replay','short_mana','countered'),
 CAVALRY:('own_bounce','own_death','foe_death','no_departure','own_exile','prior_turn','trample','replay','short_mana','countered'),
 NARNAM:('own_bounce','own_death','foe_death','no_departure','own_exile','deathtouch','no_revolt_deathtouch','replay','short_mana','countered'),
 SILKWEAVER:('own_bounce','own_death','foe_death','no_departure','own_exile','prior_turn','reach','reentry','replay','short_mana','countered'),
 REBEL:('survive','lethal','indestructible','own_bounce','own_death','foe_death','no_departure','prior_turn','replay','short_mana','countered')}
MORBID_FOLLOWERS=(GRAVETILLER,HENGE,BANSHEE,SPIDER,ULVENWALD,WAKEDANCER)
MODES.update(FOLLOW_MODES)
DEFAULT.update({GRAVETILLER:'own_death',HENGE:'own_death',BANSHEE:'survive',SPIDER:'reach',ULVENWALD:'own_target',WAKEDANCER:'own_death',
                HARPOONER:'own_bounce',LIBERATOR:'own_bounce',CAVALRY:'trample',NARNAM:'deathtouch',SILKWEAVER:'own_bounce',REBEL:'survive'})
WITNESSES |= {'Colossal Dreadmaw','Suntail Hawk','Armored Cancrix'}
TOKENS['Zombie']=dict(csvid=18860,power=2,toughness=2,color=2,artifact=0,token=1)
for c in FOLLOW_MODES:GAPS[c]=copy.deepcopy(GAPS[BOAR][:1])
for c in (GRAVETILLER,SPIDER,LIBERATOR,CAVALRY,NARNAM):GAPS[c]+=['Permanent counters arise only from actual qualifying entry and persist through cleanup. Printed cost/stats/Trample/Reach/Deathtouch are independent real combat receipts. Source aliases never substitute another card type, price or printed keyword.']
GAPS[GRAVETILLER]+=['Real pending-response creature death and paid Zombify entry retain Oracle entry-time qualification even if native cast-time helper setup misses it. No source-only baseline.']
GAPS[HENGE]+=['Gain5 is observed after actual qualifying own or opposing creature death; real bounce/recast repeats only in current history. Life gain is not damage prevention or a synthetic state change.']
GAPS[BANSHEE]+=['Actual own/enemy/self targets and indestructible low-toughness death retain mandatory -4/-4. A surviving6/6 returns to6/6 at real cleanup; no stale postcleanup pump expectation. Exact independent ETB-trigger priority/category remains unobserved.']
GAPS[SPIDER]+=['Actual printed4G2/4 Reach is retained despite Festerhide callback alias; a ground creature fails to block a real Flying attacker while the Spider legally blocks. Full scheduled turns reset prior Morbid summaries.']
GAPS[ULVENWALD]+=['Actual own/enemy/source selection distinguishes targeted counters from self-entry counters; counters remain at cleanup. No artificial target or counter setter.']
GAPS[WAKEDANCER]+=['Zombie is created only at actual qualifying entry, with native identity plus whole producer Create clause; exact2/2 black creature/token and supported Zombie subtype are observed.']
GAPS[HARPOONER]+=['Own departure plus real paid Twiddle establishes a legal tapped opposing target; untapped/indestructible contrasts retain correct destruction. Native requests a target before checking Revolt. Original no-Revolt with an eligible tapped enemy is an explicit unexecuted offer-observation hold; supported no-Revolt negatives have no eligible tapped enemy and do not claim the missing offer boundary.']
GAPS[NARNAM]+=['Real nonlethal combat damage kills a high-toughness mortal blocker through printed Deathtouch, both before and after a Revolt counter. No inferred private ability flag or AI damage allocation.']
GAPS[SILKWEAVER]+=['Exact current library top moves to hand only after qualifying entry, with actual reentry and Reach blocking. Drawn references are not later cast without rebinding. Terminal empty-library draw is outside this bounded pack.']
GAPS[REBEL]+=['Actual opposing target gets temporary -3/-3; toughness-zero kills even an indestructible creature, survivors fully restore at cleanup. Native asks for a mandatory target before checking Revolt; original no-Revolt/eligible-enemy draft is explicitly held, never a protocol baseline. Supported no-Revolt scope controls intentionally have no eligible opposing creature.']

def classify(r,c):
    if c in PILOT_MODES:return pilot_classify(r,c)
    pin=profiles()['sources'].get(r.get('name'))
    if not pin or c not in FOLLOW_MODES or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):
        raise ValueError('whole pinned normal departure-history follower required')
    return dict(csvid=c,mana_cost=r['mana_cost'],gate='morbid' if c in MORBID_FOLLOWERS else 'revolt',printed_type=r['type_line'])

def validate_witnesses(oracle,rows):
    pilot_validate(oracle,rows)
    t=profiles()['native_tokens'].get('Zombie',{})
    if not exact(t.get('registry'),rows['Zombie']) or t.get('derived_expectations')!=TOKENS['Zombie'] or not exact(t.get('producer_oracle'),oracle['Wakedancer']):
        raise ValueError('native Zombie and whole Wakedancer producer required')

class FollowerBoard(PilotBoard):
    def build(self):
        super().build();c,p,q,m=self.id,self.owner,self.foe,self.scene
        self.target_counters={};self.entry_target=None;self.target_role='enemy'
        if c in (BANSHEE,REBEL):
            self.rename('enemy','Darksteel Myr' if m=='indestructible' else 'Grizzly Bears' if m=='lethal' else 'Colossal Dreadmaw')
            self.add('own_target','Colossal Dreadmaw',p)
            if c==REBEL and m in ('no_departure','foe_death','prior_turn'):
                self.setup=[(r,s,HAND if r=='enemy' else z,i,f) for r,s,z,i,f in self.setup];self.cards['enemy'][2]=HAND
        if c==ULVENWALD:self.add('own_target','Armored Cancrix',p)
        if c in (GRAVETILLER,SPIDER) and m=='reanimate':
            self.setup=[(r,s,GRAVE if r=='source' else z,i,f) for r,s,z,i,f in self.setup];self.cards['source'][2]=GRAVE
            self.add('revive','Zombify',p,HAND)
        if c in (HENGE,WAKEDANCER,HARPOONER,SILKWEAVER) and m=='reentry':self.add('return_source','Unsummon',p,HAND)
        if c==HARPOONER:
            if m=='indestructible':self.rename('enemy','Darksteel Myr')
            self.add('tap_enemy','Twiddle',p,HAND)
            if m=='reentry':self.add('enemy2','Grizzly Bears',q);self.add('tap_enemy2','Twiddle',p,HAND)
        if c in (SPIDER,SILKWEAVER) and m=='reach':self.rename('enemy','Suntail Hawk');self.add('ground_guard','Grizzly Bears',p)
        if c==NARNAM and m in ('deathtouch','no_revolt_deathtouch') or c==NARNAM and self.mode=='replay':self.rename('enemy','Armored Cancrix')
        if c==SILKWEAVER:
            self.add('draw_top0','Forest',p,LIBRARY);self.add('draw_top1','Forest',p,LIBRARY)
        for r,e in self.entities.items():
            if 'power' in e:
                e.setdefault('damage',0);self.base[r]=(e['power'],e['toughness'])
    def stats(self,r):
        a,b=super().stats(r);n=self.target_counters.get(r,0);x,y=self.temp.get(r,(0,0));return a+n+x,b+n+y
    def state(self):
        super().state()
        for r,(n,p,z) in self.cards.items():
            if z==FIELD and (r in self.target_counters or r=='source' and self.id in (GRAVETILLER,SPIDER,LIBERATOR,CAVALRY,NARNAM)):
                self.emit('assert_counter',r,counter_kind='plus1',value=(self.counters if r=='source' else 0)+self.target_counters.get(r,0))
        for r in self.created:
            if self.cards[r][0]=='Zombie' and self.cards[r][2]==FIELD:self.emit('assert_matching_permanents',player=self.owner,index=TOKENS['Zombie']['csvid'],prop='subtype_Zombie',value=1)
    def mark_departure(self,r,destination):
        super().mark_departure(r,destination)
        self.target_counters.pop(r,None);self.temp.pop(r,None)
        if r=='source':self.counters=0
    def end_boundary(self):
        assert not self.ended
        self.emit('cleanup');self.emit('refresh');self.ended=True;self.temp={}
        for e in self.entities.values():
            if 'damage' in e:e['damage']=0
        self.state()
    def next_turn(self):
        self.fund(0,ZERO);self.fund(1,ZERO);assert not self.ended
        self.temp={}
        for e in self.entities.values():
            if 'damage' in e:e['damage']=0
        if self.id in MORBID_FOLLOWERS and self.scene=='prior_turn':
            self.emit('advance_scheduled_turn',value=1-self.active);self.active=1-self.active
            for r,(n,p,z) in self.cards.items():
                if p==self.active and z==FIELD and 'sick' in self.entities[r]:self.entities[r]['sick']=0
        else:self.advance()
        self.ended=False;self.died=False;self.revolt=[False,False]
        self.emit('untap_step',player=self.active)
        for r,(n,p,z) in self.cards.items():
            if p==self.active and z==FIELD:self.entities[r]['tapped']=0
        self.emit('turn',player=self.active,value=0);self.state()
    def establish(self):
        c,m=self.id,self.scene
        if m in ('no_revolt_deathtouch','untapped_enemy'):
            if m=='untapped_enemy':self.spell('bounce_spell','victim');self.state()
            return
        if c in MORBID_FOLLOWERS and m=='prior_turn':self.spell('death_spell','victim');self.age();self.state();return
        if c in MORBID_FOLLOWERS and m=='reentry':self.spell('death_spell','victim');self.state();return
        if c in (LIBERATOR,CAVALRY,NARNAM,SILKWEAVER,HARPOONER,REBEL):
            if m in ('no_departure','foe_death','short_mana','countered'):return super().establish()
            if m=='artifact_death':self.spell('artifact_spell','artifact')
            elif m=='own_exile':self.spell('exile_spell','victim')
            elif m=='own_death' or c==CAVALRY and m=='trample':self.spell('death_spell','victim')
            else:self.spell('bounce_spell','victim')
            if m=='prior_turn':self.age()
            self.state();return
        return super().establish()
    def prepare_target(self):
        if self.id==HARPOONER and self.revolt[self.owner] and self.scene not in ('untapped_enemy','short_mana','countered'):
            r=self.target_role;spell='tap_enemy2' if r=='enemy2' else 'tap_enemy'
            self.cast_start(spell,r);self.emit('choose_dialog',player=self.owner,value=0);self.resolve();self.move(spell,GRAVE);self.entities[r]['tapped']=1;self.state()
    def entry_choices(self):
        c,p,m=self.id,self.owner,self.scene
        if c in (BANSHEE,ULVENWALD) and self.died:
            self.entry_target='source' if m=='self_target' else 'own_target' if m in ('own_creature','own_target','cleanup') or c==ULVENWALD and m not in ('enemy_target','self_target') else 'enemy'
            self.emit('choose_target',self.entry_target,player=p)
        elif c==REBEL and self.revolt[p]:self.entry_target='enemy';self.emit('choose_target','enemy',player=p)
        elif c==HARPOONER and self.revolt[p] and self.cards[self.target_role][2]==FIELD and self.entities[self.target_role]['tapped']:
            self.entry_target=self.target_role;self.emit('choose_target',self.target_role,player=p)
    def apply_primary(self,target=None):
        c,p=self.id,self.owner;self.move('source',FIELD);self.entities['source']['sick']=1
        if c==GRAVETILLER:self.counters=4 if self.died else 0
        elif c==SPIDER:self.counters=2 if self.died else 0
        elif c==HENGE and self.died:self.life[p]+=5
        elif c==WAKEDANCER and self.died:self.create_token('Zombie')
        elif c in (LIBERATOR,CAVALRY):self.counters=2 if self.revolt[p] else 0
        elif c==NARNAM:self.counters=1 if self.revolt[p] else 0
        elif c==SILKWEAVER and self.revolt[p]:
            r=next(r for r,(n,s,z) in self.cards.items() if s==p and z==LIBRARY);self.move(r,HAND)
        elif c==ULVENWALD and self.died and self.entry_target is not None:
            r=self.entry_target;self.target_counters[r]=self.target_counters.get(r,0)+2
        elif c in (BANSHEE,REBEL) and self.entry_target is not None:
            r=self.entry_target;amount=4 if c==BANSHEE else 3;self.temp[r]=(-amount,-amount)
            if self.stats(r)[1]<=0:self.mark_departure(r,GRAVE)
        elif c==HARPOONER and self.entry_target is not None and self.cards[self.entry_target][0]!='Darksteel Myr':self.mark_departure(self.entry_target,GRAVE)
    def play_primary(self):
        if self.scene in ('short_mana','countered'):return super().play_primary()
        if self.scene=='reanimate':
            self.spell('revive',choices=lambda:self.emit('choose_zone_card',player=self.owner,value=self.id));self.apply_primary()
            self.emit('bind_permanent','source',player=self.owner,value=self.id);self.state();return True
        self.cast_start('source')
        if self.scene=='pending_death':self.emit('announce_spell','source');self.spell('death_spell','victim',response=True)
        else:self.entry_choices();self.resolve()
        self.apply_primary();self.state();return True
    def reach_combat(self):
        self.next_turn();self.emit('begin_attackers');self.emit('attack','enemy',value=1);self.entities['enemy']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        self.emit('block','ground_guard',other='enemy',value=0);self.emit('block','source',other='enemy',value=1)
        self.emit('advance_combat');self.resolve();self.at('enemy','blocked',1);self.emit('combat_damage')
        self.entities['source']['damage']+=1;self.mark_departure('enemy',GRAVE)
        self.emit('refresh');self.emit('end_combat');self.resolve();self.state()
    def deathtouch_combat(self):
        self.age();self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block','enemy',other='source',value=1)
        self.emit('advance_combat');self.resolve();self.at('source','blocked',1);self.emit('combat_damage')
        power,toughness=self.stats('source');blocker_power,_=self.stats('enemy')
        self.entities['source']['damage']+=max(0,blocker_power)
        if power>0:self.mark_departure('enemy',GRAVE)
        if self.entities['source']['damage']>=toughness:self.mark_departure('source',GRAVE)
        self.emit('refresh');self.emit('end_combat');self.resolve();self.state()
    def run(self):
        self.begin();self.establish();self.prepare_target()
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        if self.play_primary():
            if self.scene=='trample':self.age();self.combat('source',blocker='enemy',return_blocker=True,trample=True)
            if self.scene=='reach':self.reach_combat()
            if self.scene in ('deathtouch','no_revolt_deathtouch'):self.deathtouch_combat()
            if self.id in (BANSHEE,REBEL,ULVENWALD):self.end_boundary()
            if self.scene=='reentry':
                self.spell('return_source','source');self.emit('bind_hand','source',player=self.owner,value=self.id);self.entry_target=None
                if self.id==HARPOONER:self.target_role='enemy2';self.prepare_target()
                self.play_primary()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    if cid in PILOT_MODES:return pilot_expand(name,cid,d,shape,selected,rows,oracle)
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,seat=v.rsplit('_',1);b=FollowerBoard(rows[name],mode,int(seat),rows,oracle);b.run()
        setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z]) for r,p,z,i,f in b.setup]
        assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,seat),card=name,fixture='empty_main',seed=914,setup=setup,steps=b.steps,
                        _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out
