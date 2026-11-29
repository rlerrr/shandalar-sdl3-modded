"""Paid attack/block attachment controls: true declaration requirements and combat."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from recipes import card,step,cost_from_oracle,COLORS
from counter_condition_recurrence_recipes import exact
FAMILY='attachment_attack_and_block_requirements'
PROFILE=Path(__file__).with_name('data')/'attachment_attack_and_block_requirements_wave9_profiles.json'


FUROR,TRIDENT,ERRANTRY,VISAGE,CURSE,GUISE=11953,12490,1917,1983,2214,12389
SCENES={FUROR:'required_attack',TRIDENT:'equipped_requirement',ERRANTRY:'alone_declaration',VISAGE:'menace_completed_groups',CURSE:'below_equal_block_boundary',GUISE:'required_attack'}
ACTORS={cid:i%2 for i,cid in enumerate(SCENES)}
MODES={cid:(m,)for cid,m in SCENES.items()}
CONTROL_VARIANTS={cid:(f'{m}_{ACTORS[cid]}',)for cid,m in SCENES.items()}
WITNESSES=frozenset(('Counterspell', 'Forest', 'Giant Growth', 'Grizzly Bears', 'Hill Giant', 'Island', 'Merfolk of the Pearl Trident', 'Mountain', 'Naturalize', 'Plains', 'Shrink', 'Squire', 'Swamp', 'Twiddle', 'Unsummon', 'Walking Corpse'))
ZERO=[0]*6;ZONES={'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
GAPS=(
 'Diagnostic one-control-per-pilot only, not full matrix or follower coverage. Whole Oracle remains pinned. All source-loss/unable/cleanup/other-seat/recipient/target-loss/payment/counter/replay clauses remain full-pilot intentions after calibration; no prospective Known inferred.',
 'Actual paid Aura/Artifact and native Equip, real scheduled aging/untap/upkeep, production required/completed declarations and combat; no raw keyword/attack/sick/tap/history/attachment setter or output-derived PT.',
 'EVENT_MUST_ATTACK and EVENT_BEGIN_COMBAT are same0x89 in defs.h. begin_required_attackers uses actual production flag/event path; can_finish_attackers invokes native Done legality. No manually forged begin-combat callback or requirement flag.',
 'Menace control measures completed lone-blocker removal/unblocked damage and real two-blocker assignment after paid Shrink. The two-blocker0-power branch does not prove positive-power split-damage allocation; preserve that separate full-matrix intention rather than silently substitute it.',
 'Ironclaw tests actual equal-power rejection before a legal below-threshold block by the same still-available creature; rejection cannot be explained by an already-used blocker. Current toughness comes independently from full Oracle0/-1.',
 'Errantry rejects another declared attacker after actual enchanted host selection; do not infer the inverse selection order or group attacker timing without later real controls. Optional companion remains truly optional in must-attack controls.',
 'No unsupported targeting/getter, unoffered AI identity or strict-choice assertion is a rule baseline. Generic floating colored payment in later variants must use supported native choose_mana when offered. Counterspell uses real parent context and no surplus target intent.')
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
        out.append(dict(name=f'AttachmentAttackAndBlockRequirementsRecipe_{csvid}_{variant}',card=name,fixture='empty_main',seed=9027,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS)if variant in CONTROL_VARIANTS[csvid]else list(MATRIX_GAPS))))
    return out


class Board:
    def __init__(self,row,owner,mode,rows,oracle):
        self.id,self.name,self.owner,self.foe,self.mode=row['csvid'],row['name'],owner,1-owner,mode
        self.rows,self.oracle=rows,oracle;self.setup=[];self.steps=[];self.objects={};self.tapped={};self.attached={};self.mana=[ZERO.copy(),ZERO.copy()];self.life=[20,20];self.marks={};self.active=owner;self.crown_active=False;self.equipped=None;self.shrunk=False
        p,q=owner,1-owner;self.add('source',self.name,p,'hand')
        if self.id in(FUROR,TRIDENT,ERRANTRY,GUISE):self.add('host','Grizzly Bears',p);self.add('companion','Squire',p)
        elif self.id==VISAGE:
            self.add('host','Hill Giant',p);self.add('blocker0','Squire',q);self.add('blocker1','Squire',q);self.add('shrink','Shrink',p,'hand')
        else:
            self.add('host','Hill Giant',p);self.add('below','Squire',q);self.add('equal','Grizzly Bears',q)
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
        n=int(self.oracle[self.objects[r]['name']][prop]);active=self.live('source')and(self.attached.get('source')==r or self.equipped==r)
        if active:
            if self.id==FUROR:n+=2
            elif self.id==GUISE:n+=1 if prop=='power'else-1
            elif self.id in(TRIDENT,ERRANTRY)and prop=='power':n+=3
            elif self.id==CURSE and prop=='toughness':n-=1
        if self.shrunk and r=='host'and prop=='power':n-=5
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
        if self.id==TRIDENT:
            self.cast('source','battlefield');self.state();self.pool(self.owner,[3,0,0,0,0,0],fund=True);self.emit('require_can_activate','source',value=1);self.emit('choose_target','host',player=self.owner);self.emit('activate','source',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.equipped='host';self.state()
        else:self.cast_aura('source','host')
    def begin_host(self,required=False):
        self.emit('begin_required_attackers'if required else'begin_attackers')
        if required:self.emit('can_finish_attackers',value=0)
        self.emit('attack','host',value=1);self.tapped['host']=True
        if required:self.emit('can_finish_attackers',value=1)
    def finish_unblocked(self):
        self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('advance_combat');self.choices();self.emit('assert_card','host',prop='blocked',value=0);self.emit('combat_damage');self.emit('resolve');self.choices();self.life[self.foe]-=max(0,self.stat('host','power'));self.emit('end_combat');self.state()
    def menace_combat(self,two):
        self.begin_host();self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('block','blocker0',other='host',value=1)
        if two:self.emit('block','blocker1',other='host',value=1)
        self.emit('advance_combat');self.choices();self.emit('assert_card','host',prop='blocked',value=int(two))
        for r in('blocker0','blocker1'):self.emit('assert_card',r,prop='blocking_count',value=int(two))
        self.emit('combat_damage');self.emit('resolve');self.choices()
        if two:self.marks['host']=2
        else:self.life[self.foe]-=self.stat('host','power')
        self.emit('end_combat');self.state()
    def ironclaw_combat(self):
        self.go(self.foe);self.state();self.emit('begin_attackers')
        for r in('below','equal'):self.emit('attack',r,value=1);self.tapped[r]=True
        self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        # The equal-power rejection comes first, while this blocker is unused.
        self.emit('block','host',other='equal',value=0);self.emit('block','host',other='below',value=1)
        self.emit('advance_combat');self.choices();self.emit('assert_card','below',prop='blocked',value=1);self.emit('assert_card','equal',prop='blocked',value=0);self.emit('assert_card','host',prop='blocking_count',value=1)
        self.emit('combat_damage');self.emit('resolve');self.choices();self.marks['host']=1;self.objects['below']['zone']='graveyard';self.life[self.owner]-=2;self.emit('end_combat');self.state()
    def run(self):
        p=self.owner;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for seat in(0,1):self.pool(seat,ZERO,fund=True)
        self.state();self.go(self.foe);self.go(p);self.attach_source()
        if self.id in(FUROR,TRIDENT,GUISE):self.begin_host(required=True);self.finish_unblocked()
        elif self.id==ERRANTRY:self.begin_host();self.emit('attack','companion',value=0);self.finish_unblocked()
        elif self.id==VISAGE:
            self.menace_combat(False);self.go(self.foe);self.go(p);self.state()
            self.cast('shrink',target='host');self.shrunk=True;self.state();self.menace_combat(True)
        else:self.ironclaw_combat()


# Additive post-calibration pilot matrix; original controls remain untouched.
ControlBoard=Board
MATRIX_GAPS=(
 'Whole Oracle: actual signed PT, paid Aura/Equip and real attacker/blocker requirements, actor/recipient/source life, legal timing, refusal/counter/target loss and replay. Original captured control BODY/FULL is exact; no prospective source bug becomes a Known without capture.',
 'Must-attack uses native begin_required_attackers/can_finish_attackers and actual0x89 event alias, never raw flags or forced callbacks. Actual paid Twiddle, new nonhaste creature casts, real next turns and Equipment transfer distinguish unable/optional/required creatures.',
 'Menace is measured only after complete native blocker selection. Positive-power single-block/unblocked contrasts and paid Shrink0-power legal two-block group are real. Positive-power split-damage allocation remains held, never claimed by the0-power branch.',
 'All casts have real legal turn/phase: source and creatures in active main, ordinary Instants at supported priority/response windows. Counterspell uses parent context without a redundant target chooser; no activation-parent cast_response.',
 'Ironclaw compares independent current toughness/power from printed Curse and real temporary Growth. Foreign Aura controller does not change whose creature blocks or who takes unblocked damage. No output-derived threshold or guessed subtype/property.',
 'No fake state/sickness/tap/attachment/history/color/counter setter, generic target probe as source legality, unoffered AI strategy identity or strict-choice Known. Actual basic/generic fees and pools remain exact; live observations only.')
COMMON=('cast_only','short','countered','source_removed','replay')
SPECIAL={FUROR:('tapped_unable','fresh_sick','companion_only','next_owner_turn','foreign_host'),
TRIDENT:('tapped_unable','fresh_sick','companion_only','next_owner_turn','move_equipment','short_equip'),
ERRANTRY:('other_first','host_omitted','fresh_sick','foreign_host'),
VISAGE:('no_blockers','one_blocker','two_zero','source_removed_one','shrink_cleanup','foreign_host'),
CURSE:('above_boundary','grow_host','grow_attacker','foreign_host')}
SPECIAL[GUISE]=SPECIAL[FUROR]+('normal_block','lethal_toughness')
MODES={cid:(scene,*COMMON,*SPECIAL[cid],*(('target_lost',)if cid!=TRIDENT else()))for cid,scene in SCENES.items()}
def variants(shape):
    cid=shape['csvid'];old=list(CONTROL_VARIANTS[cid])
    return old+[f'{m}_{p}'for m in MODES[cid]for p in(0,1)if f'{m}_{p}'not in old]

class MatrixBoard(ControlBoard):
    def __init__(self,row,owner,mode,rows,oracle):
        super().__init__(row,owner,mode,rows,oracle);p,q=owner,1-owner;self.boosts={}
        if mode in('source_removed','source_removed_one'):self.add('remove','Naturalize',p,'hand')
        if mode=='countered':self.add('counter','Counterspell',q,'hand')
        if mode=='target_lost':self.add('bounce','Unsummon',q,'hand')
        if mode=='tapped_unable':self.add('tap','Twiddle',p,'hand')
        if mode=='fresh_sick':self.replace('host',zone='hand')
        if mode=='foreign_host':
            self.replace('host',player=q)
            if self.id==ERRANTRY:self.replace('companion',player=q)
            if self.id==VISAGE:
                for r in('blocker0','blocker1'):self.replace(r,player=p)
            if self.id==CURSE:
                for r in('below','equal'):self.replace(r,player=p)
        if self.id==GUISE and mode=='lethal_toughness':self.replace('host',name='Merfolk of the Pearl Trident')
        if self.id==GUISE and mode=='normal_block':self.add('block_attacker','Squire',q);self.add('untap','Twiddle',p,'hand')
        if self.id==ERRANTRY and mode=='host_omitted':self.add('other','Walking Corpse',p)
        if self.id==CURSE:
            if mode=='above_boundary':self.replace('equal',name='Hill Giant')
            if mode in('grow_host','grow_attacker'):self.add('growth','Giant Growth',p if mode=='grow_host'else q,'hand')
    def replace(self,r,*,name=None,player=None,zone=None):
        o=self.objects[r]
        if name:o['name']=name
        if player is not None:o['player']=player
        if zone:o['zone']=zone
        i=next(i for i,c in enumerate(self.setup)if c['ref']==r);self.setup[i]=card(o['name'],r,o['player'],o['zone'])
    def stat(self,r,prop):return super().stat(r,prop)+self.boosts.get(r,0)
    def go(self,p):
        super().go(p);self.boosts.clear();self.shrunk=False
    def opening(self):
        p=self.owner;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for s in(0,1):self.pool(s,ZERO,fund=True)
        self.state();self.go(self.foe);self.go(p)
    def resolve_damage(self):
        self.emit('combat_damage');self.emit('resolve');self.choices()
    def close_combat(self):self.emit('end_combat');self.state()
    def start_group(self,refs,required=False,finish=True):
        self.emit('begin_required_attackers'if required else'begin_attackers')
        if required:self.emit('can_finish_attackers',value=0)
        for r in refs:self.emit('attack',r,value=1);self.tapped[r]=True
        if required:self.emit('can_finish_attackers',value=1)
        if finish:self.emit('finish_attackers');self.choices()
    def unblocked(self,refs,*,finish=False):
        if finish:self.emit('finish_attackers');self.choices()
        self.emit('begin_blockers');self.emit('advance_combat');self.choices()
        for r in refs:self.emit('assert_card',r,prop='blocked',value=0)
        self.resolve_damage()
        for r in refs:self.life[1-self.objects[r]['player']]-=max(0,self.stat(r,'power'))
        self.close_combat()
    def finish_unblocked(self):self.unblocked(['host'],finish=True)
    def empty_combat(self):
        self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('advance_combat');self.choices();self.resolve_damage();self.close_combat()
    def remove_source(self):
        self.cast('remove',target='source');self.objects['source']['zone']='graveyard';self.attached['source']=None;self.equipped=None;self.state()
    def twiddle_host(self):
        p=self.owner;self.pool(p,cost_from_oracle(self.oracle['Twiddle']),fund=True);self.emit('choose_target','host',player=p);self.emit('cast','tap',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p)
        self.emit('choose_dialog',player=p,value=0);self.settle();self.objects['tap']['zone']='graveyard';self.tapped['host']=True;self.state()
    def requirement(self):
        self.emit('begin_required_attackers');self.emit('can_finish_attackers',value=0)
        if self.mode=='companion_only':
            self.emit('attack','companion',value=1);self.tapped['companion']=True;self.emit('can_finish_attackers',value=0)
        self.emit('attack','host',value=1);self.tapped['host']=True;self.emit('can_finish_attackers',value=1)
        self.unblocked(['companion','host']if self.mode=='companion_only'else['host'],finish=True)
    def menace(self,group):
        self.start_group(['host']);self.emit('begin_blockers')
        for r in group:self.emit('block',r,other='host',value=1)
        self.emit('advance_combat');self.choices();blocked=len(group)==2 or not self.live('source');self.emit('assert_card','host',prop='blocked',value=int(blocked))
        for r in('blocker0','blocker1'):self.emit('assert_card',r,prop='blocking_count',value=int(blocked and r in group))
        self.resolve_damage()
        if not blocked:self.life[1-self.objects['host']['player']]-=max(0,self.stat('host','power'))
        else:
            self.marks['host']=sum(self.stat(r,'power')for r in group)
            if len(group)==1:
                r=group[0];self.marks[r]=max(0,self.stat('host','power'))
                if self.marks[r]>=self.stat(r,'toughness'):self.objects[r]['zone']='graveyard'
            else:assert self.stat('host','power')<=0
        self.close_combat()
    def iron(self):
        attacker=self.objects['equal']['player'];defender=self.objects['host']['player']
        if self.active!=attacker:self.go(attacker)
        if self.mode in('grow_host','grow_attacker'):
            r='host'if self.mode=='grow_host'else'below';self.cast('growth',target=r);self.boosts[r]=3;self.state()
        targets=['equal']if self.mode in('grow_host','source_removed')else['below','equal']
        self.start_group(targets);self.emit('begin_blockers')
        if self.mode=='grow_host'or self.mode=='source_removed':
            self.emit('block','host',other='equal',value=1);blocked='equal'
        elif self.mode=='grow_attacker':
            self.emit('block','host',other='below',value=0);self.emit('block','host',other='equal',value=0);blocked=None
        else:
            self.emit('block','host',other='equal',value=0);self.emit('block','host',other='below',value=1);blocked='below'
        self.emit('advance_combat');self.choices();self.emit('assert_card','host',prop='blocking_count',value=int(blocked is not None))
        for r in targets:self.emit('assert_card',r,prop='blocked',value=int(r==blocked))
        self.resolve_damage()
        for r in targets:
            if r!=blocked:self.life[defender]-=self.stat(r,'power')
            else:
                self.marks['host']=self.stat(r,'power');self.marks[r]=self.stat('host','power')
                if self.marks[r]>=self.stat(r,'toughness'):self.objects[r]['zone']='graveyard'
        self.close_combat()
        if self.mode=='grow_host':self.go(defender);self.state()
    def run(self):
        p,q,m=self.owner,self.foe,self.mode
        if m==SCENES[self.id]:return super().run()
        if m=='replay':
            super().run();prefix=self.steps[:16];tail=self.steps[16:];self.steps=prefix+[step('capture')]+tail+[step('restore')]+tail;return
        self.opening()
        if m=='short':self.emit('cast','source',value=0);self.choices();self.state();return
        if m in('countered','target_lost'):
            self.pool(p,cost_from_oracle(self.oracle[self.name]),fund=True)
            if self.id!=TRIDENT:self.emit('choose_target','host',player=p)
            self.emit('cast','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p)
            r='counter'if m=='countered'else'bounce';self.pool(q,cost_from_oracle(self.oracle[self.objects[r]['name']]),fund=True)
            if m=='target_lost':self.emit('choose_target','host',player=q)
            self.emit('cast_response',r,value=1);self.mana[q]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(q);self.emit('resolve_response');self.emit('refresh');self.choices();self.emit('assert_stack',value=0);self.objects[r]['zone']='graveyard';self.objects['source']['zone']='graveyard'
            if m=='target_lost':self.objects['host']['zone']='hand'
            self.state();return
        if m=='fresh_sick':self.cast('host','battlefield');self.state()
        if self.id==GUISE and m=='lethal_toughness':
            self.cast('source','battlefield',target='host');self.objects['host']['zone']='graveyard';self.objects['source']['zone']='graveyard';self.attached['source']=None;self.state();return
        self.attach_source()
        if self.id==GUISE and m=='normal_block':
            # Guise must attack if able but has NO cannot-block clause.
            # Fulfill the actual required attack, then legally untap on foe turn.
            self.requirement();self.go(q);self.pool(p,cost_from_oracle(self.oracle['Twiddle']),fund=True);self.emit('choose_target','host',player=p);self.emit('cast','untap',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p)
            self.emit('choose_dialog',player=p,value=1);self.settle();self.objects['untap']['zone']='graveyard';self.tapped['host']=False;self.state()
            self.start_group(['block_attacker']);self.emit('begin_blockers');self.emit('block','host',other='block_attacker',value=1);self.emit('advance_combat');self.choices();self.emit('assert_card','block_attacker',prop='blocked',value=1);self.emit('assert_card','host',prop='blocking_count',value=1);self.resolve_damage()
            self.objects['host']['zone']='graveyard';self.objects['source']['zone']='graveyard';self.attached['source']=None;self.objects['block_attacker']['zone']='graveyard';self.close_combat();return
        if m=='cast_only':return
        if m in('source_removed','source_removed_one'):
            self.remove_source()
            if self.id in(FUROR,TRIDENT,GUISE):
                self.emit('begin_required_attackers');self.emit('can_finish_attackers',value=1);self.empty_combat();return
            if self.id==ERRANTRY:self.start_group(['host','companion']);self.unblocked(['host','companion']);return
            if self.id==CURSE:self.iron();return
            if m=='source_removed_one':self.menace(['blocker0'])
            return
        if m in('tapped_unable','fresh_sick'):
            if m=='tapped_unable':self.twiddle_host()
            required=self.id in(FUROR,TRIDENT,GUISE);self.emit('begin_required_attackers'if required else'begin_attackers')
            if required:self.emit('can_finish_attackers',value=1)
            self.emit('attack','host',value=0);self.empty_combat();return
        if self.id in(FUROR,TRIDENT,GUISE):
            if m=='move_equipment':
                self.pool(p,[3,0,0,0,0,0],fund=True);self.emit('require_can_activate','source',value=1);self.emit('choose_target','companion',player=p);self.emit('activate','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.equipped='companion';self.state();self.start_group(['companion'],required=True);self.unblocked(['companion']);return
            if m=='short_equip':
                self.pool(p,[2,0,0,0,0,0],fund=True);self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.choices();self.state();return
            if m=='foreign_host':self.go(q)
            self.requirement()
            if m=='next_owner_turn':self.go(q);self.go(p);self.state();self.requirement()
            return
        if self.id==ERRANTRY:
            if m=='foreign_host':self.go(q)
            if m=='other_first':
                self.start_group(['companion'],finish=False);self.emit('attack','host',value=0);self.unblocked(['companion'],finish=True)
            elif m=='host_omitted':self.start_group(['companion','other']);self.unblocked(['companion','other'])
            else:self.begin_host();self.emit('attack','companion',value=0);self.finish_unblocked()
            return
        if self.id==VISAGE:
            if m=='foreign_host':self.go(q)
            if m in('two_zero','shrink_cleanup'):
                self.cast('shrink',target='host');self.shrunk=True;self.state();self.menace(['blocker0','blocker1'])
                if m=='shrink_cleanup':self.go(q);self.go(p);self.state();self.menace(['blocker0'])
            else:self.menace([]if m=='no_blockers'else['blocker0'])
            return
        if self.id==CURSE:self.iron()
class Board:
    def __new__(cls,row,owner,mode,rows,oracle):
        return(ControlBoard if f'{mode}_{owner}'in CONTROL_VARIANTS[row['csvid']]else MatrixBoard)(row,owner,mode,rows,oracle)

