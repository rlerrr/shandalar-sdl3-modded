"""Real paid reactive Auras: packet ownership, damage, death and true upkeeps."""
from collections import Counter,deque
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import step,cost_from_oracle
from counter_condition_recurrence_recipes import exact
from activated_pump_discard_counter_costs_recipes import PaidBoard,ZERO,ZONES,ZONE_NAMES

FAMILY='aura_damage_and_lifecycle_riders'
PROFILE=Path(__file__).with_name('data')/'aura_damage_and_lifecycle_riders_wave9_profiles.json'
CLOAK,SOUL,BACKFIRE,GUILT,FROZEN,BOND,MUTATION,WARD=1319,5434,575,6539,8369,50,462,473
LINK,SHADOWS,MIRE,MORTAL,FERVOR,ANTI=8872,12269,10611,2745,16874,566
COMMON=('own','foreign','remove_aura','leave_host','countered','unfunded','short','wrong_color','lost_target','replay')
MODES={
 CLOAK:(*COMMON,'unblocked','trample','incoming','noncombat_player','noncombat_creature','foreign_damage','prevented_player','other_damage'),
 SOUL:(*COMMON,'unblocked','bidirectional','received_noncombat','dealt_noncombat','foreign_damage','foreign_received','prevented_received','second_packet','other_damage'),
 BACKFIRE:(*COMMON,'to_Aura_owner','to_other_player','blocked','noncombat_owner','noncombat_other','self_player','prevented_player'),
 GUILT:(*COMMON,'unblocked','blocked','noncombat_player','noncombat_creature','prevented_reflection','indestructible','other_damage'),
 FROZEN:(*COMMON,'skip_untap','foreign_untap','external_untap','removed_untap','noncombat','combat_damage','prevented_received','indestructible','other_damage'),
 BOND:(*COMMON,'dies','toughness_large','growth_lki','combat_death','bounce_not_death','exile_not_death','removed_before_death','prevented_player'),
 MUTATION:(*COMMON,'first_upkeep','foreign_upkeep','opposing_upkeep','two_upkeeps','remove_keeps_counters','lethal_boundary'),
 WARD:(*COMMON,'artifact_blocker','nonartifact_blocker','artifact_incoming','nonartifact_damage','artifact_ability_probe','opponent_artifact_probe','nonartifact_ability','existing_equipment','caltrops','caltrops_bare','pending_spell_probe')}
FOLLOWERS={
 LINK:(*COMMON,'unblocked','bidirectional','received_noncombat','dealt_noncombat','foreign_damage','foreign_received','prevented_received','second_packet','other_damage'),
 SHADOWS:(*COMMON,'unblocked','bidirectional','received_noncombat','dealt_noncombat','foreign_damage','foreign_received','prevented_received','second_packet','other_damage','removed_then_damage','reflected_prevention'),
 MIRE:(*COMMON,'noncombat','combat_damage','prevented_received','indestructible','other_damage','foreign_received','removed_then_damage','outgoing_only'),
 MORTAL:(*COMMON,'noncombat','combat_damage','prevented_received','indestructible','other_damage','foreign_received','removed_then_damage','outgoing_only'),
 FERVOR:MODES[MUTATION],
 ANTI:(*COMMON,'existing_aura','foreign_existing_aura','other_aura','spell_probe','foreign_spell_probe','removed_spell_probe','remove_then_aura','artifact_ability_probe','nonartifact_ability')}
MODES.update(FOLLOWERS)
MODELS={CLOAK:'pump_trample_Aura_owner_damage_gain',SOUL:'Aura_owner_dealt_and_received_gain',BACKFIRE:'damage_to_Aura_owner_reflect_to_host_controller',
 GUILT:'host_dealt_damage_Aura_reflection',FROZEN:'skip_controller_untap_damage_destroys',BOND:'dies_last_known_toughness_damage_controller',
 MUTATION:'pump_and_real_controller_upkeep_minus1',WARD:'artifact_block_prevention_ability_restrictions',
 LINK:'Aura_owner_dealt_damage_life',SHADOWS:'received_damage_reflected_by_host_to_host_controller',MIRE:'received_damage_destroys_host',MORTAL:'received_damage_destroys_host',
 FERVOR:'pump_and_granted_host_controller_upkeep_minus1',ANTI:'spell_target_and_other_Aura_prohibition'}
WITNESSES=frozenset(('Bonesplitter', 'Caltrops', 'Counterspell', 'Darksteel Plate', 'Evacuation', 'Forest', 'Giant Growth', 'Grizzly Bears', 'Hill Giant', 'Holy Strength', 'Island', 'Magebane Armor', 'Mountain', 'Murder', 'Naturalize', 'Phyrexian Hulk', 'Plains', 'Prodigal Pyromancer', 'Scaled Wurm', 'Shock', "Soul's Fire", 'Spined Wurm', 'Squire', 'Swamp', 'Swords to Plowshares', 'Triskelion', 'Twiddle', 'Unsummon', "Urza's Armor", 'Wall of Stone'))
GAPS=(
 'Net life/packet/zone receipts are actual effects. Existing wrappers complete combat/declaration/trigger work inline; independent post-damage response priority and exact life-gain event multiplicity are not inferred from net totals.',
 'Combat uses one blocker and the established native default lethal assignment for trample. Alternative legal AI allocation preferences are not game-rule failures; no priority is invented inside declarations.',
 'All casts and equipment payments are real; both seeded pools are cleared. Negative-payment fields contain no available mana producer. No history, counter, callback, attachment or sickness setter is emitted.',
 'Triggered Aura ownership is distinct from creature-controller lifelink; foreign static attachment does not claim foreign granted activated execution.',
 'Optional AI prevention choices are not forced. Prevention contrasts use actual paid passive Armor witnesses, and unoffered/unused choices or harness errors are never known failures.',
 'Battlegrowth has a registered NULL handler. Its original plus1-counter/LKI draft is retained separately as unsupported; base-toughness and actual Giant Growth cases are distinct controls, not counter-coverage substitutes.',
 'No unbounded reflection combinations, multiplayer or planeswalker damage matrix. Manual paid actions and capture/restore are used; no ai_turns/SHOULD_AI_PLAY heuristic invocation.')

@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal reactive Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=MODELS[csvid])
def variants(shape):return[f'{m}_{p}'for p in(0,1)for m in MODES[shape['csvid']]]
def validate_variants(shape,chosen):
    if(type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape))):raise ValueError('distinct supported variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if(d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']):raise ValueError('exact typed declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses'}or set(data['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in data['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in data.items():
        for n,pin in pins.items():
            if not exact(oracle.get(n),pin['oracle'])or not exact(rows.get(n),pin['registry']):raise ValueError('Oracle/registry changed:'+n)
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card':raise ValueError('normal card witness required')
            if rows[n]['handler']in(None,'NULL','0'):raise ValueError('actual stub is not an executable witness:'+n)
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact identity required')
    cases=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        cases.append(dict(name=f'AuraDamageAndLifecycleRidersRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9013,setup=b.setup,steps=b.steps,
            _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS)+(['No direct packet-source observer: Spiteful Shadows source attribution is modeled correctly and source-grounded; actual recipient/controller damage, prevention and zones are observed without claiming independent packet-source introspection.']if csvid==SHADOWS else[]))))
    return cases

class Board(PaidBoard):
    def __init__(self,*a):
        self.mana=[ZERO.copy(),ZERO.copy()];self.tapped={};self.attached=None;self.minus={};self.plus={};self.marks={};self.temp={}
        self.armor=False;self.plate=False;self.equipment=False;self.caltrops=False;self.player_armor=None;self.damage_history=[];self.holy_attached=None
        super().__init__(*a)
    def emit(self,op,ref='',other='',prop='',*,player=None,value=None,zone=None,index=None,color=None):
        d={k:v for k,v in(('player',player),('value',value),('index',index),('color',color))if v is not None}
        if ref:d['ref']=ref
        if other:d['other']=other
        if prop:d['counter_kind'if op=='assert_counter'else'property']=prop
        if zone is not None:d['zone']=ZONE_NAMES.get(zone,zone)
        self.steps.append(step(op,**d))
    def add(self,*a,**kw):super().add(*a,**kw);self.tapped[a[0]]=False
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        hp=q if m in('foreign','foreign_damage','foreign_received','foreign_untap','foreign_upkeep','to_Aura_owner','noncombat_owner','foreign_existing_aura','foreign_spell_probe')else p
        if self.id==BACKFIRE and m in('to_other_player','noncombat_other','self_player'):hp=p
        host='Scaled Wurm'if m=='toughness_large'else'Grizzly Bears'if self.id==CLOAK else'Hill Giant'
        self.add('host',host,hp);self.add('other','Spined Wurm',p)
        away='Squire'
        if m in('incoming','bidirectional','combat_damage'):away='Squire'
        if m=='combat_death':away='Scaled Wurm'
        if self.id==WARD:away='Phyrexian Hulk'if m in('artifact_blocker','artifact_incoming')else'Wall of Stone'
        self.add('away',away,1-hp)
        if m in('remove_aura','removed_before_death','removed_untap','caltrops_bare','remove_keeps_counters','removed_then_damage','removed_spell_probe','remove_then_aura'):self.add('removal','Naturalize',p,'hand')
        if m in('leave_host','bounce_not_death'):self.add('bounce','Evacuation'if self.id==ANTI else'Unsummon',p,'hand')
        if m=='lost_target':self.add('bounce','Unsummon',q,'hand')
        if self.id==FROZEN and m in('skip_untap','foreign_untap','external_untap','removed_untap'):
            self.add('twiddle','Twiddle',p,'hand')
            if m=='external_untap':self.add('untwiddle','Twiddle',p,'hand')
        if self.id in(SOUL,FROZEN,LINK,SHADOWS,MIRE,MORTAL)and m in('received_noncombat','foreign_received','prevented_received','second_packet','noncombat','indestructible','other_damage','removed_then_damage','reflected_prevention'):self.add('hit','Shock',p,'hand')
        if self.id in(SOUL,LINK,SHADOWS)and m=='second_packet':self.add('hit2','Shock',p,'hand')
        if self.id==WARD and m in('nonartifact_damage','pending_spell_probe'):self.add('hit','Shock',p,'hand')
        if m in('noncombat_player','noncombat_creature','dealt_noncombat','noncombat_owner','noncombat_other','self_player'):
            self.add('soul',"Soul's Fire",hp,'hand')
        if self.id in(CLOAK,GUILT)and m=='other_damage':self.add('soul',"Soul's Fire",p,'hand')
        if self.id==BOND and m in('dies','toughness_large','growth_lki','removed_before_death','prevented_player'):self.add('murder','Murder',p,'hand')
        if self.id==BOND and m=='growth_lki':self.add('growth','Giant Growth',p,'hand')
        if self.id==BOND and m=='exile_not_death':self.add('exile','Swords to Plowshares',p,'hand')
        if m in('prevented_received','prevented_reflection'):self.add('armor','Magebane Armor',hp,'hand')
        if m=='indestructible':self.add('plate','Darksteel Plate',hp,'hand')
        if m=='prevented_player':
            who=hp if self.id in(BOND,BACKFIRE)else 1-hp
            self.add('player_armor',"Urza's Armor",who,'hand')
            if self.id==BACKFIRE:self.add('soul',"Soul's Fire",hp,'hand')
        if self.id==SHADOWS and m=='reflected_prevention':self.add('player_armor',"Urza's Armor",hp,'hand')
        if self.id==ANTI:
            if m in('existing_aura','foreign_existing_aura','other_aura','remove_then_aura'):self.add('holy','Holy Strength',p,'hand')
            if m in('spell_probe','foreign_spell_probe','removed_spell_probe'):self.add('growth','Giant Growth',p,'hand')
            if m=='artifact_ability_probe':self.add('trike','Triskelion',p,'hand')
            if m=='nonartifact_ability':self.add('pinger','Prodigal Pyromancer',p,'hand')
        if self.id==WARD:
            if m in('artifact_ability_probe','opponent_artifact_probe'):self.add('trike','Triskelion',q if m=='opponent_artifact_probe'else p,'hand')
            if m=='nonartifact_ability':self.add('pinger','Prodigal Pyromancer',p,'hand')
            if m=='existing_equipment':self.add('equipment','Bonesplitter',hp,'hand')
            if m in('caltrops','caltrops_bare'):self.add('caltrops','Caltrops',p,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def pool(self,p,vals=None,*,fund=False):
        if vals is None:vals=self.mana[p]
        super().pool(p,vals,fund=fund)
        if fund:self.mana[p]=list(vals)
    def price(self,ref):return cost_from_oracle(self.oracle[self.objects[ref]['name']])
    def pending(self,ref,*,response=False,target=None):
        p=self.objects[ref]['player'];self.pool(p,self.price(ref),fund=True)
        if ref=='source'and target is None:target='host'
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast_response'if response else'cast',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=2 if response else 1);self.pool(p)
    def live(self,r):return self.objects[r]['zone']=='battlefield'
    def creature(self,r):return'Creature'in self.oracle[self.objects[r]['name']]['type_line']
    def enhanced(self,r):return self.live('source')and self.attached==r
    def bonus(self,r):
        shift=self.plus.get(r,0)-self.minus.get(r,0);b=[x+shift for x in self.temp.get(r,[0,0])]
        if self.enhanced(r):
            add=(2,2)if self.id==CLOAK else(3,3)if self.id in(MUTATION,FERVOR) else(0,0);b=[x+y for x,y in zip(b,add)]
        if self.id==ANTI and self.holy_attached==r and self.live('holy'):b=[b[0]+1,b[1]+2]
        if r=='host':
            if self.armor:b=[b[0]+2,b[1]+4]
            if self.equipment:b[0]+=2
        return b
    def stat(self,r,prop):return int(self.oracle[self.objects[r]['name']][prop])+self.bonus(r)[0 if prop=='power'else 1]
    def state(self):
        self.emit('assert_stack',value=0)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.pool(p)
            for z,num in ZONES.items():
                counts=Counter(o['name']for o in self.objects.values()if o['zone']==z and o['player']==p)
                self.emit('assert_zone',player=p,zone=num,value=counts.total())
                for n,c in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=num,index=self.rows[n]['csvid'],value=c)
        for r in self.objects:
            if not self.live(r):continue
            self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
            if self.creature(r):
                for prop in('power','toughness'):self.observe(r,prop,self.stat(r,prop))
                self.count(r,self.minus.get(r,0),'minus1');self.count(r,self.plus.get(r,0),'plus1')
    def attach_source(self):
        if self.active!=self.owner:self.go(self.owner)
        self.cast('source','battlefield');self.attached='host'
        if self.id==ANTI and self.holy_attached=='host':self.move('holy','graveyard');self.holy_attached=None
        self.state()
    def go(self,p,**kw):
        assert all(m==ZERO for m in self.mana);saved=self.tapped.copy();PaidBoard.go(self,p,**kw);self.temp.clear();self.marks.clear()
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=saved[r]if self.id==FROZEN and self.enhanced(r)else False
        if self.id in(MUTATION,FERVOR)and self.enhanced('host')and self.objects['host']['player']==p:self.minus['host']=self.minus.get('host',0)+1
        self.deaths()
    def age_for(self,p):
        if self.active==p:self.go(1-p)
        self.go(p)
    def remove_from_field(self,ref,zone,*,death=False):
        amount=self.stat(ref,'toughness')if death and ref=='host'and self.enhanced('host')and self.id==BOND else None
        self.move(ref,zone)
        if ref=='source':self.attached=None
        if ref=='host':
            if self.enhanced('host'):self.move('source','graveyard')
            self.attached=None
        if amount is not None:self.packet(self.objects['host']['player'],amount,'source',combat=False)
    def remove_aura(self):self.cast('removal','graveyard',target='source');self.remove_from_field('source','graveyard');self.state()
    def replay(self,action):
        self.emit('capture');self.emit('record_state');saved=deepcopy((self.objects,self.life,self.mana,self.tapped,self.attached,self.minus,self.plus,self.marks,self.temp,self.armor,self.plate,self.equipment,self.caltrops,self.player_armor,self.damage_history,self.active))
        action();self.emit('restore');self.emit('assert_recorded_state');self.objects,self.life,self.mana,self.tapped,self.attached,self.minus,self.plus,self.marks,self.temp,self.armor,self.plate,self.equipment,self.caltrops,self.player_armor,self.damage_history,self.active=deepcopy(saved);action()
    def packet(self,recipient,amount,source,*,combat=False):
        queue=deque([(recipient,amount,source,combat)])
        while queue:
            target,n,src,is_combat=queue.popleft()
            if n<=0:continue
            if isinstance(target,int):
                if self.player_armor==target:n=max(0,n-1)
            elif target=='host':
                if self.armor and not is_combat:n=0
                if self.id==WARD and self.enhanced('host')and'Artifact'in self.oracle[self.objects[src]['name']]['type_line']:n=0
            if n<=0:continue
            self.damage_history.append(dict(target=target,amount=n,source=src,combat=is_combat))
            if isinstance(target,int):self.life[target]-=n
            else:self.marks[target]=self.marks.get(target,0)+n
            if self.live('source')and self.attached=='host':
                if self.id in(CLOAK,SOUL,LINK)and src=='host':self.life[self.owner]+=n
                if self.id==SOUL and target=='host':self.life[self.owner]+=n
                if self.id==BACKFIRE and src=='host'and target==self.owner:queue.append((self.objects['host']['player'],n,'source',False))
                if self.id==GUILT and src=='host':queue.append(('host',n,'source',False))
                if self.id==SHADOWS and target=='host':queue.append((self.objects['host']['player'],n,'host',False))
    def deaths(self):
        for r in list(self.objects):
            if not self.live(r)or not self.creature(r):continue
            zero=self.stat(r,'toughness')<=0;lethal=self.marks.get(r,0)>=self.stat(r,'toughness')
            destroyed=self.id in(FROZEN,MIRE,MORTAL)and self.enhanced(r)and self.marks.get(r,0)>0
            if zero or(lethal or destroyed)and not(self.plate and r=='host'):self.remove_from_field(r,'graveyard',death=True)
    def damage_receipts(self):
        for r in('host','other','away'):
            if self.live(r):self.observe(r,'damage',self.marks.get(r,0))
    def equip_witness(self,ref,cost):
        p=self.objects[ref]['player']
        if self.active!=p:self.go(p)
        self.cast(ref,'battlefield');self.pool(p,[cost,0,0,0,0,0],fund=True);self.emit('choose_target','host',player=p);self.emit('activate',ref,value=1);self.mana[p]=ZERO.copy()
        self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle()
        if ref=='armor':self.armor=True
        if ref=='plate':self.plate=True
        if ref=='equipment':self.equipment=True
        self.state()
    def player_armor_cast(self):
        p=self.objects['player_armor']['player']
        if self.active!=p:self.go(p)
        self.cast('player_armor','battlefield');self.player_armor=p;self.state()
    def twiddle(self,*,untap=False):
        ref='untwiddle'if untap else'twiddle';self.pending(ref,target='host');self.emit('choose_dialog',player=self.owner,value=int(untap));self.settle();self.move(ref,'graveyard');self.tapped['host']=not untap;self.state()
    def shock(self,target='host',ref='hit'):
        self.pending(ref,target=target);self.settle();self.move(ref,'graveyard');self.packet(target,2,ref);self.deaths();self.damage_receipts();self.state()
    def soul_fire(self,target,*,other=False):
        p=self.objects['soul']['player'];src='other'if other else'host'
        if self.active!=p:self.go(p)
        self.pool(p,self.price('soul'),fund=True);self.emit('choose_target',src,player=p)
        if isinstance(target,int):self.emit('choose_player',player=p,value=target)
        else:self.emit('choose_target',target,player=p)
        self.emit('cast','soul',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.move('soul','graveyard')
        self.packet(target,self.stat(src,'power'),src);self.deaths();self.damage_receipts();self.state()
    def combat(self,*,incoming=False,block=False):
        attacker='away'if incoming else'host';defender='host'if incoming else'away';ap=self.objects[attacker]['player'];self.age_for(ap)
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=True;self.emit('finish_attackers');self.choices()
        if self.caltrops:self.packet(attacker,1,'caltrops');self.deaths();self.damage_receipts();self.state()
        self.emit('begin_blockers');legal=block
        if self.id==WARD and self.enhanced(attacker)and'Artifact'in self.oracle[self.objects[defender]['name']]['type_line']:legal=False
        if block:self.emit('block',defender,other=attacker,value=int(legal))
        self.emit('advance_combat');self.choices();self.observe(attacker,'blocked',int(legal));self.emit('combat_damage');self.emit('resolve');self.choices()
        if legal:
            power=self.stat(attacker,'power');amount=min(power,self.stat(defender,'toughness'))if self.id==CLOAK and self.enhanced(attacker)else power
            self.packet(defender,amount,attacker,combat=True);self.packet(attacker,self.stat(defender,'power'),defender,combat=True)
            if amount<power:self.packet(1-ap,power-amount,attacker,combat=True)
        else:self.packet(1-ap,self.stat(attacker,'power'),attacker,combat=True)
        self.deaths();self.damage_receipts();self.emit('end_combat');self.state()
    def negative(self):
        funds=self.price('source')
        if self.mode=='unfunded':funds=ZERO.copy()
        elif self.mode=='short':funds[next(i for i,n in enumerate(funds)if n)]-=1
        else:
            k=next(i for i in range(1,6)if funds[i]);funds[k]-=1;funds[next(i for i in range(1,6)if not self.price('source')[i])]+=1
        self.pool(self.owner,funds,fund=True);self.emit('cast','source',value=0);self.choices();self.state()
    def lose_pending_target(self):
        self.pending('source');self.emit('announce_spell','source');self.pending('bounce',response=True,target='host');self.emit('resolve_response');self.emit('refresh');self.choices()
        self.move('bounce','graveyard');self.remove_from_field('host','hand');self.move('source','graveyard');self.attached=None;self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        m=self.mode;hp=self.objects['host']['player']
        if m in('unfunded','short','wrong_color'):self.negative();return
        if m=='countered':self.countered();self.state();return
        if m=='lost_target':self.lose_pending_target();return
        if m=='replay':self.replay(lambda:self.attach_source());return
        if m=='existing_equipment':self.equip_witness('equipment',1)
        if self.id==ANTI and m in('existing_aura','foreign_existing_aura'):
            self.cast('holy','battlefield',target='host');self.holy_attached='host';self.state()
        self.attach_source()
        if m=='remove_aura':self.remove_aura();return
        if self.id==ANTI and m=='leave_host':
            # Anti-Magic forbids targeted spells; a real paid untargeted Evacuation is legal.
            self.cast('bounce','graveyard')
            for r in list(self.objects):
                if self.live(r)and self.creature(r):self.remove_from_field(r,'hand')
            self.state();return
        if m in('leave_host','bounce_not_death'):self.cast('bounce','graveyard',target='host');self.remove_from_field('host','hand');self.state();return
        if m=='prevented_player':self.player_armor_cast()
        if m in('prevented_received','prevented_reflection'):self.equip_witness('armor',2)
        if m=='indestructible':self.equip_witness('plate',2)
        if self.id==CLOAK:
            if m in('unblocked','foreign_damage','prevented_player'):self.combat()
            if m=='trample':self.combat(block=True)
            if m=='incoming':self.combat(incoming=True,block=True)
            if m in('noncombat_player','noncombat_creature'):self.soul_fire(1-hp if m=='noncombat_player'else'away')
            if m=='other_damage':self.soul_fire(self.foe,other=True)
        if self.id in(SOUL,LINK,SHADOWS):
            if m in('unblocked','foreign_damage'):self.combat()
            if m=='bidirectional':self.combat(block=True)
            if m in('received_noncombat','foreign_received','prevented_received','second_packet','other_damage'):
                self.shock('other'if m=='other_damage'else'host')
                if m=='second_packet':self.shock(ref='hit2')
            if m=='dealt_noncombat':self.soul_fire(1-hp)
            if m=='removed_then_damage':self.remove_aura();self.shock()
            if m=='reflected_prevention':self.player_armor_cast();self.shock()
        if self.id==BACKFIRE:
            if m in('to_Aura_owner','to_other_player'):self.combat()
            if m=='blocked':self.combat(block=True)
            if m in('noncombat_owner','noncombat_other','self_player','prevented_player'):
                target=self.owner if m in('noncombat_owner','self_player','prevented_player')else self.foe
                self.soul_fire(target)
        if self.id==GUILT:
            if m in('unblocked','prevented_reflection','indestructible'):self.combat()
            if m=='blocked':self.combat(block=True)
            if m in('noncombat_player','noncombat_creature'):self.soul_fire(1-hp if m=='noncombat_player'else'away')
            if m=='other_damage':self.soul_fire(self.foe,other=True)
        if self.id in(FROZEN,MIRE,MORTAL):
            if m in('skip_untap','foreign_untap','external_untap','removed_untap'):
                self.twiddle()
                if m=='removed_untap':self.remove_aura()
                self.age_for(hp);self.state()
                if m=='external_untap':self.twiddle(untap=True)
            if m in('noncombat','prevented_received','indestructible','other_damage'):self.shock('other'if m=='other_damage'else'host')
            if m=='combat_damage':self.combat(incoming=True,block=True)
            if m=='foreign_received':self.shock()
            if m=='removed_then_damage':self.remove_aura();self.shock()
            if m=='outgoing_only':self.combat()
        if self.id==BOND:
            if m=='growth_lki':self.cast('growth','graveyard',target='host');self.temp['host']=[3,3];self.state()
            if m=='removed_before_death':self.remove_aura()
            if m in('dies','toughness_large','growth_lki','removed_before_death','prevented_player'):
                self.cast('murder','graveyard',target='host');self.remove_from_field('host','graveyard',death=True);self.state()
            if m=='combat_death':self.combat(block=True)
            if m=='exile_not_death':
                power=self.stat('host','power');self.cast('exile','graveyard',target='host');self.life[hp]+=power;self.remove_from_field('host','exile');self.state()
        if self.id in(MUTATION,FERVOR):
            if m in('first_upkeep','foreign_upkeep','two_upkeeps','remove_keeps_counters','lethal_boundary'):
                count=6 if m=='lethal_boundary'else 2 if m=='two_upkeeps'else 1
                for _ in range(count):self.age_for(hp);self.state()
                if m=='remove_keeps_counters':self.remove_aura()
            if m=='opposing_upkeep':
                if self.active==1-hp:self.go(hp)
                self.go(1-hp);self.state()
        if self.id==WARD:
            if m in('artifact_blocker','nonartifact_blocker'):self.combat(block=True)
            if m=='artifact_incoming':self.combat(incoming=True,block=True)
            if m=='nonartifact_damage':self.shock()
            if m=='pending_spell_probe':
                self.pending('hit',target='other');self.emit('can_target_creature','hit',other='host',value=1);self.emit('can_target_creature','hit',other='other',value=1)
                self.settle();self.move('hit','graveyard');self.packet('other',2,'hit');self.deaths();self.damage_receipts();self.state()
            if m in('artifact_ability_probe','opponent_artifact_probe'):
                p=self.objects['trike']['player']
                if self.active!=p:self.go(p)
                self.cast('trike','battlefield');self.plus['trike']=3;self.state()
                self.emit('probe_activation_target','trike',other='host',index=-1,value=0);self.emit('probe_activation_target','trike',other='other',index=-1,value=1);self.state()
            if m=='nonartifact_ability':
                self.cast('pinger','battlefield');self.age_for(self.owner);self.emit('probe_activation_target','pinger',other='host',index=-1,value=1)
                self.emit('choose_target','host',player=self.owner);self.emit('activate','pinger',value=1);self.tapped['pinger']=True;self.choices();self.emit('assert_stack',value=1);self.settle()
                self.packet('host',1,'pinger');self.deaths();self.damage_receipts();self.state()
            if m=='existing_equipment':self.pool(self.owner,[1,0,0,0,0,0],fund=True);self.emit('probe_activation_target','equipment',other='host',index=-1,value=0);self.state()
            if m in('caltrops','caltrops_bare'):
                self.cast('caltrops','battlefield');self.caltrops=True
                if m=='caltrops_bare':self.remove_aura()
                self.combat()

        if self.id==ANTI:
            if m in('spell_probe','foreign_spell_probe','removed_spell_probe'):
                if m=='removed_spell_probe':self.remove_aura()
                self.pending('growth',target='other')
                self.emit('can_target_creature','growth',other='host',value=int(m=='removed_spell_probe'))
                self.emit('can_target_creature','growth',other='other',value=1)
                self.settle();self.move('growth','graveyard');self.temp['other']=[3,3];self.state()
            if m=='other_aura':
                self.pending('holy',target='other');self.emit('can_target_creature','holy',other='host',value=0);self.emit('can_target_creature','holy',other='other',value=1)
                self.settle();self.move('holy','battlefield');self.holy_attached='other';self.state()
            if m=='remove_then_aura':
                self.remove_aura();self.cast('holy','battlefield',target='host');self.holy_attached='host';self.state()
            if m=='artifact_ability_probe':
                self.cast('trike','battlefield');self.plus['trike']=3;self.state()
                self.emit('probe_activation_target','trike',other='host',index=-1,value=1);self.emit('probe_activation_target','trike',other='other',index=-1,value=1);self.state()
            if m=='nonartifact_ability':
                self.cast('pinger','battlefield');self.age_for(self.owner);self.emit('probe_activation_target','pinger',other='host',index=-1,value=1)
                self.emit('choose_target','host',player=self.owner);self.emit('activate','pinger',value=1);self.tapped['pinger']=True;self.choices();self.emit('assert_stack',value=1);self.settle()
                self.packet('host',1,'pinger');self.deaths();self.damage_receipts();self.state()
