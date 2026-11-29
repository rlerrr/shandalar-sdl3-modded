"""Private Human0 paid Aura damage/combat controls; no engine outcome assumed."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from recipes import card,step,cost_from_oracle
from counter_condition_recurrence_recipes import exact
FAMILY='aura_damage_keyword_and_trigger_receipts'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
PHYRESIS,GIFT,SIGIL,CHARISMA,WARD=11495,12957,4190,4422,14182
SCENES={PHYRESIS:'poison_and_minus_counters',GIFT:'hybrid_flying_lifelink',SIGIL:'damaged_player_bounce',CHARISMA:'damage_control_and_Aura_lifetime',WARD:'existing_Aura_and_color_protection'}
MODES={cid:(mode,)for cid,mode in SCENES.items()}
WITNESSES=frozenset(('Charisma', 'Control Magic', 'Counterspell', 'Disenchant', 'Elite Vanguard', 'Fog', 'Forest', 'Giant Growth', 'Giant Spider', 'Gift of Orzhova', 'Grizzly Bears', 'Hill Giant', 'Holy Strength', 'Hunger of the Howlpack', 'Island', 'Memnite', 'Mountain', 'Murder', 'Phyresis', 'Plains', 'Prodigal Pyromancer', 'Prodigal Sorcerer', 'Rod of Ruin', 'Sigil of Sleep', 'Sign in Blood', 'Swamp', 'Twiddle', 'Unsummon', 'Walking Corpse', 'Wall of Stone', 'Wind Drake'))
ZERO=[0]*6;ZONES={'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
CONTROL_ONLY=False
GAPS=(
 'Five Human0 paid effect controls only, not complete card acceptance; no observed Native/Wasm result or known failure is inferred. Full matrices and broader printed boundaries wait actual root calibration.',
 'Whole pinned Oracle and original intents remain exact. No fake damage, poison/counter/life/history/keyword/color/tap/controller/attachment setter. Actual P/T, poison, minus counters, life, marks, physical zones, tap and native target/combat paths are the receipts.',
 'Gift first uses the uniquely payable exact C1+W2 wallet for printed1(W/B)(W/B). Its native hybrid callback chooses the sole legal distribution without a scripted menu. Other B/B and mixed/multiple-options Human/AI payment branches wait measured calibration; no doubled cost or generic parser substitution.',
 'Source controller and native recipient controller are independent roles. First controls use actual Human0 native sources. Unsupported foreign Aura-provider execution and unoffered AI choices stay held; no strategy baseline or invented selector.',
 'Protection probes use real native red/blue pingers with positive availability, zero printed fee, untapped/mature state and a separate legal alternative. Only actual probe0/1 is asserted; unsupported sentinel-1 and generic can_target_creature are not rules evidence.',
 'Spectra Ward retains the actual preattached Holy Strength bonus and Aura. Targeting, colored combat damage and colorless Rod damage are separate receipts; no raw protection flag or assumption that every prospective Aura may target through protection.',
 'Charisma control lifetime is tied to the actual Aura, never source tap or current-turn cleanup. Physical transferred creatures are rebound by exact CSVID under the expected real controller after resolution; a failed expected return guard certifies only executed prefix, not an unexecuted tail.',
 'All positive permanent casts occur in actual owner0 main with exact printed wallets and initial both-seat pools0. Actual scheduled turns/untaps/upkeeps mature initial creatures. Life-loss/prevention/all-five-color/foreign/target-loss/counter/replay expansions remain held before controls close.',
 'Visible zone assertions exclude internal effects. After real control or bounce, use physical zone counts/rebinding instead of a retired ref; live-only typed counters are observed. No engine/assets/full Oracle copies or new bridge.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('whole normal reviewed Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=SCENES[csvid])
def variants(shape):return[f'{SCENES[shape["csvid"]]}_0']+[f'{mode}_0'for mode in EXTRA[shape["csvid"]]]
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
        out.append(dict(name=f'AuraDamageKeywordAndTriggerReceiptsRecipe_{csvid}_{variant}',card=name,fixture='empty_main',seed=9031,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS if mode==SCENES[csvid]else MATRIX_GAPS))))
    return out

class Board:
    def __init__(self,row,owner,mode,rows,oracle):
        if owner!=0 or mode!=SCENES[row['csvid']]:raise ValueError('Human0 paid source control required')
        self.id,self.name,self.owner,self.foe,self.mode=row['csvid'],row['name'],0,1,mode
        self.rows,self.oracle=rows,oracle;self.setup=[];self.steps=[];self.objects={};self.tapped={};self.marks={};self.minus={};self.attached={};self.mana=[ZERO.copy(),ZERO.copy()];self.life=[20,20];self.poison=[0,0];self.active=0
        self.add('source',self.name,0,'hand')
        self.add('host','Grizzly Bears'if self.id in(GIFT,WARD)else'Prodigal Pyromancer',0)
        if self.id in(PHYRESIS,SIGIL,CHARISMA):self.add('victim','Hill Giant',1)
        if self.id==GIFT:self.add('blocker','Hill Giant',1)
        if self.id in(PHYRESIS,GIFT,CHARISMA):self.add('remove','Disenchant',0,'hand')
        if self.id in(PHYRESIS,SIGIL,CHARISMA):self.add('untap','Twiddle',0,'hand')
        if self.id==PHYRESIS:self.add('untap2','Twiddle',0,'hand')
        if self.id==SIGIL:self.add('away','Grizzly Bears',0)
        if self.id==WARD:
            self.add('old_aura','Holy Strength',0,'hand');self.add('rod','Rod of Ruin',0,'hand')
            self.add('red','Prodigal Pyromancer',1);self.add('blue','Prodigal Sorcerer',1);self.add('away','Grizzly Bears',1)
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest')):self.add(f'library{seat}_{i}',n,seat,'library')
    def add(self,r,n,p,z='battlefield'):
        self.setup.append(card(n,r,p,z));self.objects[r]=dict(name=n,player=p,owner=p,zone=z);self.tapped[r]=False;self.marks[r]=0;self.minus[r]=0
    def emit(self,op,ref='',prop='',**kw):
        if ref:kw['ref']=ref
        if prop:kw['property']=prop
        self.steps.append(step(op,**kw))
    def live(self,r):return self.objects[r]['zone']=='battlefield'
    def creature(self,r):return'Creature'in self.oracle[self.objects[r]['name']]['type_line']
    def stat(self,r,prop):
        v=int(self.oracle[self.objects[r]['name']][prop])-self.minus[r]
        if r=='host':
            if self.id==GIFT and self.live('source'):v+=1
            if self.id==WARD:
                if self.live('source'):v+=2
                if self.live('old_aura'):v+=1 if prop=='power'else 2
        return v
    def pool(self,p,fee=None,*,fund=False):
        if fee is None:fee=self.mana[p]
        for c,n in enumerate(fee):self.emit('set_mana'if fund else'assert_mana',player=p,color=c,value=n)
        if fund:self.mana[p]=list(fee);self.emit('refresh')
    def choices(self):self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
    def state(self):
        self.emit('assert_stack',value=0)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_poison',player=p,value=self.poison[p]);self.pool(p)
            for zone,z in ZONES.items():
                counts=Counter(o['name']for o in self.objects.values()if o['player']==p and o['zone']==zone)
                self.emit('assert_zone',player=p,zone=zone,value=counts.total())
                for n,c in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=zone,index=self.rows[n]['csvid'],value=c)
        for r,o in self.objects.items():
            if not self.live(r):continue
            self.emit('require_card',r,prop='in_play',value=1);self.emit('assert_card',r,prop='tapped',value=int(self.tapped[r]))
            if self.creature(r):
                for prop in('power','toughness'):self.emit('assert_card',r,prop=prop,value=self.stat(r,prop))
                self.emit('assert_card',r,prop='damage',value=self.marks[r]);self.emit('assert_counter',r,counter_kind='minus1',value=self.minus[r])
    def settle(self,before=()):
        for choice in before:self.steps.append(choice)
        self.emit('resolve');self.emit('refresh');self.choices();self.emit('assert_stack',value=0)
    def cast(self,r,*,target=None,effect=None):
        p=self.objects[r]['player'];record=self.oracle[self.objects[r]['name']]
        # This is the exact uniquely payable printed hybrid distribution, not a
        # weakening to a nonhybrid cost or a doubled core/custom charge.
        fee=[1,0,0,0,0,2]if r=='source'and self.id==GIFT else cost_from_oracle(record)
        self.pool(p,fee,fund=True)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast',r,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle()
        self.set_zone(r,'graveyard'if any(t in record['type_line']for t in('Instant','Sorcery'))else'battlefield')
        if'Aura'in record['type_line']and target:self.attached[r]=target
        if effect:effect()
        self.state()
    def activate(self,r,*,target=None,player_target=None,fee=None,before_resolve=(),effect=None):
        p=self.objects[r]['player'];self.pool(p,ZERO if fee is None else fee,fund=True);self.emit('require_can_activate',r,value=1)
        if target:self.emit('choose_target',target,player=p)
        if player_target is not None:self.emit('choose_player',player=p,value=player_target)
        self.emit('activate',r,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle(before_resolve)
        self.tapped[r]=True
        if effect:effect()
        self.state()
    def set_zone(self,r,z):
        self.objects[r]['zone']=z
        if z!='battlefield':self.objects[r]['player']=self.objects[r]['owner']
    def control(self,r,p):
        self.objects[r]['player']=p;self.emit('bind_permanent',r,player=p,value=self.rows[self.objects[r]['name']]['csvid'])
    def visit(self,p):
        assert p==1-self.active and self.mana==[ZERO,ZERO]
        self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('upkeep_step',player=p);self.choices();self.emit('assert_stack',value=0)
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=False
        self.state();self.emit('turn',player=p,value=0);self.active=p
    def cleanup(self):
        self.emit('cleanup');self.emit('refresh');self.choices()
        for r in self.marks:self.marks[r]=0
        self.state()
    def untap_host(self,r):
        # Twiddle asks its actual two-mode dialog during resolution, not cast.
        p=self.objects[r]['player'];self.pool(p,cost_from_oracle(self.oracle['Twiddle']),fund=True);self.emit('choose_target','host',player=p)
        self.emit('cast',r,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle((step('choose_dialog',player=p,value=1),));self.set_zone(r,'graveyard');self.tapped['host']=False;self.state()
    def combat(self,attacker,blocker,allowed,effect):
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        self.emit('block',blocker,other=attacker,value=int(allowed));self.emit('advance_combat');self.choices();self.emit('combat_damage');self.emit('resolve');self.emit('refresh');self.choices();effect();self.state()
        self.emit('end_combat');self.emit('refresh');self.choices();self.state()
    def run(self):
        self.emit('turn',player=0,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.state();self.visit(1);self.visit(0)
        if self.id==WARD:
            self.cast('rod');self.cast('old_aura',target='host')
        self.cast('source',target='host')
        if self.id==PHYRESIS:
            self.activate('host',player_target=1,effect=lambda:self.poison.__setitem__(1,1));self.untap_host('untap')
            self.activate('host',target='victim',effect=lambda:self.minus.__setitem__('victim',1))
            self.cast('remove',target='source',effect=lambda:self.set_zone('source','graveyard'));self.untap_host('untap2')
            self.activate('host',player_target=1,effect=lambda:self.life.__setitem__(1,19));return
        if self.id==GIFT:
            def hit():self.life[1]-=3;self.life[0]+=3
            self.combat('host','blocker',False,hit);self.cast('remove',target='source',effect=lambda:self.set_zone('source','graveyard'));return
        if self.id==SIGIL:
            self.activate('host',target='away',effect=lambda:self.marks.__setitem__('away',1));self.untap_host('untap')
            def hit_bounce():self.life[1]-=1;self.set_zone('victim','hand')
            self.activate('host',player_target=1,before_resolve=(step('choose_target',ref='victim',player=0),),effect=hit_bounce);return
        if self.id==CHARISMA:
            def hit_control():self.marks['victim']=1;self.control('victim',0)
            self.activate('host',target='victim',effect=hit_control);self.untap_host('untap');self.cleanup();self.visit(1);self.visit(0)
            def release():self.set_zone('source','graveyard');self.control('victim',1)
            self.cast('remove',target='source',effect=release);return
        # Native target probes snapshot/restore their actual source action.
        # Both have a separate valid unprotected creature, so source availability
        # cannot masquerade as a supported negative target result.
        for r in('red','blue'):
            self.emit('require_can_activate',r,value=1)
            self.emit('probe_activation_target',r,other='away',index=-1,value=1)
            self.emit('probe_activation_target',r,other='host',index=-1,value=0)
        self.state();self.visit(1)
        self.combat('red','host',True,lambda:self.set_zone('red','graveyard'))
        self.activate('rod',target='host',fee=[3,0,0,0,0,0],effect=lambda:self.marks.__setitem__('host',1))

# Exact five calibrated controls retain their original class/metadata/order.
COMMON=('cast_short','countered','target_lost','host_dies','source_loss','replay')
EXTRA={
 PHYRESIS:COMMON+('combat_player','combat_creature','prevented_combat','life_loss','foreign_host','lethal_minus','counter_cancel','power_count'),
 GIFT:COMMON+('black_payment','mixed_payment','options_payment','flying_blocker','reach_blocker','prevented_combat','noncombat_player','noncombat_creature','foreign_host'),
 SIGIL:COMMON+('player0','foreign_host','no_target','life_loss','creature_only','twice','owner_not_controller'),
 CHARISMA:COMMON+('host_loss','creature_capture','player_hit','life_loss','foreign_host','combat_capture','no_damage'),
 WARD:('cast_short','countered','target_lost','foreign_host','all_color_blocks')}
MATRIX_GAPS=(
 'All five whole Oracle records and calibrated BODY/FULL/review rows remain exact. New cases are source-qualified real action expectations, not inferred Known outcomes; every actual new case waits root capture.',
 'Gift has actual uniquely payable1WW,1BB,1WB and explicit Human0 multiple-options payment. The options wallet1BBWW legally chooses Pay1BB and preserves WW as an observed residue, then explicitly clears fixture funding before further actions; it does not pretend five mana was charged or naturally lost.',
 'Damage forms, prevention, real life loss, typed counter cancellation and lifelink amounts are independently derived from pinned cards. Actual no-death Hunger of the Howlpack establishes one plus counter; real infect damage cancels it, without a counter/history setter.',
 'Foreign scenes use actual printed native pinger actions under its real physical controller, not an Aura-provider override. All Aura casts/mandatory Sigil targets are Human0. No unoffered AI policy choice, strategy or unsupported foreign provider is a Known.',
 'Charisma physical control and owner-return use fresh exact-CSVID binds under the expected actual controller. Its source-loss/host-loss return guard can end the scene; only the executed prefix may be certified, and remaining tails stay held.',
 'Spectra Ward only has bounded independent casts/counter/target-loss/foreign and one combined five-color block scene. Source survival is a fatal prerequisite before keyword/combat/damage tails. No repeated per-color cases that all stop at the same unavailable entry; no prospective-tail or unsupported probe Known.',
 'Native target probes are only on actual funded/untapped/mature native cards with independent legal alternatives and must yield0/1. Generic can_target_creature or raw keyword/protection flags are not rule evidence; unavailable-1 stays held.',
 'All positive permanent/Sorcery casts use actual owner0 legal main. Instants above real spells use cast_response and normal paired resolution; no illegal spell-only wrapper over an ability. Actual scheduled turns/cleanup establish age and remove temporary Growth/marked damage.',
 'Ordinary visible zones omit internal effects; live-only typed counters and physical rebinds replace stale refs after real moves. No fake life/poison/counter/damage/history/color/control/attachment/tap setter, callback fabrication or engine change.')
PilotBoard=Board
class MatrixBoard(PilotBoard):
    def __init__(self,row,owner,mode,rows,oracle):
        if owner!=0 or mode not in EXTRA[row['csvid']]:raise ValueError('qualified source0 full scene required')
        super().__init__(row,0,SCENES[row['csvid']],rows,oracle);self.mode=mode;self.source='source';self.growth={r:0 for r in self.objects};self.plus={r:0 for r in self.objects}
        if mode in('foreign_host','noncombat_player','noncombat_creature')and self.id==GIFT:self.relocate('host',name='Prodigal Pyromancer',player=1 if mode=='foreign_host'else 0)
        if mode=='foreign_host'and self.id!=GIFT:self.relocate('host',player=1)
        if mode in('player0','foreign_host')and self.id==SIGIL:self.relocate('victim',player=0)
        if self.id==PHYRESIS and mode in('combat_player','combat_creature','prevented_combat','power_count'):self.relocate('host',name='Grizzly Bears')
        if self.id==PHYRESIS and mode=='lethal_minus':self.relocate('victim',name='Memnite')
        if self.id==PHYRESIS and mode=='counter_cancel':self.relocate('victim',name='Grizzly Bears');self.add('boost','Hunger of the Howlpack',0,'hand')
        if mode=='power_count':self.add('growth','Giant Growth',0,'hand')
        if self.id==GIFT and mode=='noncombat_creature':self.add('victim','Hill Giant',1)
        if self.id==GIFT and mode in('flying_blocker','reach_blocker'):self.relocate('blocker',name='Wind Drake'if mode=='flying_blocker'else'Giant Spider')
        if self.id==CHARISMA and mode in('combat_capture','no_damage'):self.relocate('host',name='Grizzly Bears');self.relocate('victim',name='Wall of Stone')
        if mode=='countered'or mode=='replay':self.add('counter','Counterspell',1,'hand')
        if mode=='target_lost'or mode=='host_loss':self.add('bounce','Unsummon',0,'hand')
        if mode=='host_dies':self.add('kill','Murder',0,'hand')
        if mode=='source_loss'and'remove'not in self.objects:self.add('remove','Disenchant',0,'hand')
        if mode=='replay':self.add('source2',self.name,0,'hand')
        if mode in('prevented_combat','no_damage'):self.add('fog','Fog',0,'hand')
        if mode=='life_loss':self.add('loss','Sign in Blood',0,'hand')
        if mode=='twice':self.add('victim2','Grizzly Bears',1)
        if mode=='owner_not_controller':self.add('theft','Control Magic',0,'hand')
        if mode=='no_target':self.setup=[v for v in self.setup if v['ref']!='victim'];self.objects.pop('victim')
        if self.id==WARD and mode=='all_color_blocks':
            for r,n in(('white','Elite Vanguard'),('black','Walking Corpse'),('green','Grizzly Bears'),('colorless','Memnite')):self.add(r,n,1)
        for r in self.objects:self.growth.setdefault(r,0);self.plus.setdefault(r,0)
    def relocate(self,r,*,name=None,player=None):
        if name is not None:self.objects[r]['name']=name
        if player is not None:self.objects[r]['player']=self.objects[r]['owner']=player
        self.setup=[card(self.objects[r]['name'],r,self.objects[r]['player'],self.objects[r]['zone'])if v['ref']==r else v for v in self.setup]
    def stat(self,r,prop):
        v=int(self.oracle[self.objects[r]['name']][prop])-self.minus[r]+self.plus[r]+self.growth[r]
        if r=='host':
            if self.id==GIFT and self.live(self.source):v+=1
            if self.id==WARD:
                if self.live(self.source):v+=2
                if self.live('old_aura'):v+=1 if prop=='power'else 2
        return v
    def state(self):
        super().state()
        if self.mode=='counter_cancel'and self.live('victim'):self.emit('assert_counter','victim',counter_kind='plus1',value=self.plus['victim'])
    def source_fee(self):
        if self.id!=GIFT:return cost_from_oracle(self.oracle[self.name])
        if self.mode=='black_payment':return[1,2,0,0,0,0]
        if self.mode=='mixed_payment':return[1,1,0,0,0,1]
        if self.mode=='options_payment':return[1,2,0,0,0,2]
        return[1,0,0,0,0,2]
    def cast(self,r,*,target=None,effect=None,player_target=None):
        if r!=self.source and player_target is None:return super().cast(r,target=target,effect=effect)
        p=self.objects[r]['player'];record=self.oracle[self.objects[r]['name']];self.pool(p,self.source_fee()if r==self.source else cost_from_oracle(record),fund=True)
        if self.id==GIFT and r==self.source and self.mode=='options_payment':self.emit('choose_dialog',player=0,value=1)
        if target:self.emit('choose_target',target,player=p)
        if player_target is not None:self.emit('choose_player',player=p,value=player_target)
        self.emit('cast',r,value=1);self.mana[p]=[0,0,0,0,0,2]if self.id==GIFT and r==self.source and self.mode=='options_payment'else ZERO.copy()
        self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle()
        self.set_zone(r,'graveyard'if any(t in record['type_line']for t in('Instant','Sorcery'))else'battlefield')
        if'Aura'in record['type_line']and target:self.attached[r]=target
        if effect:effect()
        self.state()
    def announce(self):
        self.pool(0,self.source_fee(),fund=True);self.emit('choose_target','host',player=0);self.emit('cast',self.source,value=1);self.mana[0]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(0)
    def response(self,r,target=None):
        p=self.objects[r]['player'];self.pool(p,cost_from_oracle(self.oracle[self.objects[r]['name']]),fund=True)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast_response',r,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(p);self.emit('resolve_response');self.emit('refresh');self.choices();self.set_zone(r,'graveyard');self.set_zone(self.source,'graveyard')
        if target:self.set_zone(target,'hand')
        self.state()
    def draw(self,p,n):
        refs=[r for r,o in self.objects.items()if o['player']==p and o['zone']=='library']
        for r in refs[:n]:self.set_zone(r,'hand')
    def cleanup(self):
        for r in self.growth:self.growth[r]=0
        super().cleanup()
    def ping(self,*,recipient=None,target=None,bounce=None,capture=False,infect=None,lifelink=False):
        actor=self.objects['host']['player']
        def effect():
            if recipient is not None:
                if infect:self.poison[recipient]+=1
                else:self.life[recipient]-=1
            elif target:
                if infect:
                    if self.plus[target]:self.plus[target]-=1
                    else:self.minus[target]+=1
                    if self.stat(target,'toughness')<=0:self.set_zone(target,'graveyard')
                else:self.marks[target]+=1
            if lifelink:self.life[actor]+=1
            if bounce:
                self.set_zone(bounce,'hand')
                if self.mode=='owner_not_controller':self.set_zone('theft','graveyard')
            if capture:self.control(target,0)
        before=(step('choose_target',ref=bounce,player=0),)if bounce else()
        self.activate('host',target=target,player_target=recipient,before_resolve=before,effect=effect)
    def battle(self,*,attacker='host',blocker=None,allowed=True,prevent=False,rejects=(),effect=None):
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        for r in rejects:self.emit('block',r,other=attacker,value=0)
        if blocker:self.emit('block',blocker,other=attacker,value=int(allowed))
        self.emit('advance_combat');self.choices()
        if prevent:self.cast('fog')
        self.emit('combat_damage');self.emit('resolve');self.emit('refresh');self.choices()
        if effect:effect()
        self.state();self.emit('end_combat');self.emit('refresh');self.choices();self.state()
    def capture_victim(self):self.ping(target='victim',capture=True)
    def remove_source(self):
        def gone():
            self.set_zone(self.source,'graveyard')
            if self.id==CHARISMA:self.control('victim',1)
        self.cast('remove',target=self.source,effect=gone)
    def run(self):
        m=self.mode;self.emit('turn',player=0,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.state();self.visit(1);self.visit(0)
        if m=='cast_short':
            fee=self.source_fee();fee=fee.copy();c=next(i for i in range(1,6)if fee[i]);fee[c]-=1
            self.pool(0,fee,fund=True);self.emit('cast',self.source,value=0);self.choices();self.state();return
        if m in('countered','target_lost','replay'):
            self.announce();self.response('bounce'if m=='target_lost'else'counter','host'if m=='target_lost'else None)
            if m!='replay':return
            self.source='source2'
        self.cast(self.source,target='host')
        if m=='host_dies':
            if self.id==CHARISMA:self.capture_victim()
            def dead():
                self.set_zone('host','graveyard');self.set_zone(self.source,'graveyard')
                if self.id==CHARISMA:self.control('victim',1)
            self.cast('kill',target='host',effect=dead);return
        if m=='source_loss':
            if self.id==CHARISMA:self.capture_victim()
            self.remove_source()
            if self.id==PHYRESIS:self.ping(recipient=1)
            elif self.id==GIFT:
                def normal():self.marks['host']=3;self.set_zone('host','graveyard');self.marks['blocker']=2
                self.battle(blocker='blocker',effect=normal)
            elif self.id==SIGIL:self.ping(recipient=1)
            return
        if m=='life_loss':
            def loss():self.life[1]-=2;self.draw(1,2)
            self.cast('loss',player_target=1,effect=loss);return
        if self.id==PHYRESIS:
            if m=='counter_cancel':
                self.cast('boost',target='victim',effect=lambda:self.plus.__setitem__('victim',1));self.ping(target='victim',infect=True);return
            if m=='lethal_minus':self.ping(target='victim',infect=True);return
            if m in('foreign_host','replay'):self.ping(recipient=0 if m=='foreign_host'else 1,infect=True);return
            if m=='power_count':self.cast('growth',target='host',effect=lambda:self.growth.__setitem__('host',3))
            if m=='combat_creature':
                def infection():self.minus['victim']=2;self.marks['host']=3;self.set_zone('host','graveyard');self.set_zone(self.source,'graveyard')
                self.battle(blocker='victim',effect=infection)
            else:self.battle(prevent=m=='prevented_combat',effect=None if m=='prevented_combat'else lambda:self.poison.__setitem__(1,self.poison[1]+self.stat('host','power')))
            if m=='power_count':self.cleanup()
            return
        if self.id==GIFT:
            if m in('noncombat_player','foreign_host'):self.ping(recipient=0 if m=='foreign_host'else 1,lifelink=True);return
            if m=='noncombat_creature':self.ping(target='victim',lifelink=True);return
            if m=='options_payment':self.pool(0,ZERO,fund=True);self.state()
            if m in('flying_blocker','reach_blocker'):
                def blocked():
                    self.life[0]+=3;self.marks['host']=2;self.marks['blocker']=3
                    if m=='flying_blocker':self.set_zone('blocker','graveyard')
                self.battle(blocker='blocker',effect=blocked)
            else:
                def hit():self.life[1]-=3;self.life[0]+=3
                self.battle(prevent=m=='prevented_combat',effect=None if m=='prevented_combat'else hit)
            return
        if self.id==SIGIL:
            if m=='creature_only':self.ping(target='victim');return
            if m=='owner_not_controller':self.cast('theft',target='victim',effect=lambda:self.control('victim',0));self.ping(recipient=0,bounce='victim');return
            recipient=0 if m in('player0','foreign_host')else 1
            self.ping(recipient=recipient,bounce=None if m=='no_target'else'victim')
            if m=='twice':self.untap_host('untap');self.ping(recipient=1,bounce='victim2')
            return
        if self.id==CHARISMA:
            if m=='player_hit':self.ping(recipient=1);return
            if m in('combat_capture','no_damage'):
                def seize():self.marks['victim']=2;self.control('victim',0)
                self.battle(blocker='victim',prevent=m=='no_damage',effect=None if m=='no_damage'else seize);return
            self.capture_victim()
            if m=='host_loss':
                def leave():self.set_zone('host','hand');self.set_zone(self.source,'graveyard');self.control('victim',1)
                self.cast('bounce',target='host',effect=leave)
            return
        # Ward source guard in cast/state must succeed before any prospective
        # blocking/damage assertion can run. Five colors share one scene.
        if m=='foreign_host':self.state();return
        self.battle(rejects=('white','blue','black','red','green'),effect=lambda:self.life.__setitem__(1,16))
        self.cleanup();self.visit(1);self.visit(0)
        def colorless():self.marks['host']=1;self.marks['colorless']=4;self.set_zone('colorless','graveyard')
        self.battle(blocker='colorless',effect=colorless)
def Board(row,owner,mode,rows,oracle):
    return PilotBoard(row,owner,mode,rows,oracle)if mode==SCENES[row['csvid']]else MatrixBoard(row,owner,mode,rows,oracle)
