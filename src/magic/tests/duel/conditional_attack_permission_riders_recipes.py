"""Pinned conditional attackers, measured with real paid positive actions."""
from pathlib import Path
from functools import lru_cache
import json
from landwalk_suppression_combat_riders_recipes import Board as Ledger

FAMILY='conditional_attack_permission_riders';PREFIX='ConditionalAttackPermissionRidersRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
GOBLIN,GOON,OKK,FALCON,OCTOPUS,TERROR,RIVER,HARBOR=11099,6392,1102,12637,13898,15110,17008,11129
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
CONTROL=[(GOBLIN,'opponent_damage',0),(GOON,'own_more',1),(OKK,'greater_attacker',0),(FALCON,'soldier_flying',1),(OCTOPUS,'defending_enchantment',0),(TERROR,'seven_grave',1),(RIVER,'cycling',0),(HARBOR,'total_islands',1)]
MODES={c:(m,)for c,m,p in CONTROL}
WITNESSES={'Shock','Ornithopter','Scaled Wurm','Elite Vanguard','Hill Giant','Seal of Cleansing','Forest','Island'}
GAPS={c:[
 'Positive diagnostic control only, not whole-matrix certification. Whole source/witness Oracle and registry, real paid source or printed Cycling, legal active-main casts, scheduled aging and completed combat. No injected history, counters, pair/keyword/type flags or tokens.',
 'Other-seat, negative gates, real condition removal/reentry, attack/block companion restrictions, expiry/replay and fee variants remain original matrix intentions pending calibration. This control does not assert unexecuted clauses or source-only knowns.',
 'No multiplayer, unoffered choice, unsupported callback-priority window, arbitrary AI damage allocation or optional strategic action is a rules-known claim.'
 ]for c in MODES}
GAPS[OKK]+=['Greater-power companion is selected first, then Okk, then the real whole declaration is completed. This is supported native transport ordering, not an Oracle requirement to choose attackers sequentially. Final blocking companion and equality negatives remain matrix intents.']
GAPS[FALCON]+=['Actual Soldier qualifies; intrinsic Flying independently rejects a real ground blocker. Knight and unqualified normal blocking are separate later intents; no synthetic subtype/keyword getter.']
GAPS[OCTOPUS]+=['A real defending Seal of Cleansing is paid on that player\'s own main turn. The separate attacker-controlled Aura on a defending permanent OR branch remains an original matrix intent, not omitted whole-card scope.']
GAPS[RIVER]+=['Actual U Cycling from hand through existing discovered Rules Engine provider, real discard cost and exact top-card draw. Native one-source hand-menu DIALOG1 is transport, not an extra printed mode. Ordinary5U cast and five-card attack threshold remain separate matrix intents. No Counterspell claim about the cycling ability.']
GAPS[HARBOR]+=['Five actual Islands across both players qualify; defender Island makes intrinsic Islandwalk reject the actual ground blocker. No internal Island-summary setter or keyword proxy. Nonbasic and threshold-loss contrasts await calibration.']

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if c not in MODES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal conditional attacker required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],power=int(r['power']),toughness=int(r['toughness']),mechanism={GOBLIN:'opponent_damage_this_turn',GOON:'strict_creature_count',OKK:'greater_power_actual_declarant',FALCON:'owned_knight_or_soldier_flying',OCTOPUS:'defending_enchantment_or_enchanted_permanent',TERROR:'owned_grave_seven',RIVER:'owned_grave_five_and_paid_cycling',HARBOR:'global_five_islands_and_islandwalk'}[c])
def variants(s):return [f'{m}_{p}'for m in MODES[s['csvid']]for p in(0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('whole exact conditional attack declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses'}or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid']for x in p['sources'].values()}!=set(MODES):raise ValueError('exact eight-source/witness scope required')
    for group in('sources','witnesses'):
        for n,x in p[group].items():
            if not exact(x['oracle'],oracle.get(n))or not exact(x['registry'],rows.get(n)):raise ValueError('whole pin changed: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])

class Board(Ledger):
    def build(self):
        c,p,q=self.id,self.owner,self.foe
        if c==GOBLIN:self.add('damage_spell','Shock',p,HAND)
        elif c==GOON:self.add('qualifier','Ornithopter',p,HAND);self.add('ground','Hill Giant',q)
        elif c==OKK:self.add('qualifier','Scaled Wurm',p,HAND)
        elif c==FALCON:self.add('qualifier','Elite Vanguard',p,HAND);self.add('ground','Hill Giant',q)
        elif c==OCTOPUS:self.add('enchantment','Seal of Cleansing',q,HAND)
        elif c==TERROR:
            for i in range(7):self.add(f'grave{i}','Forest',p,GRAVE)
        elif c==RIVER:self.add('drawn','Forest',p,LIBRARY)
        elif c==HARBOR:
            for i in range(5):self.add(f'island{i}','Island',p if i<3 else q)
            self.add('ground','Hill Giant',q)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):return self.base[r]
    def paid_entry(self,r):
        assert self.cards[r][1]==self.active
        # The shared fixed-cost parser deliberately excludes zero-MV cards.
        # Ornithopter is an actual {0} cast, with exactly empty input pools.
        if self.oracle[self.cards[r][0]]['mana_cost']=='{0}':
            self.fund(self.cards[r][1],ZERO);self.emit('cast',r,value=1);self.observe_mana();self.emit('assert_stack',value=1)
        else:self.cast_start(r)
        self.resolve();self.move(r,FIELD)
        if 'Creature'in self.oracle[self.cards[r][0]]['type_line']:self.entities[r]['sick']=1
        self.state()
    def cycling(self):
        self.fund(self.owner,(0,0,1,0,0,0));self.emit('require_can_activate_hand','source',value=1)
        self.emit('choose_dialog',player=self.owner,value=1);self.emit('activate_hand','source',value=1)
        self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1)
        self.move('source',GRAVE)
        self.emit('assert_zone_multiplicity',player=self.owner,zone=GRAVE,index=self.id,value=1)
        self.emit('assert_zone_card',player=self.owner,zone=LIBRARY,index=0,value=self.rows['Forest']['csvid'])
        self.emit('assert_unused_choices',value=0);self.resolve();self.move('drawn',HAND)
        self.emit('bind_hand','drawn',player=self.owner,value=self.rows['Forest']['csvid']);self.at('drawn','in_hand',1);self.state()
    def combat(self):
        attackers=['qualifier','source']if self.id==OKK else ['source']
        self.emit('begin_attackers')
        for r in attackers:self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve()
        for r in attackers:self.at(r,'attacking',1)
        self.emit('begin_blockers')
        if self.id in(FALCON,HARBOR):self.emit('block','ground',other='source',value=0)
        self.emit('advance_combat');self.resolve()
        for r in attackers:self.at(r,'blocked',0)
        self.emit('combat_damage');self.life[self.foe]-=sum(self.stats(r)[0]for r in attackers)
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        if self.id==RIVER:self.cycling()
        else:
            self.paid_entry('source')
            if self.id in(GOON,OKK,FALCON):self.paid_entry('qualifier')
            if self.id==OCTOPUS:
                self.next_turn();self.paid_entry('enchantment');self.next_turn()
            else:self.next_turn();self.next_turn()
            if self.id==GOBLIN:
                self.cast_start('damage_spell',self.foe);self.resolve();self.move('damage_spell',GRAVE);self.life[self.foe]-=2;self.state()
            self.combat()
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=927,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out

# The captured positive controls retain Board and their original metadata.
PILOT_IDS=tuple(MODES)
COMMON=('fresh','tapped','unqualified','block_open','block_unqualified','qualifier_removed','after_attack','reentry','short_fee','countered','replay')
for c in MODES:MODES[c]+=COMMON
MODES[GOBLIN]=tuple(x for x in MODES[GOBLIN]if x not in('qualifier_removed','after_attack'))+('prior_turn','life_loss','own_damage','creature_damage','prevented')
MODES[GOON]+=('equal_count','foe_more','noncreature','tapped_qualifier')
MODES[OKK]+=('equal_power','lower_power','greater_stays')
MODES[FALCON]+=('knight','foe_soldier','wrong_type')
MODES[OCTOPUS]+=('own_enchantment','attacker_aura','wrong_aura_host')
MODES[TERROR]=tuple(x for x in MODES[TERROR]if x not in('qualifier_removed','after_attack'))+('grave_six','grave_eight','foe_grave','grave_transition')
MODES[RIVER]=tuple(x for x in MODES[RIVER]if x not in('qualifier_removed','after_attack'))+('grave_four','grave_five','grave_six','foe_grave','grave_transition','cycle_other_turn','cycle_short','cycle_wrong_color','cycle_replay')
MODES[HARBOR]+=('four_islands','own_five','foe_five','typed_nonbasic','after_last_defending_island')
WITNESSES.update({'Unsummon','Boomerang','Disenchant','Counterspell','Twiddle','Knight Errant','Grizzly Bears','Rumbling Baloth','Kraken Hatchling','Darksteel Relic','Bump in the Night','Safe Passage','Reach Through Mists','Holy Strength','Tropical Island'})
MATRIX_GAPS=[
 'Whole exact source/witness records; real paid main source/qualifier, actual ordinary or U Cycling costs, scheduled turns and physical damage/grave/Islands/creature types. No artificial history/type/counter/permission setters.',
 'Both seats, attack and unrestricted/conditional blocking, actual qualifier removal before/after declaration, reentry and cleanup, real counter and fee contrasts, capture/AI/restore replay. Raw callback affordability and generic target queries are not Oracle legality.',
 'Okk greater companion declares first and blocks a separate attacker first. This is native transport, not a unique Oracle simultaneous ordering. No arbitrary multi-block assignment or strategic AI allocation expectation.',
 'River Cycling uses actual discovered hand provider and one-source native menu; ordinary main5U cast is distinct. Terminal empty-library cycling and exact ability-counter priority remain held, not result-value or Counterspell claims.',
 'No multiplayer, independent trigger category/keyword getter, inside-callback priority or unoffered choice claim. Enchanted-permanent branch uses real Holy Strength plus independent P/T, not fabricated attachment flags.'
]

class MatrixBoard(Board):
    def build(self):
        c,p,q=(GOON if self.id==4719 else self.id),self.owner,self.foe;self.scene=MODES[c][0]if self.mode=='replay'else self.mode;m=self.scene
        self.qualifies=True;self.holy=False;self.qualified_after=True
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        if m in('tapped','tapped_qualifier'):self.add('tap','Twiddle',p,HAND)
        if m in('qualifier_removed','after_attack','after_last_defending_island','reentry'):self.add('return','Unsummon'if c!=HARBOR else'Boomerang',p,HAND)
        if m=='reentry'and c==HARBOR:self.rename('return','Unsummon')
        if c==GOBLIN:
            self.add('damage_spell','Bump in the Night'if m=='life_loss'else'Shock',p,HAND)
            if m=='creature_damage':self.add('wounded','Kraken Hatchling',p)
            if m=='prevented':self.add('prevention','Safe Passage',q,HAND)
        elif c in(GOON,OKK,FALCON):
            kind='Ornithopter'if c==GOON else'Scaled Wurm'if c==OKK else'Elite Vanguard'
            if m=='noncreature':kind='Darksteel Relic'
            if m=='equal_power':kind='Rumbling Baloth'
            if m=='lower_power':kind='Hill Giant'
            if m=='knight':kind='Knight Errant'
            if m=='wrong_type':kind='Grizzly Bears'
            if m not in('unqualified','block_unqualified','foe_more','short_fee','countered'):
                self.add('qualifier',kind,q if m=='foe_soldier'else p,HAND)
            self.add('ground','Hill Giant',q)
            if m in('equal_count','foe_more'):self.add('extra_enemy','Kraken Hatchling',q)
            if c==OKK and m in('block_open','block_unqualified'):self.add('second_attacker','Kraken Hatchling',q)
        elif c==OCTOPUS:
            if m in('attacker_aura','wrong_aura_host','fresh'):
                self.add('host','Grizzly Bears',q if m in('attacker_aura','fresh')else p);self.add('aura','Holy Strength',p,HAND)
            elif m not in('unqualified','block_unqualified','short_fee','countered'):
                self.add('enchantment','Seal of Cleansing',p if m=='own_enchantment'else q,HAND)
            if m in('qualifier_removed','after_attack'):self.rename('return','Disenchant')
        elif c in(TERROR,RIVER):
            limit=7 if c==TERROR else 5
            n=limit-1 if m in('unqualified','block_unqualified','grave_six'if c==TERROR else'grave_four','grave_transition')else limit+1 if m=='grave_eight'else limit
            if m=='grave_six'and c==RIVER:n=6
            if m in('short_fee','countered')or m.startswith('cycle_'):n=0
            for i in range(n):self.add(f'grave{i}','Forest',q if m=='foe_grave'else p,GRAVE)
            if m=='grave_transition':self.add('transition','Reach Through Mists',p,HAND);self.add('drawn','Island',p,LIBRARY)
            elif m.startswith('cycle_'):self.add('drawn','Forest',p,LIBRARY)
        elif c==HARBOR:
            n=0 if m in('short_fee','countered')else 4 if m in('unqualified','block_unqualified','four_islands')else 5
            for i in range(n):
                who=p if m=='own_five'else q if m=='foe_five'else p if i<3 else q
                self.add(f'island{i}','Tropical Island'if m=='typed_nonbasic'else'Island',who)
            self.add('ground','Hill Giant',q)
        if m in('block_open','block_unqualified')and 'ground'not in self.cards:self.add('ground','Hill Giant',q)
        if m=='after_last_defending_island':
            # Four own Islands plus exactly one defending Island. Return only
            # the latter after attack: attack persists, Islandwalk no longer evades.
            for i in range(5):
                if i<4 and self.cards[f'island{i}'][1]!=p:
                    self.setup=[x for x in self.setup if x[0]!=f'island{i}'];del self.cards[f'island{i}'];del self.owners[f'island{i}'];del self.entities[f'island{i}'];self.add(f'island{i}','Island',p)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        a,b=self.base[r]
        return(a+1,b+2)if r=='host'and self.holy else(a,b)
    def entry_qualifier(self):
        if 'qualifier'in self.cards:
            if self.cards['qualifier'][1]==self.owner:self.paid_entry('qualifier')
        if 'enchantment'in self.cards and self.cards['enchantment'][1]==self.owner:self.paid_entry('enchantment')
        if 'aura'in self.cards:
            self.cast_start('aura','host');self.resolve();self.move('aura',FIELD);self.holy=True;self.state()
    def qualify_damage(self):
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        if c!=GOBLIN:return
        if m=='life_loss':
            self.cast_start('damage_spell');self.resolve();self.move('damage_spell',GRAVE);self.life[q]-=3
        elif m not in('unqualified','block_unqualified','block_open','short_fee','countered'):
            target=p if m=='own_damage'else'wounded'if m=='creature_damage'else q
            self.cast_start('damage_spell',target)
            if m=='prevented':
                self.emit('announce_spell','damage_spell');self.cast_start('prevention',response=True);self.resolve(True);self.move('prevention',GRAVE)
            else:self.resolve()
            self.move('damage_spell',GRAVE)
            if m!='prevented':
                if isinstance(target,int):self.life[target]-=2
                else:self.entities[target]['damage']=2
        self.state()
    def condition(self):
        c,m,p,q=(GOON if self.id==4719 else self.id),self.scene,self.owner,self.foe
        if not self.qualifies:return False
        if c==GOBLIN:return m not in('unqualified','prior_turn','life_loss','own_damage','creature_damage','prevented','block_open','block_unqualified')
        if c==GOON:
            return sum(z==FIELD and'Creature'in self.oracle[n]['type_line']for n,s,z in self.cards.values()if s==p)>sum(z==FIELD and'Creature'in self.oracle[n]['type_line']for n,s,z in self.cards.values()if s==q)
        if c==OKK:return'qualifier'in self.cards and self.cards['qualifier'][2]==FIELD and self.stats('qualifier')[0]>self.stats('source')[0]and m!='greater_stays'
        if c==FALCON:return'qualifier'in self.cards and self.cards['qualifier'][1]==p and self.cards['qualifier'][2]==FIELD and any(x in self.oracle[self.cards['qualifier'][0]]['type_line']for x in('Knight','Soldier'))
        if c==OCTOPUS:return('enchantment'in self.cards and self.cards['enchantment'][1]==q and self.cards['enchantment'][2]==FIELD)or(self.holy and self.cards['host'][1]==q)
        if c in(TERROR,RIVER):return sum(z==GRAVE for n,s,z in self.cards.values()if s==p)>=(7 if c==TERROR else 5)
        return sum(z==FIELD and'Island'in self.oracle[n]['type_line']for n,s,z in self.cards.values())>=5
    def remove_qualifier(self):
        c=self.id;r='island4'if c==HARBOR else'enchantment'if c==OCTOPUS else'qualifier'
        self.cast_start('return',r);self.resolve();self.move('return',GRAVE);self.move(r,GRAVE if c==OCTOPUS else HAND)
        if c!=HARBOR:self.qualifies=False
        self.state()
    def attack_scene(self):
        c,m,p,q=self.id,self.scene,self.owner,self.foe;accepted=self.condition()and not self.entities['source']['sick']and not self.entities['source']['tapped'];attackers=[]
        self.emit('begin_attackers')
        if c==OKK and'qualifier'in self.cards and self.cards['qualifier'][2]==FIELD and not self.entities['qualifier']['sick']and m!='greater_stays':
            self.emit('attack','qualifier',value=1);self.entities['qualifier']['tapped']=1;attackers.append('qualifier')
        self.emit('attack','source',value=int(accepted))
        if accepted:self.entities['source']['tapped']=1;attackers.append('source')
        self.emit('finish_attackers');self.resolve();self.at('source','attacking',int(accepted))
        if m in('after_attack','after_last_defending_island'):
            self.remove_qualifier();attackers=[r for r in attackers if self.cards[r][2]==FIELD];self.at('source','attacking',1)
        self.emit('begin_blockers');blocker=None
        if accepted and'ground'in self.cards:
            if c==FALCON:self.emit('block','ground',other='source',value=0)
            elif c==HARBOR:
                islandwalk=any(s==q and z==FIELD and'Island'in self.oracle[n]['type_line']for n,s,z in self.cards.values());self.emit('block','ground',other='source',value=int(not islandwalk));blocker=None if islandwalk else'ground'
        self.emit('advance_combat');self.resolve();self.at('source','blocked',int(blocker is not None))
        self.emit('combat_damage')
        for r in attackers:
            if r=='source'and blocker:self.exchange(r,blocker)
            else:self.life[q]-=self.stats(r)[0]
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def exchange(self,a,b):
        ap,at=self.stats(a);bp,bt=self.stats(b)
        if ap>=bt:self.move(b,GRAVE)
        else:self.entities[b]['damage']=ap
        if bp>=at:self.move(a,GRAVE)
        else:self.entities[a]['damage']=bp
    def block_scene(self):
        c,m,p,q=(GOON if self.id==4719 else self.id),self.scene,self.owner,self.foe;self.next_turn();self.emit('begin_attackers');enemy=['ground']+(['second_attacker']if c==OKK and m=='block_open'else[])
        for r in enemy:self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');pairs=[]
        if c==OKK and m=='block_open':
            self.emit('block','qualifier',other='ground',value=1);pairs.append(('ground','qualifier'));target='second_attacker'
        else:target='ground'
        allowed=self.condition()if c in(GOON,OKK)else True
        self.emit('block','source',other=target,value=int(allowed))
        if allowed:pairs.append((target,'source'))
        self.emit('advance_combat');self.resolve();self.emit('combat_damage')
        for r in enemy:
            block=next((b for a,b in pairs if a==r),None)
            if block:self.exchange(r,block)
            else:self.life[p]-=self.stats(r)[0]
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def scenario(self):
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        if m.startswith('cycle_'):
            if m=='cycle_other_turn':self.next_turn()
            if m in('cycle_short','cycle_wrong_color'):
                fee=ZERO if m=='cycle_short'else(0,0,0,0,1,0);self.fund(p,fee);self.emit('can_activate_hand','source',value=0);self.emit('activate_hand','source',value=0);self.state()
            else:self.cycling()
            return
        if m=='short_fee':
            from recipes import cost_from_oracle
            fee=cost_from_oracle(self.oracle[self.name]);fee[next(i for i in range(5,0,-1)if fee[i])]-=1;self.fund(p,fee);self.emit('cast','source',value=0);self.state();return
        if m=='countered':
            self.cast_start('source');self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('source',GRAVE);self.move('counter',GRAVE);self.state();return
        self.paid_entry('source');self.entry_qualifier()
        if c==OCTOPUS and'enchantment'in self.cards and self.cards['enchantment'][1]==q:
            self.next_turn();self.paid_entry('enchantment');self.next_turn()
        elif c==FALCON and m=='foe_soldier':
            self.next_turn();self.paid_entry('qualifier');self.next_turn()
        elif m not in('fresh','block_open','block_unqualified'):self.next_turn();self.next_turn()
        if m=='grave_transition':
            self.cast_start('transition');self.resolve();self.move('transition',GRAVE);self.move('drawn',HAND);self.state()
        if c==GOBLIN:
            self.qualify_damage()
            if m=='prior_turn':self.next_turn();self.next_turn()
        if m in('tapped','tapped_qualifier'):
            r='qualifier'if m=='tapped_qualifier'else'source';self.cast_start('tap',r);self.emit('choose_dialog',player=p,value=0);self.resolve();self.move('tap',GRAVE);self.entities[r]['tapped']=1;self.state()
        if m=='qualifier_removed':self.remove_qualifier()
        if m=='reentry':
            self.cast_start('return','source');self.resolve();self.move('return',GRAVE);self.move('source',HAND);self.emit('bind_hand','source',player=p,value=c);self.paid_entry('source')
        if m in('block_open','block_unqualified'):self.block_scene()
        else:self.attack_scene()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        import copy
        if self.mode in('replay','cycle_replay'):self.emit('capture');cut=len(self.steps)
        self.scenario()
        if self.mode in('replay','cycle_replay'):
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);control=mode==next(m for c,m,owner in CONTROL if c==cid);b=(Board if control else MatrixBoard)(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=927,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid]if control else MATRIX_GAPS)))
    return out

# Exact source-audited scalar follower: the same whole modern rules text and
# native Goblin Goon callback, with independently pinned {1}{R},2/2 values.
MOGG=4719
MODES[MOGG]=tuple(MODES[GOON])
FOLLOW_CONTROL=[(MOGG,'own_more',0)]
GAPS[MOGG]=list(GAPS[GOON])+['Exact scalar follower control first. Both printed cannot-attack and cannot-block clauses remain pinned whole; the full strict-count blocking/equality/removal matrix waits for root control calibration.']
_pilot_classify=classify
def classify(r,c):
    if c!=MOGG:return _pilot_classify(r,c)
    pin=profiles()['sources'].get(r.get('name'))
    if not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal Mogg Toady required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],power=int(r['power']),toughness=int(r['toughness']),mechanism='strict_creature_count')

class MoggBoard(Board):
    def build(self):
        self.add('qualifier','Ornithopter',self.owner,HAND);self.add('ground','Hill Giant',self.foe)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        self.paid_entry('source');self.paid_entry('qualifier');self.next_turn();self.next_turn();self.combat();self.emit('assert_unused_choices',value=0)

_pilot_expand=expand
def expand(name,cid,d,shape,selected,rows,oracle):
    if cid!=MOGG:return _pilot_expand(name,cid,d,shape,selected,rows,oracle)
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);control=mode=='own_more';b=(MoggBoard if control else MatrixBoard)(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=927,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid]if control else MATRIX_GAPS)))
    return out

