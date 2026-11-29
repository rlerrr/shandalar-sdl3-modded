"""Paid dynamic attachment controls: independent counts, type gates and riders."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from recipes import card,step,cost_from_oracle,COLORS
from counter_condition_recurrence_recipes import exact
FAMILY='attachment_count_and_type_receipts'
PROFILE=Path(__file__).with_name('data')/'attachment_count_and_type_receipts_wave9_profiles.json'

APPROACH,GLEAM,SKILL,HOPE,WORD,SNOW,SHIELD,FLAIL=12921,14923,15805,15854,17894,2105,14172,16595
SCENES={APPROACH:'recipient_grave',GLEAM:'counters_vigilance_bolster',SKILL:'Human_trample',HOPE:'Human_first_strike',WORD:'three_word_name',SNOW:'attacking_snow',SHIELD:'creature_count_prevention',FLAIL:'color_count_cast_lock'}
ACTORS={cid:i%2 for i,cid in enumerate(SCENES)}
MODES={cid:(scene,)for cid,scene in SCENES.items()}
CONTROL_VARIANTS={cid:(f'{scene}_{ACTORS[cid]}',)for cid,scene in SCENES.items()}
WITNESSES=frozenset(('Common Bond', 'Counterspell', 'Darksteel Ingot', 'Fog', 'Forest', 'Giant Growth', 'Grizzly Bears', 'Hill Giant', 'Island', 'Lightning Bolt', 'Merfolk of the Pearl Trident', 'Mountain', 'Murder', 'Naturalize', 'Ornithopter', 'Plains', 'Raging Goblin', 'Raise the Alarm', 'Snow-Covered Forest', 'Snow-Covered Island', 'Snow-Covered Mountain', 'Snow-Covered Plains', 'Soldier', 'Squire', 'Stone Rain', 'Swamp', 'Unsummon', 'Walking Corpse', 'Wall of Stone', 'Watchwolf', 'Woodland Changeling'))
ZERO=[0]*6;ZONES={'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
GAPS=(
 'Diagnostic one-control-per-card packet only, not complete pilot. Whole Oracle remains pinned; quantitative/recipient/type/removal/payment/counter/replay boundaries await calibration. No prospective Known is inferred.',
 'Counts are independent actual printed Oracle sets and causal paid actions: no raw snow/Basic/Human/name/haste/first-strike/trample/protection getter, synthetic counter/history/state/attachment setter or output-derived expectation.',
 'Gleam own-recipient W/T Bolster execution uses actual granted pair bridge and uniquely least-tough real creature. Foreign recipient execution is held at known actor/provider bridge limitation; availability query is never misreported as foreign execution.',
 'Word count uses pinned ordinary English three-word Wall of Stone, never the native word helper result. No arbitrary name change/exotic long-name exception claims. Snow counts use physically printed Snow-Covered lands, never native supertype sentinel.',
 'Flail lock tests actual funded legal targetless opponent Instant response during source controller turn while attached. Raw local can_cast alone is not lock evidence. Actual cast failure, unchanged wallet/hand/parent stack and ordinary parent resolution are independently expected; no forced chooser or unsupported mode0 timing claim.',
 'All seeded pools clear; exact printed costs paid. Counterspell responses in later matrix must use the actual parent context without surplus target intent. These sparse controls perform no speculative countered branch.',
 'All other-player setup/targets use real legal Aura or source-specific Equip rules. Human/AI choices are only actually offered native targets, no arbitrary AI policy expectation. Ordinary derived PT, live counters, damage/life/zones/tap and stack are supported receipts.')
# Ordinary same-controller provider activation is the native nonmana grant path.
# The granted-mana pair wrapper requires EA_MANA_SOURCE, absent on Gleam.
GLEAM_GAPS=tuple(x.replace('actual granted pair bridge','ordinary nonmana same-controller provider CAN_ACTIVATE/ACTIVATE path')for x in GAPS)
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
            if oracle[n]['layout']not in(('normal',)if group=='sources'else('normal','token'))or rows[n]['kind']!='card'or rows[n]['handler']in(None,'NULL','0'):raise ValueError('normal implemented witness required')
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source required')
    out=[]
    for variant in chosen:
        mode,p=variant.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        out.append(dict(name=f'AttachmentCountAndTypeReceiptsRecipe_{csvid}_{variant}',card=name,fixture='empty_main',seed=9026,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GLEAM_GAPS if csvid==GLEAM else GAPS)if variant in CONTROL_VARIANTS[csvid]else list(MATRIX_GAPS))))
    return out

class Board:
    def __init__(self,row,owner,mode,rows,oracle):
        self.id,self.name,self.owner,self.foe,self.mode=row['csvid'],row['name'],owner,1-owner,mode
        self.rows,self.oracle=rows,oracle;self.setup=[];self.steps=[];self.objects={};self.tapped={};self.attached={};self.mana=[ZERO.copy(),ZERO.copy()];self.life=[20,20];self.marks={};self.active=owner;self.crown_active=False;self.equipped=None;self.counters={};self.attacking=False;self.pump=0
        p,q=owner,1-owner;self.add('source',self.name,p,'hand')
        if self.id==APPROACH:
            self.add('host','Hill Giant',q);self.add('victim','Grizzly Bears',q);self.add('murder','Murder',p,'hand')
        elif self.id==GLEAM:
            self.add('host','Grizzly Bears',p);self.add('member','Squire',p);self.add('tiny','Merfolk of the Pearl Trident',p);self.add('bond','Common Bond',p,'hand')
        elif self.id==SKILL:
            self.add('host','Squire',p);self.add('blocker','Grizzly Bears',q)
        elif self.id==HOPE:
            self.add('host','Squire',p);self.add('member','Grizzly Bears',p);self.add('blocker','Hill Giant',q)
        elif self.id==WORD:self.add('host','Wall of Stone',p)
        elif self.id==SNOW:
            self.add('host','Hill Giant',p);self.add('snow1','Snow-Covered Forest',p);self.add('snow2','Snow-Covered Mountain',p);self.add('foe_snow','Snow-Covered Island',q);self.add('ordinary','Island',q)
        elif self.id==SHIELD:
            self.add('host','Hill Giant',p);self.add('member','Squire',p);self.add('foreign','Grizzly Bears',q);self.add('bolt','Lightning Bolt',p,'hand')
        else:
            self.add('host','Grizzly Bears',p);self.add('member','Squire',p);self.add('multicolor','Watchwolf',p);self.add('foreign','Walking Corpse',q);self.add('new_color','Merfolk of the Pearl Trident',p,'hand');self.add('growth','Giant Growth',p,'hand');self.add('forbidden','Fog',q,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest')):self.add(f'library{seat}_{i}',n,seat,'library')
    def add(self,r,n,p,z='battlefield'):
        self.setup.append(card(n,r,p,z));self.objects[r]=dict(name=n,player=p,zone=z);self.tapped[r]=False
    def emit(self,op,ref='',other='',prop='',**kw):
        if type(kw.get('zone'))is int:kw['zone']=next(n for n,z in ZONES.items()if z==kw['zone'])
        if ref:kw['ref']=ref
        if other:kw['other']=other
        if prop:kw['counter_kind'if op=='assert_counter'else'property']=prop
        self.steps.append(step(op,**kw))
    def live(self,r):return r in self.objects and self.objects[r]['zone']=='battlefield'
    def creature(self,r):return'Creature'in self.oracle[self.objects[r]['name']]['type_line']

    def stat(self,r,prop):
        n=int(self.oracle[self.objects[r]['name']][prop])+self.counters.get(r,0)
        active=self.live('source')and(self.attached.get('source')==r or self.equipped==r)
        if not active:return n
        p=self.owner
        if self.id==APPROACH:
            n-=sum(o['zone']=='graveyard'and o['player']==self.objects[r]['player']and 'Creature'in self.oracle[o['name']]['type_line']for o in self.objects.values())
        elif self.id==GLEAM:n+=sum(v for x,v in self.counters.items()if x!=r and self.live(x)and self.objects[x]['player']==p and self.creature(x))
        elif self.id==SKILL:n+=3
        elif self.id==HOPE:n+=sum(self.live(x)and o['player']==p and self.creature(x)for x,o in self.objects.items())
        elif self.id==WORD:n+=len(self.objects[r]['name'].split())
        elif self.id==SNOW:
            seat=self.foe if self.attacking else self.objects[r]['player']
            count=sum(self.live(x)and o['player']==seat and 'Snow'in self.oracle[o['name']]['type_line']and'Land'in self.oracle[o['name']]['type_line']for x,o in self.objects.items())
            n-=count if prop=='power'else min(count,max(0,n-1))
        elif self.id==FLAIL:n+=len({c for x,o in self.objects.items()if self.live(x)and o['player']==p for c in self.oracle[o['name']]['colors']})
        if self.id==FLAIL:n+=self.pump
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

    def attach_source(self):
        if self.id in(SHIELD,FLAIL):
            self.cast('source','battlefield');self.state();self.pool(self.owner,[2,0,0,0,0,0],fund=True);self.emit('require_can_activate','source',value=1);self.emit('choose_target','host',player=self.owner);self.emit('activate','source',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.equipped='host';self.state()
        else:self.cast_aura('source','host')
    def combat(self,*,blocked=False,trample=False,first=False,vigilance=False):
        self.emit('begin_attackers');self.emit('attack','host',value=1);self.attacking=True
        if not vigilance:self.tapped['host']=True
        self.emit('finish_attackers');self.choices();self.state();power=self.stat('host','power');self.emit('begin_blockers')
        if blocked:self.emit('block','blocker',other='host',value=1)
        self.emit('advance_combat');self.choices();self.emit('assert_card','host',prop='blocked',value=int(blocked));self.emit('combat_damage');self.emit('resolve');self.choices()
        if blocked:
            if not first:self.marks['host']=int(self.oracle[self.objects['blocker']['name']]['power'])
            lethal=int(self.oracle[self.objects['blocker']['name']]['toughness']);assert power>=lethal
            if trample:self.life[self.foe]-=power-lethal
            self.objects['blocker']['zone']='graveyard'
        else:self.life[self.foe]-=power
        self.emit('end_combat');self.attacking=False;self.state()
    def run(self):
        p,q=self.owner,self.foe;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for seat in(0,1):self.pool(seat,ZERO,fund=True)
        self.state();self.go(q);self.go(p)
        if self.id==APPROACH:
            self.cast('murder',target='victim');self.objects['victim']['zone']='graveyard';self.state()
        self.attach_source()
        if self.id==GLEAM:
            self.pool(p,cost_from_oracle(self.oracle['Common Bond']),fund=True);self.emit('choose_target','member',player=p);self.emit('choose_target','host',player=p);self.emit('cast','bond',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.objects['bond']['zone']='graveyard';self.counters.update(member=1,host=1);self.emit('assert_counter','host',prop='plus1',value=1);self.emit('assert_counter','member',prop='plus1',value=1);self.state()
            self.combat(vigilance=True)
            self.pool(p,[0,0,0,0,0,1],fund=True);self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.mana[p]=ZERO.copy();self.tapped['host']=True;self.choices();self.state(stack=1);self.settle();self.counters['tiny']=1;self.emit('assert_counter','tiny',prop='plus1',value=1);self.state()
        elif self.id==SKILL:self.combat(blocked=True,trample=True)
        elif self.id==HOPE:self.combat(blocked=True,first=True)
        elif self.id==SNOW:self.combat()
        elif self.id==SHIELD:
            count=sum(self.live(r)and o['player']==p and self.creature(r)for r,o in self.objects.items());assert count==2
            self.cast('bolt',target='host');self.marks['host']=max(0,3-count);self.state()
        elif self.id==FLAIL:
            self.cast('new_color','battlefield');self.state()
            self.pool(p,cost_from_oracle(self.oracle['Giant Growth']),fund=True);self.emit('choose_target','host',player=p);self.emit('cast','growth',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p)
            self.pool(q,cost_from_oracle(self.oracle['Fog']),fund=True);self.emit('cast_response','forbidden',value=0);self.choices();self.emit('assert_stack',value=1);self.pool(q)
            # Rejected response leaves only the real parent: ordinary resolve is valid.
            self.settle();self.objects['growth']['zone']='graveyard';self.pump=3;self.state()


# Additive matrix; calibrated controls use the unchanged implementation above.
ControlBoard=Board
MATRIX_GAPS=(
 'Whole Oracle independent quantitative and type/controller/cost/cleanup boundaries are modeled through actual paid casts, native attachment/equip/granted provider callbacks, complete real combat, packet prevention, counters, exact zones and replay. Original calibrated control BODY/FULL stays byte-exact.',
 'Gleam nonmana same-controller grant uses ordinary source-provider activation with real host W/T costs; foreign recipient execution remains held. Foreign static PT is tested separately, never an unavailable actor-path Known.',
 'Snow uses physical printed Snow-Covered lands and actual attack state, not raw subtype/getter aliases. Wordmail uses ordinary pinned1/2/3/5-word names, no exotic long-name or name-change claims. Bolster uses unique least toughness; no arbitrary AI tie selection.',
 'Flail bans are actual funded legal targetless Instant attempts in the supported native pending-spell path, with exact cost/hand/stack and real turn/attachment boundaries. No raw callback alone or illegal offturn Sorcery is evidence.',
 'Counterspell receives actual pending spell context and no surplus target choice. Only live permanents receive counter observations; real tokens are bound only after actual paid Raise the Alarm, with producing Oracle/native Soldier pins. No state/history/counter/attachment/color setters.',
 'All seeded wallets clear. Real scheduled turns perform actual untap/upkeep and clear temporary pumps/damage. Unoffered AI preferences, protocol failures and unsupported getter sentinels are never Known.')
COMMON=('cast_only','short','countered','source_removed','replay')
SPECIAL={APPROACH:('zero_grave','own_host','noncreature_grave','extra_creature','other_controller_grave','lethal_count'),
GLEAM:('host_counters_only','foe_counters','member_removed','bolster_twice','foreign_recipient'),
SKILL:('nonHuman','changeling','removed_combat'),
HOPE:('nonHuman','late_creature','token_count','member_removed','foreign_host'),
WORD:('word_one','word_two','word_five'),
SNOW:('zero_snow','own_only','foe_only','land_removed','temporary_growth','more_snow_floor','foreign_host'),
SHIELD:('count_one','count_three','opponent_only','noncreature_count','repeat_packets','combat_packet','move_equipment'),
FLAIL:('duplicate_colors','all_colorless','foreign_colors','unattached_response','opponent_turn','source_removed_lock','color_removed','ordinary_land_no_color')}
MODES={cid:(scene,*COMMON,*SPECIAL[cid],*(('target_lost',)if cid not in(SHIELD,FLAIL)else()))for cid,scene in SCENES.items()}
def variants(shape):
    cid=shape['csvid'];old=list(CONTROL_VARIANTS[cid]);return old+[f'{m}_{p}'for m in MODES[cid]for p in(0,1)if f'{m}_{p}'not in old]
class MatrixBoard(ControlBoard):
    def __init__(self,row,owner,mode,rows,oracle):
        super().__init__(row,owner,mode,rows,oracle);p,q=owner,1-owner;self.temp_boost=0
        if mode in('source_removed','removed_combat','source_removed_lock'):self.add('remove','Naturalize',p,'hand')
        if mode=='countered':self.add('counter','Counterspell',q,'hand')
        if mode=='target_lost':self.add('bounce','Unsummon',q,'hand')
        if self.id==APPROACH:
            if mode=='own_host':self.replace('host',player=p);self.replace('victim',player=p)
            if mode=='other_controller_grave':self.replace('victim',player=p)
            if mode=='noncreature_grave':self.add('grave_spell','Fog',q,'hand')
            if mode in('extra_creature','lethal_count'):
                self.add('second_victim','Squire',q);self.add('second_murder','Murder',p,'hand')
            if mode=='lethal_count':self.replace('host',name='Squire')
        if self.id==GLEAM:
            if mode=='host_counters_only':self.add('foreign','Grizzly Bears',q)
            if mode=='foe_counters':self.add('foreign','Grizzly Bears',q);self.add('foreign2','Squire',q)
            if mode=='member_removed':self.add('murder','Murder',p,'hand')
            if mode=='foreign_recipient':self.replace('host',player=q)
        if self.id==SKILL:
            if mode=='nonHuman':self.replace('host',name='Grizzly Bears')
            if mode=='changeling':self.replace('host',name='Woodland Changeling')
            if mode=='removed_combat':self.replace('blocker',name='Squire')
        if self.id==HOPE:
            if mode=='nonHuman':self.replace('host',name='Grizzly Bears')
            if mode=='late_creature':self.add('late','Raging Goblin',p,'hand')
            if mode=='token_count':self.add('raise','Raise the Alarm',p,'hand')
            if mode=='member_removed':self.add('murder','Murder',p,'hand')
            if mode=='foreign_host':self.replace('host',player=q)
        if self.id==WORD:
            if mode in('word_one','word_two','word_five'):self.replace('host',name={'word_one':'Squire','word_two':'Grizzly Bears','word_five':'Merfolk of the Pearl Trident'}[mode])
        if self.id==SNOW:
            if mode in('zero_snow','foe_only'):self.replace('snow1',name='Forest');self.replace('snow2',name='Mountain')
            if mode in('zero_snow','own_only'):self.replace('foe_snow',name='Island')
            if mode=='land_removed':self.add('rain','Stone Rain',p,'hand')
            if mode=='temporary_growth':self.add('growth','Giant Growth',p,'hand')
            if mode=='more_snow_floor':self.add('snow3','Snow-Covered Plains',p);self.add('snow4','Snow-Covered Forest',p)
            if mode=='foreign_host':self.replace('host',player=q)
        if self.id==SHIELD:
            if mode in('count_one','opponent_only','noncreature_count'):self.replace('member',zone='hand')
            if mode=='count_three':self.add('extra','Walking Corpse',p)
            if mode=='opponent_only':self.add('foreign2','Squire',q);self.add('foreign3','Wall of Stone',q)
            if mode=='noncreature_count':self.add('artifact','Darksteel Ingot',p)
            if mode=='repeat_packets':self.replace('host',name='Wall of Stone');self.add('bolt2','Lightning Bolt',p,'hand')
        if self.id==FLAIL:
            if mode=='duplicate_colors':self.add('duplicate','Watchwolf',p,'hand')
            if mode=='all_colorless':self.replace('host',name='Ornithopter');self.replace('member',zone='hand');self.replace('multicolor',zone='hand')
            if mode=='foreign_colors':self.add('foreign_blue','Merfolk of the Pearl Trident',q)
            if mode=='color_removed':self.add('murder','Murder',p,'hand');self.add('murder2','Murder',p,'hand')
            if mode=='ordinary_land_no_color':
                for ref,n in(('green_land','Forest'),('red_land','Mountain'),('blue_land','Island')):self.add(ref,n,p)
    def replace(self,r,*,name=None,player=None,zone=None):
        o=self.objects[r]
        if name:o['name']=name
        if player is not None:o['player']=player
        if zone:o['zone']=zone
        i=next(i for i,c in enumerate(self.setup)if c['ref']==r);self.setup[i]=card(o['name'],r,o['player'],o['zone'])
    def stat(self,r,prop):
        n=int(self.oracle[self.objects[r]['name']][prop])+self.counters.get(r,0)+(self.temp_boost if r=='host'else 0)+(self.pump if self.id==FLAIL and r=='host'else 0)
        active=self.live('source')and(self.attached.get('source')==r or self.equipped==r)
        if not active:return n
        p=self.owner
        if self.id==APPROACH:n-=sum(o['zone']=='graveyard'and o['player']==self.objects[r]['player']and'Creature'in self.oracle[o['name']]['type_line']for o in self.objects.values())
        elif self.id==GLEAM:n+=sum(v for x,v in self.counters.items()if x!=r and self.live(x)and self.objects[x]['player']==p and self.creature(x))
        elif self.id==SKILL:n+=3
        elif self.id==HOPE:n+=sum(self.live(x)and o['player']==p and self.creature(x)for x,o in self.objects.items())
        elif self.id==WORD:n+=len(self.objects[r]['name'].split())
        elif self.id==SNOW:
            seat=1-self.objects[r]['player']if self.attacking else self.objects[r]['player']
            count=sum(self.live(x)and o['player']==seat and'Snow'in self.oracle[o['name']]['type_line']and'Land'in self.oracle[o['name']]['type_line']for x,o in self.objects.items())
            n-=count if prop=='power'else min(count,max(0,n-1))
        elif self.id==FLAIL:n+=len({c for x,o in self.objects.items()if self.live(x)and o['player']==p for c in self.oracle[o['name']]['colors']})
        return n
    def opening(self):
        p,q=self.owner,self.foe;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for s in(0,1):self.pool(s,ZERO,fund=True)
        self.state();self.go(q)
        if self.id==APPROACH and self.mode=='noncreature_grave':self.cast('grave_spell');self.state()
        self.go(p)
        if self.id==APPROACH and self.mode not in('zero_grave','noncreature_grave'):
            self.cast('murder',target='victim');self.objects['victim']['zone']='graveyard';self.state()
    def go(self,p):
        super().go(p);self.temp_boost=0
    def remove_source(self):
        self.cast('remove',target='source');self.objects['source']['zone']='graveyard';self.attached['source']=None;self.equipped=None;self.state()
    def bond(self,a,b):
        p=self.owner;self.pool(p,cost_from_oracle(self.oracle['Common Bond']),fund=True);self.emit('choose_target',a,player=p);self.emit('choose_target',b,player=p);self.emit('cast','bond',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.objects['bond']['zone']='graveyard'
        for r in(a,b):self.counters[r]=self.counters.get(r,0)+1;self.emit('assert_counter',r,prop='plus1',value=self.counters[r])
        self.state()
    def bolster(self):
        p=self.owner;self.pool(p,[0,0,0,0,0,1],fund=True);self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.mana[p]=ZERO.copy();self.tapped['host']=True;self.choices();self.state(stack=1);self.settle();self.counters['tiny']=self.counters.get('tiny',0)+1;self.emit('assert_counter','tiny',prop='plus1',value=self.counters['tiny']);self.state()
    def born_soldiers(self):
        p=self.owner;self.cast('raise')
        for i in(0,1):
            r=f'token{i}';self.emit('bind_permanent_copy',r,player=p,index=i,value=self.rows['Soldier']['csvid']);self.objects[r]=dict(name='Soldier',player=p,zone='battlefield');self.tapped[r]=False
        self.emit('assert_matching_permanents',player=p,index=self.rows['Soldier']['csvid'],prop='token',value=1);self.state()
    def combat(self,*,blocked=False,trample=False,first=False,vigilance=False):
        self.emit('begin_attackers');self.emit('attack','host',value=1);self.attacking=True
        if not vigilance:self.tapped['host']=True
        self.emit('finish_attackers');self.choices();self.state();power=max(0,self.stat('host','power'));self.emit('begin_blockers')
        if blocked:self.emit('block','blocker'if self.id!=SHIELD else'foreign',other='host',value=1)
        self.emit('advance_combat');self.choices();self.emit('assert_card','host',prop='blocked',value=int(blocked));self.emit('combat_damage');self.emit('resolve');self.choices()
        if blocked:
            b='foreign'if self.id==SHIELD else'blocker';bp=max(0,self.stat(b,'power'));bt=self.stat(b,'toughness');assigned=min(power,max(0,bt-self.marks.get(b,0)))if trample else power
            self.marks[b]=self.marks.get(b,0)+assigned
            if not first:
                prevent=sum(self.live(x)and o['player']==self.owner and self.creature(x)for x,o in self.objects.items())if self.id==SHIELD and self.equipped=='host'else 0
                self.marks['host']=self.marks.get('host',0)+max(0,bp-prevent)
            elif self.marks[b]<bt:self.marks['host']=self.marks.get('host',0)+bp
            if trample:self.life[self.foe]-=power-assigned
            if self.marks[b]>=bt:self.objects[b]['zone']='graveyard'
            if self.marks.get('host',0)>=self.stat('host','toughness'):
                self.objects['host']['zone']='graveyard'
                if self.id not in(SHIELD,FLAIL):self.objects['source']['zone']='graveyard';self.attached['source']=None
        else:self.life[self.foe]-=power
        self.emit('end_combat');self.attacking=False;self.state()
    def damage(self,r,spell='bolt'):
        prevent=sum(self.live(x)and o['player']==self.owner and self.creature(x)for x,o in self.objects.items())if self.live('source')and self.equipped==r else 0
        self.cast(spell,target=r);self.marks[r]=self.marks.get(r,0)+max(0,3-prevent);self.state()
    def response_fog(self,allowed):
        p,q=self.owner,self.foe;self.pool(p,cost_from_oracle(self.oracle['Giant Growth']),fund=True);self.emit('choose_target','host',player=p);self.emit('cast','growth',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p)
        self.pool(q,cost_from_oracle(self.oracle['Fog']),fund=True);self.emit('cast_response','forbidden',value=int(allowed))
        if allowed:self.mana[q]=ZERO.copy()
        self.choices();self.emit('assert_stack',value=2 if allowed else 1);self.pool(q);self.settle();self.objects['growth']['zone']='graveyard';self.temp_boost=3
        if allowed:self.objects['forbidden']['zone']='graveyard'
        self.state()
    def run(self):
        p,q,m=self.owner,self.foe,self.mode
        if m==SCENES[self.id]:return super().run()
        if m=='replay':
            super().run();prefix=self.steps[:16];tail=self.steps[16:];self.steps=prefix+[step('capture')]+tail+[step('restore')]+tail;return
        self.opening()
        if m=='short':self.emit('cast','source',value=0);self.choices();self.state();return
        if m in('countered','target_lost'):
            self.pool(p,cost_from_oracle(self.oracle[self.name]),fund=True)
            if self.id not in(SHIELD,FLAIL):self.emit('choose_target','host',player=p)
            self.emit('cast','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p)
            r='counter'if m=='countered'else'bounce';self.pool(q,cost_from_oracle(self.oracle[self.objects[r]['name']]),fund=True)
            if m=='target_lost':self.emit('choose_target','host',player=q)
            self.emit('cast_response',r,value=1);self.mana[q]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(q);self.emit('resolve_response');self.emit('refresh');self.choices();self.emit('assert_stack',value=0);self.objects[r]['zone']='graveyard';self.objects['source']['zone']='graveyard'
            if m=='target_lost':self.objects['host']['zone']='hand'
            self.state();return
        if self.id==FLAIL and m=='unattached_response':
            self.cast('source','battlefield');self.state();self.response_fog(True);return
        self.attach_source()
        if m=='cast_only':return
        if m=='source_removed':self.remove_source();return
        if self.id==APPROACH:
            if m in('extra_creature','lethal_count'):
                self.cast('second_murder',target='second_victim');self.objects['second_victim']['zone']='graveyard'
                if m=='lethal_count':self.objects['host']['zone']='graveyard';self.objects['source']['zone']='graveyard';self.attached['source']=None
                self.state()
            return
        if self.id==GLEAM:
            if m=='host_counters_only':self.bond('host','foreign');return
            if m=='foe_counters':self.bond('foreign','foreign2');return
            self.bond('member','host')
            if m=='member_removed':self.cast('murder',target='member');self.objects['member']['zone']='graveyard';self.state()
            elif m=='bolster_twice':self.bolster();self.go(q);self.go(p);self.state();self.bolster()
            return
        if self.id==SKILL:
            if m=='removed_combat':self.remove_source()
            self.combat(blocked=True,trample=m=='changeling');return
        if self.id==HOPE:
            if m=='late_creature':self.cast('late','battlefield');self.state()
            elif m=='token_count':self.born_soldiers()
            elif m=='member_removed':self.cast('murder',target='member');self.objects['member']['zone']='graveyard';self.state()
            elif m=='nonHuman':self.combat(blocked=True)
            return
        if self.id==WORD:return
        if self.id==SNOW:
            if m=='land_removed':self.cast('rain',target='snow1');self.objects['snow1']['zone']='graveyard';self.state()
            if m=='temporary_growth':self.cast('growth',target='host');self.temp_boost=3;self.state()
            if m!='foreign_host':self.combat()
            if m=='temporary_growth':self.go(q);self.state()
            return
        if self.id==SHIELD:
            if m=='combat_packet':self.combat(blocked=True);return
            target='host'
            if m=='move_equipment':
                self.pool(p,[2,0,0,0,0,0],fund=True);self.emit('require_can_activate','source',value=1);self.emit('choose_target','member',player=p);self.emit('activate','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.equipped='member';self.state();target='member'
            self.damage(target)
            if m=='repeat_packets':self.damage(target,'bolt2')
            return
        if self.id==FLAIL:
            if m=='duplicate_colors':self.cast('duplicate','battlefield');self.state()
            elif m=='opponent_turn':self.go(q);self.cast('forbidden');self.state()
            elif m=='source_removed_lock':self.remove_source();self.response_fog(True)
            elif m=='color_removed':
                for r,target in(('murder','member'),('murder2','multicolor')):self.cast(r,target=target);self.objects[target]['zone']='graveyard';self.state()
            return
class Board:
    def __new__(cls,row,owner,mode,rows,oracle):
        return(ControlBoard if f'{mode}_{owner}'in CONTROL_VARIANTS[row['csvid']]else MatrixBoard)(row,owner,mode,rows,oracle)

