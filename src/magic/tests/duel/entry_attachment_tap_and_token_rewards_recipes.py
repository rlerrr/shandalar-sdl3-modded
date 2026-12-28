"""Whole Oracle entry attachment, tap/untap and token rewards via real actions."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import step,cost_from_oracle
from activated_pump_discard_counter_costs_recipes import PaidBoard,ZERO,ZONES,ZONE_NAMES
from counter_condition_recurrence_recipes import exact

FAMILY='entry_attachment_tap_and_token_rewards'
PROFILE=Path(__file__).with_name('data')/'entry_attachment_tap_and_token_rewards_wave9_profiles.json'
WARCLUB,GOGGLES,HAMMER,ALARM,CAPTAIN,KITE,CHAMBER,SEED=7547,16417,17299,1063,12325,14124,6895,7737
COMMON=('countered','unfunded')
MODES={
 WARCLUB:('entry','opposing_entry','two_entries','equip','short_equip','offturn_equip','remove','replay',*COMMON),
 GOGGLES:('equip','short_equip','offturn_equip','remove',*COMMON),
 HAMMER:('entry','another_equipment','opposing_equipment','equip','short_equip','offturn_equip','indestructible','remove','replay',*COMMON),
 ALARM:('entry','opposing_entry','noncreature','own_untap','foe_untap','remove','replay',*COMMON),
 CAPTAIN:('entry','nonhuman','opposing_entry','tap','untap','short_ability','repeat_activation','replay',*COMMON),
 KITE:('entry','another_entry','opposing_entry','noncreature','no_target','flying','reach','replay',*COMMON),
 CHAMBER:('entry','opposing_entry','noncreature','tapped','token_entry','token_combat','replay',*COMMON),
 SEED:('entry','opposing_entry','nonland','two_entries','token_combat','replay',*COMMON)}
HUMAN={GOGGLES:('entry','nonmatching','opposing_entry','decline','replay'),HAMMER:('decline',),CAPTAIN:('decline_ability',)}
EQUIP={WARCLUB:(5,2,1),GOGGLES:(2,1,2),HAMMER:(4,2,0)}
TOKENS={'Myr':(0,1,('Myr',)),'Snake':(8,0,('Snake',)),'Squirrel':(8,0,('Squirrel',))}
WITNESSES=frozenset(('Bonesplitter', 'Chatter of the Squirrel', 'Counterspell', 'Darksteel Relic', 'Diregraf Ghoul', 'Disenchant', 'Elf Warrior', 'Elvish Mystic', 'Elvish Promenade', 'Etherium Sculptor', 'Forest', 'Giant Spider', 'Grizzly Bears', 'Insect', 'Isamaru, Hound of Konda', 'Island', 'Jungle Shrine', 'Mountain', 'Murder', 'Myr', 'Plains', 'Snake', 'Squire', 'Squirrel', 'Swamp', 'Twiddle', 'Walking Atlas'))
GAPS=(
 'Entry triggers resolve inline through ordinary wrappers; no invented response priority after trigger creation.',
 'Optional human acceptance/decline uses actual production offers. Automatic AI strategic refusal is not a rules baseline.',
 'Inventor\'s Goggles automatic Artificer attachment is calibrated for human acceptance only; both seats exercise its actual normal paid equip/stat clauses. Foreign optional execution and an arbitrary AI valuation choice are not claimed.',
 'Triggered target-filter introspection and simultaneous entry batches are not observed; actual legal target/no-target boards and printed effect receipts are used.',
 'No coverage is claimed for held Cloak and Dagger/Obsidian Battle-Axe foreign optional attachment components.')

@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed normal primary required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'])
def variants(shape):
    c=shape['csvid'];return [f'{m}_{p}'for p in(0,1)for m in MODES[c]+(HUMAN.get(c,())if p==0 else())]
def validate_variants(shape,chosen):
    if(type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)
       or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape))):raise ValueError('distinct supported variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if(d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2
       or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']):raise ValueError('exact typed declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses'}or set(data['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in data['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in data.items():
        for name,pin in pins.items():
            if not exact(oracle.get(name),pin['oracle'])or not exact(rows.get(name),pin['registry']):raise ValueError('Oracle/registry changed:'+name)
            if rows[name]['kind']!='card'or oracle[name]['layout']not in('normal','token'):raise ValueError('normal source/native token witness required')
            if group=='sources'and(rows[name]['handler']in(None,'NULL','0','card_dummy')or oracle[name]['layout']!='normal'):raise ValueError('implemented primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact identity required')
    cases=[]
    for v in chosen:
        m,p=v.rsplit('_',1);b=Board(rows[name],int(p),m,rows,oracle);b.run()
        cases.append(dict(name=f'EntryAttachmentTapAndTokenRewardsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9009,
            setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS))))
    return cases

class Board(PaidBoard):
    def __init__(self,*args):
        self.mana=[ZERO.copy(),ZERO.copy()];self.tapped={};self.attachments={};self.token_number=Counter();self.damage={}
        super().__init__(*args)
    def emit(self,op,ref='',other='',prop='',*,player=None,value=None,zone=None,index=None,color=None):
        vals={k:v for k,v in(('player',player),('value',value),('index',index),('color',color))if v is not None}
        if ref:vals['ref']=ref
        if other:vals['other']=other
        if prop:vals['property']=prop
        if zone is not None:vals['zone']=ZONE_NAMES.get(zone,zone)
        self.steps.append(step(op,**vals))
    def add(self,*a,**kw):
        super().add(*a,**kw);self.tapped[a[0]]=False
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        self.add('home','Grizzly Bears',p);self.add('other','Squire',p)
        if m!='no_target':self.add('away','Giant Spider'if m=='reach'else'Grizzly Bears',q)
        self.add('land','Island',p);self.add('foeland','Island',q)
        if self.id in EQUIP:
            first='Etherium Sculptor'if self.id==GOGGLES and m not in('nonmatching',)else'Squire'
            self.add('first',first,q if m=='opposing_entry'else p,'hand')
            if m=='two_entries':self.add('second','Grizzly Bears',p,'hand')
            if m in('another_equipment','opposing_equipment'):self.add('extra','Bonesplitter',q if m=='opposing_equipment'else p,'hand')
        elif self.id==ALARM:
            self.add('first','Darksteel Relic'if m=='noncreature'else'Squire',q if m=='opposing_entry'else p,'hand')
        elif self.id==CAPTAIN:
            self.add('first','Grizzly Bears'if m=='nonhuman'else'Squire',q if m=='opposing_entry'else p,'hand')
        elif self.id==KITE:self.add('first','Darksteel Relic'if m=='noncreature'else'Squire',q if m=='opposing_entry'else p,'hand')
        elif self.id==CHAMBER:self.add('first','Darksteel Relic'if m=='noncreature'else'Grizzly Bears',q if m=='opposing_entry'else p,'hand')
        else:
            self.add('first','Grizzly Bears'if m=='nonland'else'Forest',q if m=='opposing_entry'else p,'hand')
            if m=='two_entries':self.add('atlas','Walking Atlas',p,'hand');self.add('second','Forest',p,'hand')
        for i in range(3):self.add('twiddle'+str(i),'Twiddle',p,'hand')
        if m=='remove':self.add('removal','Disenchant',p,'hand')
        if m=='indestructible':self.add('murder','Murder',q,'hand')
        if m=='token_entry':self.add('chatter','Chatter of the Squirrel',p,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def pool(self,p,vals=None,*,fund=False):
        if vals is None:vals=self.mana[p]
        super().pool(p,vals,fund=fund)
        if fund:self.mana[p]=list(vals)
    def pending(self,ref,*,response=False,target=None):
        item=self.objects[ref];p=item['player'];o=self.oracle[item['name']]
        fee=ZERO.copy()if o['mana_cost']=='{0}'else cost_from_oracle(o)
        self.pool(p,fee,fund=True)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast_response'if response else'cast',ref,value=1);self.mana[p]=ZERO.copy()
        self.choices();self.emit('assert_stack',value=2 if response else 1);self.pool(p)
    def creature(self,r):return'Creature'in self.oracle[self.objects[r]['name']]['type_line']
    def live(self,r):return self.objects[r]['zone']=='battlefield'
    def bonus(self,r):
        b=[0,0]
        for e,host in self.attachments.items():
            if host==r and self.live(e):
                pair=(2,0)if e=='extra'else EQUIP[self.id][1:]
                b=[x+y for x,y in zip(b,pair)]
        return b
    def state(self):
        self.emit('assert_stack',value=0)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.pool(p)
            for z,num in ZONES.items():
                counts=Counter(o['name']for o in self.objects.values()if o['player']==p and o['zone']==z)
                self.emit('assert_zone',player=p,zone=num,value=counts.total())
                for name,n in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=num,index=self.rows[name]['csvid'],value=n)
        for r,o in self.objects.items():
            if not self.live(r)or o.get('unbound'):continue
            self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
            if self.creature(r):
                for prop,b in zip(('power','toughness'),self.bonus(r)):self.observe(r,prop,int(self.oracle[o['name']][prop])+b)
    def source(self):
        self.pending('source')
        if self.id==HAMMER:
            self.emit('choose_cancel_target',player=self.owner)if self.mode=='decline'else self.emit('choose_target','home',player=self.owner)
        if self.id==KITE and'away'in self.objects:self.emit('choose_target','away',player=self.owner)
        self.emit('resolve');self.emit('refresh');self.move('source','battlefield')
        if self.id==HAMMER and self.mode!='decline':self.attachments['source']='home'
        if self.id==KITE and'away'in self.objects:self.tapped['away']=True
        self.choices();self.state()
    def go(self,p,**kw):
        assert all(m==ZERO for m in self.mana)
        PaidBoard.go(self,p,**kw);self.damage.clear()
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p and not(self.id==ALARM and self.live('source')and self.creature(r)):self.tapped[r]=False
    def age(self):self.go(self.foe);self.go(self.owner)
    def twiddle(self,r,i=0,untap=False):
        ref='twiddle'+str(i);self.pending(ref,target=r)
        self.emit('choose_dialog',player=self.owner,value=1 if untap else 0);self.emit('resolve');self.move(ref,'graveyard')
        self.tapped[r]=not untap;self.choices();self.emit('assert_stack',value=0);self.observe(r,'tapped',int(not untap));self.pool(self.owner)
    def enter(self,ref='first',take=True):
        obj=self.objects[ref];p=obj['player'];name=obj['name'];land='Land'in self.oracle[name]['type_line']
        if p!=self.active:self.go(p)
        if not land:self.pending(ref)
        watch=self.live('source');own=p==self.owner;creature='Creature'in self.oracle[name]['type_line'];artifact='Artifact'in self.oracle[name]['type_line']
        if watch and self.id==GOGGLES and own and'Artificer'in self.oracle[name]['type_line']and take:self.emit('choose_trigger_source','source',player=self.owner)
        if watch and self.id==HAMMER and artifact and'Equipment'in self.oracle[name]['type_line']and own:self.emit('choose_target','other',player=self.owner)
        if watch and self.id==KITE and creature and own and'away'in self.objects:self.emit('choose_target','away',player=self.owner)
        self.emit('play_land',ref,value=1)if land else self.emit('resolve')
        self.move(ref,'battlefield')
        if watch and self.id==WARCLUB and own and creature:self.attachments['source']=ref
        if watch and self.id==GOGGLES and own and'Artificer'in self.oracle[name]['type_line']and take:self.attachments['source']=ref
        if watch and self.id==HAMMER and own and'Equipment'in self.oracle[name]['type_line']:self.attachments[ref]='other'
        if watch and self.id==ALARM and creature:
            for r in self.objects:
                if self.live(r)and self.creature(r):self.tapped[r]=False
        if watch and self.id==CAPTAIN and own and'Human'in self.oracle[name]['type_line']:self.tapped['source']=False
        if watch and self.id==KITE and own and creature and'away'in self.objects:self.tapped['away']=True
        if watch and self.id==CHAMBER and creature and not self.tapped['source']:self.create_token('Myr',p)
        if watch and self.id==SEED and land:self.create_token('Snake',p)
        self.emit('refresh');self.choices();self.state()
    def create_token(self,name,p):
        index=self.token_number[(p,name)];self.token_number[(p,name)]+=1
        r=f'token{p}_{name}_{index}';self.objects[r]=dict(name=name,player=p,zone='battlefield',token=True,unbound=True);self.tapped[r]=False
        color,artifact,types=TOKENS[name];cid=self.rows[name]['csvid']
        for prop,v in(('token',1),('color',color),('artifact',artifact),('power',1),('toughness',1),('tapped',0),('attacking',0),*((f'subtype_{t}',1)for t in types)):
            self.emit('assert_matching_permanents',prop=prop,player=p,index=cid,value=v)
    def equip(self,target='home',short=False):
        # A real untapped Island is otherwise a legal extra mana source.
        if short:self.twiddle('land',2);self.state()
        fee=EQUIP[self.id][0];self.pool(self.owner,[fee-int(short),0,0,0,0,0],fund=True)
        self.emit('can_activate','source',value=int(not short))
        if short:self.state();return
        self.emit('choose_target',target,player=self.owner);self.emit('activate','source',value=1);self.mana[self.owner]=ZERO.copy()
        self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.emit('resolve');self.attachments['source']=target
        self.choices();self.state()
    def remove(self):
        self.cast('removal','graveyard',target='source');self.move('source','graveyard');self.state()
    def replay(self,action):
        self.emit('capture');self.emit('record_state')
        saved=deepcopy((self.objects,self.life,self.mana,self.tapped,self.attachments,self.token_number,self.damage,self.active))
        action();self.emit('restore');self.emit('assert_recorded_state')
        self.objects,self.life,self.mana,self.tapped,self.attachments,self.token_number,self.damage,self.active=deepcopy(saved);action()
    def combat(self,ref,*,reach=False):
        self.age();self.emit('begin_attackers');self.emit('attack',ref,value=1);self.emit('finish_attackers');self.choices()
        self.tapped[ref]=True;self.observe(ref,'attacking',1);self.emit('begin_blockers')
        if self.id==KITE:self.emit('block','away',other=ref,value=int(reach))
        self.emit('advance_combat');self.choices();self.emit('combat_damage');self.emit('resolve');self.choices()
        if reach:self.observe(ref,'damage',2);self.observe('away','damage',3)
        else:self.life[self.foe]-=int(self.oracle[self.objects[ref]['name']]['power'])+self.bonus(ref)[0]
        self.emit('end_combat');self.state()
    def activate_captain(self,untap=False,short=False,decline=False):
        # Keep real turn aging, but exhaust the otherwise-payable Island.
        if short:self.twiddle('land',2);self.state()
        self.pool(self.owner,[0 if short else 1,0,1,0,0,0],fund=True);self.emit('can_activate','source',value=int(not short))
        if short:self.state();return
        self.emit('choose_target','away',player=self.owner);self.emit('activate','source',value=1);self.mana[self.owner]=ZERO.copy();self.tapped['source']=True
        self.choices();self.emit('assert_stack',value=1);self.pool(self.owner)
        self.emit('choose_dialog',player=self.owner,value=2 if decline else 1 if untap else 0);self.emit('resolve')
        if not decline:self.tapped['away']=not untap
        self.choices();self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        if self.mode=='unfunded':
            if self.id==GOGGLES:self.twiddle('land',2);self.state()
            self.emit('cast','source',value=0);self.choices();self.state();return
        if self.mode=='countered':self.countered();self.enter();self.state();return
        self.source();m=self.mode
        if self.id in EQUIP:
            if m=='decline'and self.id==HAMMER:return
            if m=='offturn_equip':
                self.go(self.foe);self.pool(self.owner,[EQUIP[self.id][0],0,0,0,0,0],fund=True);self.emit('can_activate','source',value=0);self.state();return
            if m in('equip','short_equip'):self.equip('other'if self.id==HAMMER else'home',m=='short_equip');return
            if self.id==GOGGLES and m=='remove':self.equip()
            if m=='remove':
                if self.id==WARCLUB:self.enter()
                self.remove();return
            if m=='indestructible':self.cast('murder','graveyard',target='home');self.state();return
            if m in('another_equipment','opposing_equipment'):self.enter('extra');return
            action=lambda:self.enter(take=m!='decline')
            if m=='replay':self.replay(action)
            else:action()
            if m=='two_entries':self.enter('second')
            return
        if self.id==ALARM:
            self.twiddle('home');self.twiddle('away',1);self.twiddle('foeland',2)
            if m in('own_untap','foe_untap','remove'):
                if m=='remove':self.remove()
                self.go(self.foe);self.state()
                if m!='foe_untap':self.go(self.owner);self.state()
            elif m=='replay':self.replay(lambda:self.enter())
            else:self.enter()
            return
        if self.id==CAPTAIN:
            if m in('tap','untap','short_ability','repeat_activation','decline_ability'):
                self.age()
                if m=='untap':self.twiddle('away')
                self.activate_captain(untap=m=='untap',short=m=='short_ability',decline=m=='decline_ability')
                if m=='repeat_activation':self.enter();self.activate_captain(untap=True)
            else:
                self.twiddle('source')
                self.replay(lambda:self.enter())if m=='replay'else self.enter()
            return
        if self.id==KITE:
            if m in('flying','reach'):self.combat('source',reach=m=='reach')
            elif m=='entry'or m=='no_target':pass
            else:
                # Make the repeated tap observable instead of tapping an
                # already-tapped target from the source's own entry.
                self.twiddle('away',untap=True)
                self.replay(lambda:self.enter())if m=='replay'else self.enter()
            return
        if m=='token_entry':
            self.cast('chatter','graveyard');self.create_token('Squirrel',self.owner);self.state();return
        if m=='tapped':self.twiddle('source')
        if m=='two_entries':self.cast('atlas','battlefield');self.age()
        if m=='replay':self.replay(lambda:self.enter())
        else:self.enter()
        if m=='two_entries':
            self.emit('can_activate','atlas',value=1);self.emit('activate','atlas',value=1);self.tapped['atlas']=True;self.emit('assert_stack',value=1)
            self.emit('choose_zone_card',player=self.owner,value=self.rows['Forest']['csvid']);self.emit('resolve');self.move('second','battlefield')
            self.create_token('Snake',self.owner);self.choices();self.state()
        if m=='token_combat':
            name='Myr'if self.id==CHAMBER else'Snake';r=f'token{self.owner}_{name}_0'
            self.emit('bind_permanent_copy',r,player=self.owner,index=0,value=self.rows[name]['csvid']);self.objects[r]['unbound']=False;self.combat(r)

# Additive follower adapters. The calibrated eight-card implementation above
# is retained verbatim; the factory routes those identities to that same class.
PilotBoard=Board
PILOT_IDS=frozenset(MODES)
SAI,HERO,RIG,AMULET,GOLEM,GUARD,COURT,LUMEN,TECTONIC,HIVEMASTER=12531,14567,15038,10720,7012,12231,12913,6715,5141,6469
MODES.update({
 SAI:('entry','opposing_entry','two_entries','equip','short_equip','offturn_equip','remove','replay',*COMMON),
 HERO:('entry','nonmatching','opposing_entry','equip','short_equip','offturn_equip','remove','replay',*COMMON),
 RIG:('entry','opposing_entry','two_entries','equip','short_equip','offturn_equip','remove','replay',*COMMON),
 AMULET:('entry','tapped_creature','opposing_entry','untapped_entry','nonland','mana','remove','replay',*COMMON),
 GOLEM:('entry','opposing_entry','nonartifact','own_untap','remove','replay',*COMMON),
 GUARD:('entry','opposing_entry','noncreature','token_entry','remove','replay',*COMMON),
 COURT:('entry','nonwhite','opposing_entry','noncreature','no_target','next_untap','remove','replay',*COMMON),
 LUMEN:('entry','own_target','land_target','opposing_entry','nonartifact','flying','remove','replay',*COMMON),
 TECTONIC:('entry','opposing_entry','nonland','next_untap','reset','remove','replay',*COMMON),
 HIVEMASTER:('entry','opposing_entry','nonelf','token_entry','token_combat','remove','replay',*COMMON)})
HUMAN.update({SAI:('decline',),HERO:('decline',),RIG:('decline',),GOLEM:('decline',),LUMEN:('decline',),HIVEMASTER:('decline',)})
EQUIP.update({SAI:(2,1,1),HERO:(4,3,2),RIG:(2,1,1)})
TOKENS.update({'Insect':(8,0,('Insect',)),'Elf Warrior':(8,0,('Elf','Warrior'))})

class FollowerBoard(PilotBoard):
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        self.add('home','Grizzly Bears',p);self.add('other','Squire',p)
        if m!='no_target':self.add('away','Grizzly Bears',q)
        self.add('land','Island',p);self.add('foeland','Island',q)
        if self.id in(SAI,HERO,RIG):name='Isamaru, Hound of Konda'if self.id==HERO and m!='nonmatching'else'Squire'
        elif self.id==AMULET:name='Diregraf Ghoul'if m=='tapped_creature'else'Squire'if m=='nonland'else'Forest'if m=='untapped_entry'else'Jungle Shrine'
        elif self.id==GOLEM:name='Squire'if m=='nonartifact'else'Darksteel Relic'
        elif self.id==GUARD:name='Darksteel Relic'if m=='noncreature'else'Squire'
        elif self.id==COURT:name='Darksteel Relic'if m=='noncreature'else'Grizzly Bears'if m=='nonwhite'else'Squire'
        elif self.id==LUMEN:name='Squire'if m=='nonartifact'else'Darksteel Relic'
        elif self.id==TECTONIC:name='Squire'if m=='nonland'else'Forest'
        else:name='Squire'if m=='nonelf'else'Elvish Mystic'
        self.add('first',name,q if m=='opposing_entry'else p,'hand')
        if m in('two_entries','reset'):self.add('second','Grizzly Bears'if self.id in(SAI,RIG)else'Forest',p,'hand')
        if self.id==TECTONIC:self.add('land2','Forest',p);self.add('foeland2','Forest',q)
        for i in range(3):self.add('twiddle'+str(i),'Twiddle',p,'hand')
        if m=='remove':self.add('removal','Disenchant'if self.id in(SAI,HERO,RIG,AMULET,GOLEM,TECTONIC)else'Murder',p,'hand')
        if m=='token_entry':self.add('token_spell','Elvish Promenade'if self.id==HIVEMASTER else'Chatter of the Squirrel',p,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def go(self,p,**kw):
        was=self.tapped.get('source',False);super().go(p,**kw)
        if self.id==GOLEM and self.live('source')and p==self.owner:self.tapped['source']=was
    def remove(self):
        self.cast('removal','graveyard',target='source');self.move('source','graveyard');self.state()
    def enter(self,ref='first',take=True):
        obj=self.objects[ref];p=obj['player'];record=self.oracle[obj['name']]
        if p!=self.active:self.go(p)
        own=p==self.owner;watch=self.live('source');creature='Creature'in record['type_line'];artifact='Artifact'in record['type_line'];land='Land'in record['type_line']
        qualified=(creature and own if self.id in(SAI,RIG)else creature and own and'Legendary'in record['type_line']if self.id==HERO else
            creature and own and'W'in record.get('colors',())if self.id==COURT else artifact and own if self.id==LUMEN else artifact if self.id==GOLEM else
            creature and'Elf'in record['type_line']if self.id==HIVEMASTER else False)
        optional=self.id in(SAI,HERO,RIG,LUMEN,HIVEMASTER,GOLEM)
        if not land:self.pending(ref)
        if watch and qualified and optional and take and self.owner==0:self.emit('choose_trigger_source','source',player=self.owner)
        target='home'if self.mode=='own_target'else'foeland'if self.mode=='land_target'else'away'
        if watch and qualified and take and self.id in(COURT,LUMEN)and target in self.objects:self.emit('choose_target',target,player=self.owner)
        self.emit('play_land',ref,value=1)if land else self.emit('resolve');self.move(ref,'battlefield')
        if obj['name']=='Jungle Shrine'or obj['name']=='Diregraf Ghoul':self.tapped[ref]=True
        if watch:
            if self.id in(SAI,HERO,RIG)and qualified and take:self.attachments['source']=ref
            if self.id==AMULET and own and self.tapped[ref]:self.tapped[ref]=False
            if self.id==GOLEM and artifact and take:self.tapped['source']=False
            if self.id==GUARD and creature:self.tapped['source']=False
            if self.id in(COURT,LUMEN)and qualified and take and target in self.objects:self.tapped[target]=True
            if self.id==TECTONIC and land:
                for r,o in self.objects.items():
                    if self.live(r)and o['player']==p and'Land'in self.oracle[o['name']]['type_line']:self.tapped[r]=True
            if self.id==HIVEMASTER and qualified and take:self.create_token('Insect',self.owner)
        self.emit('refresh');self.choices();self.state()
    def flying_combat(self):
        self.age();self.emit('begin_attackers');self.emit('attack','source',value=1);self.emit('finish_attackers');self.choices();self.tapped['source']=True
        self.emit('begin_blockers');self.emit('block','away',other='source',value=0);self.emit('advance_combat');self.choices()
        self.emit('combat_damage');self.emit('resolve');self.choices();self.life[self.foe]-=1;self.emit('end_combat');self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        m=self.mode
        if m=='unfunded':
            # Clear all real mana sources, not just floating pools. The same
            # fully paid Twiddle preparation calibrated the original pilot.
            self.twiddle('land',2)
            if self.id==TECTONIC:self.twiddle('land2',1)
            self.state();self.emit('cast','source',value=0);self.choices();self.state();return
        if m=='countered':self.countered();self.enter();self.state();return
        self.source()
        if self.id in(SAI,HERO,RIG):
            if m=='offturn_equip':
                self.go(self.foe);self.pool(self.owner,[EQUIP[self.id][0],0,0,0,0,0],fund=True);self.emit('can_activate','source',value=0);self.state();return
            if m in('equip','short_equip'):self.equip(short=m=='short_equip');return
            if m=='remove':self.enter();self.remove();return
            action=lambda:self.enter(take=m!='decline')
            self.replay(action)if m=='replay'else action()
            if m=='two_entries':self.enter('second')
            return
        if self.id==AMULET:
            if m=='remove':self.remove()
            self.replay(lambda:self.enter())if m=='replay'else self.enter()
            if m=='mana':
                self.emit('require_can_activate','first',value=1);self.emit('choose_color',player=self.owner,value=4);self.emit('activate','first',value=1)
                self.mana[self.owner][4]=1;self.tapped['first']=True;self.choices();self.state()
            return
        if self.id in(GOLEM,GUARD):
            self.twiddle('source')
            if m=='own_untap':self.age();self.state();return
            if m=='remove':self.remove()
            if m=='token_entry':
                self.cast('token_spell','graveyard');self.create_token('Squirrel',self.owner)
                if self.live('source'):self.tapped['source']=False
                self.state();return
            action=lambda:self.enter(take=m!='decline')
            self.replay(action)if m=='replay'else action();return
        if self.id in(COURT,LUMEN):
            if m=='flying':self.flying_combat();return
            if m=='remove':self.remove()
            action=lambda:self.enter(take=m!='decline')
            self.replay(action)if m=='replay'else action()
            if m=='next_untap':self.go(self.foe);self.state()
            return
        if self.id==TECTONIC:
            if m=='remove':self.remove()
            self.replay(lambda:self.enter())if m=='replay'else self.enter()
            if m in('next_untap','reset'):
                if self.active==self.owner:self.go(self.foe)
                self.go(self.owner);self.state()
                if m=='reset':self.enter('second')
            return
        if m=='remove':self.remove()
        if m=='token_entry':
            # Hivemaster itself is the only actual Elf before this paid spell.
            # It creates one real Elf Warrior, excluded by the nontoken clause.
            self.cast('token_spell','graveyard');self.create_token('Elf Warrior',self.owner);self.state();return
        self.replay(lambda:self.enter())if m=='replay'else self.enter(take=m!='decline')
        if m=='token_combat':
            r=f'token{self.owner}_Insect_0';self.emit('bind_permanent_copy',r,player=self.owner,index=0,value=self.rows['Insect']['csvid'])
            self.objects[r]['unbound']=False
            # Source Oracle creates a plain green Insect: a real ground block
            # independently rejects inheriting the generic Oracle token alias's
            # unrelated flying/black traits. Source-printed traits govern.
            self.age();self.emit('begin_attackers');self.emit('attack',r,value=1);self.emit('finish_attackers');self.choices();self.tapped[r]=True
            self.emit('begin_blockers');self.emit('block','away',other=r,value=1);self.emit('advance_combat');self.choices()
            self.emit('combat_damage');self.emit('resolve');self.objects[r]['zone']='gone';self.choices();self.observe('away','damage',1)
            self.emit('end_combat');self.state()

def Board(record,*args):
    return(PilotBoard if record['csvid']in PILOT_IDS else FollowerBoard)(record,*args)
