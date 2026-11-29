"""Paid continuous-control Auras, real native rebinding and printed riders."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import cost_from_oracle
from counter_condition_recurrence_recipes import exact
from aura_damage_and_lifecycle_riders_recipes import Board as AuraBoard
from activated_pump_discard_counter_costs_recipes import ZERO,ZONES
FAMILY='aura_control_and_recipient_riders'
PROFILE=Path(__file__).with_name('data')/'aura_control_and_recipient_riders_wave9_profiles.json'
ANNEX,STEAL,MIND,THREADS,INFECT,SPIRIT,DREAM,GAINS=1325,234,10446,7578,11433,12475,7827,14939
CONQUER,PERSUASION=1560,5653
FACE_DOWN=13252
COMMON=('steal','own','remove_aura','host_bounce','host_destroyed','countered','unfunded','short','wrong_color','lost_target','replay')
MODES={ANNEX:(*COMMON,'native_mana','release_mana','tapped_stays_tapped'),
 STEAL:(*COMMON,'artifact_ability','artifact_creature','nontap_ability'),
 MIND:(*COMMON,'new_control_sick','aged_attack','own_aged_attack'),
 THREADS:(*COMMON,'too_large','mana_value_boundary','new_control_sick','aged_attack'),
 INFECT:(*COMMON,'unblocked','blocked','noncombat_player','noncombat_creature','prevented','removed_infect'),
 SPIRIT:(*COMMON,'ground_block','reach_block','flying_block','removed_flying','own_aged_attack'),
 DREAM:(*COMMON,'untapped_rejected','untapped_response','later_untap','artifact_subject','land_subject'),
 GAINS:(*COMMON,'opponent_entry','own_entry','noncreature_entry','two_entries','shroud_entry')}
FOLLOWERS={CONQUER:MODES[ANNEX],PERSUASION:MODES[MIND]}
MODES.update(FOLLOWERS)
MODELS={ANNEX:'land_continuous_control',STEAL:'artifact_continuous_control',MIND:'creature_continuous_control',THREADS:'MV2_or_less_continuous_control',
 INFECT:'continuous_control_and_infect',SPIRIT:'continuous_control_plus2_stats_and_flying',DREAM:'tapped_as_cast_choice_then_continuous_control',GAINS:'continuous_control_opponent_entry_retarget',CONQUER:'land_continuous_control',PERSUASION:'creature_continuous_control'}
WITNESSES=frozenset(('Bonesplitter', 'Boomerang', 'Counterspell', 'Deadly Insect', 'Fog', 'Forest', 'Giant Spider', 'Gray Ogre', 'Grizzly Bears', 'Hill Giant', 'Hystrodon', 'Island', 'Millstone', 'Mountain', 'Murder', 'Naturalize', 'Plains', "Soul's Fire", 'Spined Wurm', 'Squire', 'Stone Rain', 'Suntail Hawk', 'Swamp', 'Triskelion', 'Twiddle', 'Wall of Stone'))
GAPS=(
 'Owner and controller are distinct. Every actual native control transfer is followed by bind_permanent at its real controller/unique current CSVID before live inspection or activation. Grave/hand cards use original-owner zone receipts; no stale-slot instance query.',
 'Cast-time custom target negatives use actual funded cast rejection with no legal eligible target and no forced illegal target plan. Preliminary local can_cast alone is not complete game legality.',
 'Threads uses actual paid face-down casting and paid face-up action, with registered Face-Down Creature13252 representation. The Morph callback acts immediately; existing resolve drains only its genuine bookkeeping proxy. No callback, mana-value, control or face-up setter.',
 'Complete paid-entry and declaration wrappers resolve mandatory work inline. No priority between ETB and Illusory Gains transfer is invented, and no AI/unused-choice/harness outcome is a game-rule known.',
 'Take Possession split-second and In Bolas\'s Clutches legendary clause remain outside this reserved model. No control-only substitute is claimed for those original held protocols.',
 'Two-player single-Aura control lifecycle and one-blocker combat only. Nested timestamp effects, multiplayer and independent trigger-order permutations are untested. Both seeded wallets are cleared; actual payments, real turns and capture/restore establish state.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal control Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=MODELS[csvid])
def variants(shape):return[f'{m}_{p}'for p in(0,1)for m in MODES[shape['csvid']]]
def validate_variants(shape,chosen):
    if type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape)):raise ValueError('distinct supported variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact typed declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses','representations'}or set(p['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in p['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group in('sources','witnesses'):
        for n,v in p[group].items():
            if not exact(oracle.get(n),v['oracle'])or not exact(rows.get(n),v['registry']):raise ValueError('Oracle/registry changed:'+n)
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card'or rows[n]['handler']in(None,'NULL','0'):raise ValueError('implemented normal source/witness required')
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
    r=p['representations']
    if set(r)!={'face_down'}or r['face_down']['csvid']!=FACE_DOWN or not exact(rows.get(r['face_down']['name']),r['face_down']):raise ValueError('actual registered Morph representation required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source identity required')
    result=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        result.append(dict(name=f'AuraControlAndRecipientRidersRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9015,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS))))
    return result

class Board(AuraBoard):
    def __init__(self,*a):
        self.owners={};self.prior={};self.sick={};self.poison=[0,0];self.hidden=False;self.fog=False
        super().__init__(*a)
    def add(self,*a,**kw):
        super().add(*a,**kw);self.owners[a[0]]=a[2];self.sick[a[0]]=False
    def move(self,r,zone):
        self.objects[r]['zone']=zone
        if zone!='battlefield':self.objects[r]['player']=self.owners[r]
        if r=='host'and zone!='battlefield':self.hidden=False
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode;hp=p if m in('own','own_aged_attack')else q
        host='Mountain'if self.id in(ANNEX,CONQUER) or m=='land_subject'else'Millstone'if self.id==STEAL or m=='artifact_subject'else'Grizzly Bears'if self.id==THREADS else'Hill Giant'
        if self.id==THREADS and m=='too_large':host='Hill Giant'
        if self.id==THREADS and m=='mana_value_boundary':host='Hystrodon'
        if self.id==STEAL and m in('artifact_creature','nontap_ability'):host='Triskelion'
        self.add('host',host,hp,'hand'if host in('Hystrodon','Triskelion')else'battlefield')
        self.add('other','Spined Wurm',p)
        away='Spined Wurm'if self.id==INFECT and m in('blocked','noncombat_creature')else'Giant Spider'if m=='reach_block'else'Suntail Hawk'if m=='flying_block'else'Squire'if self.id==SPIRIT else'Wall of Stone'
        self.add('away',away,p if m=='removed_flying'else q)
        if m in('remove_aura','replay','release_mana','removed_infect','removed_flying'):self.add('removal','Naturalize',p,'hand')
        if m=='host_bounce':self.add('bounce','Boomerang',p,'hand')
        if m=='lost_target':self.add('bounce','Boomerang',q,'hand')
        if m=='host_destroyed':self.add('kill','Stone Rain'if self.id in(ANNEX,CONQUER) else'Naturalize'if self.id==STEAL else'Murder',p,'hand')
        if(self.id==DREAM and m!='untapped_rejected')or m=='tapped_stays_tapped':self.add('tap','Twiddle',p,'hand')
        if m=='untapped_response':self.add('untap','Twiddle',q,'hand')
        if m=='later_untap':self.add('untap','Twiddle',p,'hand')
        if m in('noncombat_player','noncombat_creature','removed_infect'):self.add('fire',"Soul's Fire",q if m=='removed_infect'else p,'hand')
        if m=='prevented':self.add('fog','Fog',q,'hand')
        if self.id==GAINS and m in('opponent_entry','own_entry','two_entries','shroud_entry'):
            self.add('follow1','Deadly Insect'if m=='shroud_entry'else'Grizzly Bears',p if m=='own_entry'else q,'hand')
            if m=='two_entries':self.add('follow2','Gray Ogre',q,'hand')
        if m=='noncreature_entry':self.add('follow1','Bonesplitter',q,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def visible(self,r):return FACE_DOWN if r=='host'and self.hidden and self.live(r)else self.rows[self.objects[r]['name']]['csvid']
    def stat(self,r,prop):return(2 if r=='host'and self.hidden else int(self.oracle[self.objects[r]['name']][prop]))+self.bonus(r)[int(prop=='toughness')]
    def bonus(self,r):
        b=super().bonus(r)
        if self.id==SPIRIT and self.enhanced(r):b=[b[0]+2,b[1]+2]
        return b
    def state(self):
        self.emit('assert_stack',value=0)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_poison',player=p,value=self.poison[p]);self.pool(p)
            for zone,num in ZONES.items():
                counts=Counter(self.visible(r)for r,o in self.objects.items()if o['zone']==zone and o['player']==p)
                self.emit('assert_zone',player=p,zone=num,value=counts.total())
                for cid,n in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=num,index=cid,value=n)
        for r in self.objects:
            if not self.live(r):continue
            self.observe(r,'in_play',1);self.observe(r,'csvid',self.visible(r));self.observe(r,'tapped',int(self.tapped[r]))
            if self.creature(r):
                self.observe(r,'power',self.stat(r,'power'));self.observe(r,'toughness',self.stat(r,'toughness'));self.observe(r,'damage',self.marks.get(r,0))
                self.count(r,self.plus.get(r,0),'plus1');self.count(r,self.minus.get(r,0),'minus1')
    def transfer(self,r,p):
        old=self.objects[r]['player'];self.objects[r]['player']=p
        if old!=p:
            self.sick[r]=self.creature(r);self.emit('bind_permanent',r,player=p,index=-1,value=self.visible(r))
    def attach_source(self):
        if self.active!=self.owner:self.go(self.owner)
        self.cast('source','battlefield');self.attached='host';self.prior['host']=self.objects['host']['player'];self.transfer('host',self.owner);self.state()
    def remove_from_field(self,r,zone,*,death=False):
        if r=='source':
            target=self.attached;self.move(r,zone);self.attached=None
            if target and self.live(target):self.transfer(target,self.prior[target])
        elif r==self.attached:
            self.move(r,zone)
            if self.live('source'):self.move('source','graveyard')
            self.attached=None
        else:self.move(r,zone)
    def go(self,p,**kw):
        super().go(p,**kw)
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.sick[r]=False
        self.fog=False
    def replay(self,action):
        self.emit('capture');self.emit('record_state')
        names=('objects','life','mana','tapped','attached','minus','plus','marks','temp','armor','plate','equipment','caltrops','player_armor','damage_history','active','owners','prior','sick','poison','hidden','fog')
        saved=deepcopy([getattr(self,n)for n in names]);action();self.emit('restore');self.emit('assert_recorded_state')
        for n,v in zip(names,deepcopy(saved)):setattr(self,n,v)
        action()
    def packet(self,target,n,source,*,combat=False):
        if combat and self.fog:return
        if self.id==INFECT and self.enhanced(source):
            if isinstance(target,int):self.poison[target]+=n
            else:self.minus[target]=self.minus.get(target,0)+n
        else:super().packet(target,n,source,combat=combat)
    def twiddle(self,ref='tap',*,untap=False,response=False):
        self.pending(ref,target='host',response=response);self.emit('choose_dialog',player=self.objects[ref]['player'],value=int(untap))
        self.settle(response=response);self.move(ref,'graveyard');self.tapped['host']=not untap
    def prepare_host(self):
        if self.objects['host']['zone']=='hand':
            hp=self.objects['host']['player']
            if self.active!=hp:self.go(hp)
            if self.objects['host']['name']=='Hystrodon':
                self.pool(hp,[3,0,0,0,0,0],fund=True);self.emit('cast','host',value=1);self.mana[hp]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(hp)
                self.settle();self.move('host','battlefield');self.hidden=True
            else:self.cast('host','battlefield');self.plus['host']=3
            self.state()
        if self.active!=self.owner:self.go(self.owner)
        if 'tap'in self.objects:self.twiddle();self.state()
    def combat(self,*,block=False,allowed_block=True,age=True,allowed_attack=True):
        ap=self.objects['host']['player']
        if age:self.age_for(ap)
        self.emit('begin_attackers');self.emit('attack','host',value=int(allowed_attack))
        if allowed_attack:self.tapped['host']=True
        self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        if block:self.emit('block','away',other='host',value=int(allowed_block))
        legal=block and allowed_block;self.emit('advance_combat');self.choices();self.observe('host','blocked',int(legal))
        if self.mode=='prevented':self.cast('fog','graveyard');self.fog=True
        self.emit('combat_damage');self.emit('resolve');self.choices()
        if allowed_attack:
            if legal:
                a,b=self.stat('host','power'),self.stat('away','power');self.packet('away',a,'host',combat=True);self.packet('host',b,'away',combat=True)
            else:self.packet(1-ap,self.stat('host','power'),'host',combat=True)
            self.deaths()
        self.emit('end_combat');self.state()
    def fire(self,target):
        p=self.objects['fire']['player'];self.pool(p,self.price('fire'),fund=True);self.emit('choose_target','host',player=p)
        if isinstance(target,int):self.emit('choose_player',player=p,value=target)
        else:self.emit('choose_target',target,player=p)
        self.emit('cast','fire',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.move('fire','graveyard')
        self.packet(target,self.stat('host','power'),'host');self.deaths();self.state()
    def host_mana(self):
        p=self.objects['host']['player'];self.emit('activate','host',value=1);self.tapped['host']=True;self.mana[p][4]+=1;self.choices();self.state()
    def mill(self):
        p=self.objects['host']['player'];q=1-p;self.pool(p,[2,0,0,0,0,0],fund=True);self.emit('choose_player',player=p,value=q);self.emit('activate','host',value=1)
        self.mana[p]=ZERO.copy();self.tapped['host']=True;self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle()
        for i in(0,1):self.move(f'library{q}_{i}','graveyard')
        self.state()
    def trike(self):
        p=self.objects['host']['player'];self.emit('choose_target','other',player=p);self.emit('activate','host',value=1);self.plus['host']-=1;self.choices();self.emit('assert_stack',value=1);self.count('host',2);self.settle()
        self.packet('other',1,'host');self.state()
    def gains_entry(self,r):
        original=self.objects[r]['player'];self.cast(r,'battlefield')
        if self.creature(r)and original==self.foe:
            previous=self.attached;self.attached=None
            if previous and self.live(previous):self.transfer(previous,self.prior[previous])
            self.prior[r]=original;self.attached=r;self.transfer(r,self.owner)
        self.state()
    def reveal_boundary(self):
        p=self.objects['host']['player'];self.pool(p,[1,0,0,2,0,0],fund=True);self.emit('can_activate','host',value=1);self.emit('activate','host',value=1);self.mana[p]=ZERO.copy()
        self.hidden=False;self.move('source','graveyard');self.attached=None;self.emit('refresh');self.transfer('host',self.prior['host'])
        self.observe('host','csvid',self.visible('host'));self.observe('host','power',self.stat('host','power'));self.observe('host','toughness',self.stat('host','toughness'));self.pool(p)
        self.emit('resolve');self.emit('refresh');self.choices();self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.prepare_host();m=self.mode
        if m in('unfunded','short','wrong_color'):self.negative();return
        if m in('too_large','untapped_rejected'):
            self.pool(self.owner,self.price('source'),fund=True);self.emit('cast','source',value=0);self.choices();self.state();return
        if m=='countered':self.countered();self.state();return
        if m=='lost_target':self.lose_pending_target();return
        if m=='untapped_response':
            self.pending('source');self.emit('announce_spell','source');self.twiddle('untap',untap=True,response=True)
            self.move('source','battlefield');self.attached='host';self.prior['host']=self.objects['host']['player'];self.transfer('host',self.owner);self.state();return
        if m=='own_aged_attack':self.age_for(self.owner)
        self.attach_source()
        if m=='remove_aura':self.remove_aura();return
        if m=='replay':self.replay(self.remove_aura);return
        if m=='host_bounce':self.cast('bounce','graveyard',target='host');self.remove_from_field('host','hand');self.state();return
        if m=='host_destroyed':self.cast('kill','graveyard',target='host');self.remove_from_field('host','graveyard',death=True);self.state();return
        if m=='new_control_sick':self.combat(age=False,allowed_attack=False)
        if m in('aged_attack','own_aged_attack'):self.combat(age=m!='own_aged_attack')
        if m=='native_mana':self.host_mana()
        if m=='release_mana':self.remove_aura();self.host_mana()
        if m=='artifact_ability':self.mill()
        if m=='nontap_ability':self.trike()
        if m=='mana_value_boundary':self.reveal_boundary()
        if self.id==INFECT:
            if m in('unblocked','blocked','prevented'):self.combat(block=m=='blocked')
            if m in('noncombat_player','noncombat_creature'):self.fire(self.foe if m=='noncombat_player'else'away')
            if m=='removed_infect':self.remove_aura();self.fire(self.owner)
        if self.id==SPIRIT:
            if m in('ground_block','reach_block','flying_block'):self.combat(block=True,allowed_block=m!='ground_block')
            if m=='removed_flying':self.remove_aura();self.combat(block=True)
        if m=='later_untap':self.twiddle('untap',untap=True);self.state()
        if self.id==GAINS:
            if m in('opponent_entry','own_entry','noncreature_entry','two_entries','shroud_entry'):
                p=self.objects['follow1']['player']
                if self.active!=p:self.go(p)
                self.gains_entry('follow1')
                if m=='two_entries':self.gains_entry('follow2')
