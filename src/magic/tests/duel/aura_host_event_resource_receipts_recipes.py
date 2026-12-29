"""Private Human0 paid Aura damage/combat controls; no engine outcome assumed."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from recipes import card,step,cost_from_oracle
from counter_condition_recurrence_recipes import exact
FAMILY='aura_host_event_resource_receipts'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
KUDZU,RELIC,FUNERAL,MARK,IMPRISON,CONSCRIPTION=137,768,2206,7513,680,10916
SCENES={KUDZU:'tap_relocates_then_last_land_dies',RELIC:'artifact_tap_damage_then_gain',FUNERAL:'bounce_requires_real_sacrifice',MARK:'combat_mana_retained_and_spent',IMPRISON:'paid_combat_then_unfunded_activation',CONSCRIPTION:'boost_and_actual_annihilator_two'}
MODES={cid:(mode,)for cid,mode in SCENES.items()}
WITNESSES=frozenset(('Act of Treason', "Altar's Reap", 'Boomerang', 'Counterspell', 'Darksteel Citadel', 'Disenchant', 'Elvish Mystic', 'Fog', 'Forest', 'Giant Growth', 'Grizzly Bears', 'Hill Giant', 'Island', 'Jace, Architect of Thought', 'Memnite', 'Mountain', 'Murder', 'Ornithopter', 'Plains', 'Prodigal Pyromancer', 'Shivan Dragon', 'Sol Ring', 'Swords to Plowshares', 'Tajuru Preserver', 'Twiddle', 'Unsummon'))
ZERO=[0]*6;ZONES={'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
CONTROL_ONLY=False
GAPS=(
 'Six actual Human0 paid controls only, not complete card acceptance. No Native/Wasm outcome or Known is inferred; broad matrices wait root calibration.',
 'Actual host tap, paid spell, complete combat declaration, physical leave/sacrifice and real end_combat_step are the event receipts. No synthetic dispatch, life/damage/history/controller/tap/attachment/counter setters or unsupported raw keyword aliases.',
 'Kudzu first uses an actual Human0 land chooser and then taps the new last land with no other available land, so no absent selector is queued. Original optional non-target relocation/protected-host/AI intents stay held pending actual input qualification.',
 'Relic Bind actual Twiddle Tap, own modal Damage/Gain dialog and player target are queued separately. Only the printed player damage/life modes are observed initially; planeswalker and artifact mana-tap boundaries remain full-matrix intents, never generic creature-target probes.',
 'Funeral March uses actual Human0 sacrifice after real Unsummon. Independent owner/controller zone ledgers and fresh hand binding avoid stale refs. Other departure causes, foreign last controller and AI identity paths await calibration.',
 'Mark generates GG from actual2 combat damage, retains it across native end_combat_step which runs resolve_mana_burn, and pays a real G Instant without resetting generated mana. Lightweight end_combat is not retention evidence. Ordinary-mana comparison, foreign recipient, prevention/noncombat and exact EOT expiry remain distinct full intents.',
 'Imprison actual offered combat dialog pays1 and removes attacking host. Later actual T-nonmana activation with Aura-controller pool0 requires printed cannot-pay Aura destruction without inventing optional payment intent. Funded absent counter dialog is an explicit engine UI omission component; no unused/AI Known.',
 'Conscription actual12/12 comes independently from Bears2/2 plus printed10/10. A real attack must sacrifice the defenders only two homogeneous Forests; no arbitrary AI identity is forced. Trample allocation, other defender-controller and fewer-resource boundaries remain explicit full intents, not an inferred optimal damage split.',
 'All permanent casts occur in actual Human0 main after scheduled turns and initial twelve pools0. No foreign granted execution, prospective failure baseline, full Oracle/source/tree/engine copy or new API.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('whole normal reviewed Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=SCENES[csvid])
def variants(shape):return[f'{mode}_0'for mode in MODES[shape['csvid']]]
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
        out.append(dict(name=f'AuraHostEventResourceReceiptsRecipe_{csvid}_{variant}',card=name,fixture='empty_main',seed=9031,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS if mode==SCENES[csvid]else MATRIX_GAPS))))
    return out

class ControlBoard:
    def __init__(self,row,owner,mode,rows,oracle):
        if owner!=0 or mode!=SCENES[row['csvid']]:raise ValueError('Human0 reviewed paid control required')
        self.id,self.name,self.mode=row['csvid'],row['name'],mode;self.rows,self.oracle=rows,oracle
        self.setup=[];self.steps=[];self.objects={};self.tapped={};self.buff={};self.mana=[ZERO.copy(),ZERO.copy()];self.life=[20,20];self.active=0
        self.add('source',self.name,0,'hand')
        self.add('host','Forest'if self.id==KUDZU else'Ornithopter'if self.id==RELIC else'Prodigal Pyromancer'if self.id==IMPRISON else'Grizzly Bears',1 if self.id==RELIC else 0)
        if self.id==KUDZU:self.add('away_land','Mountain',0)
        if self.id in(KUDZU,RELIC):
            self.add('tap_first','Twiddle',0,'hand');self.add('tap_again','Twiddle',0,'hand')
        if self.id==RELIC:self.add('untap','Twiddle',0,'hand')
        if self.id==FUNERAL:self.add('sacrifice','Elvish Mystic',0);self.add('bounce','Unsummon',0,'hand')
        if self.id==MARK:self.add('growth','Giant Growth',0,'hand')
        if self.id==CONSCRIPTION:
            self.add('def_land0','Forest',1);self.add('def_land1','Forest',1)
        for p in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains')):self.add(f'library{p}_{i}',n,p,'library')
    def add(self,r,n,p,z='battlefield'):
        self.setup.append(card(n,r,p,z));self.objects[r]=dict(name=n,player=p,owner=p,zone=z);self.tapped[r]=False
    def emit(self,op,ref='',prop='',**kw):
        if ref:kw['ref']=ref
        if prop:kw['property']=prop
        self.steps.append(step(op,**kw))
    def live(self,r):return self.objects[r]['zone']=='battlefield'
    def creature(self,r):return'Creature'in self.oracle[self.objects[r]['name']]['type_line']
    def stat(self,r,prop):
        n=int(self.oracle[self.objects[r]['name']][prop])+self.buff.get(r,0)
        if self.id==CONSCRIPTION and r=='host'and self.live('source'):n+=10
        return n
    def pool(self,p,fee=None,*,fund=False):
        if fee is None:fee=self.mana[p]
        for c,n in enumerate(fee):self.emit('set_mana'if fund else'assert_mana',player=p,color=c,value=n)
        if fund:self.mana[p]=list(fee);self.emit('refresh')
    def choices(self):self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
    def zone(self,r,z):
        self.objects[r]['zone']=z
        if z!='battlefield':self.objects[r]['player']=self.objects[r]['owner']
        else:self.tapped[r]=False
    def state(self):
        self.emit('assert_stack',value=0)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.pool(p)
            for zone in ZONES:
                counts=Counter(o['name']for o in self.objects.values()if o['player']==p and o['zone']==zone)
                self.emit('assert_zone',player=p,zone=zone,value=counts.total())
                for n,c in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=zone,index=self.rows[n]['csvid'],value=c)
        for r,o in self.objects.items():
            if not self.live(r):continue
            self.emit('require_card',r,prop='in_play',value=1);self.emit('assert_card',r,prop='tapped',value=int(self.tapped[r]))
            if self.creature(r):
                for prop in('power','toughness'):self.emit('assert_card',r,prop=prop,value=self.stat(r,prop))
                self.emit('assert_card',r,prop='damage',value=0)
    def settle(self):self.emit('resolve');self.emit('refresh');self.choices();self.emit('assert_stack',value=0)
    def cast(self,r,target=None,*,before=(),effect=None,fund=True):
        assert self.active==0
        p=self.objects[r]['player'];record=self.oracle[self.objects[r]['name']];fee=cost_from_oracle(record)
        if fund:self.pool(p,fee,fund=True)
        else:
            # This real G cast spends a combat-generated pool, never a reset.
            assert fee==[0,0,0,1,0,0]and self.mana[p][3]>=1
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast',r,value=1)
        if fund:self.mana[p]=ZERO.copy()
        else:self.mana[p][3]-=1
        self.choices();self.emit('assert_stack',value=1);self.pool(p)
        for s in before:self.steps.append(s)
        self.settle();self.zone(r,'graveyard'if any(t in record['type_line']for t in('Instant','Sorcery'))else'battlefield')
        if effect:effect()
        self.state()
    def visit(self,p):
        assert p==1-self.active and self.mana==[ZERO,ZERO]
        self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('upkeep_step',player=p);self.choices();self.emit('assert_stack',value=0)
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=False
        self.state();self.emit('turn',player=p,value=0);self.active=p
    def twiddle(self,r,target,mode,*,extra=(),effect=None):
        def change():
            self.tapped[target]=mode==0
            if effect:effect()
        self.cast(r,target,before=(step('choose_dialog',player=0,value=mode),*extra),effect=change)
    def attack_open(self):
        self.emit('begin_attackers');self.emit('attack','host',value=1);self.tapped['host']=True
    def damage(self,effect,*,phase_edge=False):
        self.emit('begin_blockers');self.emit('advance_combat');self.choices();self.emit('combat_damage');self.settle();effect();self.state()
        if phase_edge:self.emit('end_combat_step',value=0)
        else:self.emit('end_combat')
        self.emit('refresh');self.choices();self.state()
    def run(self):
        self.emit('turn',player=0,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.state();self.visit(1);self.visit(0);self.cast('source','host')
        if self.id==KUDZU:
            self.twiddle('tap_first','host',0,extra=(step('choose_target',ref='away_land',player=0),),effect=lambda:self.zone('host','graveyard'))
            # A second real tap proves the same physical Aura moved to this
            # land. No other land remains, so no absent land selector is queued.
            def last():self.zone('away_land','graveyard');self.zone('source','graveyard')
            self.twiddle('tap_again','away_land',0,effect=last);return
        if self.id==RELIC:
            self.twiddle('tap_first','host',0,extra=(step('choose_dialog',player=0,value=0),step('choose_player',player=0,value=1)),effect=lambda:self.life.__setitem__(1,19))
            self.twiddle('untap','host',1)
            self.twiddle('tap_again','host',0,extra=(step('choose_dialog',player=0,value=1),step('choose_player',player=0,value=0)),effect=lambda:self.life.__setitem__(0,21));return
        if self.id==FUNERAL:
            def leave():
                self.zone('host','hand');self.zone('sacrifice','graveyard');self.zone('source','graveyard');self.emit('bind_hand','host',player=0,value=self.rows['Grizzly Bears']['csvid'])
            self.cast('bounce','host',before=(step('choose_target',ref='sacrifice',player=0),),effect=leave);return
        if self.id==MARK:
            self.attack_open();self.emit('finish_attackers');self.choices();self.settle()
            def hit():self.life[1]-=2;self.mana[0][3]=2
            self.damage(hit,phase_edge=True)
            self.cast('growth','host',fund=False,effect=lambda:self.buff.__setitem__('host',3));return
        if self.id==IMPRISON:
            self.pool(0,[1,0,0,0,0,0],fund=True);self.attack_open();self.emit('choose_dialog',player=0,value=0);self.emit('finish_attackers');self.mana[0]=ZERO.copy();self.choices();self.settle()
            self.emit('assert_card','host',prop='attacking',value=0);self.state();self.damage(lambda:None)
            self.visit(1);self.visit(0)
            # Pay once to counter the ping. The tap cost stays paid and the Aura remains.
            self.pool(0,[1,0,0,0,0,0],fund=True)
            self.emit('require_can_activate','host',value=1)
            self.emit('choose_player',player=0,value=1)
            self.emit('choose_dialog',player=0,value=0)
            self.emit('activate','host',value=1)
            self.choices()
            self.settle()
            self.mana[0]=ZERO.copy()
            self.tapped['host']=True
            self.state()
            self.visit(1);self.visit(0)
            # No mana to pay the printed optional1: destruction is mandatory,
            # independent of any absent funded payment dialog or AI intent.
            self.emit('require_can_activate','host',value=1);self.emit('choose_player',player=0,value=1);self.emit('activate','host',value=1);self.choices();self.emit('assert_stack',value=1);self.settle();self.tapped['host']=True;self.life[1]-=1;self.zone('source','graveyard');self.state();return
        self.attack_open();self.emit('finish_attackers');self.choices();self.settle()
        # Both defending lands are equivalent Forests and the only permanents.
        # Their total sacrifice is forced by printed annihilator2, not AI rank.
        self.zone('def_land0','graveyard');self.zone('def_land1','graveyard');self.state()
        self.damage(lambda:self.life.__setitem__(1,8))

COMMON=('countered','source_removed','target_left','short_payment')
MODES={
 KUDZU:(SCENES[KUDZU],*COMMON,'decline_relocation','untap_negative','other_land_tap','indestructible_land','foreign_chooser'),
 RELIC:(SCENES[RELIC],*COMMON,'damage_self','gain_foe','planeswalker','other_artifact','mana_tap','already_tapped','host_becomes_owned'),
 FUNERAL:(SCENES[FUNERAL],*COMMON,'destroy_host','exile_host','sacrifice_cost','no_other_creature','other_creature_leaves','foreign_controller','temporary_controller'),
 MARK:(SCENES[MARK],*COMMON,'noncombat','blocked_creature','prevented','foreign_recipient','other_attacker','grown_power'),
 IMPRISON:(SCENES[IMPRISON],*COMMON,'decline_attack','unfunded_attack','block_paid','block_decline','mana_exception','nontap_exception'),
 CONSCRIPTION:(SCENES[CONSCRIPTION],*COMMON,'empty_defender','one_defender','blocks_not_attacks','growth_stacks','trample_sacrifice_protected')}
MATRIX_GAPS=(
 'Whole pinned Oracle and six calibrated BODY/FULL records are preserved literally, including two measured source failures and their unchanged review. New cases test distinct physical host/source/controller/resource/cost/lifetime boundaries; no prospective Known.',
 'All new source casts are actual legal Human0 main. Instant responses above pending Aura spells use the existing cast_response bridge and actual target where required; Counterspell adds no redundant parent target intent. Short payment is a real unannounced cast rejection with no queued target.',
 'Foreign Kudzu chooser and Funeral controller outcomes use sole eligible physical candidates, never arbitrary AI identities. If an unmeasured prompt differs, it is input calibration, not a baseline. Real temporary Act of Treason separates last controller from owner.',
 'Relic modal/player and live planeswalker loyalty receipts stay separate. Artifact mana-tap uses actual Sol Ring fixed CC with the Aura controller actual modal choice. Enchant opponent artifact is tested through an actual control change and physical Aura retirement, not a generic target alias.',
 'Mark rewards actual combat-to-player damage and protects generated green across real end_combat_step draining. Same-pool actual spending is already calibrated. Foreign recipient is a passive mandatory trigger, not a foreign granted activation. Exact end-of-turn draining beyond exposed atomic wrappers remains held; no lightweight phase claim or generated-mana reset.',
 'Imprison funded absent nonmana-T counter option remains an explicit source UI omission, not forced input. Existing unfunded T activation is the one measured missing-mode control. New paid/declined/no-funds combat, sole-blocker unblocking, mana and nontapping exceptions are distinct branches.',
 'Conscription granted annihilator resolution failure remains the actual prior review. New empty/fewer resource, source loss, defending/blocking and additive-stat boundaries avoid multiplying fatal admission scenes. A real Tajuru Preserver witness qualifies sacrifice prevention via can_cause_sacrifice_part hardcoded11061 even though its printed card callback is dummy.',
 'Single-blocker trample uses the existing deterministic native one-blocker damage path: it marks the combat packet as trample and creates excess player damage after lethal toughness. No invented optimal AI allocation or per-point chooser is queued. Sacrifice-protected defender isolates this receipt from the known grant routing bug. Positive-power multiblock assignment and response between atomic attack trigger dispatch/resolution remain held.',
 'No synthetic callback/event/history/life/damage/counter/tap/controller/attachment setters, unsupported keyword aliases, unoffered optional selection or strategy Known. Original held intents remain explicit; no extra family enrollment, full copies, runtime or live edits.')

class Board(ControlBoard):
    def __init__(self,row,owner,mode,rows,oracle):
        if owner!=0 or mode not in MODES[row['csvid']]:raise ValueError('reviewed Human0 source scene required')
        super().__init__(row,owner,SCENES[row['csvid']],rows,oracle);self.mode=mode;self.marks={};self.loyalty={};self.power_only={}
        if mode==SCENES[self.id]:return
        if mode=='countered':self.add('counter','Counterspell',1,'hand')
        if mode=='source_removed':self.add('remove','Disenchant',0,'hand')
        if mode=='target_left':self.add('answer','Boomerang'if self.id==KUDZU else'Unsummon',0,'hand')
        if self.id==KUDZU:
            if mode=='indestructible_land':self.m_host('Darksteel Citadel')
            if mode=='foreign_chooser':self.m_host(player=1)
        if self.id==RELIC:
            if mode=='planeswalker':self.add('walker','Jace, Architect of Thought',0,'hand')
            if mode=='other_artifact':self.add('other','Memnite',0)
            if mode=='mana_tap':self.m_host('Sol Ring')
            if mode=='host_becomes_owned':self.add('borrow','Act of Treason',0,'hand')
        if self.id==FUNERAL:
            if mode=='destroy_host':self.add('kill','Murder',0,'hand')
            if mode=='exile_host':self.add('exile','Swords to Plowshares',0,'hand')
            if mode=='sacrifice_cost':self.add('reap',"Altar's Reap",0,'hand')
            if mode=='no_other_creature':self.m_drop('sacrifice')
            if mode in('foreign_controller','temporary_controller'):self.m_host(player=1)
            if mode=='foreign_controller':self.m_replace('sacrifice',player=1)
            if mode=='temporary_controller':self.add('borrow','Act of Treason',0,'hand')
        if self.id==MARK:
            if mode=='noncombat':self.m_host('Prodigal Pyromancer')
            if mode=='blocked_creature':self.add('blocker','Hill Giant',1)
            if mode=='prevented':self.add('fog','Fog',0,'hand')
            if mode=='foreign_recipient':self.m_host(player=1)
            if mode=='other_attacker':self.add('away','Grizzly Bears',0)
        if self.id==IMPRISON:
            if mode in('block_paid','block_decline'):self.add('attacker','Grizzly Bears',1)
            if mode=='mana_exception':self.m_host('Elvish Mystic')
            if mode=='nontap_exception':self.m_host('Shivan Dragon')
        if self.id==CONSCRIPTION:
            if mode=='empty_defender':self.m_drop('def_land0');self.m_drop('def_land1')
            if mode=='one_defender':self.m_drop('def_land1')
            if mode=='blocks_not_attacks':self.add('attacker','Hill Giant',1)
            if mode=='growth_stacks':self.add('growth','Giant Growth',0,'hand')
            if mode=='trample_sacrifice_protected':self.add('preserver','Tajuru Preserver',1);self.add('blocker','Hill Giant',1)
    def m_drop(self,r):
        self.setup=[s for s in self.setup if s['ref']!=r];self.objects.pop(r);self.tapped.pop(r)
    def m_replace(self,r,n=None,player=None):
        o=self.objects[r]
        if n is not None:o['name']=n
        if player is not None:o['player']=o['owner']=player
        i=next(i for i,s in enumerate(self.setup)if s['ref']==r);self.setup[i]=card(o['name'],r,o['player'],o['zone'])
    def m_host(self,n=None,player=None):self.m_replace('host',n,player)
    def stat(self,r,prop):return super().stat(r,prop)+(self.power_only.get(r,0)if prop=='power'else 0)
    def state(self):
        if self.mode==SCENES[self.id]:return super().state()
        self.emit('assert_stack',value=0)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.pool(p)
            for z in ZONES:
                counts=Counter(o['name']for o in self.objects.values()if o['player']==p and o['zone']==z)
                self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n,c in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=c)
        for r,o in self.objects.items():
            if not self.live(r):continue
            self.emit('require_card',r,prop='in_play',value=1);self.emit('assert_card',r,prop='tapped',value=int(self.tapped[r]))
            if self.creature(r):
                for prop in('power','toughness'):self.emit('assert_card',r,prop=prop,value=self.stat(r,prop))
                self.emit('assert_card',r,prop='damage',value=self.marks.get(r,0))
            if r in self.loyalty:self.emit('assert_counter',r,counter_kind='loyalty',value=self.loyalty[r])
    def m_start(self):
        self.emit('turn',player=0,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.state();self.visit(1);self.visit(0)
    def m_move(self,r,z):
        self.zone(r,z)
        if z!='battlefield':self.buff[r]=self.power_only[r]=self.marks[r]=0
    def m_bind_hand(self,r):self.emit('bind_hand',r,player=self.objects[r]['owner'],value=self.rows[self.objects[r]['name']]['csvid'])
    def m_control(self,r,p):self.objects[r]['player']=p;self.emit('bind_permanent',r,player=p,value=self.rows[self.objects[r]['name']]['csvid'])
    def m_visit(self,p):
        self.marks.clear();self.buff.clear();self.power_only.clear();self.visit(p)
    def m_cleanup(self):
        self.emit('cleanup');self.emit('refresh');self.choices();self.marks.clear();self.buff.clear();self.power_only.clear();self.state()
    def m_pay_source(self):return cost_from_oracle(self.oracle[self.name])
    def m_announce(self):
        self.pool(0,self.m_pay_source(),fund=True);self.emit('choose_target','host',player=0);self.emit('cast','source',value=1);self.mana[0]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(0)
    def m_counter(self):
        self.m_announce();self.pool(1,cost_from_oracle(self.oracle['Counterspell']),fund=True);self.emit('cast_response','counter',value=1);self.mana[1]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(1);self.emit('resolve_response');self.emit('refresh');self.choices();self.m_move('counter','graveyard');self.m_move('source','graveyard');self.state()
    def m_target_left(self):
        self.m_announce();self.pool(0,cost_from_oracle(self.oracle[self.objects['answer']['name']]),fund=True);self.emit('choose_target','host',player=0);self.emit('cast_response','answer',value=1);self.mana[0]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(0);self.emit('resolve_response');self.emit('refresh');self.choices();self.m_move('answer','graveyard');self.m_move('source','graveyard');self.m_move('host','hand');self.m_bind_hand('host');self.state()
    def m_short(self):
        fee=self.m_pay_source()
        if self.id==CONSCRIPTION:fee[0]-=1
        else:
            col=next(c for c in range(1,6)if fee[c]);fee[col]=0
        self.pool(0,fee,fund=True);self.emit('cast','source',value=0);self.choices();self.state()
    def m_relic(self,r='tap_first',mode=0,target=1,*,loyalty=False):
        choice=step('choose_target',ref=target,player=0)if isinstance(target,str)else step('choose_player',player=0,value=target)
        def hit():
            if loyalty:self.loyalty[target]-=1
            elif isinstance(target,int):self.life[target]+=1 if mode else-1
        self.twiddle(r,'host',0,extra=(step('choose_dialog',player=0,value=mode),choice),effect=hit)
    def m_bounce(self,r='host',*,sac=True,actor=0):
        extra=(step('choose_target',ref='sacrifice',player=0),)if sac and actor==0 and'sacrifice'in self.objects else()
        def leave():
            self.m_move(r,'hand');self.m_bind_hand(r)
            if r=='host':
                self.m_move('source','graveyard')
                if sac and'sacrifice'in self.objects:self.m_move('sacrifice','graveyard')
        self.cast('bounce',r,before=extra,effect=leave)
    def m_attack(self,r='host'):self.emit('begin_attackers');self.emit('attack',r,value=1);self.tapped[r]=True
    def m_combat(self,effect,*,attacker='host',blocker=None,attack_effect=None,block_mode=None,block_effect=None,fog=False,edge=False):
        self.m_attack(attacker);self.emit('finish_attackers');self.choices();self.settle()
        if attack_effect:attack_effect()
        self.state();self.emit('begin_blockers')
        if blocker:self.emit('block',blocker,other=attacker,value=1)
        if block_mode is not None:self.emit('choose_dialog',player=0,value=block_mode)
        self.emit('advance_combat');self.choices();self.settle()
        if block_effect:block_effect()
        if fog:self.cast('fog')
        self.emit('combat_damage');self.settle();effect();self.state()
        if edge:self.emit('end_combat_step',value=0)
        else:self.emit('end_combat')
        self.emit('refresh');self.choices();self.state()
    def m_pinger(self):
        self.emit('require_can_activate','host',value=1);self.emit('choose_player',player=0,value=1);self.emit('activate','host',value=1);self.choices();self.emit('assert_stack',value=1);self.settle();self.tapped['host']=True;self.life[1]-=1;self.state()
    def m_sacrifice_cost(self):
        self.pool(0,cost_from_oracle(self.oracle["Altar's Reap"]),fund=True);self.emit('choose_target','host',player=0);self.emit('choose_target','sacrifice',player=0);self.emit('cast','reap',value=1);self.mana[0]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(0)
        for r in('host','sacrifice','source'):self.m_move(r,'graveyard')
        self.state_pending_cost();self.settle();self.m_move('reap','graveyard')
        for r in('library0_0','library0_1'):self.m_move(r,'hand');self.m_bind_hand(r)
        self.state()
    def state_pending_cost(self):
        # Costs are already paid while the actual draw spell is still pending.
        for r in('host','sacrifice','source'):self.emit('assert_zone_multiplicity',player=0,zone='graveyard',index=self.rows[self.objects[r]['name']]['csvid'],value=1)
    def run(self):
        if self.mode==SCENES[self.id]:return super().run()
        self.m_start()
        if self.mode=='short_payment':self.m_short();return
        if self.mode=='countered':self.m_counter();return
        if self.mode=='target_left':self.m_target_left();return
        if self.id==KUDZU and self.mode=='untap_negative':self.twiddle('tap_first','host',0)
        if self.id==RELIC and self.mode=='planeswalker':self.cast('walker',effect=lambda:self.loyalty.__setitem__('walker',int(self.oracle['Jace, Architect of Thought']['loyalty'])))
        self.cast('source','host')
        if self.mode=='source_removed':
            self.cast('remove','source',effect=lambda:self.m_move('source','graveyard'))
            if self.id in(KUDZU,RELIC):self.twiddle('tap_first','host',0)
            elif self.id==FUNERAL:self.m_bounce(sac=False)
            else:self.m_combat(lambda:self.life.__setitem__(1,19 if self.id==IMPRISON else 18),edge=self.id==MARK)
            return
        if self.id==KUDZU:
            if self.mode=='decline_relocation':
                def gone():self.m_move('host','graveyard');self.m_move('source','graveyard')
                self.twiddle('tap_first','host',0,extra=(step('choose_cancel_target',player=0),),effect=gone);return
            if self.mode=='untap_negative':self.twiddle('tap_again','host',1);return
            if self.mode=='other_land_tap':self.twiddle('tap_first','away_land',0);return
            if self.mode=='foreign_chooser':
                # Captured Native requests TARGET player1 despite the sole
                # legal other land. Supply that measured chooser input; this
                # fixes transport without selecting an arbitrary AI preference.
                self.twiddle('tap_first','host',0,extra=(step('choose_target',ref='away_land',player=1),),effect=lambda:self.m_move('host','graveyard'));return
            self.twiddle('tap_first','host',0,extra=(step('choose_target',ref='away_land',player=0),))
            self.twiddle('tap_again','away_land',0,extra=(step('choose_target',ref='host',player=0),),effect=lambda:self.m_move('away_land','graveyard'));return
        if self.id==RELIC:
            if self.mode=='damage_self':self.m_relic(target=0);return
            if self.mode=='gain_foe':self.m_relic(mode=1,target=1);return
            if self.mode=='planeswalker':self.m_relic(target='walker',loyalty=True);return
            if self.mode=='other_artifact':self.twiddle('tap_first','other',0);return
            if self.mode=='already_tapped':self.m_relic();self.twiddle('tap_again','host',0);return
            if self.mode=='mana_tap':
                self.emit('require_can_activate','host',value=1);self.emit('choose_dialog',player=0,value=1);self.emit('choose_player',player=0,value=0);self.emit('activate','host',value=1);self.choices();self.emit('assert_stack',value=0);self.tapped['host']=True;self.mana[1][0]=2;self.life[0]=21;self.state();return
            def borrow():self.m_control('host',0);self.m_move('source','graveyard')
            self.cast('borrow','host',effect=borrow);self.twiddle('tap_first','host',0)
            self.emit('cleanup');self.emit('refresh');self.choices();self.m_control('host',1);self.state();return
        if self.id==FUNERAL:
            if self.mode=='sacrifice_cost':self.m_sacrifice_cost();return
            if self.mode=='no_other_creature':self.m_bounce(sac=False);return
            if self.mode=='other_creature_leaves':self.m_bounce('sacrifice',sac=False);return
            if self.mode=='foreign_controller':self.m_bounce(actor=1);return
            if self.mode=='temporary_controller':self.cast('borrow','host',effect=lambda:self.m_control('host',0));self.m_bounce();return
            def dies():
                self.m_move('host','exile'if self.mode=='exile_host'else'graveyard');self.m_move('sacrifice','graveyard');self.m_move('source','graveyard')
                if self.mode=='exile_host':self.life[0]+=2
            self.cast('exile'if self.mode=='exile_host'else'kill','host',before=(step('choose_target',ref='sacrifice',player=0),),effect=dies);return
        if self.id==MARK:
            if self.mode=='noncombat':self.m_pinger();return
            if self.mode=='grown_power':self.cast('growth','host',effect=lambda:self.buff.__setitem__('host',3))
            if self.mode=='foreign_recipient':self.m_visit(1)
            def hit():
                if self.mode=='blocked_creature':self.m_move('host','graveyard');self.m_move('source','graveyard');self.marks['blocker']=2
                elif self.mode!='prevented':
                    recipient=self.objects['host']['player'];victim=1-recipient;amount=5 if self.mode=='grown_power'else 2;self.life[victim]-=amount
                    if self.mode!='other_attacker':self.mana[recipient][3]=amount
            self.m_combat(hit,attacker='away'if self.mode=='other_attacker'else'host',blocker='blocker'if self.mode=='blocked_creature'else None,fog=self.mode=='prevented',edge=True);return
        if self.id==IMPRISON:
            if self.mode in('mana_exception','nontap_exception'):
                fee=ZERO if self.mode=='mana_exception'else[0,0,0,0,1,0];self.pool(0,fee,fund=True);self.emit('require_can_activate','host',value=1);self.emit('activate','host',value=1);self.choices()
                if self.mode=='mana_exception':self.mana[0][3]=1;self.tapped['host']=True;self.emit('assert_stack',value=0);self.state()
                else:self.mana[0]=ZERO.copy();self.emit('assert_stack',value=1);self.settle();self.power_only['host']=1;self.state();self.m_cleanup()
                return
            if self.mode in('decline_attack','unfunded_attack'):
                if self.mode=='decline_attack':self.pool(0,[1,0,0,0,0,0],fund=True)
                self.m_attack()
                if self.mode=='decline_attack':self.emit('choose_dialog',player=0,value=1)
                self.emit('finish_attackers');self.choices();self.settle();self.m_move('source','graveyard');self.damage(lambda:self.life.__setitem__(1,19));return
            self.m_visit(1);self.pool(0,[1,0,0,0,0,0],fund=True)
            def remove_block():
                if self.mode=='block_paid':self.mana[0]=ZERO.copy();self.tapped['host']=True;self.emit('assert_card','attacker',prop='blocked',value=0)
                else:self.m_move('source','graveyard')
            def blocked():
                if self.mode=='block_paid':self.life[0]-=2
                else:self.m_move('host','graveyard');self.marks['attacker']=1
            self.m_combat(blocked,attacker='attacker',blocker='host',block_mode=0 if self.mode=='block_paid'else 1,block_effect=remove_block);return
        if self.mode=='growth_stacks':self.cast('growth','host',effect=lambda:self.buff.__setitem__('host',3));self.m_cleanup();return
        if self.mode=='blocks_not_attacks':
            self.m_visit(1)
            def defended():self.m_move('attacker','graveyard');self.marks['host']=3
            self.m_combat(defended,attacker='attacker',blocker='host');return
        def sacrifice():
            if self.mode=='one_defender':self.m_move('def_land0','graveyard')
        def hit():
            if self.mode=='trample_sacrifice_protected':self.m_move('blocker','graveyard');self.marks['host']=3;self.life[1]-=9
            else:self.life[1]-=12
        self.m_combat(hit,blocker='blocker'if self.mode=='trample_sacrifice_protected'else None,attack_effect=sacrifice)
