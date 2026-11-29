"""Pinned combat riders composed with real paid casts and declarations."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import copy,json
from activated_pump_tap_costs_recipes import Board as PaidBoard
from recipes import cost_from_oracle

FAMILY,PREFIX,SEED='combat_trigger_rider_composition','CombatTriggerRiderCompositionRecipe',909
PROFILE=Path(__file__).with_name('data')/'combat_trigger_rider_composition_wave9_profiles.json'
ELITE,WOLVERINE,LIGHTMINE,JARETH,ALPHA,BLADE,WOOLLY,GUARDIAN=1023,8395,10981,6190,15221,15347,8471,12967
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5)
ZONES=('hand','battlefield','library','graveyard','exile');ZERO=(0,)*6
MODES={ELITE:('block_target','other_attacker','target_removed','other_block','source_attack','replay','short_mana'),
 WOLVERINE:('player','creature','walker','decline','unblocked','source_removed','replay','short_mana'),
 LIGHTMINE:('one','two','foe_two','lethal','born_attacking','resting','replay','short_mana'),
 JARETH:('block','source_attack','other_block','protection_black','protection_blue','protection_green','protection_red','protection_white','multiple','short_activation','replay','short_mana'),
 ALPHA:('own_blocked','two_blockers','foe_blocked','grant_trample','scope','expiry','replay','short_mana'),
 BLADE:('colorless_artifact','colorless_nonartifact','colored','mixed','unequipped','reequip','expiry','replay','short_equip','short_mana'),
 WOOLLY:('first_block','three_blocks','other_block','unblocked_then_three','reentered','replay','short_mana'),
 GUARDIAN:('one','two','three','flying','other_block','source_removed','replay','short_mana')}
DEFAULT={ELITE:'block_target',WOLVERINE:'player',LIGHTMINE:'two',JARETH:'block',ALPHA:'grant_trample',BLADE:'colorless_artifact',WOOLLY:'three_blocks',GUARDIAN:'two'}
WITNESSES={'Grizzly Bears','Phyrexian Walker','Ornithopter','Wall of Stone','Armored Cancrix','Hill Giant','Wall of Tanglecord','Silent Skimmer','Darksteel Myr',
 'Unsummon','Shock','Doom Blade','Giant Growth','Swords to Plowshares','Jace Beleren','Brimaz, King of Oreskos','Accorder\'s Shield'}
NATIVE_TOKEN=dict(csvid=18706,power=1,toughness=1,color=32,artifact=0,subtypes=['Cat','Soldier'])
GAPS={c:['Two actual seats and ordinary combat; multiplayer, planeswalker defenders, arbitrary damage division, and precombat priority inside pending native damage are unobserved. Pending damage is checked after a real damage boundary, never certified as an Oracle delay.'] for c in MODES}
GAPS[ELITE]+=['The trigger-only attacking-creature selector has no independent legal-target probe; actual legal target movement and a later departed target are covered without forcing an illegal selection.']
GAPS[WOLVERINE]+=['Optional decline uses the real target selector cancellation contract. No synthetic automatic-trigger identity or category assertion.']
GAPS[WOOLLY]+=['No read-only ice alias is available. Three real blocks, combat prevention and Defender rejection/permission independently test its printed ice lifecycle; no counter fixture or setter.']
GAPS[GUARDIAN]+=['Finite one/two/three additional blocks are tested. Extra attackers are returned after declaration receipts to avoid treating AI damage allocation as a rule.']
GAPS[LIGHTMINE]+=['Runtime Cat Soldier identity is registry/Brimaz-Oracle derived, never fabricated token Oracle or setup. Only declared attackers contribute to the expected amount.']

def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    x=profiles()['sources'].get(r.get('name'))
    if not x or c not in MODES or x['registry']['csvid']!=c or not exact(x['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):raise ValueError('whole pinned normal combat rider required')
    return dict(csvid=c,mana_cost=r['mana_cost'],mechanism={ELITE:'blocking_attacker_damage',WOLVERINE:'blocked_optional_any_target_damage',LIGHTMINE:'declared_attacker_count_damage',JARETH:'blocking_stats_paid_protection',ALPHA:'blocked_team_stats_paid_trample',BLADE:'equip_colorless_block_deathtouch',WOOLLY:'entry_three_ice_block_remove_defender_prevention',GUARDIAN:'flying_any_blocks_per_attacker_stats'}[c])
def variants(s):return [f'{m}_{p}' for m in MODES[s['csvid']] for p in (0,1)]
def spec(d,r):
    x=profiles()['sources'].get(r.get('name'));s=classify(r,x['registry']['csvid']) if x else None
    if not s or d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('whole pinned recipe required')
    v=d.get('variants')
    if type(v) is not list or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses','native_tokens'} or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid'] for x in p['sources'].values()}!=set(MODES):raise ValueError('exact eight-primary scope required')
    for group in ('sources','witnesses'):
        for n,x in p[group].items():
            if not exact(x['oracle'],oracle.get(n)) or not exact(x['registry'],rows.get(n)):raise ValueError('changed pin: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])
    t=p['native_tokens'].get('Cat Soldier',{})
    if set(p['native_tokens'])!={'Cat Soldier'} or not exact(t.get('registry'),rows['Cat Soldier']) or t.get('derived_expectations')!=NATIVE_TOKEN or not exact(t.get('producer_oracle'),oracle['Brimaz, King of Oreskos']):raise ValueError('real producer-derived token pin required')

class Board(PaidBoard):
    def emit(self,op,ref='',other='',prop='',**kw):
        s=dict(op=op)
        if ref:s['ref']=ref
        if other:s['other']=other
        if prop:s['property']=prop
        if 'zone' in kw and isinstance(kw['zone'],int):kw['zone']=ZONES[kw['zone']]
        s.update(kw);self.steps.append(s)
    def build(self):
        p,q,c=self.owner,self.foe,self.id;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.temp={};self.protection=set();self.deathtouch=set();self.trample=set();self.host=None;self.ice=3 if c==WOOLLY else 0
        self.attackers=[];self.blocks={};self.pending=[];self.tokens={};self.loyalty={}
        self.add('ally','Grizzly Bears',p);self.add('guard','Phyrexian Walker',p)
        self.add('enemy','Phyrexian Walker',q)
        if c==ELITE and m in ('other_attacker','target_removed'):self.add('other_enemy','Armored Cancrix',q)
        if c==WOLVERINE and m=='walker':self.add('walker','Jace Beleren',q,HAND)
        if c==LIGHTMINE:
            self.add('host','Armored Cancrix',q if m=='foe_two' else p)
            self.add('second','Grizzly Bears' if m=='lethal' else 'Hill Giant',q if m=='foe_two' else p)
            if m=='born_attacking':self.add('brimaz','Brimaz, King of Oreskos',p,HAND)
            if m=='lethal':self.add('settle','Shock',p,HAND)
        if c==JARETH:
            self.rename('enemy','Armored Cancrix' if m=='block' or self.mode=='replay' else 'Hill Giant')
            for color,n in enumerate(('Doom Blade','Unsummon','Giant Growth','Shock','Swords to Plowshares'),1):self.add(f'probe{color}',n,q,HAND)
        if c==ALPHA:
            self.rename('enemy','Armored Cancrix' if m=='foe_blocked' else 'Grizzly Bears' if m in ('grant_trample','expiry') else 'Wall of Stone')
            self.add('other_enemy','Wall of Stone',q);self.add('later_enemy','Darksteel Myr',q);self.add('artifact',"Accorder's Shield",p)
        if c==BLADE:
            self.rename('enemy','Silent Skimmer' if m=='colorless_nonartifact' else 'Armored Cancrix' if m=='colored' else 'Wall of Tanglecord')
            self.add('other_enemy','Armored Cancrix',q);self.add('second_host','Hill Giant',p)
        if c==WOOLLY:
            self.add('enemy2','Phyrexian Walker',q);self.add('enemy3','Phyrexian Walker',q)
        if c==GUARDIAN:
            if m=='flying':self.rename('enemy','Ornithopter')
            self.add('enemy2','Phyrexian Walker',q);self.add('enemy3','Phyrexian Walker',q)
        # All later spell refs exist in initial setup so early hand receipts are exact.
        if (c==ELITE and m=='target_removed') or (c==GUARDIAN and m in ('two','three')):self.add('bounce0','Unsummon',q,HAND)
        if c==GUARDIAN and m=='three':self.add('bounce1','Unsummon',q,HAND)
        if c==ALPHA and m=='two_blockers':self.add('bounce0','Unsummon',p,HAND)
        if c==BLADE and m=='mixed':self.add('bounce0','Unsummon',q,HAND)
        if (c==WOLVERINE and m=='source_removed') or (c==WOOLLY and m=='reentered') or (c==GUARDIAN and m=='source_removed'):self.add('bounce0','Unsummon',p,HAND)
        for e in self.entities.values():
            if 'power' in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def rename(self,ref,name):
        p,z=self.cards[ref][1:];self.setup=[s for s in self.setup if s[0]!=ref];del self.cards[ref];del self.owners[ref];del self.entities[ref];self.add(ref,name,p,z)
    def cast(self,ref,target=None):
        n,p,z=self.cards[ref];assert z==HAND;due=cost_from_oracle(self.oracle[n]);self.fund(p,due)
        if isinstance(target,int):self.emit('choose_player',player=p,value=target)
        elif target:self.emit('choose_target',target,player=p)
        self.emit('cast',ref,value=1);self.pools[p]=[a-b for a,b in zip(self.pools[p],due)];self.observe_mana();self.resolve()
        self.move(ref,FIELD if any(k in self.oracle[n]['type_line'] for k in ('Creature','Artifact','Enchantment','Planeswalker')) else GRAVE)
        if 'Creature' in self.oracle[n]['type_line']:self.entities[ref]['sick']=1
        if 'Planeswalker' in self.oracle[n]['type_line']:self.loyalty[ref]=int(self.oracle[n]['loyalty'])
    def start(self):
        self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.mode=='short_mana':
            pool=list(cost_from_oracle(self.oracle[self.name]));i=next(i for i,n in enumerate(pool) if n);pool[i]-=1
            self.fund(self.owner,pool);self.emit('cast','source',value=0);self.state();return False
        self.cast('source');self.state();return True
    def stats(self,r):
        a,b=self.base[r];x,y=self.temp.get(r,(0,0));n=int(self.host==r and self.cards['source'][2]==FIELD and self.cards[r][2]==FIELD)
        return a+x+n,b+y+n
    def pump(self,r,a,b):
        x,y=self.temp.get(r,(0,0));self.temp[r]=(x+a,y+b)
    def state(self):
        self.emit('assert_stack',value=0);self.observe_mana();pending={r for r,n in self.pending}
        for p in (0,1):
            if p not in pending:self.emit('assert_life',player=p,value=self.life[p])
            for z in range(5):
                counts=Counter(n for n,s,zone in self.cards.values() if s==p and zone==z)
                self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n,count in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=count)
        for r,e in self.entities.items():
            if self.cards[r][2]!=FIELD:continue
            self.at(r,'in_play',1)
            if 'power' in e:
                a,b=self.stats(r);self.at(r,'power',a);self.at(r,'toughness',b)
            for prop in ('tapped','sick','damage'):
                if prop in e and not(prop=='damage' and r in pending):self.at(r,prop,e[prop])
            if r in self.loyalty and r not in pending:self.emit('assert_counter',r,counter_kind='loyalty',value=self.loyalty[r])
        for r in self.tokens:
            if self.cards[r][2]==FIELD:
                self.at(r,'csvid',NATIVE_TOKEN['csvid'])
                for prop,n in [('token',1),('color',32),('artifact',0),('subtype_Cat',1),('subtype_Soldier',1)]:self.emit('assert_matching_permanents',player=self.owner,index=NATIVE_TOKEN['csvid'],prop=prop,value=n)
    def clean_model(self):
        self.temp={};self.protection=set();self.deathtouch=set();self.trample=set()
        for e in self.entities.values():
            if 'damage' in e:e['damage']=0
    def clean(self):self.emit('cleanup');self.emit('refresh');self.clean_model();self.state()
    def visit(self,p):
        assert p!=self.active and not self.pending;self.advance();self.clean_model();self.emit('untap_step',player=p)
        for r,(n,s,z) in self.cards.items():
            if s==p and z==FIELD:self.entities[r]['tapped']=0
        self.emit('turn',player=p,value=0);self.state()
    def mature(self):self.visit(self.foe);self.visit(self.owner)
    def damage(self,r,n,*,source=None,deathtouch=False):
        if isinstance(r,int):self.life[r]-=n;return
        if self.cards[r][2]!=FIELD:return
        if r=='source' and source and self.protection:
            colors=self.oracle[self.cards[source][0]].get('colors',[])
            if any(x in self.protection for x in colors):return
        if r in self.loyalty:self.loyalty[r]-=n;return
        e=self.entities[r];e['damage']=e.get('damage',0)+max(0,n)
        if (e['damage']>=self.stats(r)[1] or n>0 and deathtouch) and self.cards[r][0]!='Darksteel Myr':self.move(r,GRAVE)
    def settle(self):
        for r,n in self.pending:self.damage(r,n)
        self.pending=[]
    def bounce(self,ref,target):
        self.cast(ref,target);self.move(target,HAND)
        if target==self.host:self.host=None
        self.state()
    def attack(self,refs,rejected=()):
        self.attackers=list(refs);self.blocks={};self.emit('begin_attackers')
        for r in rejected:self.emit('attack',r,value=0)
        for r in refs:
            self.emit('attack',r,value=1);self.entities[r]['tapped']=int(self.cards[r][0]!='Brimaz, King of Oreskos' and r not in self.tokens)
        self.emit('finish_attackers');self.resolve()
        if self.id==LIGHTMINE:
            self.pending.extend((r,len(refs)) for r in refs)
            if 'brimaz' in refs:
                r='cat';self.cards[r]=['Cat Soldier',self.owner,FIELD];self.owners[r]=self.owner;self.tokens[r]=True
                self.entities[r]=dict(power=1,toughness=1,tapped=0,damage=0);self.base[r]=(1,1);self.attackers.append(r)
                self.emit('bind_permanent_copy',r,player=self.owner,value=18706,index=0);self.at(r,'attacking',1)
            if self.scene=='lethal':
                # A real damage spell closes the native queued-damage window
                # before any lethal zone receipt is taken.
                self.cast('settle','host');self.settle();self.damage('host',2)
        for r in self.attackers:self.at(r,'attacking',1)
        self.state()
    def block(self,assignments=(),*,target=None,decline=False):
        self.emit('begin_blockers')
        for b,a in assignments:self.emit('block',b,other=a,value=1);self.blocks.setdefault(a,[]).append(b)
        active_source='source' in self.attackers and bool(self.blocks.get('source'))
        source_blocks=any('source' in bs for bs in self.blocks.values())
        trigger=(self.id==ELITE and source_blocks) or (self.id==WOLVERINE and active_source)
        if trigger:
            if decline:self.emit('choose_optional_target','enemy',player=self.owner)
            elif isinstance(target,int):self.emit('choose_player',player=self.owner,value=target)
            else:self.emit('choose_target',target or 'enemy',player=self.owner)
        self.emit('advance_combat');self.resolve()
        if trigger:
            if decline:self.emit('assert_forced_target_choices',value=0)
            else:self.pending.append((self.foe if target is None and self.id==WOLVERINE else 'enemy' if target is None else target,1))
        if self.id==JARETH and source_blocks:self.pump('source',7,7)
        if self.id==ALPHA:
            for a in self.blocks:
                if self.cards[a][1]==self.owner:self.pump(a,1,1)
        if self.id==BLADE and self.host in self.blocks:
            if any(not self.oracle[self.cards[b][0]].get('colors') for b in self.blocks[self.host]):self.deathtouch.add(self.host)
        if self.id==WOOLLY and source_blocks:self.ice=max(0,self.ice-1)
        if self.id==GUARDIAN and source_blocks:
            n=sum('source' in bs for bs in self.blocks.values());self.pump('source',n,n);self.at('source','blocking_count',n)
        for a in self.attackers:self.at(a,'blocked',int(a in self.blocks))
        self.state()
    def finish(self):
        self.emit('combat_damage');self.settle()
        # Every remaining damage group has one live recipient. Any additional
        # attackers/blockers have been legally returned after trigger receipts.
        hits=[]
        for a in self.attackers:
            if self.cards[a][2]!=FIELD:continue
            ap=max(0,self.stats(a)[0]);bs=[b for b in self.blocks.get(a,[]) if self.cards[b][2]==FIELD]
            if a not in self.blocks:hits.append((1-self.active,ap,a,False));continue
            if not bs:
                if a in self.trample:hits.append((1-self.active,ap,a,False))
                continue
            assert len(bs)==1
            b=bs[0];bp=max(0,self.stats(b)[0]);out=0 if b=='source' and self.id==WOOLLY and self.ice else bp
            hits.append((a,out,b,b in self.deathtouch))
            if a in self.trample:
                lethal=max(0,self.stats(b)[1]-self.entities[b].get('damage',0));assign=min(ap,lethal);hits.extend(((b,assign,a,a in self.deathtouch),(1-self.active,ap-assign,a,False)))
            else:hits.append((b,ap,a,a in self.deathtouch))
        for r,n,s,dt in hits:self.damage(r,n,source=s,deathtouch=dt)
        self.emit('refresh');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.state()
        self.emit('end_combat');self.resolve();self.state()
    def ability(self,cost,target=None,*,color=None,equip=False):
        p=self.owner;self.fund(p,cost);self.emit('require_can_activate','source',value=1)
        if color:self.emit('choose_color',player=p,value=color)
        if target:self.emit('choose_target',target,player=p)
        self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve()
        if equip:self.host=target
        elif color:self.protection.add(('B','U','G','R','W')[color-1])
        elif self.id==ALPHA:self.trample.add(target)
        self.state()
    def probes(self,protected=()):
        for i in range(1,6):self.emit('can_target_creature',f'probe{i}',other='source',value=int(i not in protected))
    def elite(self):
        m=self.scene
        if m=='source_attack':self.mature();self.attack(['source']);self.block();self.finish();return
        self.visit(self.foe);attackers=['enemy']+(['other_enemy'] if 'other_enemy' in self.cards else []);self.attack(attackers)
        self.block([('guard' if m=='other_block' else 'source','enemy')],target='other_enemy' if 'other_enemy' in self.cards else 'enemy')
        if m=='target_removed':self.bounce('bounce0','other_enemy')
        self.finish();self.clean()
    def wolverine(self):
        m=self.scene
        self.visit(self.foe)
        if m=='walker':self.cast('walker');self.state()
        self.visit(self.owner);self.attack(['source'])
        self.block([] if m=='unblocked' else [('enemy','source')],target='enemy' if m=='creature' else 'walker' if m=='walker' else self.foe,decline=m=='decline')
        if m=='source_removed':self.bounce('bounce0','source')
        self.finish();self.clean()
    def lightmine(self):
        m=self.scene
        if m=='born_attacking':self.cast('brimaz');self.mature();refs=['brimaz']
        elif m=='foe_two':self.visit(self.foe);refs=['host','second']
        else:refs=['host'] if m=='one' else ['host','second']
        self.attack(refs)
        self.block();self.finish();self.clean()
    def jareth(self):
        m=self.scene
        if m.startswith('protection_') or m in ('multiple','short_activation'):
            if m=='short_activation':self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.probes();return
            chosen=[4,2] if m=='multiple' else [dict(black=1,blue=2,green=3,red=4,white=5)[m[11:]]]
            if m=='protection_red':self.visit(self.foe)
            for i in chosen:self.ability((0,0,0,0,0,1),color=i)
            self.probes(chosen)
            if m=='protection_red':self.attack(['enemy']);self.block([('source','enemy')]);self.finish()
            self.clean();self.probes();return
        if m=='source_attack':self.mature();self.attack(['source']);self.block()
        else:self.visit(self.foe);self.attack(['enemy']);self.block([('guard' if m=='other_block' else 'source','enemy')])
        self.finish();self.clean()
    def alpha(self):
        m=self.scene
        if m=='scope':
            self.fund(self.owner,(1,0,0,1,0,0))
            for r,n in [('ally',1),('enemy',0),('artifact',0)]:self.emit('probe_activation_target','source',other=r,index=-1,value=n)
            self.fund(self.owner,ZERO);return
        if m=='foe_blocked':self.visit(self.foe);self.attack(['enemy']);self.block([('guard','enemy')]);self.finish();self.clean();return
        if m in ('grant_trample','expiry'):self.ability((1,0,0,1,0,0),'ally')
        self.attack(['ally']);self.block([('enemy','ally')]+([('other_enemy','ally')] if m=='two_blockers' else []))
        if m=='two_blockers':self.bounce('bounce0','other_enemy')
        self.finish();self.clean()
        if m=='expiry':self.mature();self.attack(['ally']);self.block([('later_enemy','ally')]);self.finish();self.clean()
    def blade(self):
        m=self.scene
        if m=='short_equip':self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);return
        if m!='unequipped':self.ability((2,0,0,0,0,0),'ally',equip=True)
        host='ally'
        if m=='reequip':self.ability((2,0,0,0,0,0),'second_host',equip=True);host='second_host'
        self.attack([host]);self.block([('enemy',host)]+([('other_enemy',host)] if m=='mixed' else []))
        if m=='mixed':self.bounce('bounce0','enemy')
        self.finish();self.clean()
        if m=='expiry':self.mature();self.attack(['ally']);self.block([('other_enemy','ally')]);self.finish();self.clean()
    def woolly(self):
        m=self.scene;self.mature()
        self.attack([],rejected=['source']);self.block();self.finish()
        if m=='other_block':self.visit(self.foe);self.attack(['enemy']);self.block([('guard','enemy')]);self.finish();return
        if m=='unblocked_then_three':self.visit(self.foe);self.attack(['enemy']);self.block();self.finish();self.visit(self.owner)
        count=1 if m in ('first_block','reentered') else 3
        for i in range(count):
            self.visit(self.foe);r=('enemy','enemy2','enemy3')[i];self.attack([r]);self.block([('source',r)]);self.finish()
            self.visit(self.owner)
            if i<2:self.attack([],rejected=['source']);self.block();self.finish()
        if m=='reentered':
            self.bounce('bounce0','source');self.emit('bind_hand','source',player=self.owner,value=WOOLLY);self.cast('source');self.ice=3;self.mature()
            for r in ('enemy2','enemy3'):
                self.visit(self.foe);self.attack([r]);self.block([('source',r)]);self.finish();self.visit(self.owner)
            self.attack([],rejected=['source']);self.block();self.finish()
        elif count==3:self.attack(['source']);self.block();self.finish()
        self.clean()
    def guardian(self):
        m=self.scene;self.visit(self.foe);refs=['enemy']+(['enemy2'] if m in ('two','three') else [])+(['enemy3'] if m=='three' else [])
        self.attack(refs);self.block([('guard' if m=='other_block' else 'source',r) for r in refs])
        if m=='source_removed':self.bounce('bounce0','source')
        elif len(refs)>1:
            for i,r in enumerate(refs[1:]):self.bounce(f'bounce{i}',r)
        self.finish();self.clean()
    def run(self):
        if not self.start():return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        {ELITE:self.elite,WOLVERINE:self.wolverine,LIGHTMINE:self.lightmine,JARETH:self.jareth,ALPHA:self.alpha,BLADE:self.blade,WOOLLY:self.woolly,GUARDIAN:self.guardian}[self.id]()
        self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};result=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run();setup=[]
        for r,who,z,i,f in b.setup:
            assert f==0;setup.append(dict(ref=r,name=names[i],player=who,zone=ZONES[z]))
        result.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=SEED,setup=setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return result

# Additive followers. The calibrated pilot renderer is retained byte-for-byte.
PilotBoard, pilot_classify = Board, classify
PILOT_MODES=copy.deepcopy(MODES)
SHARK,SLUG,MANTLE,FOLIAGE,KARN,ZHANG,MACH,AETHER,ANTHEM,ZUR,ASH,WURM,SAPLING,SOVEREIGNS,KAALIA,STAKE,KROND,NEFAROX,ALESHA,KOLAGHAN,ULAMOG,GORE=327,328,1776,2402,3813,4294,4314,8021,8165,8473,9451,9723,9862,10350,11756,12126,12527,12596,14508,14577,15473,18932
FOLLOW_MODES={SHARK:('damaged_blocker','clean_blocker','blocking_damaged','no_enemy_island','no_own_island','lose_island','replay'),
 SLUG:('paid_attack','unfunded_attack','paid_block','unfunded_block','unblocked','replay','short_mana'),
 MANTLE:('damage','decline','blocked','foreign_host','replay','short_mana'),
 FOLIAGE:('ground','flying','flanking','own_attack','replay','short_mana'),
 KARN:('blocked','blocking','unblocked','animate_own','animate_foreign','animate_zero','scope','replay','short_mana'),
 ZHANG:('alone','group','other_attack','horsemanship','replay','short_mana'),
 MACH:('alone','group_horse','group_ground','other_attack','replay','short_mana'),
 AETHER:('replace','return_only','decline','unblocked','other_block','replay','short_mana'),
 ANTHEM:('nonempty','hellbent','group','foe_attack','burn','replay','short_mana'),
 ZUR:('search','decline','other_attack','flying','replay','short_mana'),
 ASH:('blocked','self_trample','champion_treefolk','no_support','source_return','replay','short_mana'),
 WURM:('attacking','blocking','remove_counters','other_hits','replay','short_mana'),
 SAPLING:('creature','noncreature','empty','indestructible','replay','short_mana'),
 SOVEREIGNS:('ally_alone','source_alone','group','decline','replay','short_mana'),
 KAALIA:('angel','demon','dragon','wrong_type','other_attack','flying','replay','short_mana'),
 STAKE:('attacking_vampire','blocking_vampire','regeneration','nonvampire','unequipped','replay','short_mana'),
 KROND:('enchanted_creature','enchanted_artifact','not_enchanted','other_attack','flying','replay','short_mana'),
 NEFAROX:('source_alone','ally_alone','group','flying','replay','short_mana'),
 ALESHA:('black','white','mixed','wrong_power','opponent_grave','first_strike','replay','short_mana'),
 KOLAGHAN:('one_dragon','two_dragons','nondragon','dash','normal_fresh','flying','replay','short_mana'),
 ULAMOG:('twenty','short_deck','empty_deck','other_attack','indestructible','replay','short_mana'),
 GORE:('power_four_cost','low_power_cost','opponent_cost','colored_floor','trample','team','replay','short_mana')}
MODES.update(FOLLOW_MODES)
DEFAULT.update({c:v[0] for c,v in FOLLOW_MODES.items()})
FOLLOW_WITNESSES={'Island','Swamp','Forest','Plains','Eye of Nowhere','Barony Vampire','Wrap in Vigor','Wei Strike Force','Redwood Treefolk','Viashino Warrior',
 'Benalish Cavalry','Suntail Hawk','Serra Angel','Rakshasa Deathdealer','Volcanic Dragon','Holy Strength','Seal of Cleansing','Fervor',
 'Gilded Lotus','Stampeding Rhino','Air Elemental','Lightning Bolt','Naturalize','Counterspell'}
WITNESSES |= FOLLOW_WITNESSES
for c in FOLLOW_MODES:GAPS[c]=['Actual two-player ordinary combat, paid source/action and full pinned Oracle. Multiplayer/Commander targeting and deck-construction rules are outside this fixture. No synthetic counters, history or callbacks.']
GAPS[AETHER]+=['The native post-block MAY action is executed through its actual activation response proxy; automatic trigger identity/category/response classification is not independently observed or treated as an unprinted activated ability.']
GAPS[ZUR]+=['Printed optional whole-search decline is human-seat0 only; no forced AI refusal. Search offers are observed through real selected movement, retained invalid cards and shuffle, not an unsupported hidden-selector legality observer.']
GAPS[SOVEREIGNS]+=['Only enchant-creature Aura fixtures are automatically enrolled. Broader attachment legality/foreign hidden cards remain unobserved; real Holy Strength attachment is proved by target-specific P/T and departure. Whole-action decline is human-only.']
GAPS[KAALIA]+=['Angel/Demon/Dragon and wrong-type hand controls use real hand selection. Optional AI strategy is not a rules expectation; human whole-action decline is not forced.']
GAPS[SLUG]+=['Funded actual automatic payment and unfunded fallback are exercised; optional cancellation of the legacy automatic charge is not synthesized.']
GAPS[ANTHEM]+=['Queued native damage is checked only after real combat/damage settlement; no Oracle timing claim is made from an early native pending window.']
GAPS[KARN]+=['Temporary creature type is proved with real creature-target eligibility and exact mana-value P/T; no dynamic identity setter or extra card home.']
GAPS[WURM]+=['Persistent -1/-1 counters come only from actual opposing combat damage with granted wither. Cleanup and later opponent contact independently test their persistence/removal.']

def classify(r,c):
    if c in PILOT_MODES:return pilot_classify(r,c)
    x=profiles()['sources'].get(r.get('name'))
    if c not in FOLLOW_MODES or not x or x['registry']['csvid']!=c or not exact(x['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):raise ValueError('whole pinned normal follower required')
    return dict(csvid=c,mana_cost=r['mana_cost'],mechanism={SHARK:'islandhome_damaged_contact_trample',SLUG:'paid_or_opposing_first_strike',MANTLE:'unblocked_optional_redirect',FOLIAGE:'opposing_attack_flying_flanking',KARN:'contact_stats_artifact_animation',ZHANG:'horsemanship_other_team_pump',MACH:'horsemanship_alone_unblockable',AETHER:'block_owner_return_hand_replacement',ANTHEM:'own_attack_pump_self_damage_hellbent',ZUR:'flying_optional_enchantment_search',ASH:'champion_blocked_toughness_trample',WURM:'contact_grants_wither_remove_on_opponent_damage',SAPLING:'indestructible_attack_reveal_creature_life',SOVEREIGNS:'exalted_optional_aura_attach_search',KAALIA:'flying_typed_hand_attacking_entry',STAKE:'equip_vampire_bury',KROND:'flying_vigilance_enchanted_attack_exile',NEFAROX:'flying_exalted_source_alone_sacrifice',ALESHA:'first_strike_hybrid_power_reanimation',KOLAGHAN:'flying_dragon_count_pump_dash',ULAMOG:'cast_two_exile_indestructible_attack_twenty',GORE:'power_cost_reduction_attack_trample_team'}[c])

def variants(s):return [f'{m}_{p}' for m in MODES[s['csvid']] for p in (0,1) if not(s['csvid'] in (ZUR,SOVEREIGNS) and m=='decline' and p==1)]

class FollowBoard(PilotBoard):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.temp={};self.static={};self.minus={};self.protection=set();self.deathtouch=set();self.trample=set();self.first=set();self.wither=set();self.prevent=set();self.host=None;self.ice=0
        self.attackers=[];self.blocks={};self.pending=[];self.tokens={};self.loyalty={};self.shuffles=0;self.attached=None;self.animated=set()
        self.add('ally','Grizzly Bears',p);self.add('guard','Phyrexian Walker',p);self.add('enemy','Armored Cancrix',q)
        if c==SHARK:
            if m!='no_own_island':self.add('own_island','Island',p)
            self.add('foe_land','Swamp' if m=='no_enemy_island' else 'Island',q)
            if m in ('damaged_blocker','blocking_damaged'):self.add('mark','Shock',p,HAND)
            if m=='lose_island':self.add('remove_land','Eye of Nowhere',p,HAND)
        if c==SLUG:self.rename('enemy','Grizzly Bears')
        if c==MANTLE:
            self.add('host','Grizzly Bears',q if m=='foreign_host' else p)
        if c==FOLIAGE:
            self.rename('enemy','Suntail Hawk' if m=='flying' else 'Benalish Cavalry' if m=='flanking' else 'Armored Cancrix')
            if m=='flanking':self.rename('guard','Grizzly Bears')
        if c==KARN:
            self.add('artifact','Accorder\'s Shield' if m in ('animate_zero','short_mana') else 'Gilded Lotus',q if m=='animate_foreign' else p)
            self.add('creature_artifact','Ornithopter',p);self.add('probe','Giant Growth',p,HAND)
        if c in (ZHANG,MACH):self.rename('enemy','Wei Strike Force' if m in ('horsemanship','group_horse') or c==MACH and m=='alone' else 'Armored Cancrix')
        if c==AETHER:self.add('replacement','Grizzly Bears',p,HAND)
        if c==ANTHEM:
            if m=='nonempty':self.add('hold','Hill Giant',p,HAND)
            if m=='burn':self.add('burn','Shock',p,HAND)
        if c in (ZUR,SOVEREIGNS):
            self.add('found','Seal of Cleansing' if c==ZUR else 'Holy Strength',p,LIBRARY)
            self.add('invalid_type','Grizzly Bears',p,LIBRARY);self.add('invalid_predicate','Lightmine Field' if c==ZUR else 'Fervor',p,LIBRARY)
        if c==ASH:
            if m=='no_support':
                for r in ('ally','guard'):
                    self.setup=[s for s in self.setup if s[0]!=r];del self.cards[r];del self.owners[r];del self.entities[r]
            if m!='no_support':self.add('champion','Redwood Treefolk' if m=='champion_treefolk' else 'Viashino Warrior',p)
            self.rename('enemy','Grizzly Bears')
            if m=='source_return':self.add('bounce','Unsummon',p,HAND)
        if c==WURM:self.rename('enemy','Armored Cancrix')
        if c==SAPLING:
            if m!='empty':self.add('top','Forest' if m=='noncreature' else 'Armored Cancrix',p,LIBRARY)
            if m=='indestructible':self.add('burn','Lightning Bolt',q,HAND);self.add('burn2','Lightning Bolt',q,HAND)
        if c==KAALIA:self.add('found','Rakshasa Deathdealer' if m=='demon' else 'Volcanic Dragon' if m=='dragon' else 'Grizzly Bears' if m=='wrong_type' else 'Serra Angel',p,HAND)
        if c==STAKE:
            self.rename('enemy','Armored Cancrix' if m=='nonvampire' else 'Barony Vampire')
            if m=='regeneration':self.add('shield','Wrap in Vigor',q,HAND)
        if c==KROND:
            if m not in ('not_enchanted','other_attack'):self.add('aura','Holy Strength',p,HAND)
            self.add('exile_artifact',"Accorder's Shield",q)
        if c==ALESHA:
            self.first.add('source');self.add('found','Hill Giant' if m=='wrong_power' else 'Armored Cancrix' if m=='mixed' else 'Grizzly Bears',q if m=='opponent_grave' else p,GRAVE)
            self.add('invalid_power','Hill Giant',p,GRAVE);self.rename('enemy','Grizzly Bears')
        if c==KOLAGHAN:
            self.add('dragon','Volcanic Dragon',p)
        if c==ULAMOG:
            self.add('exile_artifact',"Accorder's Shield",q)
            for i in range(0 if m=='empty_deck' else 3 if m=='short_deck' else 23):self.add(f'deck{i}',('Forest','Island','Swamp')[i%3],q,LIBRARY)
        if c==GORE:
            self.add('high','Air Elemental' if m=='colored_floor' else 'Stampeding Rhino',q if m=='opponent_cost' else p,HAND)
            self.add('low','Hill Giant',p,HAND)
            if m=='trample':self.rename('enemy','Phyrexian Walker')
        for e in self.entities.values():
            if 'power' in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def cost(self,r):
        if r=='source' and self.id==SAPLING:return (3,2,0,0,0,0)
        return cost_from_oracle(self.oracle[self.cards[r][0]])
    def stats(self,r):
        a,b=self.base[r];x,y=self.temp.get(r,(0,0));u,v=self.static.get(r,(0,0));n=self.minus.get(r,0)
        if self.host==r and self.cards['source'][2]==FIELD:a+=1
        return a+x+u-n,b+y+v-n
    def state(self):
        super().state()
        for r,n in self.minus.items():
            if self.cards[r][2]==FIELD:self.emit('assert_counter',r,counter_kind='minus1',value=n)
        for r in self.animated:
            if self.cards[r][2]==FIELD:self.emit('can_target_creature','probe',other=r,value=1)
        if self.id==ULAMOG:
            refs=[r for r in self.cards if r.startswith('deck') and self.cards[r][2]==LIBRARY]
            for i,r in enumerate(refs):self.emit('assert_zone_card',player=self.foe,zone=LIBRARY,index=i,value=self.rows[self.cards[r][0]]['csvid'])
    def clean_model(self):
        super().clean_model();self.first={'source'} if self.id==ALESHA else set();self.wither=set();self.prevent=set()
        for r in self.animated:self.base[r]=(None,None);self.entities[r].pop('power',None);self.entities[r].pop('toughness',None)
        self.animated=set()
    def clean(self):
        self.emit('cleanup');self.emit('refresh');self.clean_model()
        if self.id==KOLAGHAN and self.scene=='dash' and self.cards['source'][2]==FIELD:self.move('source',HAND)
        self.state()
    def cast(self,r,target=None,*,due=None):
        n,p,z=self.cards[r];assert z==HAND;fee=list(self.cost(r) if due is None else due);self.fund(p,fee)
        if r=='source' and self.id==KOLAGHAN:self.emit('choose_dialog',player=p,value=0 if self.scene=='dash' else 1)
        if r=='source' and self.id==ASH and self.scene!='no_support':self.emit('choose_target','champion',player=p)
        if r=='source' and self.id==ULAMOG:
            self.emit('choose_target','enemy',player=p);self.emit('choose_target','exile_artifact',player=p)
        if isinstance(target,int):self.emit('choose_player',player=p,value=target)
        elif target:self.emit('choose_target',target,player=p)
        self.emit('cast',r,value=1);self.pools[p]=list(ZERO);self.observe_mana();self.resolve()
        permanent=any(k in self.oracle[n]['type_line'] for k in ('Creature','Artifact','Enchantment','Planeswalker'));self.move(r,FIELD if permanent else GRAVE)
        if 'Creature' in self.oracle[n]['type_line']:self.entities[r]['sick']=int('Haste' not in self.oracle[n].get('keywords',[]) and not(r=='source' and self.id==KOLAGHAN and self.scene=='dash'))
        if r=='source' and self.id==ASH:
            if self.scene=='no_support':self.move(r,GRAVE)
            else:self.move('champion',EXILE)
        if r=='source' and self.id==ULAMOG:self.move('enemy',EXILE);self.move('exile_artifact',EXILE)
        if r=='source' and self.id==SHARK and self.scene=='no_own_island':self.move('source',GRAVE)
        if r=='aura':self.static['source']=(1,2);self.attached='source'
    def start(self):
        self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.mode=='short_mana':
            pool=list(self.cost('source'));i=next(i for i,n in enumerate(pool) if n);pool[i]-=1;self.fund(self.owner,pool);self.emit('cast','source',value=0);self.state();return False
        self.cast('source','host' if self.id==MANTLE else None);self.state()
        if self.cards['source'][2]!=FIELD:return False
        if self.id==KROND and 'aura' in self.cards:self.cast('aura','source');self.state()
        return True
    def optional_trigger(self):
        if self.owner==0:self.emit('choose_trigger_source','source',player=0)
    def put_attacking(self,r):
        ordinal=sum(s==self.owner and z==FIELD and n==self.cards[r][0] for x,(n,s,z) in self.cards.items() if x!=r)
        self.move(r,FIELD);self.entities[r].update(tapped=1,sick=int('Haste' not in self.oracle[self.cards[r][0]].get('keywords',[])),damage=0);self.attackers.append(r)
        if ordinal:self.emit('bind_permanent_copy',r,player=self.owner,value=self.rows[self.cards[r][0]]['csvid'],index=ordinal)
        else:self.emit('bind_permanent',r,player=self.owner,value=self.rows[self.cards[r][0]]['csvid'])
        self.at(r,'attacking',1)
    def attack(self,refs,rejected=()):
        c,m,p,q=self.id,self.scene,self.owner,self.foe;self.attackers=list(refs);self.blocks={};self.emit('begin_attackers')
        for r in rejected:self.emit('attack',r,value=0)
        for r in refs:
            self.emit('attack',r,value=1);self.entities[r]['tapped']=int(not(r=='source' and c==KROND) and self.cards[r][0]!='Serra Angel')
        source='source' in refs;own=self.active==p;single=len(refs)==1
        search=c in (ZUR,SOVEREIGNS) and own and (source if c==ZUR else single) and m!='decline'
        kaalia=c==KAALIA and source and m!='wrong_type'
        alesha=c==ALESHA and source and m not in ('wrong_power','opponent_grave','first_strike')
        if search:
            if c==ZUR:self.optional_trigger()
            elif p==0:self.emit('choose_dialog',player=p,value=0)
            self.emit('choose_zone_card',player=p,value=self.rows[self.cards['found'][0]]['csvid'])
        if c==SOVEREIGNS and own and single and m=='decline' and p==0:self.emit('choose_dialog',player=p,value=1)
        if kaalia:self.optional_trigger();self.emit('choose_zone_card',player=p,value=self.rows[self.cards['found'][0]]['csvid'])
        if alesha:
            self.optional_trigger();self.fund(p,(0,0 if m=='white' else 1 if m=='mixed' else 2,0,0,0,2 if m=='white' else 1 if m=='mixed' else 0));self.emit('choose_zone_card',player=p,value=self.rows[self.cards['found'][0]]['csvid'])
        if c==KROND and source and self.attached:self.emit('choose_target','exile_artifact' if m in ('enchanted_artifact','flying') else 'enemy',player=p)
        if c==NEFAROX and source and single and q==0:self.emit('choose_target','enemy',player=q)
        if c==SAPLING and source and 'top' in self.cards and p==0:self.emit('choose_dialog',player=p,value=0)
        self.emit('finish_attackers');self.resolve()
        if c==ZHANG and source:
            for r,(_,who,z) in self.cards.items():
                if who==p and z==FIELD and r!='source' and 'power' in self.entities[r]:self.pump(r,1,0)
        if c in (SOVEREIGNS,NEFAROX) and own and single:self.pump(refs[0],1,1)
        if search:
            self.move('found',FIELD);self.emit('bind_permanent','found',player=p,value=self.rows[self.cards['found'][0]]['csvid']);self.shuffles+=1
            if c==SOVEREIGNS:self.static[refs[0]]=(1,2);self.attached=refs[0]
            self.emit('assert_shuffle_count',player=p,value=self.shuffles)
        if kaalia or alesha:
            self.put_attacking('found')
            if alesha:self.pools[p]=list(ZERO);self.observe_mana()
        if c==KROND and source and self.attached:self.move('exile_artifact' if m in ('enchanted_artifact','flying') else 'enemy',EXILE)
        if c==NEFAROX and source and single:self.move('enemy',GRAVE)
        if c==SAPLING and source and 'top' in self.cards and 'Creature' in self.oracle[self.cards['top'][0]]['type_line']:
            r=self.oracle[self.cards['top'][0]];self.life[p]+=int(r['toughness'])-int(r['power']);self.move('top',HAND)
        if c==ULAMOG and source:
            refs_deck=[r for r in self.cards if r.startswith('deck') and self.cards[r][2]==LIBRARY]
            for r in refs_deck[:20]:self.move(r,EXILE)
        if c==GORE and source:
            for r,(_,who,z) in self.cards.items():
                if who==p and z==FIELD and 'power' in self.entities[r] and self.stats(r)[0]>=4:self.pump(r,1,1);self.trample.add(r)
        if c==KOLAGHAN and own:
            n=sum('Dragon' in self.oracle[self.cards[r][0]]['type_line'] for r in refs)
            for r,(_,who,z) in self.cards.items():
                if who==p and z==FIELD and 'power' in self.entities[r]:self.pump(r,n,0)
        if c==ANTHEM and own:
            for r in refs:self.pump(r,2,0);self.pending.append((p,1))
        if c==FOLIAGE and not own:
            for r in refs:
                if 'Flying' not in self.oracle[self.cards[r][0]].get('keywords',[]):self.pending.append((r,1))
        self.state()
    def block(self,assignments=(),rejected=()):
        c,m,p=self.id,self.scene,self.owner;self.emit('begin_blockers')
        for b,a in rejected:self.emit('block',b,other=a,value=0)
        for b,a in assignments:self.emit('block',b,other=a,value=1);self.blocks.setdefault(a,[]).append(b)
        involved='source' in self.blocks or any('source' in bs for bs in self.blocks.values())
        mantle=c==MANTLE and 'host' in self.attackers and 'host' not in self.blocks
        if c==SLUG and involved and m.startswith('paid'):self.fund(p,(1,0,0,1,0,0))
        if mantle:
            actor=self.cards['host'][1];self.emit('choose_dialog',player=actor,value=1 if m=='decline' else 0)
            if m!='decline':self.emit('choose_target','guard' if m=='foreign_host' else 'enemy',player=actor)
        self.emit('advance_combat');self.resolve()
        if c==KARN and involved:self.pump('source',-4,4)
        if c==SHARK and involved:
            other=next(iter(self.blocks.get('source',[])),None) if 'source' in self.blocks else next((a for a,bs in self.blocks.items() if 'source' in bs),None)
            if other and self.entities[other].get('damage',0):self.pump('source',2,0);self.trample.add('source')
        if c==SLUG and involved:
            if m.startswith('paid'):self.first.add('source');self.pools[p]=list(ZERO);self.observe_mana()
            else:self.first.update(self.blocks.get('source',[]));self.first.update(a for a,bs in self.blocks.items() if 'source' in bs)
        if c==ASH:
            for a in self.blocks:
                if self.cards[a][1]==p:self.pump(a,0,5)
        if c==STAKE and self.host:
            vampires=[b for b in self.blocks.get(self.host,[]) if 'Vampire' in self.oracle[self.cards[b][0]]['type_line']]
            vampires += [a for a,bs in self.blocks.items() if self.host in bs and 'Vampire' in self.oracle[self.cards[a][0]]['type_line']]
            for r in vampires:self.move(r,GRAVE)
        if c==WURM and involved:self.wither.update(self.blocks.get('source',[]));self.wither.update(a for a,bs in self.blocks.items() if 'source' in bs)
        if mantle and m!='decline':self.pending.append(('guard' if m=='foreign_host' else 'enemy',self.stats('host')[0]+2));self.prevent.add('host')
        for a in self.attackers:
            if self.cards[a][2]==FIELD:self.at(a,'blocked',int(a in self.blocks))
        self.state()
    def damage(self,r,n,*,source=None,deathtouch=False):
        if n<=0:return
        if self.id==ANTHEM and source and self.cards[source][1]==self.owner and not any(w==self.owner and z==HAND for _,w,z in self.cards.values()):n*=2
        if not isinstance(r,int) and self.cards[r][2]!=FIELD:return
        if not isinstance(r,int) and source in self.wither:
            self.minus[r]=self.minus.get(r,0)+n
            if self.stats(r)[1]<=0:self.move(r,GRAVE)
            return
        indestructible=not isinstance(r,int) and r=='source' and self.id in (SAPLING,ULAMOG)
        if indestructible:
            self.entities[r]['damage']=self.entities[r].get('damage',0)+n;return
        super().damage(r,n,source=source,deathtouch=deathtouch)
        if self.id==MANTLE and self.cards['host'][2]!=FIELD and self.cards['source'][2]==FIELD:self.move('source',GRAVE)
        if isinstance(r,int) and r==self.foe and source=='source' and self.id==WURM:self.minus['source']=0
    def settle(self):
        for r,n in self.pending:self.damage(r,n,source='source')
        self.pending=[]
    def finish(self):
        self.emit('combat_damage');self.settle()
        # First strike is a real earlier damage pass; a dead opponent never
        # contributes ordinary damage. Remaining groups are one-to-one.
        def hits(first):
            result=[]
            for a in self.attackers:
                if self.cards[a][2]!=FIELD:continue
                bs=[b for b in self.blocks.get(a,[]) if self.cards[b][2]==FIELD];ap=0 if a in self.prevent else max(0,self.stats(a)[0])
                if a not in self.blocks:
                    if (a in self.first)==first:result.append((1-self.active,ap,a))
                elif not bs:
                    if a in self.trample and (a in self.first)==first:result.append((1-self.active,ap,a))
                else:
                    assert len(bs)==1;b=bs[0]
                    if (a in self.first)==first:
                        amount=min(ap,max(0,self.stats(b)[1]-self.entities[b].get('damage',0))) if a in self.trample else ap;result.append((b,amount,a))
                        if a in self.trample:result.append((1-self.active,ap-amount,a))
                    if (b in self.first)==first:result.append((a,max(0,self.stats(b)[0]),b))
            return result
        for phase in (True,False):
            for r,n,s in hits(phase):self.damage(r,n,source=s)
        self.emit('refresh');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.state();self.emit('end_combat');self.resolve();self.state()
    def plain(self,refs,blocks=(),rejected=()):self.attack(refs);self.block(blocks,rejected);self.finish();self.clean()
    def pay_action(self,fee,target=None):
        self.fund(self.owner,fee);self.emit('require_can_activate','source',value=1)
        if target:self.emit('choose_target',target,player=self.owner)
        self.emit('activate','source',value=1);self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve()
    def source_mature(self):self.mature()
    def run_scene(self):
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        if c==KARN:
            if m.startswith('animate'):
                self.emit('can_target_creature','probe',other='artifact',value=0);self.pay_action((1,0,0,0,0,0),'artifact');mv=0 if m=='animate_zero' else 5
                if mv==0:self.move('artifact',GRAVE)
                else:self.base['artifact']=(mv,mv);self.entities['artifact'].update(power=mv,toughness=mv,damage=0);self.animated.add('artifact')
                self.state();self.clean()
                if mv:self.emit('can_target_creature','probe',other='artifact',value=0)
                return
            if m=='scope':
                self.fund(p,(1,0,0,0,0,0))
                for r,n in [('artifact',1),('creature_artifact',0),('ally',0)]:self.emit('probe_activation_target','source',other=r,index=-1,value=n)
                self.fund(p,ZERO);return
        if c==SHARK:
            if m=='lose_island':self.cast('remove_land','own_island');self.move('own_island',HAND);self.move('source',GRAVE);self.state();return
            if m=='no_enemy_island':self.mature();self.attack_denied();return
            if m=='blocking_damaged':self.visit(q);self.cast('mark','enemy');self.damage('enemy',2);self.plain(['enemy'],[('source','enemy')]);return
            self.mature()
            if m=='damaged_blocker':self.cast('mark','enemy');self.damage('enemy',2)
            self.plain(['source'],[('enemy','source')]);return
        if c in (SLUG,KARN,WURM):
            defensive=m.endswith('block') or m=='blocking'
            if defensive:self.visit(q);self.plain(['enemy'],[('source','enemy')])
            else:
                self.mature();self.plain(['source'],[] if m=='unblocked' else [('enemy','source')])
            if c==WURM and m in ('remove_counters','other_hits'):
                self.mature();self.plain(['source' if m=='remove_counters' else 'ally'])
            return
        if c==MANTLE:
            if m=='foreign_host':self.visit(q)
            self.plain(['host'],[('enemy','host')] if m=='blocked' else []);return
        if c==FOLIAGE:
            if m=='own_attack':self.plain(['ally'])
            else:self.visit(q);self.plain(['enemy'],[('guard','enemy')] if m=='flanking' else [])
            return
        if c in (ZHANG,MACH):
            self.mature()
            refs=['ally'] if m=='other_attack' else ['source','ally'] if m.startswith('group') else ['source']
            allowed=c==MACH and m=='group_horse' or c==ZHANG and m=='horsemanship'
            self.plain(refs,[('enemy','source')] if allowed else [],[('enemy','source')] if 'source' in refs and not allowed else []);return
        if c==AETHER:
            self.visit(q);self.attack(['enemy']);self.block([] if m=='unblocked' else [('guard' if m=='other_block' else 'source','enemy')])
            if m in ('replace','return_only'):
                self.emit('activate','source',value=1);self.move('source',HAND);self.emit('assert_stack',value=1)
                if m=='return_only':self.emit('choose_optional_zone',player=p,value=self.id)
                else:self.emit('choose_zone_card',player=p,value=self.rows['Grizzly Bears']['csvid'])
                self.resolve()
                if m=='return_only':self.emit('assert_forced_zone_choices',value=0)
                else:
                    self.move('replacement',FIELD);self.entities['replacement'].update(sick=1,damage=0);self.emit('bind_permanent_copy','replacement',player=p,value=self.rows['Grizzly Bears']['csvid'],index=1);self.blocks['enemy']=['replacement']
            self.finish();self.clean();return
        if c==ANTHEM:
            if m=='foe_attack':self.visit(q);self.plain(['enemy']);return
            self.plain(['ally','guard'] if m=='group' else ['ally'])
            if m=='burn':self.cast('burn',q);self.damage(q,2,source='ally');self.state()
            return
        if c in (ZUR,SOVEREIGNS):
            self.mature();refs=['ally'] if c==ZUR and m=='other_attack' or c==SOVEREIGNS and m in ('ally_alone','decline') else ['source','ally'] if m=='group' else ['source']
            self.plain(refs,rejected=[('enemy','source')] if c==ZUR and m=='flying' else []);return
        if c==ASH:
            if m=='source_return':
                self.cast('bounce','source');self.move('source',HAND);self.move('champion',FIELD);self.entities['champion'].update(sick=1,damage=0);self.emit('bind_permanent','champion',player=p,value=self.rows[self.cards['champion'][0]]['csvid']);self.state();return
            if m=='self_trample':self.mature();self.trample.add('source');self.plain(['source'],[('enemy','source')])
            else:self.plain(['ally'],[('enemy','ally')])
            return
        if c==SAPLING:
            if m=='indestructible':
                self.visit(q);self.cast('burn','source');self.damage('source',3);self.cast('burn2','source');self.damage('source',3);self.state();self.visit(p)
            else:self.mature()
            self.plain(['source']);return
        if c==KAALIA:
            self.mature();self.plain(['ally'] if m=='other_attack' else ['source'],rejected=[('enemy','source')] if m=='flying' else []);return
        if c==STAKE:
            if m!='unequipped':self.pay_action((1,0,0,0,0,0),'ally');self.host='ally';self.state()
            if m=='blocking_vampire':self.visit(q);self.plain(['enemy'],[('ally','enemy')]);return
            if m=='regeneration':self.cast('shield');self.state()
            self.plain(['ally'],[('enemy','ally')]);return
        if c==KROND:
            self.mature();refs=['ally'] if m=='other_attack' else ['source'];self.plain(refs,rejected=[('enemy','source')] if m=='flying' else []);return
        if c==NEFAROX:
            self.mature();refs=['ally'] if m=='ally_alone' else ['source','ally'] if m in ('group','flying') else ['source']
            self.plain(refs,rejected=[('enemy','source')] if m=='flying' else []);return
        if c==ALESHA:
            self.mature();self.plain(['source'],[('enemy','source')] if m=='first_strike' else []);return
        if c==KOLAGHAN:
            if m=='normal_fresh':self.attack_denied();return
            if m!='dash':self.mature()
            refs=['dragon'] if m=='one_dragon' else ['source','dragon'] if m=='two_dragons' else ['ally'] if m=='nondragon' else ['source']
            self.plain(refs,rejected=[('enemy','source')] if m=='flying' else [])
            return
        if c==ULAMOG:
            if m=='indestructible':self.emit('destroy','source');self.emit('refresh');self.state()
            self.mature();self.plain(['ally'] if m=='other_attack' else ['source']);return
        if c==GORE:
            if m in ('power_four_cost','opponent_cost','colored_floor'):
                if m=='opponent_cost':self.visit(q)
                due=list(self.cost('high'));due[0]-=0 if m=='opponent_cost' else 2;self.cast('high',due=due);self.state();return
            if m=='low_power_cost':self.cast('low');self.state();return
            self.mature();self.plain(['source','ally'] if m=='team' else ['source'],[('enemy','source')]);return
    def attack_denied(self):self.attack([],rejected=['source']);self.block();self.finish();self.clean()
    def run(self):
        if not self.start():return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        self.run_scene();self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};result=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=(PilotBoard if cid in PILOT_MODES else FollowBoard)(rows[name],mode,int(p),rows,oracle);b.run();setup=[]
        for r,who,z,i,f in b.setup:
            assert f==0;setup.append(dict(ref=r,name=names[i],player=who,zone=ZONES[z]))
        result.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=SEED,setup=setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return result
