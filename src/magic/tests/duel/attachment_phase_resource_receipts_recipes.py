"""Paid Aura phase-resource controls: actual triggers, payers and physical resources."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from recipes import card,step,cost_from_oracle,COLORS
from counter_condition_recurrence_recipes import exact
FAMILY='attachment_phase_resource_receipts'
PROFILE=Path(__file__).with_name('data')/'attachment_phase_resource_receipts_wave9_profiles.json'


EROSION,FARMSTEAD,AUTHORITY,EMBRACE,URBAN,OBLIVION,TITHE,REALITY=314,79,12331,8719,12862,11915,12829,16877
SCENES={EROSION:'life_payment',FARMSTEAD:'white_payment',AUTHORITY:'own_upkeep_Human',EMBRACE:'each_upkeep_Saproling',URBAN:'other_untap_mana',OBLIVION:'exile_two',TITHE:'mana_value_payment',REALITY:'creature_sacrifice'}
ACTORS={EROSION:0,FARMSTEAD:0,AUTHORITY:1,EMBRACE:0,URBAN:1,OBLIVION:1,TITHE:0,REALITY:1}
MODES={cid:(scene,)for cid,scene in SCENES.items()}
CONTROL_VARIANTS={cid:(f'{scene}_{ACTORS[cid]}',)for cid,scene in SCENES.items()}
WITNESSES=frozenset(('Bonesplitter', 'Boomerang', 'Chandra Nalaar', "Commander's Authority", 'Counterspell', 'Darksteel Citadel', 'Darksteel Myr', 'Disenchant', 'Fog', 'Forest', 'Grizzly Bears', 'Human', 'Island', 'Mountain', 'Murder', 'Ornithopter', 'Plains', 'Saproling', 'Swamp', 'Verdant Embrace'))
ZERO=[0]*6;ZONES={'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
GAPS=(
 'Diagnostic one-control-per-card only, not full pilot matrix. Whole pinned Oracle stays unchanged; foreign/other-seat/decline/short/zero-fee/source-loss/target-loss/counter/replay and remaining clauses stay explicit full-pilot intentions after calibration.',
 'Real advance_scheduled_turn -> untap_step -> upkeep_step has same-player/turn and BOTH pools0. Payments use actual available basic lands and choose_mana_source inside native payment, never illegal prefunded upkeep or fake phase/history/counter setters. Count every actual intervening upkeep.',
 'Erosion/Farmstead/Soul Tithe optional and foreign payer/chooser paths require actual offered prompts; no forced unavailable mode or arbitrary AI payment strategy Known. CMC0 automatic payment does not prove legal decline0; that missing optional UI branch remains held until independently observable.',
 'Human and Saproling traits derive from complete producing Oracle and actual registered token definitions. Tokens are bound only after real upkeep creates them; no setup token or guessed unsupported subtype/getter. Foreign nonmana activations are not routed through the granted-mana pair bridge.',
 'Urban control taps its real Forest, spends THAT produced green on actual Fog without pool refill, then measures untap on actual other-player untap. No raw land/basic subtype or tapped setter.',
 'Mandatory grave/sacrifice selection uses actual legal human target/zone choices. AI identity/payment preferences, unused choices and protocol failures never become Known. These controls choose homogeneous grave cards and a unique legal sacrifice, with exact zones and opposing resources.',
 'Only live refs receive supported PT/tap observations. Player Aura controllers and enchanted player remain separate fields. Correct source effects are never inferred from helper names or native outcome values.')
TOKEN_SPECS={'Human':(18764,32,'Human'),'Saproling':(18813,8,'Saproling')}
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal attachment required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=SCENES[csvid])
def variants(shape):return list(CONTROL_VARIANTS[shape['csvid']])+[f'{mode}_{p}'for mode,players in MATRIX[shape['csvid']]for p in players if f'{mode}_{p}'not in CONTROL_VARIANTS[shape['csvid']]]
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
        out.append(dict(name=f'AttachmentPhaseResourceReceiptsRecipe_{csvid}_{variant}',card=name,fixture='empty_main',seed=9028,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS if variant in CONTROL_VARIANTS[csvid] else MATRIX_GAPS))))
    return out


class CapturedBoard:
    def __init__(self,row,owner,mode,rows,oracle):
        self.id,self.name,self.owner,self.foe,self.mode=row['csvid'],row['name'],owner,1-owner,mode
        self.rows,self.oracle=rows,oracle;self.setup=[];self.steps=[];self.objects={};self.tapped={};self.attached={};self.mana=[ZERO.copy(),ZERO.copy()];self.life=[20,20];self.marks={};self.active=owner;self.enchanted_player=None;self.token_count=0
        p,q=owner,1-owner;self.add('source',self.name,p,'hand')
        if self.id==EROSION:self.add('host','Forest',p)
        elif self.id==FARMSTEAD:self.add('host','Plains',p);self.add('pay2','Plains',p)
        elif self.id in(AUTHORITY,EMBRACE):self.add('host','Grizzly Bears',p)
        elif self.id==URBAN:self.add('host','Forest',p);self.add('spender','Fog',p,'hand')
        elif self.id==OBLIVION:self.add('grave0','Grizzly Bears',q,'graveyard');self.add('grave1','Grizzly Bears',q,'graveyard')
        elif self.id==TITHE:self.add('host','Grizzly Bears',p);self.add('pay1','Forest',p);self.add('pay2','Forest',p)
        else:self.add('victim','Grizzly Bears',q)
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
        if r.startswith('token'):return 1
        n=int(self.oracle[self.objects[r]['name']][prop])
        if self.id==EMBRACE and self.live('source')and self.attached.get('source')==r:n+=3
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

    def token(self,name):
        p=self.objects['host']['player'];cid,color,subtype=TOKEN_SPECS[name];i=self.token_count;r=f'token{i}'
        self.emit('bind_permanent_copy',r,player=p,index=i,value=cid);self.objects[r]=dict(name=name,player=p,zone='battlefield');self.tapped[r]=False;self.token_count+=1
        for prop,value in(('token',1),('power',1),('toughness',1),('color',color),('subtype_'+subtype,1),('artifact',0)):
            self.emit('assert_matching_permanents',player=p,index=cid,prop=prop,value=value)
    def plan_upkeep(self,p):
        if not self.live('source'):return
        if self.id==EROSION and p==self.objects['host']['player']:self.emit('choose_dialog',player=p,value=1)
        elif self.id==FARMSTEAD and p==self.objects['host']['player']:
            self.emit('choose_trigger_source','source',player=p);self.emit('choose_mana_source','host');self.emit('choose_mana_source','pay2')
        elif self.id==OBLIVION and p==self.enchanted_player:
            self.emit('choose_zone_card',player=p,value=self.rows['Grizzly Bears']['csvid']);self.emit('choose_zone_card',player=p,value=self.rows['Grizzly Bears']['csvid'])
        elif self.id==TITHE and p==self.objects['host']['player']:
            self.emit('choose_mana_source','pay1');self.emit('choose_mana_source','pay2')
        elif self.id==REALITY and p==self.enchanted_player:self.emit('choose_target','victim',player=p)
    def effects(self,p):
        if not self.live('source'):return
        if self.id==EROSION and p==self.objects['host']['player']:self.life[p]-=1
        elif self.id==FARMSTEAD and p==self.objects['host']['player']:self.tapped['host']=self.tapped['pay2']=True;self.life[p]+=1
        elif self.id==AUTHORITY and p==self.objects['host']['player']:self.token('Human')
        elif self.id==EMBRACE:self.token('Saproling')
        elif self.id==OBLIVION and p==self.enchanted_player:
            for r in('grave0','grave1'):self.objects[r]['zone']='exile'
        elif self.id==TITHE and p==self.objects['host']['player']:self.tapped['pay1']=self.tapped['pay2']=True
        elif self.id==REALITY and p==self.enchanted_player:self.objects['victim']['zone']='graveyard'
    def visit(self,p):
        assert p==1-self.active and self.mana==[ZERO,ZERO]
        self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p)
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=False
        if self.id==URBAN and self.live('source')and self.objects['host']['player']!=p:self.tapped['host']=False
        self.state();self.plan_upkeep(p);self.emit('upkeep_step',player=p);self.effects(p);self.choices();self.emit('assert_stack',value=0);self.state();self.emit('turn',player=p,value=0);self.active=p
    def cast(self,r,zone='graveyard',target=None):
        p=self.objects[r]['player'];self.pool(p,cost_from_oracle(self.oracle[self.objects[r]['name']]),fund=True)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast',r,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.objects[r]['zone']=zone
    def cast_aura(self,r,target):
        self.cast(r,'battlefield',target);self.attached[r]=target;self.state()


    def attach_source(self):
        if self.id in(OBLIVION,REALITY):
            p=self.owner;self.pool(p,cost_from_oracle(self.oracle[self.name]),fund=True);self.emit('choose_player',player=p,value=self.foe);self.emit('cast','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.objects['source']['zone']='battlefield';self.enchanted_player=self.foe;self.state()
        else:self.cast_aura('source','host')
    def urban_mana(self):
        p=self.owner;self.emit('require_can_activate','host',value=1);self.emit('activate','host',value=1);self.tapped['host']=True;self.mana[p][COLORS['G']]=1;self.choices();self.emit('assert_stack',value=0);self.state()
        # Spend the physically produced green with no set_mana refill.
        self.emit('cast','spender',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.objects['spender']['zone']='graveyard';self.state()
    def run(self):
        p=self.owner;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for seat in(0,1):self.pool(seat,ZERO,fund=True)
        self.state();self.visit(self.foe);self.visit(p);self.attach_source()
        if self.id==URBAN:self.urban_mana();self.visit(self.foe);return
        self.visit(self.foe)
        if self.id not in(OBLIVION,REALITY):self.visit(p)

# Captured controls keep their original operations and metadata. Additive matrix
# cases use the same independent printed-cost/zone/life ledger and real phases.
COMMON=(('source_removed',(0,1)),('countered',(0,1)),('replay',(0,1)),('short',(0,1)))
HOST=(('host_removed',(0,1)),('target_lost',(0,1)),('wrong_type',(0,1)))
MATRIX={
 EROSION:(('mana_payment',(0,)),('decline',(0,)),('decline_indestructible',(0,)),('repeat_life',(0,)),('foreign_life',(1,)),('foreign_decline',(1,)))+COMMON+HOST,
 FARMSTEAD:(('repeat_white',(0,)),('one_white',(0,1)),('wrong_color',(0,1)),('decline',(0,)))+COMMON+HOST,
 AUTHORITY:(('own_upkeep_Human',(0,)),('foreign_host',(0,1)),('repeat',(0,1)),('two_sources',(0,1)),('source_after_upkeep',(0,1)))+COMMON+HOST,
 EMBRACE:(('each_upkeep_Saproling',(1,)),('foreign_host',(0,1)),('repeat',(0,1)),('two_sources',(0,1)),('source_after_upkeep',(0,1)))+COMMON+HOST,
 URBAN:(('other_untap_mana',(0,)),('foreign_host',(0,1)),('repeat_mana',(0,1)),('already_untapped',(0,1)))+COMMON+HOST,
 OBLIVION:(('exile_two',(0,)),('grave_zero',(0,1)),('grave_one',(0,1)),('grave_three',(0,1)),('self_player',(0,1)),('repeat',(0,1)),('opposing_grave',(0,1)),('grave_from_death',(0,1)))+COMMON,
 TITHE:(('mana_value_payment',(1,)),('foreign_host',(0,1)),('one_short',(0,1)),('artifact_one',(0,1)),('zero_value',(0,1)),('indestructible_short',(0,1)),('planeswalker_short',(0,1)),('decline',(0,)),('repeat',(0,1)))+COMMON+HOST,
 REALITY:(('creature_sacrifice',(0,)),('no_victim',(0,1)),('artifact_only',(0,1)),('land_only',(0,1)),('indestructible',(0,1)),('planeswalker',(0,1)),('self_player',(0,1)),('repeat',(0,1)))+COMMON,
}
# Optional AI mode/acceptance is held, rather than imposing a strategy.
for _cid in(EROSION,FARMSTEAD):MATRIX[_cid]=tuple((mode,(0,)if mode=='replay'else players)for mode,players in MATRIX[_cid])
MATRIX_GAPS=(
 'Whole pinned Oracle remains authoritative. Real paid attachment, phases, physical land taps, life/zone/token receipts cover the executable matrix; no source outcome is used to manufacture an expectation.',
 'Foreign Erosion mana-option availability and Farmstead foreign trigger/payer optionality are held: native source-controller UI gates may omit the recipient legal choice. No forced unavailable intent, arbitrary AI optional payment, or unused-input Known. Human Erosion life/decline and same-controller Farmstead pay/decline are separate executable paths.',
 'Erosion optional payment modes and Farmstead payable acceptance are human0 paths. AI1 identity/payment preferences are not scripted or rules baselines; mandatory equal-resource grave choices and unique sacrifices remain unforced for AI1.',
 'Soul Tithe zero-mana-value automatic survival is observed, but legal optional decline of a zero fee remains untested without an offered choice. Foreign nonmana execution, injected extra upkeep, raw basic subtype and specialty counter aliases remain held.',
 'Actual advance_scheduled_turn -> untap_step -> upkeep_step requires both pools0. All upkeep fees arise from actual available lands during the native cost callback, never prefilled phase-entry pools.',
 'Token characteristics derive from complete pinned producing Oracle; live matching token traits and exact counts are observed only after actual upkeeps create them. Source loss stops future triggers but does not erase earlier tokens.',
 'Player Aura controller and enchanted player, land/creature controller and Aura controller are independent. Physical hand rebinding after paid Boomerang precedes replay; counters and target loss use actual stack response operations. No claims about unexecuted tails or unsupported generic legality probes.')

class Board(CapturedBoard):
    def __init__(self,row,owner,mode,rows,oracle):
        self.captured=f'{mode}_{owner}'in CONTROL_VARIANTS[row['csvid']]
        super().__init__(row,owner,mode,rows,oracle)
        if self.captured:return
        self.target_player=self.foe;self.pay_refs=[]
        p,q=owner,1-owner
        # Every resource is an ordinary fixture card or an actual paid product.
        if mode.startswith('foreign')and 'host'in self.objects:self.replace('host',self.objects['host']['name'],q)
        if mode=='decline_indestructible':self.replace('host','Darksteel Citadel',p)
        if mode=='wrong_type':self.replace('host','Forest'if self.id in(AUTHORITY,EMBRACE,TITHE)else'Grizzly Bears',p)
        if mode=='short'and self.id==URBAN:self.replace('host','Island',p)
        if self.id==FARMSTEAD:
            # Wrong-type isolation must remove the otherwise legal second Plains.
            if mode=='wrong_type':self.drop('pay2')
            if mode=='one_white':self.replace('pay2','Forest',p)
            if mode=='wrong_color':self.replace('host','Forest',p);self.replace('pay2','Forest',p)
        if self.id in(AUTHORITY,EMBRACE)and mode=='two_sources':self.add('source2',self.name,p,'hand');self.add('host2','Grizzly Bears',p)
        if self.id==URBAN:
            self.replace('spender','Fog',self.objects['host']['player'],'hand')
            if mode=='repeat_mana':self.add('spender2','Fog',p,'hand')
        if self.id==OBLIVION:
            if mode=='self_player':self.target_player=p
            count={'grave_zero':0,'grave_one':1,'grave_three':3,'repeat':3,'grave_from_death':0}.get(mode,2)
            for r in('grave0','grave1'):self.drop(r)
            for i in range(count):self.add(f'grave{i}','Grizzly Bears',self.target_player,'graveyard')
            if mode=='opposing_grave':self.add('untouched0','Grizzly Bears',1-self.target_player,'graveyard');self.add('untouched1','Grizzly Bears',1-self.target_player,'graveyard')
            if mode=='grave_from_death':self.add('victim','Grizzly Bears',self.target_player);self.add('murder','Murder',p,'hand')
        if self.id==TITHE:
            if mode=='artifact_one':self.replace('host','Bonesplitter',p);self.drop('pay2')
            if mode=='zero_value':self.replace('host','Ornithopter',p);self.drop('pay1');self.drop('pay2')
            if mode=='indestructible_short':self.replace('host','Darksteel Myr',p)
            if mode=='planeswalker_short':self.replace('host','Chandra Nalaar',p,'hand')
            if mode=='one_short':self.drop('pay2')
            if mode=='foreign_host':
                for r in('pay1','pay2'):self.replace(r,'Forest',q)
            self.pay_refs=[r for r in('pay1','pay2')if r in self.objects]
        if self.id==REALITY:
            if mode=='self_player':self.target_player=p;self.replace('victim','Grizzly Bears',p)
            if mode in('no_victim','artifact_only','land_only'):self.drop('victim')
            if mode=='artifact_only':self.add('irrelevant','Bonesplitter',self.target_player)
            if mode=='land_only':self.add('irrelevant','Forest',self.target_player)
            if mode=='indestructible':self.replace('victim','Darksteel Myr',self.target_player)
            if mode=='planeswalker':self.replace('victim','Chandra Nalaar',self.target_player,'hand')
        if mode in('source_removed','source_after_upkeep'):self.add('disenchant','Disenchant',p,'hand')
        if mode in('host_removed','target_lost','replay'):self.add('bounce','Boomerang',p,'hand')
        if mode=='countered':self.add('counter','Counterspell',q,'hand')
    def drop(self,r):
        self.setup=[x for x in self.setup if x['ref']!=r];self.objects.pop(r,None);self.tapped.pop(r,None)
    def replace(self,r,n,p,z='battlefield'):
        self.drop(r);self.add(r,n,p,z)
    def stat(self,r,prop):
        if self.captured:return super().stat(r,prop)
        if r.startswith('token'):return 1
        n=int(self.oracle[self.objects[r]['name']][prop])
        if self.id==EMBRACE:
            for a,h in self.attached.items():
                if self.live(a)and h==r:n+=3
        return n
    def upkeep_payer(self):
        return self.target_player if self.id in(OBLIVION,REALITY)else self.objects['host']['player']
    def applicable(self,p):return self.live('source')and(self.id==EMBRACE or p==self.upkeep_payer())
    def grave_refs(self,p):return[r for r,o in self.objects.items()if o['player']==p and o['zone']=='graveyard']
    def tithe_fee(self):
        # Printed independent non-X mana values of the pinned target witnesses.
        return {'Grizzly Bears':2,'Bonesplitter':1,'Ornithopter':0,'Darksteel Myr':3,'Chandra Nalaar':5}[self.objects['host']['name']]
    def plan_upkeep(self,p):
        if self.captured:return super().plan_upkeep(p)
        if not self.applicable(p):return
        if self.id==EROSION:
            choice=0 if self.mode=='mana_payment'else 2 if self.mode in('decline','decline_indestructible','foreign_decline')else 1
            self.emit('choose_dialog',player=p,value=choice)
            if choice==0:self.emit('choose_mana_source','host')
        elif self.id==FARMSTEAD:
            if self.mode not in('decline','one_white','wrong_color'):
                self.emit('choose_trigger_source','source',player=p);self.emit('choose_mana_source','host');self.emit('choose_mana_source','pay2')
        elif self.id==OBLIVION:
            for r in self.grave_refs(p)[:2]:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
        elif self.id==TITHE:
            if self.mode=='decline':self.emit('choose_cancel_mana',player=p)
            elif len(self.pay_refs)>=self.tithe_fee()and p==0:
                for r in self.pay_refs[:self.tithe_fee()]:self.emit('choose_mana_source',r)
        elif self.id==REALITY and self.live('victim')and p==0:self.emit('choose_target','victim',player=p)
    def effects(self,p):
        if self.captured:return super().effects(p)
        if not self.applicable(p):return
        if self.id==EROSION:
            if self.mode=='mana_payment':self.tapped['host']=True
            elif self.mode in('decline','foreign_decline'):self.objects['host']['zone']='graveyard';self.objects['source']['zone']='graveyard'
            elif self.mode!='decline_indestructible':self.life[p]-=1
        elif self.id==FARMSTEAD:
            if self.mode not in('decline','one_white','wrong_color'):self.tapped['host']=self.tapped['pay2']=True;self.life[p]+=1
        elif self.id in(AUTHORITY,EMBRACE):
            for a in('source','source2'):
                if self.live(a):self.token('Human'if self.id==AUTHORITY else'Saproling')
        elif self.id==OBLIVION:
            for r in self.grave_refs(p)[:2]:self.objects[r]['zone']='exile'
        elif self.id==TITHE:
            fee=self.tithe_fee()
            if self.mode=='decline'or len(self.pay_refs)<fee:self.objects['host']['zone']='graveyard';self.objects['source']['zone']='graveyard'
            else:
                for r in self.pay_refs[:fee]:self.tapped[r]=True
        elif self.id==REALITY:
            if self.live('victim'):self.objects['victim']['zone']='graveyard'
            else:self.life[p]-=5
    def visit(self,p):
        if self.captured:return super().visit(p)
        assert p==1-self.active and self.mana==[ZERO,ZERO]
        self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p)
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=False
        if self.id==URBAN and self.live('source')and self.objects['host']['player']!=p:self.tapped['host']=False
        self.state();self.plan_upkeep(p);self.emit('upkeep_step',player=p);self.effects(p);self.choices();self.emit('assert_stack',value=0);self.state();self.emit('turn',player=p,value=0);self.active=p
    def attach_source(self):
        if self.captured:return super().attach_source()
        if self.id in(OBLIVION,REALITY):
            p=self.owner;self.pool(p,cost_from_oracle(self.oracle[self.name]),fund=True);self.emit('choose_player',player=p,value=self.target_player);self.emit('cast','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.objects['source']['zone']='battlefield';self.enchanted_player=self.target_player;self.state()
        else:self.cast_aura('source','host')
    def urban_mana(self,ref='spender'):
        if self.captured:return super().urban_mana()
        p=self.objects['host']['player'];self.emit('require_can_activate','host',value=1);self.emit('activate','host',value=1);self.tapped['host']=True;self.mana[p][COLORS['G']]=1;self.choices();self.emit('assert_stack',value=0);self.state()
        self.emit('cast',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.objects[ref]['zone']='graveyard';self.state()
    def cycle(self):self.visit(1-self.active);self.visit(1-self.active)
    def response(self,kind):
        p=self.owner;q=self.foe
        self.pool(p,cost_from_oracle(self.oracle[self.name]),fund=True);self.emit('choose_target','host',player=p);self.emit('cast','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p)
        r='counter'if kind=='countered'else'bounce';actor=self.objects[r]['player'];self.pool(actor,cost_from_oracle(self.oracle[self.objects[r]['name']]),fund=True)
        if kind!='countered':self.emit('choose_target','host',player=actor)
        self.emit('cast_response',r,value=1);self.mana[actor]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(actor);self.emit('resolve_response');self.emit('refresh');self.choices();self.emit('assert_stack',value=0)
        self.objects[r]['zone']='graveyard';self.objects['source']['zone']='graveyard'
        if kind!='countered':self.objects['host']['zone']='hand'
        self.state()
    def player_counter(self):
        p=self.owner;q=self.foe;self.pool(p,cost_from_oracle(self.oracle[self.name]),fund=True);self.emit('choose_player',player=p,value=self.target_player);self.emit('cast','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p)
        self.pool(q,cost_from_oracle(self.oracle['Counterspell']),fund=True);self.emit('cast_response','counter',value=1);self.mana[q]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(q);self.emit('resolve_response');self.emit('refresh');self.choices();self.objects['counter']['zone']='graveyard';self.objects['source']['zone']='graveyard';self.state()
    def run(self):
        if self.captured:return super().run()
        p=self.owner;mode=self.mode;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for seat in(0,1):self.pool(seat,ZERO,fund=True)
        self.state();self.visit(self.foe)
        if self.id==REALITY and mode=='planeswalker':self.cast('victim','battlefield');self.state()
        self.visit(p)
        if self.id==TITHE and mode=='planeswalker_short':self.cast('host','battlefield');self.state()
        if mode in('short','wrong_type'):
            fee=cost_from_oracle(self.oracle[self.name])
            if mode=='short':
                if self.id==FARMSTEAD:fee=ZERO.copy()
                else:fee=fee.copy();c=next(c for c in range(1,6)if fee[c]);fee[c]-=1
            self.pool(p,fee,fund=True)
            if mode=='wrong_type':self.emit('require_can_cast','source',value=0)
            self.emit('cast','source',value=0);self.choices();self.state();return
        if self.id==OBLIVION and mode=='grave_from_death':self.cast('murder',target='victim');self.objects['victim']['zone']='graveyard';self.state()
        if mode in('countered','target_lost'):
            if self.id in(OBLIVION,REALITY):self.player_counter()
            else:self.response(mode)
            self.cycle();return
        self.attach_source()
        if mode=='two_sources':self.cast_aura('source2','host2')
        if mode=='source_removed':
            self.cast('disenchant',target='source');self.objects['source']['zone']='graveyard';self.state()
        if mode=='host_removed':
            self.cast('bounce',target='host');self.objects['host']['zone']='hand';self.objects['source']['zone']='graveyard';self.state()
        if mode=='replay':
            self.cast('bounce',target='source');self.objects['source']['zone']='hand';self.state();self.emit('bind_hand_copy','source',player=p,index=0,value=self.id);self.attach_source()
        if self.id==URBAN:
            if mode=='foreign_host':self.visit(self.foe)
            if mode!='already_untapped'and self.live('host'):self.urban_mana()
            self.visit(1-self.active)
            if mode=='repeat_mana':self.urban_mana('spender2');self.visit(1-self.active)
            elif mode=='source_removed':self.visit(1-self.active)
            return
        self.cycle()
        if mode in('repeat','repeat_life','repeat_white'):self.cycle()
        if mode=='source_after_upkeep':
            self.cast('disenchant',target='source');self.objects['source']['zone']='graveyard';self.state();self.cycle()
