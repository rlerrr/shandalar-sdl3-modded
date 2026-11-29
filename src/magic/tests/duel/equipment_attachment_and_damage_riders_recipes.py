"""Paid Equipment, real damage and Oracle attachment/prevention boundaries."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import step,cost_from_oracle
from counter_condition_recurrence_recipes import exact
from activated_pump_discard_counter_costs_recipes import PaidBoard,ZERO,ZONES,ZONE_NAMES

FAMILY='equipment_attachment_and_damage_riders'
PROFILE=Path(__file__).with_name('data')/'equipment_attachment_and_damage_riders_wave9_profiles.json'
SICKLE,KABUTO,MAGEBANE,PARIAH,FLAIL,WARGEAR,NAGINATA,GHOSTFIRE=9481,7213,10442,7919,11989,7063,7704,14274
COMMON=('equip','offturn_equip','move','remove','countered','unfunded','replay','target_lost','foreign_target')
MODES={SICKLE:(*COMMON,'short_equip','player_hit','wither_blocker','wither_persists','source_noncombat'),
 KABUTO:(*COMMON,'short_equip','incoming_combat','outgoing_blocked','noncombat','removed_combat'),
 MAGEBANE:(*COMMON,'short_equip','ground_block','removed_flying','incoming_combat','noncombat','other_noncombat'),
 PARIAH:(*COMMON,'short_equip','owner_spell','foreign_player','recipient_spell','incoming_combat','second_packet','removed_redirect'),
 FLAIL:(*COMMON,'short_equip','player_hit','outgoing_blocked','incoming_combat','noncombat','source_noncombat'),
 WARGEAR:(*COMMON,'player_hit','bounce','indestructible_sacrifice'),
 NAGINATA:(*COMMON,'short_equip','trample','below_threshold','growth_enable','lost_threshold'),
 GHOSTFIRE:(*COMMON,'short_equip','colorless_discount','colored_with_colorless','colorless_short','player_hit')}
EQUIP={SICKLE:2,KABUTO:2,MAGEBANE:2,PARIAH:3,FLAIL:2,WARGEAR:0,NAGINATA:2,GHOSTFIRE:3}
WITNESSES=frozenset(('Angelic Page', 'Bonesplitter', 'Boomerang', 'Counterspell', 'Darksteel Plate', 'Disenchant', 'Disfigure', 'Elite Vanguard', 'Forest', 'Giant Growth', 'Glory Seeker', 'Grizzly Bears', 'Helm of Kaldra', 'Hill Giant', 'Island', 'Magebane Armor', 'Mountain', 'Murder', 'Ornithopter', 'Plains', 'Pyroclasm', 'Scaled Wurm', 'Shock', 'Shrink', "Soul's Fire", 'Spined Wurm', 'Squire', 'Stone Rain', 'Swamp', 'Sword of Kaldra', 'Unsummon', 'Wall of Stone'))
GAPS=(
 'Only actual own-controller Equip execution is exercised; foreign attachment execution/control-transfer interactions are not inferred from a provider availability query.',
 'Combat uses one blocker and real completed declarations. No priority is invented inside declaration, and positive-power multiblock allocation is outside scope.',
 'Actual marked damage, minus1 counters, life, target legality and resulting stats prove effects; no raw attachment/keyword flag is substituted for an Oracle rule.',
 'Mana-source cancellation is not exercised; costs use exact floating pools with both seeded pools explicitly cleared and no battlefield mana producers.',
 'Ghostfire uses its real target-first selection then exact chosen-target payment. Generic source availability is not a target-specific affordability observer.',
 'Negative power immediately after Shrink is not inspected; actual later cleanup stats/equip legality prove whether the power restriction detached Equipment.',
 'Shroud queries use the established real source/recipient Native validator; no foreign granted activation or AI target preference is claimed.')

@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed normal Equipment required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],equip_generic=EQUIP[csvid])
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
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card':raise ValueError('normal active card/vanilla witness required')
            if group=='sources'and rows[n]['handler']in(None,'NULL','0','card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact identity required')
    cases=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        cases.append(dict(name=f'EquipmentAttachmentAndDamageRidersRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9011,setup=b.setup,steps=b.steps,
            _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS))))
    return cases

class Board(PaidBoard):
    def __init__(self,*a):
        self.mana=[ZERO.copy(),ZERO.copy()];self.tapped={};self.equipped=None;self.temp={};self.minus={};self.marks={};self.plate=False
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
        host='Hill Giant'
        if self.id==MAGEBANE:host='Angelic Page'
        if self.id==PARIAH:host='Wall of Stone'
        if self.id==WARGEAR:host='Grizzly Bears'
        if self.id==NAGINATA and m in('below_threshold','growth_enable'):host='Grizzly Bears'
        if self.id==GHOSTFIRE and m in('colorless_discount','colorless_short'):host='Ornithopter'
        self.add('host',host,p)
        other='Squire'if self.id==NAGINATA and m=='below_threshold'else'Ornithopter'if self.id==GHOSTFIRE and m=='colored_with_colorless'else'Hill Giant'
        self.add('other',other,p)
        away='Wall of Stone'if self.id==SICKLE or m in('ground_block','removed_flying','source_noncombat')else'Squire'
        if self.id==NAGINATA and m=='foreign_target':away='Hill Giant'
        if self.id==MAGEBANE and m=='incoming_combat':away='Hill Giant'
        self.add('away',away,q)
        if m in('remove','removed_combat','removed_flying','removed_redirect','indestructible_sacrifice'):self.add('removal','Disenchant',p,'hand')
        if m in('target_lost','bounce'):self.add('bounce','Unsummon'if m=='target_lost'else'Boomerang',p,'hand')
        if self.id==KABUTO:
            self.add('own_probe','Unsummon',p,'hand');self.add('foe_probe','Unsummon',q,'hand')
        if m in('noncombat','other_noncombat','owner_spell','foreign_player','recipient_spell','second_packet','removed_redirect'):
            self.add('hit','Pyroclasm'if self.id==KABUTO else'Shock',p,'hand')
        if m=='second_packet':self.add('hit2','Shock',p,'hand')
        if m=='source_noncombat':self.add('soul',"Soul's Fire",p,'hand')
        if m=='growth_enable':self.add('growth','Giant Growth',p,'hand')
        if m=='lost_threshold':self.add('shrink','Shrink',p,'hand')
        if m=='indestructible_sacrifice':self.add('plate','Darksteel Plate',p,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def pool(self,p,vals=None,*,fund=False):
        if vals is None:vals=self.mana[p]
        super().pool(p,vals,fund=fund)
        if fund:self.mana[p]=list(vals)
    def pending(self,ref,*,response=False,target=None):
        p=self.objects[ref]['player'];fee=cost_from_oracle(self.oracle[self.objects[ref]['name']]);self.pool(p,fee,fund=True)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast_response'if response else'cast',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=2 if response else 1);self.pool(p)
    def live(self,r):return self.objects[r]['zone']=='battlefield'
    def enhanced(self,r):return self.live('source')and self.equipped==r
    def bonus(self,r):
        base=self.temp.get(r,[0,0]).copy();n=self.minus.get(r,0);base=[x-n for x in base]
        if self.enhanced(r):
            add={SICKLE:(1,0),KABUTO:(0,0),MAGEBANE:(2,4),PARIAH:(0,0),FLAIL:(0,0),WARGEAR:(3,2),NAGINATA:(3,0),GHOSTFIRE:(2,2)}[self.id]
            base=[a+b for a,b in zip(base,add)]
        return base
    def stat(self,r,prop):return int(self.oracle[self.objects[r]['name']][prop])+self.bonus(r)[0 if prop=='power'else 1]
    def state(self):
        self.emit('assert_stack',value=0)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.pool(p)
            for z,num in ZONES.items():
                counts=Counter(o['name']for o in self.objects.values()if o['zone']==z and o['player']==p)
                self.emit('assert_zone',player=p,zone=num,value=counts.total())
                for name,n in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=num,index=self.rows[name]['csvid'],value=n)
        for r,o in self.objects.items():
            if not self.live(r):continue
            self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
            if'Creature'in self.oracle[o['name']]['type_line']:
                for prop in('power','toughness'):
                    # The legacy power getter's negative clamp is not an
                    # independent rules receipt. Observe later cleanup instead.
                    if prop=='power'and self.stat(r,prop)<0:continue
                    self.observe(r,prop,self.stat(r,prop))
                self.count(r,self.minus.get(r,0),'minus1')
        if self.id==KABUTO and self.live('host'):
            legal=int(not self.enhanced('host'))
            self.emit('can_target_creature','own_probe',other='host',value=legal);self.emit('can_target_creature','foe_probe',other='host',value=legal)
    def equip_fee(self,target):
        if self.id==GHOSTFIRE and not self.oracle[self.objects[target]['name']]['colors']:return 1
        return EQUIP[self.id]
    def detached(self,old):
        if self.id==WARGEAR and old and self.live(old):self.move(old,'graveyard')
    def equip(self,target='host',*,short=False,lost=False):
        fee=self.equip_fee(target);self.pool(self.owner,[fee-int(short),0,0,0,0,0],fund=True)
        self.emit('can_activate','source',value=int(not short))
        if short:self.state();return
        self.emit('choose_target',target,player=self.owner);self.emit('activate','source',value=1);self.mana[self.owner]=ZERO.copy()
        self.choices();self.emit('assert_stack',value=1);self.pool(self.owner)
        if lost:
            # Normal cast can respond to an activation; cast_response is the
            # distinct pending-spell-only API and must not be used here.
            self.pool(self.owner,cost_from_oracle(self.oracle['Unsummon']),fund=True)
            self.emit('choose_target',target,player=self.owner);self.emit('cast','bounce',value=1);self.mana[self.owner]=ZERO.copy();self.choices()
            self.emit('assert_stack',value=2);self.pool(self.owner);self.emit('resolve');self.move('bounce','graveyard');self.move(target,'hand')
        else:
            self.emit('resolve');self.detached(self.equipped);self.equipped=target
        self.emit('refresh');self.choices();self.state()
    def go(self,p,**kw):
        assert all(m==ZERO for m in self.mana);PaidBoard.go(self,p,**kw);self.temp.clear();self.marks.clear()
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=False
    def age(self):self.go(self.foe);self.go(self.owner)
    def remove(self,*,bounce=False):
        self.cast('bounce'if bounce else'removal','graveyard',target='source');old=self.equipped
        self.move('source','hand'if bounce else'graveyard');self.equipped=None;self.detached(old);self.state()
    def replay(self,action):
        self.emit('capture');self.emit('record_state');saved=deepcopy((self.objects,self.life,self.mana,self.tapped,self.equipped,self.temp,self.minus,self.marks,self.plate,self.active))
        action();self.emit('restore');self.emit('assert_recorded_state');self.objects,self.life,self.mana,self.tapped,self.equipped,self.temp,self.minus,self.marks,self.plate,self.active=deepcopy(saved);action()
    def packet(self,recipient,amount,*,combat=False,source=None):
        if self.id==PARIAH and isinstance(recipient,int)and recipient==self.owner and self.equipped and self.live('source'):recipient=self.equipped
        if self.id==FLAIL and combat and(self.enhanced(recipient)or source and self.enhanced(source)):amount*=2
        if isinstance(recipient,int):self.life[recipient]-=amount;return
        if self.enhanced(recipient)and((self.id==KABUTO and combat)or(self.id==MAGEBANE and not combat)):return
        if source and self.id==SICKLE and self.enhanced(source):self.minus[recipient]=self.minus.get(recipient,0)+amount
        else:self.marks[recipient]=self.marks.get(recipient,0)+amount
    def deaths(self):
        for r in list(self.objects):
            if self.live(r)and'Creature'in self.oracle[self.objects[r]['name']]['type_line']:
                if self.stat(r,'toughness')<=0 or self.marks.get(r,0)>=self.stat(r,'toughness'):
                    self.move(r,'graveyard')
                    if r==self.equipped:self.equipped=None
    def observe_damage(self):
        for r in('host','other','away'):
            if self.live(r):self.observe(r,'damage',self.marks.get(r,0));self.count(r,self.minus.get(r,0),'minus1')
    def spell_damage(self,recipient,ref='hit'):
        p=self.objects[ref]['player'];name=self.objects[ref]['name'];self.pool(p,cost_from_oracle(self.oracle[name]),fund=True)
        if name!='Pyroclasm':
            if isinstance(recipient,int):self.emit('choose_player',player=p,value=recipient)
            else:self.emit('choose_target',recipient,player=p)
        self.emit('cast',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.move(ref,'graveyard')
        if name=='Pyroclasm':
            for r in('host','other','away'):self.packet(r,2)
        else:self.packet(recipient,2)
        self.deaths();self.observe_damage();self.state()
    def source_noncombat(self):
        p=self.owner;self.pool(p,cost_from_oracle(self.oracle["Soul's Fire"]),fund=True)
        self.emit('choose_target','host',player=p)
        if self.id==FLAIL:self.emit('choose_player',player=p,value=self.foe)
        else:self.emit('choose_target','away',player=p)
        self.emit('cast','soul',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.move('soul','graveyard')
        self.packet(self.foe if self.id==FLAIL else'away',self.stat('host','power'),source='host');self.deaths();self.observe_damage();self.state()
    def fight_combat(self,*,incoming=False,block=False,block_allowed=True):
        if incoming:self.go(self.foe)
        else:self.age()
        attacker='away'if incoming else'host';blocker='host'if incoming else'away'
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=True
        self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        legal=block and block_allowed
        if block:self.emit('block',blocker,other=attacker,value=int(legal))
        self.emit('advance_combat');self.choices();self.observe(attacker,'blocked',int(legal))
        self.emit('combat_damage');self.emit('resolve');self.choices()
        if legal:
            ap,bp=self.stat(attacker,'power'),self.stat(blocker,'power')
            dealt=min(ap,self.stat(blocker,'toughness'))if self.id==NAGINATA and self.enhanced(attacker)else ap
            self.packet(blocker,dealt,combat=True,source=attacker);self.packet(attacker,bp,combat=True,source=blocker)
            if dealt<ap:self.packet(self.foe,ap-dealt,combat=True,source=attacker)
        else:self.packet(self.owner if incoming else self.foe,self.stat(attacker,'power'),combat=True,source=attacker)
        self.deaths();self.observe_damage();self.emit('end_combat');self.state()
    def plate_equip(self):
        self.cast('plate','battlefield');self.pool(self.owner,[2,0,0,0,0,0],fund=True)
        self.emit('choose_target','host',player=self.owner);self.emit('activate','plate',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.plate=True;self.state()
    def threshold(self):
        if self.mode=='below_threshold':
            self.pool(self.owner,[2,0,0,0,0,0],fund=True);self.emit('can_activate','source',value=0);self.state();return
        if self.mode=='growth_enable':
            self.cast('growth','graveyard',target='host');self.temp['host']=[3,3];self.state();self.equip();self.age();self.state();return
        self.equip();self.cast('shrink','graveyard',target='host');self.temp['host']=[-5,0];self.equipped=None
        self.state();self.age();self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        m=self.mode
        if m=='unfunded':self.emit('cast','source',value=0);self.choices();self.state();return
        if m=='countered':self.countered();self.state();return
        self.cast('source','battlefield');self.state()
        if m=='offturn_equip':self.go(self.foe);self.pool(self.owner,[EQUIP[self.id],0,0,0,0,0],fund=True);self.emit('can_activate','source',value=0);self.state();return
        if m=='foreign_target':
            self.pool(self.owner,[EQUIP[self.id],0,0,0,0,0],fund=True);self.emit('probe_activation_target','source',other='away',index=-1,value=0);self.state();return
        if m=='short_equip'or m=='colorless_short':self.equip(short=True);return
        if m=='target_lost':self.equip(lost=True);return
        if m=='replay':self.replay(lambda:self.equip());return
        if self.id==NAGINATA and m in('below_threshold','growth_enable','lost_threshold'):self.threshold();return
        if m=='indestructible_sacrifice':self.plate_equip()
        self.equip()
        if m=='move':self.equip('other');return
        if m=='remove':self.remove();return
        if m=='bounce':self.remove(bounce=True);return
        if m=='indestructible_sacrifice':self.remove();return
        if m in('removed_combat','removed_flying','removed_redirect'):self.remove()
        if m in('player_hit','outgoing_blocked','wither_blocker','wither_persists','ground_block','removed_flying','trample'):
            self.fight_combat(block=m!='player_hit',block_allowed=m!='removed_flying')
            if m=='wither_persists':self.age();self.observe_damage();self.state()
            return
        if m in('incoming_combat','removed_combat'):
            self.fight_combat(incoming=True,block=self.id!=PARIAH);return
        if m=='source_noncombat':self.source_noncombat();return
        if m in('noncombat','other_noncombat','owner_spell','foreign_player','recipient_spell','second_packet','removed_redirect'):
            target=self.owner if m in('owner_spell','second_packet','removed_redirect')else self.foe if m=='foreign_player'else'other'if m=='other_noncombat'else'host'
            self.spell_damage(target)
            if m=='second_packet':self.spell_damage(target,'hit2')
            return

# Six exact followers. The calibrated PilotBoard remains unchanged.
PilotBoard=Board
PILOT_IDS=frozenset(MODES)
SOUP,EXOSKELETON,SMASHER,SHIELD,PIKE,MASTERWORK=14113,11272,14920,6954,12059,15691
FOLLOWER_IDS=frozenset((SOUP,EXOSKELETON,SMASHER,SHIELD,PIKE,MASTERWORK))
MODES.update({
 SOUP:(*COMMON,'short_equip','player_hit','damaged','other_damaged','indestructible','prevented'),
 EXOSKELETON:(*COMMON,'short_equip','player_hit','wither_blocker','wither_persists','infect_noncombat','normal_other','bounce','indestructible_sacrifice'),
 SMASHER:(*COMMON,'short_equip','trample','below_threshold','growth_enable','lost_threshold'),
 SHIELD:(*COMMON,'short_equip','named_own','named_foreign','unnamed','named_after_removal','self_indestructible','recipient_destroy','other_destroy','recipient_lethal','removed_recipient'),
 PIKE:(*COMMON,'short_equip','grave_spells','grave_nontypes','foe_spells','first_strike','removed_first_strike','cast_adds_spell','player_hit'),
 MASTERWORK:(*COMMON,'short_equip','one_shared','two_shared','no_shared','foe_only','multitype_once','enter_shared','remove_shared','self_only','player_hit')})
EQUIP.update({SOUP:3,EXOSKELETON:2,SMASHER:3,SHIELD:4,PIKE:2,MASTERWORK:2})

class FollowerBoard(PilotBoard):
    def __init__(self,*a):
        self.poison=[0,0];self.armor=False;self.forced_destroy=set()
        super().__init__(*a)
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        host='Spined Wurm'if self.id==SMASHER else'Squire'if self.id==MASTERWORK else'Hill Giant'
        if self.id==SMASHER and m in('below_threshold','growth_enable'):host='Hill Giant'
        self.add('host',host,p)
        other='Squire'if self.id==SMASHER and m=='below_threshold'else'Scaled Wurm'if self.id==SMASHER else'Grizzly Bears'if self.id==MASTERWORK else'Hill Giant'
        self.add('other',other,p)
        away='Wall of Stone'if self.id==EXOSKELETON else'Scaled Wurm'if m=='recipient_lethal'else'Hill Giant'if self.id==PIKE and m in('first_strike','removed_first_strike')else'Squire'
        if self.id==SMASHER and m=='foreign_target':away='Wall of Stone'
        self.add('away',away,q)
        if m in('remove','removed_first_strike','removed_recipient','named_after_removal','indestructible_sacrifice'):
            self.add('removal','Boomerang'if self.id==SHIELD else'Disenchant',p,'hand')
        if m in('target_lost','bounce'):self.add('bounce','Unsummon'if m=='target_lost'else'Boomerang',p,'hand')
        if m in('damaged','other_damaged','indestructible','prevented'):self.add('hit','Shock',p,'hand')
        if m in('indestructible','indestructible_sacrifice'):self.add('plate','Darksteel Plate',p,'hand')
        if m=='prevented':self.add('armor','Magebane Armor',p,'hand')
        if m=='growth_enable'or m=='cast_adds_spell':self.add('growth','Giant Growth',p,'hand')
        if m=='lost_threshold':self.add('weaken','Disfigure',p,'hand')
        if m in('infect_noncombat','normal_other'):self.add('soul',"Soul's Fire",p,'hand')
        if self.id==SHIELD:
            if m in('named_own','named_foreign','named_after_removal'):
                who=q if m=='named_foreign'else p
                self.add('sword','Sword of Kaldra',who);self.add('helm','Helm of Kaldra',who)
            if m=='unnamed':self.add('unnamed','Bonesplitter',p)
            if m in('named_own','named_foreign','named_after_removal','unnamed','self_indestructible'):self.add('destroy_artifact','Disenchant',p,'hand')
            if m in('named_own','named_foreign'):self.add('destroy_helm','Disenchant',p,'hand')
            if m in('recipient_destroy','other_destroy','removed_recipient'):self.add('murder','Murder',p,'hand')
        if self.id==PIKE:
            if m=='grave_spells':
                self.add('grave_instant','Shock',p,'graveyard');self.add('grave_sorcery','Stone Rain',p,'graveyard')
            if m=='grave_nontypes':
                self.add('grave_creature','Grizzly Bears',p,'graveyard');self.add('grave_artifact','Ornithopter',p,'graveyard')
            if m=='foe_spells':
                self.add('foe_instant','Shock',q,'graveyard');self.add('foe_sorcery','Stone Rain',q,'graveyard')
        if self.id==MASTERWORK:
            if m in('one_shared','two_shared','remove_shared','player_hit'):self.add('ally','Elite Vanguard',p)
            if m=='two_shared':self.add('ally2','Glory Seeker',p)
            if m=='multitype_once':self.add('ally','Squire',p)
            if m=='enter_shared':self.add('ally','Elite Vanguard',p,'hand')
            if m=='remove_shared':self.add('ally_bounce','Unsummon',p,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def creature_types(self,r):
        text=self.oracle[self.objects[r]['name']]['type_line']
        if'Creature'not in text:return set()
        # Pinned ordinary Human/Soldier and nonmatching Bear/Wurm witnesses.
        return set(text.replace('—',' ').replace('â\u0080\u0094',' ').split())-{'Creature','Artifact','Legendary','Enchantment','â€”'}
    def bonus(self,r):
        base=self.temp.get(r,[0,0]).copy();n=self.minus.get(r,0);base=[x-n for x in base]
        if self.armor and r=='host':base=[base[0]+2,base[1]+4]
        if not self.enhanced(r):return base
        add={SOUP:(0,0),EXOSKELETON:(2,2),SMASHER:(3,0),SHIELD:(0,0),PIKE:(0,0),MASTERWORK:(0,0)}[self.id]
        if self.id==PIKE:
            count=sum(o['player']==self.owner and o['zone']=='graveyard'and any(t in self.oracle[o['name']]['type_line']for t in('Instant','Sorcery'))for o in self.objects.values())
            add=(count,0)
        if self.id==MASTERWORK:
            count=sum(ref!=r and self.live(ref)and o['player']==self.owner and bool(self.creature_types(r)&self.creature_types(ref))for ref,o in self.objects.items())
            add=(count,count)
        return[a+b for a,b in zip(base,add)]
    def state(self):
        super().state()
        if self.id==EXOSKELETON:
            for p in(0,1):self.emit('assert_poison',player=p,value=self.poison[p])
    def detached(self,old):
        if self.id==EXOSKELETON and old and self.live(old):self.move(old,'graveyard')
    def remove(self,*,bounce=False):
        is_bounce=bounce or self.id==SHIELD
        self.cast('bounce'if bounce else'removal','graveyard',target='source');old=self.equipped
        self.move('source','hand'if is_bounce else'graveyard');self.equipped=None;self.detached(old);self.state()
    def indestructible(self,r):return(self.id==SHIELD and self.enhanced(r))or(self.plate and r=='host')
    def packet(self,recipient,amount,*,combat=False,source=None):
        if not isinstance(recipient,int)and self.armor and recipient=='host'and not combat:return
        if source and self.id==EXOSKELETON and self.enhanced(source):
            if isinstance(recipient,int):self.poison[recipient]+=amount
            else:self.minus[recipient]=self.minus.get(recipient,0)+amount
        elif isinstance(recipient,int):self.life[recipient]-=amount
        else:self.marks[recipient]=self.marks.get(recipient,0)+amount
        if self.id==SOUP and self.enhanced(recipient)and amount>0:self.forced_destroy.add(recipient)
    def deaths(self):
        for r in list(self.objects):
            if self.live(r)and'Creature'in self.oracle[self.objects[r]['name']]['type_line']:
                zero=self.stat(r,'toughness')<=0
                destroy=self.marks.get(r,0)>=self.stat(r,'toughness')or r in self.forced_destroy
                if zero or destroy and not self.indestructible(r):
                    self.move(r,'graveyard')
                    if r==self.equipped:self.equipped=None
        self.forced_destroy.clear()
    def replay(self,action):
        self.emit('capture');self.emit('record_state');saved=deepcopy((self.objects,self.life,self.mana,self.tapped,self.equipped,self.temp,self.minus,self.marks,self.plate,self.active,self.poison,self.armor,self.forced_destroy))
        action();self.emit('restore');self.emit('assert_recorded_state');self.objects,self.life,self.mana,self.tapped,self.equipped,self.temp,self.minus,self.marks,self.plate,self.active,self.poison,self.armor,self.forced_destroy=deepcopy(saved);action()
    def fight_combat(self,*,incoming=False,block=False,block_allowed=True):
        if incoming:self.go(self.foe)
        else:self.age()
        attacker='away'if incoming else'host';blocker='host'if incoming else'away'
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=True
        self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        legal=block and block_allowed and not(self.id==SOUP and self.enhanced(attacker))
        if block:self.emit('block',blocker,other=attacker,value=int(legal))
        self.emit('advance_combat');self.choices();self.observe(attacker,'blocked',int(legal))
        self.emit('combat_damage');self.emit('resolve');self.choices()
        if legal:
            ap,bp=self.stat(attacker,'power'),self.stat(blocker,'power')
            first=self.id==PIKE and self.live('source')and self.equipped in(attacker,blocker)
            if first:
                striker=self.equipped;victim=blocker if striker==attacker else attacker
                self.packet(victim,self.stat(striker,'power'),combat=True,source=striker);self.deaths()
                if self.live(victim):self.packet(striker,self.stat(victim,'power'),combat=True,source=victim)
            else:
                dealt=min(ap,self.stat(blocker,'toughness'))if self.id==SMASHER and self.enhanced(attacker)else ap
                self.packet(blocker,dealt,combat=True,source=attacker);self.packet(attacker,bp,combat=True,source=blocker)
                if dealt<ap:self.packet(self.foe,ap-dealt,combat=True,source=attacker)
        else:self.packet(self.owner if incoming else self.foe,self.stat(attacker,'power'),combat=True,source=attacker)
        self.deaths();self.observe_damage();self.emit('end_combat');self.state()
    def armor_equip(self):
        self.cast('armor','battlefield');self.pool(self.owner,[2,0,0,0,0,0],fund=True)
        self.emit('choose_target','host',player=self.owner);self.emit('activate','armor',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.armor=True;self.state()
    def infect_spell(self):
        p=self.owner;src='other'if self.mode=='normal_other'else'host'
        self.pool(p,cost_from_oracle(self.oracle["Soul's Fire"]),fund=True);self.emit('choose_target',src,player=p);self.emit('choose_player',player=p,value=self.foe)
        self.emit('cast','soul',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.move('soul','graveyard')
        self.packet(self.foe,self.stat(src,'power'),source=src);self.state()
    def smasher_threshold(self):
        if self.mode=='below_threshold':
            self.pool(self.owner,[3,0,0,0,0,0],fund=True);self.emit('can_activate','source',value=0);self.state();return
        if self.mode=='growth_enable':
            self.cast('growth','graveyard',target='host');self.temp['host']=[3,3];self.state();self.equip();self.age();self.equipped=None;self.state();return
        self.equip();self.cast('weaken','graveyard',target='host');self.temp['host']=[-2,-2];self.equipped=None
        self.state();self.age();self.state()
    def destroy_artifact(self,target,*,immune,ref='destroy_artifact'):
        self.cast(ref,'graveyard',target=target)
        if not immune:self.move(target,'graveyard')
        self.state()
    def kill_creature(self,target):
        self.cast('murder','graveyard',target=target)
        if not self.indestructible(target):self.move(target,'graveyard')
        self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        m=self.mode
        if m=='unfunded':self.emit('cast','source',value=0);self.choices();self.state();return
        if m=='countered':self.countered();self.state();return
        self.cast('source','battlefield');self.state()
        if m=='offturn_equip':self.go(self.foe);self.pool(self.owner,[EQUIP[self.id],0,0,0,0,0],fund=True);self.emit('can_activate','source',value=0);self.state();return
        if m=='foreign_target':
            self.pool(self.owner,[EQUIP[self.id],0,0,0,0,0],fund=True);self.emit('probe_activation_target','source',other='away',index=-1,value=0);self.state();return
        if m=='short_equip':self.equip(short=True);return
        if m=='target_lost':self.equip(lost=True);return
        if m=='replay':self.replay(lambda:self.equip());return
        if self.id==SMASHER and m in('below_threshold','growth_enable','lost_threshold'):self.smasher_threshold();return
        if m in('indestructible','indestructible_sacrifice'):self.plate_equip()
        self.equip()
        if m=='move':self.equip('other');return
        if m=='remove':self.remove();return
        if m=='bounce':self.remove(bounce=True);return
        if m=='indestructible_sacrifice':self.remove();return
        if m=='prevented':self.armor_equip()
        if self.id==SOUP:
            if m=='player_hit':self.fight_combat(block=True);return
            if m in('damaged','indestructible','prevented','other_damaged'):self.spell_damage('other'if m=='other_damaged'else'host');return
        if self.id==EXOSKELETON:
            if m in('infect_noncombat','normal_other'):self.infect_spell();return
            if m in('player_hit','wither_blocker','wither_persists'):
                self.fight_combat(block=m!='player_hit')
                if m=='wither_persists':self.age();self.observe_damage();self.state()
                return
        if self.id==SMASHER and m=='trample':self.fight_combat(block=True);return
        if self.id==SHIELD:
            if m=='named_after_removal':self.remove()
            if m in('named_own','named_foreign','named_after_removal'):
                self.destroy_artifact('sword',immune=m!='named_after_removal')
                if m!='named_after_removal':self.destroy_artifact('helm',immune=True,ref='destroy_helm')
                return
            if m=='unnamed':self.destroy_artifact('unnamed',immune=False);return
            if m=='self_indestructible':self.destroy_artifact('source',immune=True);return
            if m=='removed_recipient':self.remove()
            if m in('recipient_destroy','removed_recipient','other_destroy'):self.kill_creature('other'if m=='other_destroy'else'host');return
            if m=='recipient_lethal':self.fight_combat(incoming=True,block=True);return
        if self.id==PIKE:
            if m=='removed_first_strike':self.remove()
            if m in('first_strike','removed_first_strike'):self.fight_combat(incoming=True,block=True);return
            if m=='cast_adds_spell':
                self.cast('growth','graveyard',target='host');self.temp['host']=[3,3];self.state();self.age();self.state();return
            if m=='player_hit':self.fight_combat();return
        if self.id==MASTERWORK:
            if m=='enter_shared':self.cast('ally','battlefield');self.state();return
            if m=='remove_shared':self.cast('ally_bounce','graveyard',target='ally');self.move('ally','hand');self.state();return
            if m=='player_hit':self.fight_combat();return

def Board(row,*args):
    return(PilotBoard if row['csvid']in PILOT_IDS else FollowerBoard)(row,*args)
