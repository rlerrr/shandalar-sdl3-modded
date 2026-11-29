"""Paid attachment-team controls: actual stats, combat, sacrifice and replacement."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from recipes import card,step,cost_from_oracle,COLORS
from counter_condition_recurrence_recipes import exact
FAMILY='attachment_team_modifiers'
PROFILE=Path(__file__).with_name('data')/'attachment_team_modifiers_wave9_profiles.json'
FENCER,INFILTRATOR,NECRO,AWE,SUSPICION,EMBLEM,CAVES,BANNER=8050,8074,8093,6098,6100,8920,329,7288
SCENES={FENCER:'first_strike_team',INFILTRATOR:'defender_evasion',NECRO:'would_die_replacement',AWE:'sacrifice_protection',SUSPICION:'sacrifice_shared_stats',EMBLEM:'fresh_team_haste',CAVES:'basic_mountain_team',BANNER:'shared_color_type'}
ACTORS={cid:i%2 for i,cid in enumerate(SCENES)}
MODES={cid:(scene,)for cid,scene in SCENES.items()}
CONTROL_VARIANTS={cid:(f'{scene}_{ACTORS[cid]}',)for cid,scene in SCENES.items()}
WITNESSES=frozenset(('Akroan Mastiff', 'Bonesplitter', 'Counterspell', 'Forest', 'Goblin Mountaineer', 'Goblin Piker', 'Grizzly Bears', 'Holy Strength', 'Isamaru, Hound of Konda', 'Island', 'Mirri, Cat Warrior', 'Mountain', 'Murder', 'Naturalize', 'Plains', 'Prodigal Pyromancer', 'Pyroclasm', 'Savannah Lions', 'Squire', 'Swamp', 'Swords to Plowshares', 'Taiga', 'Walking Corpse', 'Wall of Stone', 'Woodland Changeling', 'Zulaport Cutthroat'))
ZERO=[0]*6;ZONES={'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
GAPS=(
 'Sparse positive controls only. Whole Oracle remains pinned; full own/foreign/enchanted/matching/color/Basic-land/legendary/payment/counter/removal/replay boundaries and original source-review holds remain full-pilot intentions until calibration. No prospective Known is inferred.',
 'Enchanted means actual Aura attachment, not Equipment alone. Static bonuses derive from independent full Oracle/real attachment ledger; no output-derived expectations, raw keyword/type/Basic/legendary alias, fake history/tap/sickness/counter or callback setter.',
 'Necromancer control preserves true instead-of-dying: actual Murder must return the enchanted creature to owner hand without triggering the live untargeted Zulaport dies drain. A later hand return alone is insufficient. The native GFP implementation is a source lead, never permission to weaken Oracle.',
 'Crown source sacrifice and no-mana cost are actual; only live permanent properties are observed. Resolution snapshots real shared-type creatures across both players, including host; true next turns expire the effect. Dead-host LKI edge requires explicit rules qualification before drafting; current source in_play guard is not Oracle authority.',
 'First strike, Defender restriction, protection and haste use actual combat/damage/activated admission. No has_first_strike/has_haste/protection getter is invented. Crown control calibrates red damage and expiry; separate black/protection/target paths remain full-matrix intentions.',
 'Goblin Caves control uses actual printed Basic Mountain and both-player Goblin PT, never a raw is_basic flag. Its AI-only native land-chooser restriction remains an explicit uncalibrated path; no unoffered input or AI-strategy Known.',
 'Konda targets an actual legendary creature through its native source query/paid equip. Shared-color and shared-type are boolean bonuses across both players and include equipped host. No legend flag setter, generic Aura-target probe or source-self-exclusion expectation.',
 'All seeded wallets clear. Real declared costs use actual pool actions; any human colored floating unit spent on a generic-only fee requires the supported choose_mana transport, not a refill or fee normalization. These controls fund exact printed colored and generic components, and source-sacrifice costs remain0.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal attachment required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=SCENES[csvid])
def variants(shape):return list(CONTROL_VARIANTS[shape['csvid']])
def validate_variants(shape,chosen):
    if type(chosen)is not list or not chosen or any(type(x)is not str for x in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape)):raise ValueError('reviewed distinct variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses'}or set(data['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in data['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in data.items():
        for n,pin in pins.items():
            if not exact(oracle.get(n),pin['oracle'])or not exact(rows.get(n),pin['registry']):raise ValueError('Oracle/registry drift:'+n)
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card'or rows[n]['handler']in(None,'NULL','0'):raise ValueError('normal implemented witness required')
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source required')
    out=[]
    for variant in chosen:
        mode,p=variant.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        out.append(dict(name=f'AttachmentTeamModifiersRecipe_{csvid}_{variant}',card=name,fixture='empty_main',seed=9025,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS)if variant in CONTROL_VARIANTS[csvid]else list(MATRIX_GAPS))))
    return out
class Board:
    def __init__(self,row,owner,mode,rows,oracle):
        self.id,self.name,self.owner,self.foe,self.mode=row['csvid'],row['name'],owner,1-owner,mode
        self.rows,self.oracle=rows,oracle;self.setup=[];self.steps=[];self.objects={};self.tapped={};self.attached={};self.mana=[ZERO.copy(),ZERO.copy()];self.life=[20,20];self.marks={};self.active=owner;self.crown_active=False;self.equipped=None
        p,q=self.owner,self.foe;self.add('source',self.name,p,'hand')
        if self.id in(FENCER,INFILTRATOR):
            self.add('host','Grizzly Bears',p);self.add('member','Squire',p);self.add('bare','Walking Corpse',p);self.add('foreign','Goblin Piker',q)
            self.add('holy','Holy Strength',p,'hand');self.add('foreign_holy','Holy Strength',q,'hand');self.add('blocker','Grizzly Bears',q)
            if self.id==INFILTRATOR:self.add('wall','Wall of Stone',q)
        elif self.id==NECRO:
            self.add('host','Grizzly Bears',p);self.add('bare','Squire',p);self.add('foreign','Goblin Piker',q);self.add('death_observer','Zulaport Cutthroat',p);self.add('murder','Murder',p,'hand')
        elif self.id in(AWE,SUSPICION):
            self.add('host','Grizzly Bears',p);self.add('member','Grizzly Bears',p);self.add('foreign_member','Grizzly Bears',q);self.add('unrelated','Goblin Piker',q)
            if self.id==AWE:self.add('red1','Pyroclasm',p,'hand');self.add('red2','Pyroclasm',p,'hand')
        elif self.id==EMBLEM:
            self.add('host','Grizzly Bears',p);self.add('fresh','Goblin Piker',p,'hand');self.add('pinger','Prodigal Pyromancer',p,'hand');self.add('foreign','Squire',q)
        elif self.id==CAVES:
            self.add('land','Mountain',p);self.add('member','Goblin Piker',p);self.add('foreign_member','Goblin Mountaineer',q);self.add('bare','Grizzly Bears',p);self.add('foreign','Squire',q);self.add('spender','Bonesplitter',p,'hand')
        else:
            self.add('host','Isamaru, Hound of Konda',p);self.add('color_only','Savannah Lions',p);self.add('type_only','Woodland Changeling',p);self.add('both','Akroan Mastiff',q);self.add('neither','Goblin Piker',q)
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest')):self.add(f'library{seat}_{i}',n,seat,'library')
    def add(self,r,n,p,z='battlefield'):
        self.setup.append(card(n,r,p,z));self.objects[r]=dict(name=n,player=p,zone=z);self.tapped[r]=False
    def emit(self,op,ref='',other='',prop='',**kw):
        if type(kw.get('zone'))is int:kw['zone']=next(n for n,z in ZONES.items()if z==kw['zone'])
        if ref:kw['ref']=ref
        if other:kw['other']=other
        if prop:kw['property']=prop
        self.steps.append(step(op,**kw))
    def live(self,r):return r in self.objects and self.objects[r]['zone']=='battlefield'
    def creature(self,r):return'Creature'in self.oracle[self.objects[r]['name']]['type_line']
    def enchanted(self,r):return any(self.live(a)and target==r for a,target in self.attached.items())
    def types(self,r):
        record=self.oracle[self.objects[r]['name']]
        return set(record['type_line'].split('—',1)[1].split())if'—'in record['type_line']else set()
    def shares_type(self,a,b):
        return bool(self.types(a)&self.types(b))or'Changeling'in self.oracle[self.objects[a]['name']]['keywords']or'Changeling'in self.oracle[self.objects[b]['name']]['keywords']
    def stat(self,r,prop):
        n=int(self.oracle[self.objects[r]['name']][prop])
        for a,target in self.attached.items():
            if self.live(a)and target==r and self.objects[a]['name']=='Holy Strength':n+=1 if prop=='power'else 2
        source_live=self.live('source')and bool(self.attached.get('source'))
        if self.id in(FENCER,INFILTRATOR,NECRO)and source_live and self.objects[r]['player']==self.owner and self.enchanted(r):n+=1
        if self.id==SUSPICION:
            if source_live and self.attached['source']==r:n+=2 if prop=='power'else-1
            if self.crown_active and self.shares_type('host',r):n+=2 if prop=='power'else-1
        if self.id==CAVES and source_live and prop=='toughness'and'Goblin'in self.types(r):n+=2
        if self.id==BANNER and self.live('source')and self.equipped:
            a=self.oracle[self.objects[self.equipped]['name']];b=self.oracle[self.objects[r]['name']]
            n+=int(bool(set(a['colors'])&set(b['colors'])))+int(self.shares_type(self.equipped,r))
        return n
    def pool(self,p,fee=None,*,fund=False):
        if fee is None:fee=self.mana[p]
        for c,n in enumerate(fee):self.emit('set_mana'if fund else'assert_mana',player=p,color=c,value=n)
        if fund:self.mana[p]=list(fee);self.emit('refresh')
    def choices(self):self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
    def settle(self):self.emit('resolve');self.emit('refresh');self.choices();self.emit('assert_stack',value=0)
    def state(self,stack=0):
        self.emit('assert_stack',value=stack)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.pool(p)
            for zone,z in ZONES.items():
                counts=Counter(o['name']for o in self.objects.values()if o['player']==p and o['zone']==zone)
                self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n,c in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=c)
        for r,o in self.objects.items():
            if not self.live(r):continue
            self.emit('require_card',r,prop='in_play',value=1);self.emit('assert_card',r,prop='tapped',value=int(self.tapped[r]))
            if self.creature(r):
                for prop in('power','toughness'):self.emit('assert_card',r,prop=prop,value=self.stat(r,prop))
                self.emit('assert_card',r,prop='damage',value=self.marks.get(r,0))
    def go(self,p):
        assert p==1-self.active and self.mana==[ZERO,ZERO]
        self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('upkeep_step',player=p);self.choices();self.emit('assert_stack',value=0);self.emit('turn',player=p,value=0);self.active=p;self.crown_active=False;self.marks.clear()
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=False
    def cast(self,r,zone='graveyard',target=None):
        p=self.objects[r]['player'];self.pool(p,cost_from_oracle(self.oracle[self.objects[r]['name']]),fund=True)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast',r,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.objects[r]['zone']=zone
    def cast_aura(self,r,target):
        self.cast(r,'battlefield',target);self.attached[r]=target;self.state()
    def attack_block(self,*,first=False):
        self.emit('begin_attackers');self.emit('attack','host',value=1);self.tapped['host']=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        if first:self.emit('block','blocker',other='host',value=1)
        else:self.emit('block','blocker',other='host',value=0);self.emit('block','wall',other='host',value=1)
        self.emit('advance_combat');self.choices();self.emit('assert_card','host',prop='blocked',value=1);self.emit('combat_damage');self.emit('resolve');self.choices()
        if first:self.objects['blocker']['zone']='graveyard'
        else:self.marks['wall']=3
        self.emit('end_combat');self.state()
    def crown(self):
        self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.objects['source']['zone']='graveyard';self.attached['source']=None;self.choices();self.state(stack=1);self.settle();self.crown_active=True;self.state()
        if self.id==AWE:
            self.cast('red1');self.objects['unrelated']['zone']='graveyard';self.state();self.go(self.foe);self.go(self.owner)
            self.cast('red2')
            for r in('host','member','foreign_member'):self.objects[r]['zone']='graveyard'
            self.state()
        else:self.go(self.foe);self.state()
    def caves_spend(self):
        p=self.owner;self.emit('require_can_activate','land',value=1);self.emit('activate','land',value=1);self.tapped['land']=True;self.mana[p][COLORS['R']]=1;self.choices();self.emit('assert_stack',value=0);self.state()
        # Spend the real non-green unit on a generic fee: no pool refill.
        if p==0:self.emit('choose_mana',player=p,color=COLORS['R'])
        self.emit('cast','spender',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.objects['spender']['zone']='battlefield';self.state()
    def run(self):
        p=self.owner;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for q in(0,1):self.pool(q,ZERO,fund=True)
        self.state();self.go(self.foe)
        if self.id in(FENCER,INFILTRATOR):self.cast_aura('foreign_holy','foreign')
        self.go(p)
        if self.id in(FENCER,INFILTRATOR):self.cast_aura('holy','member')
        if self.id==BANNER:
            self.cast('source','battlefield');self.state();self.pool(p,[2,0,0,0,0,0],fund=True);self.emit('require_can_activate','source',value=1);self.emit('choose_target','host',player=p);self.emit('activate','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.state(stack=1);self.settle();self.equipped='host';self.state();return
        self.cast_aura('source','land'if self.id==CAVES else'host')
        if self.id in(FENCER,INFILTRATOR):self.attack_block(first=self.id==FENCER);return
        if self.id==NECRO:
            self.cast('murder',target='host');self.objects['host']['zone']='hand';self.objects['source']['zone']='graveyard';self.attached['source']=None;self.state();return
        if self.id in(AWE,SUSPICION):self.crown();return
        if self.id==CAVES:self.caves_spend();return
        if self.id==EMBLEM:
            self.cast('pinger','battlefield');self.state();self.emit('require_can_activate','pinger',value=1);self.emit('choose_player',player=p,value=self.foe);self.emit('activate','pinger',value=1);self.tapped['pinger']=True;self.choices();self.state(stack=1);self.settle();self.life[self.foe]-=1;self.state()
            self.cast('fresh','battlefield');self.state();self.emit('begin_attackers');self.emit('attack','fresh',value=1);self.tapped['fresh']=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('advance_combat');self.choices();self.emit('assert_card','fresh',prop='blocked',value=0);self.emit('combat_damage');self.emit('resolve');self.choices();self.life[self.foe]-=2;self.emit('end_combat');self.state()

# Additive matrix; every original control dispatches the unmodified Board below.
ControlBoard=Board
MATRIX_GAPS=(
 'Whole Oracle team selection, costs, normal casting, real combat/tap/protection/replacement, removal, actual counterspell and replay are tested through named live objects and paid production callbacks. No engine output sets an expectation.',
 'Crown dead-host LKI while its ability is pending is explicitly held for separate rule-qualified design. Source sacrifice, static versus shared temporary payload, both-player matches, late entrants and actual turn expiry remain real tested actions. No sacrificed-source property is queried.',
 'Goblin Caves non-Mountain/nonbasic land execution for AI is held because the native AI target definition forbids those Oracle-legal choices. Human actual targeted cast and source-specific funded AI admission are separated; no forced illegal selector or AI strategy baseline.',
 'No unsupported protection/haste/legendary/Basic keyword getter is used. Banner legend/controller target queries use actual native activation target mode-1 with funded source; foreign execution is not claimed. No black blocker damage or Crown absent-host LKI scenario is claimed.',
 'Each replay reexecutes actual source history and choices from a real captured initial main-phase snapshot. Pending/source casts and real costs precede effect observations. Fresh creatures get no fabricated aging or sickness setters.')
COMMON=('cast_only','short','countered','source_removed','replay')
SPECIAL={FENCER:('extra_aura','member_aura_removed','foreign_host'),INFILTRATOR:('extra_aura','member_aura_removed','foreign_host'),NECRO:('bare_die','foreign_die','other_enchanted','exile_host','equipment_not_aura'),AWE:('static_red','black_response','late_match'),SUSPICION:('combat_shared','late_match','foreign_host'),EMBLEM:('removed_haste','foreign_host','foreign_fresh'),CAVES:('foreign_mountain','not_mountain','nonbasic_mountain'),BANNER:('legend_boundary','foreign_legend','move_equipment','short_equip')}
MODES={cid:(scene,*COMMON,*SPECIAL[cid])for cid,scene in SCENES.items()}
def variants(shape):
    cid=shape['csvid'];old=list(CONTROL_VARIANTS[cid]);return old+[f'{mode}_{p}'for mode in MODES[cid]for p in(0,1)if f'{mode}_{p}'not in old and not(cid==CAVES and mode in('not_mountain','nonbasic_mountain')and p==1)]
class MatrixBoard(ControlBoard):
    def __init__(self,row,owner,mode,rows,oracle):
        super().__init__(row,owner,mode,rows,oracle);p,q=owner,1-owner
        self.caves_condition=True
        if mode=='source_removed'or mode=='member_aura_removed'or mode=='removed_haste':self.add('remove','Naturalize',p,'hand')
        if mode=='countered':self.add('counter','Counterspell',q,'hand')
        if mode=='extra_aura'or mode=='other_enchanted':self.add('extra','Holy Strength',p,'hand')
        if self.id==NECRO:
            if mode=='exile_host':self.add('exile','Swords to Plowshares',p,'hand')
            if mode=='equipment_not_aura':self.add('equipment','Bonesplitter',p,'hand')
        if self.id==AWE:
            if mode=='black_response':self.add('black','Murder',p,'hand')
            if mode=='late_match':self.add('late','Grizzly Bears',p,'hand')
        if self.id==SUSPICION and mode=='late_match':self.add('late','Grizzly Bears',p,'hand')
        if self.id==EMBLEM and mode=='foreign_host':self.replace('host',zone='hand')
        if self.id==EMBLEM and mode=='foreign_fresh':self.add('foreign_pinger','Prodigal Pyromancer',q,'hand')
        if self.id==CAVES:
            if mode=='foreign_mountain':self.replace('land',player=q)
            if mode=='not_mountain':self.replace('land',name='Island');self.caves_condition=False
            if mode=='nonbasic_mountain':self.replace('land',name='Taiga');self.caves_condition=False
        if self.id==BANNER:
            if mode in('foreign_legend','move_equipment'):self.add('second','Mirri, Cat Warrior',q if mode=='foreign_legend'else p)
    def replace(self,r,*,name=None,player=None,zone=None):
        o=self.objects[r]
        if zone:o['zone']=zone
        if name:o['name']=name
        if player is not None:o['player']=player
        i=next(i for i,c in enumerate(self.setup)if c['ref']==r);self.setup[i]=card(o['name'],r,o['player'],o['zone'])
    def stat(self,r,prop):
        n=super().stat(r,prop)
        if self.id==SUSPICION and self.crown_active and r=='late':n-=2 if prop=='power'else-1
        if self.id==CAVES and not self.caves_condition and self.live('source')and self.attached.get('source')and prop=='toughness'and'Goblin'in self.types(r):n-=2
        if self.live('equipment')and self.equipped==r and self.objects['equipment']['name']=='Bonesplitter'and prop=='power':n+=2
        return n
    def opening(self):
        p=self.owner;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for q in(0,1):self.pool(q,ZERO,fund=True)
        self.state();self.go(self.foe)
        if self.id in(FENCER,INFILTRATOR):self.cast_aura('foreign_holy','foreign')
        self.go(p)
        if self.id in(FENCER,INFILTRATOR):self.cast_aura('holy','member')
    def attach_source(self):
        if self.id==BANNER:
            self.cast('source','battlefield');self.state();self.equip('source','host',2);return
        target='land'if self.id==CAVES else'host'
        if self.mode=='foreign_host'and self.id!=EMBLEM:target='foreign_member'if self.id==SUSPICION else'foreign'
        self.cast_aura('source',target)
    def equip(self,r,target,fee):
        p=self.owner;self.pool(p,[fee,0,0,0,0,0],fund=True);self.emit('require_can_activate',r,value=1);self.emit('choose_target',target,player=p);self.emit('activate',r,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.equipped=target;self.state()
    def kill(self,r):
        self.cast('murder',target=r);self.objects[r]['zone']='graveyard'
        for a,target in self.attached.items():
            if target==r and self.live(a):self.objects[a]['zone']='graveyard'
        if self.objects[r]['player']==self.owner:self.life[self.owner]+=1;self.life[self.foe]-=1
        self.state()
    def return_instead(self,r):
        self.cast('murder',target=r);self.objects[r]['zone']='hand'
        for a,target in self.attached.items():
            if target==r and self.live(a):self.objects[a]['zone']='graveyard'
        self.state()
    def activate_crown(self,response=False):
        self.emit('require_can_activate','source',value=1);self.emit('activate_response'if response else'activate','source',value=1);self.objects['source']['zone']='graveyard';self.attached['source']=None;self.choices()
        if response:self.emit('resolve_response');self.emit('refresh');self.choices();self.emit('assert_stack',value=0)
        else:self.state(stack=1);self.settle()
        self.crown_active=True;self.state()
    def hit(self,r,amount):
        self.emit('begin_attackers');self.emit('attack',r,value=1);self.tapped[r]=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('advance_combat');self.choices();self.emit('assert_card',r,prop='blocked',value=0);self.emit('combat_damage');self.emit('resolve');self.choices();self.life[self.foe]-=amount;self.emit('end_combat');self.state()
    def fresh_actions(self):
        p=self.owner;self.cast('pinger','battlefield');self.state();self.emit('require_can_activate','pinger',value=1);self.emit('choose_player',player=p,value=self.foe);self.emit('activate','pinger',value=1);self.tapped['pinger']=True;self.choices();self.state(stack=1);self.settle();self.life[self.foe]-=1;self.state();self.cast('fresh','battlefield');self.state();self.hit('fresh',2)
    def run(self):
        p,q,mode=self.owner,self.foe,self.mode
        if mode==SCENES[self.id]:return super().run()
        if mode=='replay':
            # Replay the entire real main/history/effect tail twice, never synthesize state.
            super().run();prefix=self.steps[:16];tail=self.steps[16:];self.steps=prefix+[step('capture')]+tail+[step('restore')]+tail;return
        self.opening()
        if mode=='short':
            self.emit('cast','source',value=0);self.choices();self.state();return
        if mode=='countered':
            self.pool(p,cost_from_oracle(self.oracle[self.name]),fund=True)
            if self.id!=BANNER:self.emit('choose_target','land'if self.id==CAVES else'host',player=p)
            self.emit('cast','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p)
            # Counterspell uses the real pending-spell context, not a separate target chooser.
            self.pool(q,cost_from_oracle(self.oracle['Counterspell']),fund=True);self.emit('cast_response','counter',value=1);self.mana[q]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(q);self.emit('resolve_response');self.emit('refresh');self.choices();self.emit('assert_stack',value=0);self.objects['counter']['zone']='graveyard';self.objects['source']['zone']='graveyard';self.state();return
        if self.id==EMBLEM and mode=='foreign_host':
            # Full Oracle says enchant creature YOU control. Isolate the foreign-only
            # source TD before creating a legal own recipient by actual paid cast.
            self.pool(p,cost_from_oracle(self.oracle[self.name]),fund=True);self.emit('require_can_cast','source',value=0);self.emit('cast','source',value=0);self.choices();self.state();self.pool(p,ZERO,fund=True)
            self.cast('host','battlefield');self.state()
        self.attach_source()
        if mode=='cast_only':return
        if mode in('source_removed','removed_haste'):
            self.cast('remove',target='source');self.objects['source']['zone']='graveyard';self.attached['source']=None
            if self.id==BANNER:self.equipped=None
            self.state()
            if mode=='removed_haste':
                self.cast('pinger','battlefield');self.emit('require_can_activate','pinger',value=0);self.cast('fresh','battlefield');self.emit('begin_attackers');self.emit('attack','fresh',value=0);self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.choices();self.emit('end_combat');self.state()
            return
        if mode=='extra_aura':self.cast_aura('extra','host');return
        if mode=='member_aura_removed':self.cast('remove',target='holy');self.objects['holy']['zone']='graveyard';self.attached['holy']=None;self.state();return
        if self.id in(FENCER,INFILTRATOR):return
        if self.id==NECRO:
            if mode=='bare_die':self.kill('bare')
            elif mode=='foreign_die':self.kill('foreign')
            elif mode=='other_enchanted':self.cast_aura('extra','bare');self.return_instead('bare')
            elif mode=='exile_host':
                gain=self.stat('host','power');self.cast('exile',target='host');self.objects['host']['zone']='exile';self.objects['source']['zone']='graveyard';self.attached['source']=None;self.life[p]+=gain;self.state()
            elif mode=='equipment_not_aura':self.cast('equipment','battlefield');self.equip('equipment','bare',1);self.kill('bare')
            return
        if self.id in(AWE,SUSPICION):
            if mode=='static_red':
                self.cast('red1')
                for r in('member','foreign_member','unrelated'):self.objects[r]['zone']='graveyard'
                self.state();return
            if mode=='black_response':
                self.pool(p,cost_from_oracle(self.oracle['Murder']),fund=True);self.emit('choose_target','member',player=p);self.emit('cast','black',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.objects['black']['zone']='graveyard';self.activate_crown(response=True);self.state();self.go(q);self.state();return
            self.activate_crown()
            if mode=='late_match':
                self.cast('late','battlefield');self.state()
                if self.id==AWE:self.cast('red1');self.objects['unrelated']['zone']='graveyard';self.objects['late']['zone']='graveyard';self.state()
            elif mode=='combat_shared':self.hit('host',4)
            self.go(q);self.state();return
        if self.id==EMBLEM:
            if mode=='foreign_fresh':
                self.go(q);self.cast('foreign_pinger','battlefield');self.emit('require_can_activate','foreign_pinger',value=0);self.state();return
            self.fresh_actions();return
        if self.id==CAVES:return
        if self.id==BANNER:
            if mode in('legend_boundary','foreign_legend'):
                self.pool(p,[2,0,0,0,0,0],fund=True)
                self.emit('probe_activation_target','source',other='color_only'if mode=='legend_boundary'else'second',value=0,index=-1)
                self.emit('probe_activation_target','source',other='host',value=1,index=-1);self.choices();self.pool(p,[0]*6,fund=True);self.state()
            elif mode=='short_equip':
                self.pool(p,[1,0,0,0,0,0],fund=True);self.emit('require_can_activate','source',value=0);self.choices();self.pool(p,[0]*6,fund=True);self.state()
            elif mode=='move_equipment':self.equip('source','second',2)
class Board:
    def __new__(cls,row,owner,mode,rows,oracle):
        return(ControlBoard if f'{mode}_{owner}'in CONTROL_VARIANTS[row['csvid']]else MatrixBoard)(row,owner,mode,rows,oracle)
