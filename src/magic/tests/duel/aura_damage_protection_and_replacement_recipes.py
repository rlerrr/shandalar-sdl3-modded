"""Private early Aura protection controls; broader pilot matrix waits calibration."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from recipes import card,step,cost_from_oracle
from counter_condition_recurrence_recipes import exact
FAMILY='aura_damage_protection_and_replacement'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
CONSECRATE,CHROMATIC,PARIAH,INDESTRUCTIBILITY,SNAKE,FAITH=41,1889,3847,10434,11042,15541
SCENES={CONSECRATE:'land_survival_and_existing_Aura',CHROMATIC:'last_color_and_growing_fee',PARIAH:'foreign_host_and_life_loss',INDESTRUCTIBILITY:'lethal_marks_and_source_loss',SNAKE:'damage_draw_and_destroy_replacement',FAITH:'accepted_entry_reattachment'}
MODES={cid:(mode,)for cid,mode in SCENES.items()}
WITNESSES=frozenset(('Bonesplitter', 'Boomerang', 'Counterspell', 'Darksteel Myr', 'Deadly Insect', 'Diabolic Edict', 'Disenchant', 'Fog', 'Forest', 'Grasp of Darkness', 'Grizzly Bears', 'Hill Giant', 'Island', 'Lightning Bolt', 'Mountain', 'Murder', 'Myr Enforcer', 'Plains', 'Prodigal Pyromancer', 'Prodigal Sorcerer', 'Pyroclasm', 'Sign in Blood', 'Stone Rain', 'Swamp', 'Swords to Plowshares', 'Twiddle', 'Urban Burgeoning', 'Wall of Stone'))
ZERO=[0]*6;ZONES={'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
CONTROL_ONLY=True
GAPS=(
 'Private six-control packet under the frozen root pilot plan. The supported full matrix waits actual control calibration; no observed Native/Wasm outcome or known failure is claimed.',
 'Whole pinned Oracle is retained. Broad combat/controller/negative/removal/counter/replay matrix and independent original unsupported drafts wait for the root pilot release; these controls are not complete card acceptance.',
 'No sleight counter observer exists. Chromatic counter1 and one added per resolved activation independently imply printed fees1 then2; actual exact payment and last-color damage receipts observe that relationship without a fabricated counter alias or outcome-derived expectation.',
 'Human0 offered optional Snake draw and Shielded reattachment are explicit controls. AI optional acceptance/foreign omission and foreign nonmana execution stay held; no forced unavailable intent or strategy baseline. Grant recipient and Aura controller remain separate rules roles.',
 'Umbra armor must remove damage and preserve appropriate tap/combat state; native use of regeneration/KILL_SACRIFICE is a source lead, never the expectation. Aura grave movement alone cannot certify destroy-vs-sacrifice classification; retain that independent trigger-observer hold.',
 'No ambiguous competing replacement/prevention ordering or reflecting host loop is attempted. Pariah uses a plain foreign Wall and real damage versus actual life loss. No artificial damage/history/counter/life/color/tap/callback setter, generic Aura eligibility shortcut or raw keyword alias.',
 'All positive spells use actual legal main/Instant timing and exact Oracle funding. Initial both-seat pools are explicitly zero; real scheduled turns/untaps/upkeeps age the actual initial creatures. Grave and hand movements use exact physical zone counts, not stale post-move refs.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('whole normal reviewed Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=SCENES[csvid])
def variants(shape):
    cid=shape['csvid'];return[f'{SCENES[cid]}_0']+[f'{mode}_{p}'for mode,players in MATRIX[cid]for p in players]
def validate_variants(shape,chosen):
    if type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape)):raise ValueError('distinct reviewed draft controls required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole Oracle pin required')
    shape=classify(record,pin['registry']['csvid'])
    if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact draft declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    d=profiles()
    if set(d)!={'sources','witnesses'}or set(d['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in d['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in d.items():
        for n,p in pins.items():
            if not exact(oracle.get(n),p['oracle'])or not exact(rows.get(n),p['registry']):raise ValueError('Oracle/registry drift:'+n)
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card'or rows[n]['handler']in(None,'NULL','0'):raise ValueError('implemented normal card required')
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary source required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source identity required')
    out=[]
    for variant in chosen:
        mode,p=variant.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        out.append(dict(name=f'AuraDamageProtectionAndReplacementRecipe_{csvid}_{variant}',card=name,fixture='empty_main',seed=9029,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS if mode==SCENES[csvid] and int(p)==0 else MATRIX_GAPS))))
    return out

class CapturedBoard:
    def __init__(self,row,owner,mode,rows,oracle):
        if owner!=0 or mode!=SCENES[row['csvid']]:raise ValueError('human positive draft control only')
        self.id,self.name,self.owner,self.foe,self.mode=row['csvid'],row['name'],owner,1-owner,mode
        self.rows,self.oracle=rows,oracle;self.setup=[];self.steps=[];self.objects={};self.tapped={};self.marks={};self.attached={};self.mana=[ZERO.copy(),ZERO.copy()];self.life=[20,20];self.active=owner
        p,q=owner,1-owner;self.add('source',self.name,p,'hand')
        if self.id==CONSECRATE:
            self.add('host','Forest',p);self.add('old_aura','Urban Burgeoning',p,'hand');self.add('rain','Stone Rain',p,'hand')
        elif self.id==CHROMATIC:
            self.add('host','Wall of Stone',p)
            for i in range(3):self.add(f'bolt{i}','Lightning Bolt',q,'hand')
        elif self.id==PARIAH:
            self.add('host','Wall of Stone',q);self.add('to_you','Lightning Bolt',q,'hand');self.add('to_other','Lightning Bolt',p,'hand');self.add('life_loss','Sign in Blood',p,'hand')
        elif self.id==INDESTRUCTIBILITY:
            self.add('host','Grizzly Bears',p);self.add('murder','Murder',q,'hand');self.add('bolt','Lightning Bolt',q,'hand');self.add('remove','Disenchant',p,'hand')
        elif self.id==SNAKE:
            self.add('host','Prodigal Pyromancer',p);self.add('damage_source','Prodigal Sorcerer',q);self.add('untap','Twiddle',p,'hand');self.add('murder','Murder',q,'hand')
        else:
            self.add('host','Grizzly Bears',p);self.add('entrant','Hill Giant',p,'hand');self.add('kill_old','Murder',q,'hand');self.add('kill_new','Murder',q,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest')):self.add(f'library{seat}_{i}',n,seat,'library')
    def add(self,r,n,p,z='battlefield'):
        self.setup.append(card(n,r,p,z));self.objects[r]=dict(name=n,player=p,zone=z);self.tapped[r]=False
    def emit(self,op,ref='',prop='',**kw):
        if ref:kw['ref']=ref
        if prop:kw['property']=prop
        self.steps.append(step(op,**kw))
    def live(self,r):return r in self.objects and self.objects[r]['zone']=='battlefield'
    def creature(self,r):return'Creature'in self.oracle[self.objects[r]['name']]['type_line']
    def stat(self,r,prop):
        n=int(self.oracle[self.objects[r]['name']][prop])
        if self.id==SNAKE and self.live('source')and self.attached.get('source')==r:n+=1
        return n
    def pool(self,p,fee=None,*,fund=False):
        if fee is None:fee=self.mana[p]
        for c,n in enumerate(fee):self.emit('set_mana'if fund else'assert_mana',player=p,color=c,value=n)
        if fund:self.mana[p]=list(fee);self.emit('refresh')
    def choices(self):self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
    def state(self,stack=0):
        self.emit('assert_stack',value=stack)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.pool(p)
            for zone,z in ZONES.items():
                counts=Counter(o['name']for o in self.objects.values()if o['player']==p and o['zone']==zone)
                self.emit('assert_zone',player=p,zone=zone,value=counts.total())
                for n,c in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=zone,index=self.rows[n]['csvid'],value=c)
        for r,o in self.objects.items():
            if not self.live(r):continue
            self.emit('require_card',r,prop='in_play',value=1);self.emit('assert_card',r,prop='tapped',value=int(self.tapped[r]))
            if self.creature(r):
                for prop in('power','toughness'):self.emit('assert_card',r,prop=prop,value=self.stat(r,prop))
                self.emit('assert_card',r,prop='damage',value=self.marks.get(r,0))
    def settle(self,before=()):
        for choice in before:self.steps.append(choice)
        self.emit('resolve');self.emit('refresh');self.choices();self.emit('assert_stack',value=0)
    def cast(self,r,*,target=None,player_target=None,before_resolve=(),effect=None):
        p=self.objects[r]['player'];record=self.oracle[self.objects[r]['name']];self.pool(p,cost_from_oracle(record),fund=True)
        if target:self.emit('choose_target',target,player=p)
        if player_target is not None:self.emit('choose_player',player=p,value=player_target)
        self.emit('cast',r,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle(before_resolve)
        self.objects[r]['zone']='graveyard'if any(t in record['type_line']for t in('Instant','Sorcery'))else'battlefield'
        if 'Aura'in record['type_line']and target:self.attached[r]=target
        if effect:effect()
        self.state()
    def activate(self,r,*,target=None,player_target=None,fee=None,before_resolve=(),effect=None):
        p=self.objects[r]['player'];self.pool(p,ZERO if fee is None else fee,fund=True);self.emit('require_can_activate',r,value=1)
        if target:self.emit('choose_target',target,player=p)
        if player_target is not None:self.emit('choose_player',player=p,value=player_target)
        self.emit('activate',r,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle(before_resolve)
        if r in('host','damage_source'):self.tapped[r]=True
        if effect:effect()
        self.state()
    def visit(self,p):
        assert p==1-self.active and self.mana==[ZERO,ZERO]
        self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('upkeep_step',player=p);self.choices();self.emit('assert_stack',value=0)
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=False
        self.state();self.emit('turn',player=p,value=0);self.active=p
    def set_zone(self,r,z):self.objects[r]['zone']=z
    def draw(self,p,n):
        refs=[r for r,o in self.objects.items()if o['player']==p and o['zone']=='library']
        for r in refs[:n]:self.set_zone(r,'hand')
    def mark(self,r,n):self.marks[r]=self.marks.get(r,0)+n
    def lose(self,p,n):self.life[p]-=n
    def run(self):
        p,q=self.owner,self.foe;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for seat in(0,1):self.pool(seat,ZERO,fund=True)
        self.state();self.visit(q);self.visit(p)
        if self.id==CONSECRATE:
            self.cast('old_aura',target='host');self.cast('source',target='host',effect=lambda:self.set_zone('old_aura','graveyard'));self.cast('rain',target='host');return
        if self.id==CHROMATIC:
            self.cast('source',target='host',before_resolve=(step('choose_color',player=p,value=4),));self.cast('bolt0',target='host')
            self.activate('source',fee=[1,0,0,0,0,0],before_resolve=(step('choose_color',player=p,value=2),));self.cast('bolt1',target='host',effect=lambda:self.mark('host',3))
            # Independent Oracle count ledger: entry1, one resolved activation
            # adds1, so the NEXT printed X fee is2, never inferred from a result.
            self.pool(p,[1,0,0,0,0,0],fund=True);self.emit('require_can_activate','source',value=0);self.pool(p)
            self.activate('source',fee=[2,0,0,0,0,0],before_resolve=(step('choose_color',player=p,value=4),));self.cast('bolt2',target='host');return
        self.cast('source',target='host')
        if self.id==PARIAH:
            self.cast('to_you',player_target=p,effect=lambda:self.mark('host',3));self.cast('to_other',player_target=q,effect=lambda:self.lose(q,3))
            def loss():self.lose(p,2);self.draw(p,2)
            self.cast('life_loss',player_target=p,effect=loss);return
        if self.id==INDESTRUCTIBILITY:
            self.cast('murder',target='host');self.cast('bolt',target='host',effect=lambda:self.mark('host',3))
            def remove():self.set_zone('source','graveyard');self.set_zone('host','graveyard')
            self.cast('remove',target='source',effect=remove);return
        if self.id==SNAKE:
            def hit_draw():self.lose(q,1);self.draw(p,1)
            self.activate('host',player_target=q,before_resolve=(step('choose_trigger_source',ref='source',player=p),),effect=hit_draw)
            self.activate('damage_source',target='host',effect=lambda:self.mark('host',1))
            def untap():self.tapped['host']=False
            self.cast('untap',target='host',before_resolve=(step('choose_dialog',player=p,value=1),),effect=untap)
            def replace():self.set_zone('source','graveyard');self.marks['host']=0
            self.cast('murder',target='host',effect=replace);self.emit('require_can_activate','host',value=1)
            self.activate('host',player_target=q,effect=lambda:self.lose(q,1));return
        def move():self.attached['source']='entrant'
        self.cast('entrant',before_resolve=(step('choose_trigger_source',ref='source',player=p),),effect=move)
        self.cast('kill_old',target='host',effect=lambda:self.set_zone('host','graveyard'));self.cast('kill_new',target='entrant')

# Additive full matrix. The six calibrated controls retain their exact class,
# action order and FULL metadata, including their correct failing expectations.
COMMON=('cast_only','short','countered','target_lost','source_removed','host_removed','replay','wrong_type')
MATRIX={
 CONSECRATE:tuple((m,(0,1))for m in COMMON+('destroy_land','existing_aura','foreign_host','other_land','mana_retained')),
 CHROMATIC:tuple((m,(0,1)if m in('short','countered','target_lost','wrong_type')else(0,))for m in COMMON)+tuple((m,(0,))for m in('red_prevention','red_excluded','blue_prevention','choose_black','choose_green','choose_white','last_color','foreign_host','other_player','other_creature','fee_short','combat_red','combat_colorless')),
 PARIAH:tuple((m,(0,1))for m in COMMON+('player_damage','foreign_host','other_player','other_creature','life_loss','lethal_redirect','indestructible_host','combat','combat_foreign')),
 INDESTRUCTIBILITY:tuple((m,(0,1))for m in COMMON+('artifact_survives','land_survives','destroy','lethal','sacrifice','exile','zero_toughness','foreign_host','combat')),
 SNAKE:tuple((m,(0,1))for m in COMMON+('nonlethal','destroy','lethal','sacrifice','exile','zero_toughness','damage_creature','incoming_damage','foreign_destroy'))+tuple((m,(0,))for m in('combat_draw','combat_prevented','combat_armor','decline_draw')),
 FAITH:tuple((m,(0,1))for m in COMMON+('destroy','lethal','sacrifice','exile','zero_toughness','foreign_host'))+tuple((m,(0,))for m in('entry_accept','entry_decline','foreign_entry_accept','foreign_entry_decline','noncreature_entry','shroud_entry')),
}
MATRIX_GAPS=(
 'Whole pinned Oracle and all six calibrated BODY/FULL pairs remain exact. Actual paid Aura, spells, activations and real combat observe source/recipient/owner, fees, damage versus life loss, color, survival/replacement/attachment/lifecycle. New outcomes are expectations, never prospective Known failures.',
 'Chromatic entry/switch color paths use human0 real color prompts; other-seat resolved-color chooser paths remain held until actual input calibration, while mirrored short/counter/target-loss/type negatives need no color prompt. No COUNTER_SLEIGHT alias: entry1 plus one per resolved activation independently defines next fees1/2, actual mana spend and short availability.',
 'Snake optional draw acceptance/decline and Shielded optional reattachment use actual human0 offered triggers. No forced AI optional decision or foreign granted nonmana execution. Mirrored passive immunity/replacement, costs and source/target lifecycle need no optional AI strategy. Foreign Snake opponent/draw recipient execution remains held without a safely offered recipient option.',
 'Negative no-draw scenes observe exact hand/library results under ordinary default optional-trigger pass, not the absence of an unrequested optional priority choice. They never certify a hidden trigger gate or UI availability from that default alone.',
 'Default-decline/noncreature reattachment scenes observe actual resulting protection/attachment receipts, not the absence of an unrequested optional ETB priority window. Human explicit accept cases independently exercise the offered movement.',
 'Native Umbra armor regeneration and Aura-sacrifice kill mode are source leads, not expectations. Real host damage must clear, appropriate tap/combat state must remain and Aura must cease granting its bonus. Distinguishing Aura destroy versus sacrifice by independent kill-code trigger remains held; no raw counter/history/kill-code observer is invented.',
 'Only explicit source-specific sole-ineligible-target admission is queried, followed by real funded rejection; generic target probes and direct off-turn Sorcery negatives are absent. All positive Sorcery/Artifact/Creature casts occur on that caster main turn; Instants and ordinary activated abilities use actual legal current timing.',
 'No ambiguous competing replacement ordering, reflected damage loops or fabricated game state. Physical bounce/replay binds the actual hand copy before re-casting. Initial both-seat seeded pools are cleared, real scheduled untap/upkeep ages initial creatures, and every resource/life/draw expectation comes independently from pinned Oracle.')

class Board(CapturedBoard):
    def __init__(self,row,owner,mode,rows,oracle):
        self.captured=owner==0 and mode==SCENES[row['csvid']]
        if self.captured:super().__init__(row,owner,mode,rows,oracle);return
        self.id,self.name,self.owner,self.foe,self.mode=row['csvid'],row['name'],owner,1-owner,mode
        self.rows,self.oracle=rows,oracle;self.setup=[];self.steps=[];self.objects={};self.tapped={};self.marks={};self.attached={};self.mana=[ZERO.copy(),ZERO.copy()];self.life=[20,20];self.active=owner;self.chosen=4
        p,q=owner,1-owner;self.add('source',self.name,p,'hand')
        host='Forest'if self.id==CONSECRATE else'Wall of Stone'if self.id in(CHROMATIC,PARIAH)else'Grizzly Bears'
        hp=q if mode in('foreign_host','foreign_destroy','combat_foreign')else p
        if mode=='indestructible_host':host='Darksteel Myr'
        if mode=='artifact_survives':host='Bonesplitter'
        if mode=='land_survives':host='Forest'
        if mode=='wrong_type':
            if self.id==CONSECRATE:host='Grizzly Bears'
            elif self.id==INDESTRUCTIBILITY:host=None
            else:host='Forest'
        if host:self.add('host',host,hp)
        if mode=='existing_aura':self.add('old_aura','Urban Burgeoning',p,'hand')
        if mode=='other_land':self.add('other_land','Forest',q)
        if mode=='source_removed':self.add('remove','Disenchant',q,'hand')
        if mode in('host_removed','target_lost','replay'):self.add('bounce','Boomerang',p,'hand')
        if mode=='countered':self.add('counter','Counterspell',q,'hand')
        if mode in('sacrifice','exile','zero_toughness'):
            self.add('exception',{'sacrifice':'Diabolic Edict','exile':'Swords to Plowshares','zero_toughness':'Grasp of Darkness'}[mode],q,'hand')
        if self.id==CONSECRATE and mode in('destroy_land','existing_aura','foreign_host','source_removed','replay','other_land'):self.add('effect','Stone Rain',p,'hand')
        if self.id==CONSECRATE and mode=='mana_retained':self.add('spender','Fog',hp,'hand')
        if self.id==CHROMATIC:
            if mode in('red_excluded','last_color'):self.chosen=2
            if mode in('choose_black','choose_green','choose_white'):self.chosen={'choose_black':1,'choose_green':3,'choose_white':5}[mode]
            if mode=='blue_prevention':self.chosen=2;self.add('damage_source','Prodigal Sorcerer',q)
            elif mode in('red_prevention','red_excluded','choose_black','choose_green','choose_white','last_color','foreign_host','other_player','other_creature','source_removed','replay'):self.add('effect','Lightning Bolt',p,'hand')
            if mode=='other_creature':self.add('other_creature','Grizzly Bears',q)
            if mode in('combat_red','combat_colorless'):self.add('attacker','Hill Giant'if mode=='combat_red'else'Myr Enforcer',q)
        if self.id==PARIAH:
            if mode in('player_damage','foreign_host','other_player','other_creature','lethal_redirect','indestructible_host','source_removed','replay'):self.add('effect','Lightning Bolt',p,'hand')
            if mode=='other_creature':self.add('other_creature','Grizzly Bears',q)
            if mode=='life_loss':self.add('effect','Sign in Blood',p,'hand')
            if mode in('combat','combat_foreign'):self.add('attacker','Hill Giant',q)
            if mode=='lethal_redirect':self.drop('host');self.add('host','Grizzly Bears',p)
        if self.id in(INDESTRUCTIBILITY,SNAKE,FAITH):
            if mode in('destroy','foreign_host','foreign_destroy','source_removed','replay'):self.add('effect','Murder',1-hp,'hand')
            if mode=='artifact_survives':self.add('effect','Disenchant',q,'hand')
            if mode=='land_survives':self.add('effect','Stone Rain',p,'hand')
            if mode=='lethal':self.add('effect','Lightning Bolt',q,'hand')
            if mode in('nonlethal','incoming_damage'):self.add('damage_source','Prodigal Sorcerer',q)
            if mode=='damage_creature':self.drop('host');self.add('host','Prodigal Pyromancer',p);self.add('other_creature','Wall of Stone',q)
            if mode=='combat':self.add('attacker','Hill Giant',q)
        if self.id==SNAKE:
            if mode in('combat_draw','combat_prevented','combat_armor','decline_draw'):
                if mode=='decline_draw':self.drop('host');self.add('host','Prodigal Pyromancer',p)
                if mode=='combat_prevented':self.add('fog','Fog',q,'hand')
                if mode=='combat_armor':self.add('blocker','Hill Giant',q)
        if self.id==FAITH and mode in('entry_accept','entry_decline','foreign_entry_accept','foreign_entry_decline','noncreature_entry','shroud_entry'):
            ep=q if mode.startswith('foreign_')else p;entrant='Bonesplitter'if mode=='noncreature_entry'else'Deadly Insect'if mode=='shroud_entry'else'Hill Giant';self.add('entrant',entrant,ep,'hand')
            if mode=='shroud_entry':self.add('sweep','Pyroclasm',p,'hand')
            else:
                self.add('kill_old','Murder',q,'hand')
                if mode!='noncreature_entry':self.add('kill_new','Murder',1-ep,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest')):self.add(f'library{seat}_{i}',n,seat,'library')
    def drop(self,r):
        self.setup=[x for x in self.setup if x['ref']!=r];self.objects.pop(r,None);self.tapped.pop(r,None)
    def stat(self,r,prop):return super().stat(r,prop)
    def attach(self):
        colors=(step('choose_color',player=self.owner,value=self.chosen),)if self.id==CHROMATIC else()
        # Illegal existing Auras leave as part of this resolution's state checks.
        effect=(lambda:self.set_zone('old_aura','graveyard'))if self.id==CONSECRATE and self.mode=='existing_aura'else None
        self.cast('source',target='host',before_resolve=colors,effect=effect)
    def host_dies(self,zone='graveyard'):
        self.set_zone('host',zone);self.set_zone('source','graveyard')
    def armor(self):self.set_zone('source','graveyard');self.marks['host']=0
    def damage_host(self,n):
        if self.id==CHROMATIC and self.live('source')and self.chosen==4:return
        self.mark('host',n)
        if self.marks['host']>=self.stat('host','toughness'):
            if self.id in(INDESTRUCTIBILITY,FAITH)and self.live('source'):return
            if self.objects['host']['name']=='Darksteel Myr':return
            if self.id==SNAKE and self.live('source'):self.armor()
            else:self.host_dies()
    def destroy_host(self):
        if self.id in(CONSECRATE,INDESTRUCTIBILITY,FAITH)and self.live('source'):return
        if self.id==SNAKE and self.live('source'):self.armor()
        elif self.objects['host']['name']!='Darksteel Myr':self.host_dies()
    def response(self):
        p=self.owner;self.pool(p,cost_from_oracle(self.oracle[self.name]),fund=True);self.emit('choose_target','host',player=p);self.emit('cast','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p)
        r='counter'if self.mode=='countered'else'bounce';rp=self.objects[r]['player'];self.pool(rp,cost_from_oracle(self.oracle[self.objects[r]['name']]),fund=True)
        if r=='bounce':self.emit('choose_target','host',player=rp)
        self.emit('cast_response',r,value=1);self.mana[rp]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(rp)
        # Legacy Chromatic asks color before checking its failed target. This
        # consumes only the actual observed prompt; no ETB/color effect is
        # claimed. Historical no-color hold wording is superseded in proof.
        if self.id==CHROMATIC and self.mode=='target_lost':self.emit('choose_color',player=p,value=4)
        self.emit('resolve_response');self.emit('refresh');self.choices();self.emit('assert_stack',value=0);self.set_zone(r,'graveyard');self.set_zone('source','graveyard')
        if r=='bounce':self.set_zone('host','hand')
        self.state()
    def combat(self,kind):
        p,q=self.owner,self.foe
        own=kind in('combat_draw','combat_prevented','combat_armor');attacker='host'if own else'attacker';blocker='blocker'if kind=='combat_armor'else None if self.id==PARIAH or own else'host'
        if not own:self.visit(q)
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        if blocker:self.emit('block',blocker,other=attacker,value=1)
        self.emit('advance_combat');self.choices()
        if kind=='combat_prevented':self.cast('fog')
        if kind=='combat_draw':self.emit('choose_trigger_source','source',player=p)
        self.emit('combat_damage');self.emit('resolve');self.emit('refresh');self.choices()
        if self.id==PARIAH:self.mark('host',3)
        elif kind=='combat_draw':self.lose(q,3);self.draw(p,1)
        elif kind=='combat_prevented':pass
        elif kind=='combat_armor':self.armor();self.set_zone('blocker','graveyard');self.emit('assert_card','host',prop='attacking',value=1)
        elif self.id==CHROMATIC:
            if kind=='combat_colorless':self.mark('host',4)
        else:self.mark('host',3);self.mark('attacker',2)
        self.emit('end_combat');self.state()
    def run(self):
        if self.captured:return super().run()
        p,q=self.owner,self.foe;m=self.mode;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for seat in(0,1):self.pool(seat,ZERO,fund=True)
        self.state();self.visit(q);self.visit(p)
        if m in('short','wrong_type'):
            fee=cost_from_oracle(self.oracle[self.name])
            if m=='short':fee=fee.copy();c=next(c for c in range(1,6)if fee[c]);fee[c]-=1
            self.pool(p,fee,fund=True)
            if m=='wrong_type':self.emit('require_can_cast','source',value=0)
            self.emit('cast','source',value=0);self.choices();self.state();return
        if m in('countered','target_lost'):self.response();return
        if m=='existing_aura':self.cast('old_aura',target='host')
        self.attach()
        if m=='existing_aura':self.state()
        if m=='cast_only':return
        if m=='source_removed':self.cast('remove',target='source',effect=lambda:self.set_zone('source','graveyard'))
        if m=='host_removed':self.cast('bounce',target='host',effect=lambda:self.host_dies('hand'));return
        if m=='replay':
            self.cast('bounce',target='source',effect=lambda:self.set_zone('source','hand'));self.emit('bind_hand_copy','source',player=p,index=0,value=self.id);self.attach()
        if m in('sacrifice','exile','zero_toughness'):
            hp=self.objects['host']['player']
            if m=='sacrifice':self.cast('exception',player_target=hp,before_resolve=(step('choose_target',ref='host',player=hp),)if hp==0 else(),effect=self.host_dies)
            elif m=='exile':
                power=self.stat('host','power')
                def exiled():self.host_dies('exile');self.life[hp]+=max(0,power)
                self.cast('exception',target='host',effect=exiled)
            else:self.cast('exception',target='host',effect=self.host_dies)
            return
        if m.startswith('combat'):self.combat(m);return
        if self.id==CONSECRATE:
            if m=='other_land':self.cast('effect',target='other_land',effect=lambda:self.set_zone('other_land','graveyard'))
            elif m=='mana_retained':
                hp=self.objects['host']['player'];self.emit('require_can_activate','host',value=1);self.emit('activate','host',value=1);self.tapped['host']=True;self.mana[hp][3]=1;self.choices();self.emit('assert_stack',value=0);self.state();self.emit('cast','spender',value=1);self.mana[hp]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(hp);self.settle();self.set_zone('spender','graveyard');self.state()
            elif 'effect'in self.objects:self.cast('effect',target='host',effect=self.destroy_host)
            return
        if self.id==CHROMATIC:
            if m=='fee_short':self.pool(p,ZERO,fund=True);self.emit('require_can_activate','source',value=0);self.state()
            elif m=='blue_prevention':self.activate('damage_source',target='host')
            elif m=='last_color':
                # Entry was blue; switch to red with independent fee1, so red
                # damage is now prevented. No guessed raw counter observation.
                self.activate('source',fee=[1,0,0,0,0,0],before_resolve=(step('choose_color',player=p,value=4),));self.chosen=4;self.cast('effect',target='host')
            elif m=='other_player':self.cast('effect',player_target=q,effect=lambda:self.lose(q,3))
            elif m=='other_creature':self.cast('effect',target='other_creature',effect=lambda:self.set_zone('other_creature','graveyard'))
            elif 'effect'in self.objects:self.cast('effect',target='host',effect=lambda:self.damage_host(3))
            return
        if self.id==PARIAH:
            if m=='life_loss':
                def loss():self.lose(p,2);self.draw(p,2)
                self.cast('effect',player_target=p,effect=loss)
            elif m=='other_player':self.cast('effect',player_target=q,effect=lambda:self.lose(q,3))
            elif m=='other_creature':self.cast('effect',target='other_creature',effect=lambda:self.set_zone('other_creature','graveyard'))
            elif 'effect'in self.objects:self.cast('effect',player_target=p,effect=(lambda:self.damage_host(3))if self.live('source')else lambda:self.lose(p,3))
            return
        if self.id==FAITH and 'entrant'in self.objects:
            ep=self.objects['entrant']['player'];accept=m in('entry_accept','foreign_entry_accept','shroud_entry')
            if ep!=self.active:self.visit(ep)
            def entry():
                if accept:self.attached['source']='entrant'
            self.cast('entrant',before_resolve=(step('choose_trigger_source',ref='source',player=p),)if accept else(),effect=entry)
            if m=='shroud_entry':
                def sweep():self.set_zone('host','graveyard');self.marks['entrant']=2
                self.cast('sweep',effect=sweep)
            else:
                self.cast('kill_old',target='host',effect=(lambda:self.set_zone('host','graveyard'))if accept else None)
                if 'kill_new'in self.objects:self.cast('kill_new',target='entrant',effect=None if accept else lambda:self.set_zone('entrant','graveyard'))
            return
        if m=='decline_draw':self.activate('host',player_target=q,effect=lambda:self.lose(q,1));return
        if m=='damage_creature':self.activate('host',target='other_creature',effect=lambda:self.mark('other_creature',1));return
        if m in('incoming_damage','nonlethal'):self.activate('damage_source',target='host',effect=lambda:self.mark('host',1));return
        if 'effect'in self.objects:
            if m=='lethal':self.cast('effect',target='host',effect=lambda:self.damage_host(3))
            else:self.cast('effect',target='host',effect=self.destroy_host)
