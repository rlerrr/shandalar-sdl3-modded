"""Whole pinned Raid/Prowl cards through actual combat history and paid casts."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import copy
import json
from combat_trigger_rider_composition_recipes import Board as Ledger
from recipes import cost_from_oracle

FAMILY = 'combat_history_cast_riders'
PREFIX = 'CombatHistoryCastRidersRecipe'
PROFILE = Path(__file__).with_name('data') / (FAMILY + '_wave9_profiles.json')
HAND, FIELD, LIBRARY, GRAVE, EXILE = range(5)
ZONES = ('hand', 'battlefield', 'library', 'graveyard', 'exile')
ZERO = (0,) * 6
SADDLE, ASPIRANT, HOWL, KNOWLEDGE, MORSEL, NOGGIN, THRONG, BANDIT = 14227,14426,14290,9375,9388,9398,9399,9438
PROWL = {KNOWLEDGE:(3,0,1,0,0,0), MORSEL:(1,1,0,0,0,0), NOGGIN:(1,1,0,0,0,0), THRONG:(5,0,1,0,0,0), BANDIT:(1,1,0,0,0,0)}
MODES = {
 SADDLE:('attack','no_attack','blocked','removed_attacker','shock_only','foe_attack','prior_turn','replay','short_mana','countered'),
 ASPIRANT:('attack','no_attack','block_one','block_two','removed_attacker','prior_turn','replay','short_mana','countered'),
 HOWL:('raid','ferocious_only','no_raid','creature_first','retarget','expired','replay','short_mana','countered'),
 KNOWLEDGE:('prowl','normal_choice','no_hit','wrong_tribe','empty_search','decline_search','replay','short_mana','countered'),
 MORSEL:('prowl','normal_choice','no_hit','wrong_tribe','blocked_hit','foe_hit','shock_only','self_target','replay','short_mana','countered'),
 NOGGIN:('prowl','normal_choice','short_hand','empty_hand','no_hit','replay','short_mana','countered'),
 THRONG:('prowl','normal_choice','noncombat_add','damage_only','zero','replay','short_mana','countered'),
 BANDIT:('prowl','goblin_hit','wrong_tribe','blocked_hit','normal_choice','team_unblocked','team_blocked','foe_rogue','replay','short_mana','countered')}
DEFAULT = {SADDLE:'attack',ASPIRANT:'attack',HOWL:'raid',KNOWLEDGE:'prowl',MORSEL:'prowl',NOGGIN:'prowl',THRONG:'prowl',BANDIT:'team_unblocked'}
WITNESSES = {'Rathi Trapper','Raging Goblin','Grizzly Bears','Phyrexian Walker','Craw Wurm','Armored Cancrix',
 'Unsummon','Shock','Reach Through Mists','Forest','Island','Mountain','Counterspell'}
TOKEN = dict(csvid=18736,power=1,toughness=1,color=2,artifact=0,token=1)
GAPS = {c:['Two seats only; real declaration/damage histories, no trap/counter setters or synthetic callbacks. '
 'Preliminary can_cast is not full affordability. Optional AI strategy is not an expected rules outcome. '
 'Exact automatic trigger stack category and precombat priority inside pending native damage are unobserved.'] for c in MODES}
GAPS[KNOWLEDGE] += ['Search-selection then independently declining the free cast has no certified separate offered input; '
 'the original positive draft is preserved outside runnable declarations. Accepted selection/free cast and search decline '
 'remain real outcomes. Informational reveal visibility and arbitrary chosen spell counter windows are not inferred from zones.']
GAPS[NOGGIN] += ['Three identical Forests make either legal reveal/discard policy exact; the actual target-player '
 'reveal and caster-discard selectors are still separately scripted. Visible information disclosure has no independent observer.']
GAPS[HOWL] += ['Source Ferocious-versus-Raid discrepancy remains an Oracle-correct runtime probe, never a source-only baseline. '
 'Copied spells are not cast; target retention/retarget and cleanup are independently represented.']
GAPS[THRONG] += ['Faerie Rogue identity is native registry plus this primary Create clause, not fabricated token Oracle. '
 'Rogue subtype, supported token characteristics, real Flying block rejection and actual extra scheduled turn are observed. '
 'The direct Faerie subtype alias is unavailable and explicitly untested; arbitrary multiplayer total damage is outside scope.']

def exact(a,b): return json.dumps(a,sort_keys=True,ensure_ascii=False) == json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p): return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles(): return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if not pin or c not in MODES or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):
        raise ValueError('whole pinned normal Raid/Prowl source required')
    return dict(csvid=c,mana_cost=r['mana_cost'],mechanism='raid' if c in (SADDLE,ASPIRANT,HOWL) else 'prowl',printed_type=r['type_line'])
def variants(s): return [f'{m}_{p}' for m in MODES[s['csvid']] for p in (0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid']) if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:
        raise ValueError('exact whole-card declaration required')
    selected=d.get('variants')
    if not isinstance(selected,list) or not selected or len(selected)!=len(set(selected)) or set(selected)-set(variants(s)):
        raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!= {'sources','witnesses','native_tokens'} or set(p['witnesses'])!=WITNESSES or {v['registry']['csvid'] for v in p['sources'].values()}!=set(MODES):
        raise ValueError('exact eight-primary and witness scope required')
    for group in ('sources','witnesses'):
        for n,pin in p[group].items():
            if not exact(pin['oracle'],oracle.get(n)) or not exact(pin['registry'],rows.get(n)):
                raise ValueError('changed whole pin: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])
    t=p['native_tokens'].get('Faerie Rogue',{})
    if set(p['native_tokens'])!={'Faerie Rogue'} or not exact(t.get('registry'),rows['Faerie Rogue']) or t.get('derived_expectations')!=TOKEN or not exact(t.get('producer_oracle'),oracle['Notorious Throng']):
        raise ValueError('native token identity and actual whole producer required')

class Board(Ledger):
    def build(self):
        p,q,c=self.owner,self.foe,self.id;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.history=[False,False];self.qualified=[False,False];self.damage_taken=[0,0];self.token_refs=[];self.shuffles=[0,0]
        self.temp={};self.pending=[];self.attackers=[];self.blocks={};self.loyalty={};self.tokens={}
        self.add('raider','Raging Goblin' if m=='goblin_hit' else 'Grizzly Bears' if m=='wrong_tribe' else 'Rathi Trapper',q if m in ('foe_attack','foe_hit') else p)
        self.add('blocker','Phyrexian Walker',q)
        if m in ('block_one','block_two'):self.rename('blocker','Raging Goblin' if m=='block_one' else 'Armored Cancrix')
        if m=='ferocious_only':self.add('ferocious','Craw Wurm',p)
        if m in ('shock_only','damage_only','noncombat_add') or c==HOWL:self.add('shock','Shock',p,HAND)
        if m=='removed_attacker':self.add('bounce','Unsummon',p,HAND)
        if c==HOWL:
            self.add('draw','Reach Through Mists',p,HAND)
            if m=='creature_first':self.add('intervening','Grizzly Bears',p,HAND)
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        # Libraries and all future hand references exist before the first receipt.
        if c in (MORSEL,HOWL,KNOWLEDGE):
            for i,n in enumerate(('Forest','Island','Mountain','Forest','Island','Mountain')):self.add(f'own_top{i}',n,p,LIBRARY)
        if c==KNOWLEDGE and m!='empty_search':
            self.add('stolen','Reach Through Mists',q,LIBRARY);self.add('foe_land','Forest',q,LIBRARY)
        if c==NOGGIN:
            count=0 if m=='empty_hand' else 1 if m=='short_hand' else 3
            for i in range(count):self.add(f'victim{i}','Forest',q,HAND)
        if c==BANDIT:
            self.add('ally_rogue','Rathi Trapper',p);self.add('ally_other','Grizzly Bears',p);self.add('foe_rogue','Rathi Trapper',q)
        for e in self.entities.values():
            if 'power' in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def resolve(self):
        self.emit('resolve');self.emit('refresh');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0)
    def state(self):
        self.emit('assert_stack',value=0);self.observe_mana()
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
            for z in range(5):
                counts=Counter(n for n,s,zone in self.cards.values() if s==p and zone==z)
                self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n in sorted({n for n,_,_ in self.cards.values()}):self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
                if z==LIBRARY and not self.shuffles[p]:
                    for i,(r,(n,s,zone)) in enumerate((x for x in self.cards.items() if x[1][1]==p and x[1][2]==LIBRARY)):
                        self.emit('assert_zone_card',player=p,zone=z,index=i,value=self.rows[n]['csvid'])
        for r,e in self.entities.items():
            if self.cards[r][2]!=FIELD:continue
            self.at(r,'in_play',1)
            if 'power' in e:
                a,b=self.base[r];x,y=self.temp.get(r,(0,0));self.at(r,'power',a+x);self.at(r,'toughness',b+y)
            for prop in ('tapped','sick','damage'):
                if prop in e:self.at(r,prop,e[prop])
        for r in self.token_refs:
            for prop in ('token','color','artifact','subtype_Rogue'):
                self.emit('assert_matching_permanents',player=self.owner,index=TOKEN['csvid'],prop=prop,value=TOKEN.get(prop,1))
    def draw(self,p):
        r=next(r for r,(n,s,z) in self.cards.items() if s==p and z==LIBRARY);self.move(r,HAND)
    def clear_pools(self):self.fund(0,ZERO);self.fund(1,ZERO)
    def begin(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.clear_pools()
    def next_turn(self):
        self.clear_pools();self.emit('cleanup');self.emit('refresh');self.temp={}
        self.advance();self.history=[False,False];self.qualified=[False,False];self.damage_taken=[0,0]
        self.emit('untap_step',player=self.active)
        for r,(n,p,z) in self.cards.items():
            if p==self.active and z==FIELD:self.entities[r]['tapped']=0
        self.emit('turn',player=self.active,value=0)
        for e in self.entities.values():
            if 'damage' in e:e['damage']=0
    def simple_cast(self,r,target=None):
        n,p,z=self.cards[r];self.fund(p,cost_from_oracle(self.oracle[n]))
        if isinstance(target,int):self.emit('choose_player',player=p,value=target)
        elif target:self.emit('choose_target',target,player=p)
        self.emit('cast',r,value=1);self.pools[p]=list(ZERO);self.observe_mana();self.resolve()
        self.move(r,FIELD if 'Creature' in self.oracle[n]['type_line'] else GRAVE)
        if 'Creature' in self.oracle[n]['type_line']:self.entities[r]['sick']=1
        if n=='Shock':
            if isinstance(target,int):self.life[target]-=2;self.damage_taken[target]+=2
            else:self.entities[target]['damage']+=2
        if n=='Unsummon':self.move(target,HAND)
    def combat(self,refs,block=(),rejected=(),*,remove=False,pump=False):
        p=self.active;self.emit('begin_attackers')
        for r in refs:self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.history[p]=True
        if remove:self.simple_cast('bounce','raider')
        self.emit('begin_blockers')
        for b,a in rejected:self.emit('block',b,other=a,value=0)
        for b,a in block:self.emit('block',b,other=a,value=1)
        self.emit('advance_combat');self.resolve();blocked={a for b,a in block}
        if pump:
            for r in refs:
                if self.cards[r][1]==self.owner and 'Rogue' in self.oracle[self.cards[r][0]]['type_line'] and r not in blocked:self.temp[r]=(2,1)
        for a in refs:
            if self.cards[a][2]==FIELD:self.at(a,'blocked',int(a in blocked))
        self.state();self.emit('combat_damage')
        for a in refs:
            if self.cards[a][2]!=FIELD:continue
            power,tough=self.base[a];x,y=self.temp.get(a,(0,0));power+=x;tough+=y
            bs=[b for b,att in block if att==a]
            if bs:
                b=bs[0];bp,bt=self.base[b];self.entities[b]['damage']+=power;self.entities[a]['damage']+=bp
                if self.entities[b]['damage']>=bt:self.move(b,GRAVE)
                if self.entities[a]['damage']>=tough:self.move(a,GRAVE)
            else:
                self.life[1-p]-=power;self.damage_taken[1-p]+=power
                tribes=self.oracle[self.cards[a][0]]['type_line']
                if power>0 and ('Rogue' in tribes or self.id==BANDIT and 'Goblin' in tribes):self.qualified[p]=True
        self.emit('refresh');self.emit('end_combat');self.resolve();self.state()
    def establish(self):
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        if m in ('short_mana','countered','no_attack','no_hit','no_raid','ferocious_only','zero'):return
        if c==HOWL and m=='retarget':return
        if m in ('shock_only','damage_only'):self.simple_cast('shock',q);self.state();return
        if m in ('foe_attack','foe_hit'):
            self.next_turn();self.combat(['raider']);self.next_turn();return
        self.combat(['raider'],[('blocker','raider')] if m in ('blocked','blocked_hit') else [],remove=m=='removed_attacker')
        if m=='noncombat_add':self.simple_cast('shock',q)
        if m=='prior_turn':self.next_turn();self.next_turn()
    def announce_source(self):
        c,p,q=self.id,self.owner,self.foe;printed=list(cost_from_oracle(self.oracle[self.name]));eligible=c in PROWL and self.qualified[p]
        paid=eligible and self.scene!='normal_choice';fee=list(PROWL[c]) if paid else printed
        budget=[max(a,b) for a,b in zip(printed,fee)]
        if c==THRONG and self.scene=='normal_choice' and eligible:
            budget=[max(a,b) for a,b in zip(budget,PROWL[c])]
        self.fund(p,budget)
        if eligible:self.emit('choose_dialog',player=p,value=0 if paid else 1)
        target=None
        if c in (KNOWLEDGE,NOGGIN):target=q
        if c==MORSEL:target=p if self.scene=='self_target' else q
        if target is not None and c!=KNOWLEDGE:self.emit('choose_player',player=p,value=target)
        self.emit('cast','source',value=1);self.pools[p]=[a-b for a,b in zip(budget,fee)];self.observe_mana();self.emit('assert_stack',value=1)
        self.paid=paid;self.target=target
    def apply_source(self):
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        self.move('source',FIELD if 'Creature' in self.oracle[self.name]['type_line'] else GRAVE)
        if self.cards['source'][2]==FIELD:self.entities['source']['sick']=1
        if c==SADDLE and not self.history[p]:self.life[p]-=4
        if c==ASPIRANT:
            n=int(self.history[p]);self.base['source']=(2+n,1+n);self.emit('assert_counter','source',counter_kind='plus1',value=n)
        if c==MORSEL:
            self.life[self.target]-=3;self.life[p]+=3
            if self.paid:self.draw(p)
        if c==NOGGIN:
            for r in [r for r in self.cards if r.startswith('victim')][:2]:self.move(r,GRAVE)
        if c==KNOWLEDGE:
            self.shuffles[q]+=1
            if m not in ('empty_search','decline_search'):
                self.move('stolen',GRAVE);self.draw(p)
        if c==THRONG:
            for i in range(self.damage_taken[q]):
                r=f'faerie{i}';self.cards[r]=['Faerie Rogue',p,FIELD];self.owners[r]=p
                self.entities[r]=dict(tapped=0,sick=1,damage=0);self.base[r]=(1,1);self.entities[r].update(power=1,toughness=1)
                self.token_refs.append(r);self.emit('bind_permanent_copy',r,player=p,value=TOKEN['csvid'],index=i)
    def reward_choices(self):
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        if c==KNOWLEDGE and m!='empty_search':
            self.emit('choose_optional_zone' if m=='decline_search' else 'choose_zone_card',player=p,value=self.rows['Reach Through Mists']['csvid'])
        if c==NOGGIN:
            count=sum(r.startswith('victim') for r in self.cards)
            for _ in range(count):self.emit('choose_zone_card',player=q,value=self.rows['Forest']['csvid'])
            for _ in range(min(2,count)):self.emit('choose_zone_card',player=p,value=self.rows['Forest']['csvid'])
    def source(self):
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        if m=='short_mana':
            fee=list(cost_from_oracle(self.oracle[self.name]));fee[next(i for i,n in enumerate(fee) if n)]-=1
            self.fund(p,fee);self.emit('cast','source',value=0);self.state();return False
        self.announce_source()
        if m=='countered':
            self.emit('announce_spell','source');self.fund(q,cost_from_oracle(self.oracle['Counterspell']))
            self.emit('cast_response','counter',value=1);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh')
            self.move('source',GRAVE);self.move('counter',GRAVE);self.emit('assert_unused_choices',value=0);self.state();return False
        self.reward_choices();self.resolve();self.apply_source();self.state();return True
    def howl(self):
        p,q,m=self.owner,self.foe,self.scene
        if m=='creature_first':self.simple_cast('intervening');self.state()
        if m=='expired':self.emit('cleanup');self.emit('refresh')
        copies=0 if m=='expired' else 2 if self.history[p] else 1
        r='shock' if m=='retarget' else 'draw';n=self.cards[r][0];self.fund(p,cost_from_oracle(self.oracle[n]))
        if r=='shock':self.emit('choose_player',player=p,value=q)
        self.emit('cast',r,value=1);self.pools[p]=list(ZERO);self.observe_mana()
        if r=='shock':
            for _ in range(copies):self.emit('choose_player',player=p,value=p)
        self.emit('announce_spell',r);self.resolve();self.move(r,GRAVE)
        if r=='shock':self.life[q]-=2;self.life[p]-=2*copies
        else:
            for _ in range(1+copies):self.draw(p)
        self.state()
    def secondary_combat(self):
        c,p,q,m=self.id,self.owner,self.foe,self.scene
        self.next_turn();self.next_turn()
        if c==ASPIRANT:
            self.combat(['source'],[('blocker','source')] if m=='block_two' else [],[('blocker','source')] if m=='block_one' else [])
            self.emit('cleanup');self.emit('refresh')
            for e in self.entities.values():
                if 'damage' in e:e['damage']=0
            self.state()
        else:
            refs=['source','ally_rogue','ally_other'];block=[('blocker','ally_rogue')] if m=='team_blocked' else []
            if m=='foe_rogue':self.next_turn();refs=['foe_rogue'];block=[]
            self.combat(refs,block,pump=True);self.emit('cleanup');self.emit('refresh');self.temp={}
            for e in self.entities.values():
                if 'damage' in e:e['damage']=0
            self.state()
    def run(self):
        self.begin();self.establish();self.state()
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        if self.source():
            if self.id==HOWL:self.howl()
            if self.id==ASPIRANT and self.scene in ('block_one','block_two'):self.secondary_combat()
            if self.id==BANDIT:self.secondary_combat()
            if self.id==THRONG:
                self.clear_pools();seat=self.owner if self.paid else self.foe
                self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat);self.emit('turn',player=seat,value=0)
                if seat!=self.owner:
                    self.emit('advance_scheduled_turn',value=self.owner);self.emit('untap_step',player=self.owner);self.emit('turn',player=self.owner,value=0)
                self.active=self.owner
                for r,(n,p,z) in self.cards.items():
                    if p==self.owner and z==FIELD:
                        self.entities[r]['tapped']=0
                        if 'sick' in self.entities[r]:self.entities[r]['sick']=0
                if self.token_refs:
                    self.combat([self.token_refs[0]],rejected=[('blocker',self.token_refs[0])])
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run()
        setup=[dict(ref=r,name=names[i],player=who,zone=ZONES[z]) for r,who,z,i,f in b.setup]
        assert all(f==0 for r,who,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=913,setup=setup,steps=b.steps,
                        _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out

# Additive followers: every calibrated pilot body and metadata path stays intact.
PilotBoard, pilot_classify, pilot_expand = Board, classify, expand
PILOT_MODES = copy.deepcopy(MODES)
PIERCER, HORDECHIEF, SKULLHUNTER, PYROMANCER, FORTUNE = 14319,14320,14322,17548,9448
FOLLOW_MODES = {
 PIERCER:('player','own_creature','enemy_creature','walker','no_attack','blocked','foe_attack','prior_turn','replay','short_mana','countered'),
 PYROMANCER:('player','own_creature','enemy_creature','walker','no_attack','blocked','foe_attack','prior_turn','replay','short_mana','countered'),
 HORDECHIEF:('attack','no_attack','blocked','foe_attack','prior_turn','reentry','replay','short_mana','countered'),
 SKULLHUNTER:('attack','no_attack','blocked','foe_attack','prior_turn','empty_hand','replay','short_mana','countered'),
 FORTUNE:('prowl','normal_choice','no_hit','wrong_tribe','blocked_hit','foe_hit','shock_only','reverse_bottom','short_library','empty_library','replay','short_mana','countered')}
MODES.update(FOLLOW_MODES)
DEFAULT.update({PIERCER:'player',PYROMANCER:'player',HORDECHIEF:'attack',SKULLHUNTER:'attack',FORTUNE:'reverse_bottom'})
PROWL[FORTUNE]=(0,0,1,0,0,0)
WITNESSES |= {'Jace Beleren'}
WARRIOR_TOKEN=dict(csvid=18852,power=1,toughness=1,color=32,artifact=0,token=1)
for c in FOLLOW_MODES:GAPS[c]=copy.deepcopy(GAPS[SADDLE])
for c in (PIERCER,PYROMANCER):GAPS[c]+=['Any-target eligibility is represented by real opposing-player, own/enemy-creature and actual paid Jace targets. Damage is inspected only after a separate real paid Shock at a surviving own6/4, never by assuming native pending damage settled immediately. The source alias preserves its own actual cost, type and stats. Separate ETB-trigger target departure/counter-category priority is unobserved.']
GAPS[HORDECHIEF]+=['Warrior exists only through actual source entry. Native identity and this whole producer Oracle Create clause pin its1/1 white Warrior properties; no token fixture. Actual bounce, hand rebind and recast test same-turn reentry.']
GAPS[SKULLHUNTER]+=['The sole opponent is implicit in the callback. Human opponent chooses a real hand-zone card; AI has exactly one eligible Forest and only its actual informational discard notice is acknowledged. No AI discard identity policy is asserted. Source enters tapped independently of Raid.']
GAPS[FORTUNE]+=['Actual Kindred Instant typing and normal/Prowl mana are preserved. Top-four and bounded short/empty offers use existing impulse_effect; exact retained choice and every genuinely offered bottom-order choice are represented. No informational reveal is invented for a look effect.']

def classify(r,c):
    if c in PILOT_MODES:return pilot_classify(r,c)
    pin=profiles()['sources'].get(r.get('name'))
    if not pin or c not in FOLLOW_MODES or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):
        raise ValueError('whole pinned normal Raid/Prowl follower required')
    return dict(csvid=c,mana_cost=r['mana_cost'],mechanism='prowl' if c==FORTUNE else 'raid',printed_type=r['type_line'])

def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!= {'sources','witnesses','native_tokens'} or set(p['witnesses'])!=WITNESSES or {v['registry']['csvid'] for v in p['sources'].values()}!=set(MODES):
        raise ValueError('exact thirteen-primary and witness scope required')
    for group in ('sources','witnesses'):
        for n,pin in p[group].items():
            if not exact(pin['oracle'],oracle.get(n)) or not exact(pin['registry'],rows.get(n)):
                raise ValueError('changed whole pin: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])
    for n,c,expected in [('Faerie Rogue','Notorious Throng',TOKEN),('Warrior','Mardu Hordechief',WARRIOR_TOKEN)]:
        t=p['native_tokens'].get(n,{})
        if not exact(t.get('registry'),rows[n]) or t.get('derived_expectations')!=expected or not exact(t.get('producer_oracle'),oracle[c]):
            raise ValueError('native token identity and actual whole producer required')
    if set(p['native_tokens'])!={'Faerie Rogue','Warrior'}:raise ValueError('exact native-token identities required')

class FollowerBoard(PilotBoard):
    def build(self):
        super().build();c,p,q,m=self.id,self.owner,self.foe,self.scene
        self.warriors=[];self.walker_loyalty=3
        if c in (PIERCER,PYROMANCER):
            self.add('settler','Craw Wurm',p);self.add('settle_spell','Shock',p,HAND)
            self.add('own_target','Armored Cancrix',p)
            if m=='walker':self.add('walker','Jace Beleren',q,HAND)
        if c==HORDECHIEF and m=='reentry':self.add('return_source','Unsummon',p,HAND)
        if c==SKULLHUNTER and m!='empty_hand':self.add('discard_card','Forest',q,HAND)
        if c==FORTUNE and m!='empty_library':
            cards=['Forest'] if m=='short_library' else ['Forest','Island','Mountain','Grizzly Bears','Counterspell','Shock']
            for i,n in enumerate(cards):self.add(f'fortune_top{i}',n,p,LIBRARY)
        for r,e in self.entities.items():
            if 'power' in e and r not in self.base:e['damage']=0;self.base[r]=(e['power'],e['toughness'])
    def state(self):
        super().state()
        if 'walker' in self.cards and self.cards['walker'][2]==FIELD:self.emit('assert_counter','walker',counter_kind='loyalty',value=self.walker_loyalty)
        for r in self.warriors:
            for prop in ('token','color','artifact','subtype_Warrior'):
                self.emit('assert_matching_permanents',player=self.owner,index=WARRIOR_TOKEN['csvid'],prop=prop,value=WARRIOR_TOKEN.get(prop,1))
    def prepare_walker(self):
        if self.scene!='walker':return
        self.next_turn();self.fund(self.foe,cost_from_oracle(self.oracle['Jace Beleren']))
        self.emit('cast','walker',value=1);self.pools[self.foe]=list(ZERO);self.observe_mana();self.resolve();self.move('walker',FIELD)
        self.state();self.next_turn()
    def fortune_window(self):
        deck=[r for r,(n,p,z) in self.cards.items() if p==self.owner and z==LIBRARY];window=deck[:4]
        self.fortune_deck=deck
        if not window:self.fortune_selected=None;self.fortune_rest=[];return
        chosen=window[-1] if self.scene=='reverse_bottom' else window[0]
        rest=[r for r in window if r!=chosen]
        if self.scene=='reverse_bottom':rest.reverse()
        self.emit('choose_zone_card',player=self.owner,value=self.rows[self.cards[chosen][0]]['csvid'])
        for r in rest[:-1]:self.emit('choose_zone_card',player=self.owner,value=self.rows[self.cards[r][0]]['csvid'])
        self.fortune_selected=chosen;self.fortune_rest=rest
    def reward_choices(self):
        c,p,q,m=self.id,self.owner,self.foe,self.scene
        if c==FORTUNE:self.fortune_window();return
        if not self.history[p]:return
        if c in (PIERCER,PYROMANCER):
            self.damage_target='own_target' if m=='own_creature' else 'blocker' if m=='enemy_creature' else 'walker' if m=='walker' else q
            if isinstance(self.damage_target,int):self.emit('choose_player',player=p,value=self.damage_target)
            else:self.emit('choose_target',self.damage_target,player=p)
        if c==SKULLHUNTER and 'discard_card' in self.cards:
            if q==0:self.emit('choose_zone_card',player=q,value=self.rows['Forest']['csvid'])
            else:self.emit('choose_dialog',player=q,value=0)
    def apply_source(self):
        c,p,q=self.id,self.owner,self.foe
        self.move('source',GRAVE if c==FORTUNE else FIELD)
        if c!=FORTUNE:self.entities['source']['sick']=1
        if c==SKULLHUNTER:self.entities['source']['tapped']=1
        if c==FORTUNE:
            chosen=self.fortune_selected
            if chosen:
                self.move(chosen,HAND)
                remaining=self.fortune_deck[4:]+self.fortune_rest
                values={r:self.cards.pop(r) for r in remaining}
                for r in remaining:self.cards[r]=values[r]
            return
        if not self.history[p]:return
        if c in (PIERCER,PYROMANCER):
            target=self.damage_target
            if isinstance(target,int):self.life[target]-=2
            elif target=='walker':self.walker_loyalty-=2
            else:self.entities[target]['damage']+=2
        elif c==SKULLHUNTER:
            if 'discard_card' in self.cards:self.move('discard_card',GRAVE)
        elif c==HORDECHIEF:
            ordinal=len(self.warriors);r=f'warrior{ordinal}';self.cards[r]=['Warrior',p,FIELD];self.owners[r]=p
            self.entities[r]=dict(power=1,toughness=1,tapped=0,sick=1,damage=0);self.base[r]=(1,1);self.warriors.append(r)
            self.emit('bind_permanent_copy',r,player=p,value=WARRIOR_TOKEN['csvid'],index=ordinal)
    def source(self):
        if self.id not in (PIERCER,PYROMANCER) or self.scene in ('short_mana','countered'):return super().source()
        self.announce_source();self.reward_choices();self.resolve();self.apply_source()
        # Close actual native damage processing with an independent real damage spell.
        self.simple_cast('settle_spell','settler');self.state();return True
    def run(self):
        self.begin();self.prepare_walker();self.establish();self.state()
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        if self.source() and self.id==HORDECHIEF and self.scene=='reentry':
            self.simple_cast('return_source','source');self.emit('bind_hand','source',player=self.owner,value=self.id);self.state();self.source()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    if cid in PILOT_MODES:return pilot_expand(name,cid,d,shape,selected,rows,oracle)
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=FollowerBoard(rows[name],mode,int(p),rows,oracle);b.run()
        setup=[dict(ref=r,name=names[i],player=who,zone=ZONES[z]) for r,who,z,i,f in b.setup]
        assert all(f==0 for r,who,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=913,setup=setup,steps=b.steps,
                        _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out
