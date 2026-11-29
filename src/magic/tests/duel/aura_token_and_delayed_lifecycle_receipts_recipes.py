"""Private Human0 paid Aura damage/combat controls; no engine outcome assumed."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from recipes import card,step,cost_from_oracle
from counter_condition_recurrence_recipes import exact
FAMILY='aura_token_and_delayed_lifecycle_receipts'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
MASTERY,TWIN,FLICKER,SHADOW=9522,11051,7846,17327
SCENES={MASTERY:'two_hasty_Elementals_exile',TWIN:'real_copy_after_original_bounce',FLICKER:'linked_host_and_Auras_return',SHADOW:'haste_and_real_upkeep_replacement'}
MODES={cid:(mode,)for cid,mode in SCENES.items()}
WITNESSES=frozenset(('Act of Treason', 'Counterspell', 'Darksteel Myr', 'Disenchant', 'Elemental', 'Forest', 'Giant Growth', 'Grizzly Bears', 'Hill Giant', 'Holy Strength', 'Hunger of the Howlpack', 'Island', 'Mountain', 'Ornithopter', 'Plains', 'Prodigal Pyromancer', 'Raise the Alarm', 'Soldier', 'Swamp', 'Twiddle', 'Unsummon', 'Zulaport Cutthroat'))
ZERO=[0]*6;ZONES={'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
CONTROL_ONLY=False
GAPS=(
 'Four Human0 paid controls only, not complete card acceptance. No observed Native/Wasm result or known failure is inferred; broader matrices wait root calibration.',
 'Creator Oracle defines Mastery tokens as blank1/1 red Elementals with haste and delayed exile. The full Elemental18726 alias record has a modern tap-damage ability that is metadata only, never imported into these tokens. Active tokens.c special_infos0 is separately pinned.',
 'Ordinary same-controller Aura-provider activation is used for nonmana grants. Foreign granted execution, AI optional choices and after-boundary priority are held; no synthetic dispatch, phase flags, counter, tap, damage or history setter.',
 'cleanup calls native cleanup_phase then end_turn_phase and real TRIGGER_EOT. This tests the next ordinary end-turn trigger, not a separate priority interval after the end step begins.',
 'Copy token traits are asserted only after actual Unsummon removes the original from the matching group. Actual copy ordinals bind real objects; token haste is proved by same-turn attack, not a sick flag. Layered/multiface/exotic copying remains held.',
 'Flickerform returns each physical card under its owner and resets fresh physical refs. Separate foreign ownership, token-host no-return and duplicate same-ID exile identity wait calibration; no fabricated exile removal.',
 'Shifting Shadow queues two ordinary Cancel acknowledgements only for the actual known informational show_deck pair. The last offered list proves public reveal; separate per-player retained history and arbitrary random permutation distribution are unobserved. Homogeneous revealed Forests preserve a deterministic correct remaining multiset.',
 'Shifting upkeep uses real scheduled turn/untap/upkeep. Foreign recipient-controller scope and indestructible-host replacement remain original unexecuted intents until calibrated. No source lead is treated as Known.',
 'All positive permanent casts occur in actual Human0 main. Both seats twelve seeded pools are cleared. Unsupported token/subtype/haste per-ref getters and after-boundary timing claims are absent.')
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
            if oracle[n]['layout']not in('normal','token')or rows[n]['kind']!='card'or rows[n]['handler']in(None,'NULL','0'):raise ValueError('implemented normal card required')
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary source required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source identity required')
    out=[]
    for variant in chosen:
        mode,p=variant.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        out.append(dict(name=f'AuraTokenAndDelayedLifecycleReceiptsRecipe_{csvid}_{variant}',card=name,fixture='empty_main',seed=9031,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS if mode==SCENES[csvid]else MATRIX_GAPS))))
    return out

class ControlBoard:
    def __init__(self,row,owner,mode,rows,oracle):
        if owner!=0 or mode!=SCENES[row['csvid']]:raise ValueError('Human0 paid control required')
        self.id,self.name,self.mode=row['csvid'],row['name'],mode
        self.rows,self.oracle=rows,oracle;self.setup=[];self.steps=[];self.objects={};self.tapped={};self.tokens={};self.attached={};self.mana=[ZERO.copy(),ZERO.copy()];self.life=[20,20];self.active=0
        self.add('source',self.name,0,'hand')
        self.add('host','Grizzly Bears',0,'hand'if self.id==SHADOW else'battlefield')
        if self.id==TWIN:self.add('bounce','Unsummon',0,'hand')
        if self.id==FLICKER:self.add('old_aura','Holy Strength',0,'hand')
        names=('Forest','Forest','Hill Giant','Swamp')if self.id==SHADOW else('Forest','Island','Mountain','Plains')
        for p in(0,1):
            for i,n in enumerate(names if p==0 else('Forest','Island','Mountain','Plains')):self.add(f'library{p}_{i}',n,p,'library')
    def add(self,r,n,p,z='battlefield'):
        self.setup.append(card(n,r,p,z));self.objects[r]=dict(name=n,player=p,owner=p,zone=z);self.tapped[r]=False
    def emit(self,op,ref='',prop='',**kw):
        if ref:kw['ref']=ref
        if prop:kw['property']=prop
        self.steps.append(step(op,**kw))
    def live(self,r):return self.objects[r]['zone']=='battlefield'
    def creature(self,r):return r in self.tokens or'Creature'in self.oracle[self.objects[r]['name']]['type_line']
    def stat(self,r,prop):
        n=self.tokens[r][prop]if r in self.tokens else int(self.oracle[self.objects[r]['name']][prop])
        if r=='host'and self.id==FLICKER and self.live('old_aura'):n+=1 if prop=='power'else 2
        return n
    def pool(self,p,fee=None,*,fund=False):
        if fee is None:fee=self.mana[p]
        for c,n in enumerate(fee):self.emit('set_mana'if fund else'assert_mana',player=p,color=c,value=n)
        if fund:self.mana[p]=list(fee);self.emit('refresh')
    def choices(self):self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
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
    def settle(self):
        self.emit('resolve');self.emit('refresh');self.choices();self.emit('assert_stack',value=0)
    def zone(self,r,z):
        self.objects[r]['zone']=z
        if z!='battlefield':self.objects[r]['player']=self.objects[r]['owner']
        else:self.tapped[r]=False
    def cast(self,r,target=None,effect=None):
        assert self.active==0
        p=self.objects[r]['player'];record=self.oracle[self.objects[r]['name']]
        self.pool(p,cost_from_oracle(record),fund=True)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast',r,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle()
        self.zone(r,'graveyard'if any(t in record['type_line']for t in('Instant','Sorcery'))else'battlefield')
        if'Aura'in record['type_line']and target:self.attached[r]=target
        if effect:effect()
        self.state()
    def activate(self,fee,effect):
        self.pool(0,fee,fund=True);self.emit('require_can_activate','source',value=1)
        self.emit('activate','source',value=1);self.mana[0]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(0)
        if self.id in(MASTERY,TWIN):self.tapped['host']=True
        self.emit('assert_card','host',prop='tapped',value=int(self.tapped['host']))
        self.settle();effect();self.state()
    def bind(self,r):
        self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'])
    def token(self,r,n,index,power,toughness,color,subtype):
        self.objects[r]=dict(name=n,player=0,owner=0,zone='battlefield');self.tapped[r]=False
        self.tokens[r]=dict(power=power,toughness=toughness,color=color,subtype=subtype)
        self.emit('bind_permanent_copy',r,player=0,index=index,value=self.rows[n]['csvid'])
    def traits(self,n,color,subtype):
        for prop,value in(('token',1),('color',color),('artifact',0),('subtype_'+subtype,1)):
            self.emit('assert_matching_permanents',player=0,index=self.rows[n]['csvid'],property=prop,value=value)
    def combat(self,refs):
        self.emit('begin_attackers')
        for r in refs:self.emit('attack',r,value=1);self.tapped[r]=True
        self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('advance_combat');self.choices()
        self.emit('combat_damage');self.emit('resolve');self.emit('refresh');self.choices()
        self.life[1]-=sum(self.stat(r,'power')for r in refs);self.state();self.emit('end_combat');self.emit('refresh');self.choices();self.state()
    def cleanup(self,effect=None):
        self.emit('cleanup');self.emit('refresh');self.choices()
        if effect:effect()
        self.state()
    def visit(self,p,*,reveal=False,effect=None):
        assert p==1-self.active and self.mana==[ZERO,ZERO]
        self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p)
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=False
        if reveal:
            # Actual info-only show_deck offers Cancel. No optional-zone policy.
            self.emit('choose_zone',player=p,value=-1);self.emit('choose_zone',player=1-p,value=-1)
        self.emit('upkeep_step',player=p);self.emit('refresh');self.choices();self.emit('assert_stack',value=0)
        if effect:effect()
        self.state();self.emit('turn',player=p,value=0);self.active=p
    def run(self):
        self.emit('turn',player=0,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.state();self.visit(1);self.visit(0)
        if self.id==SHADOW:self.cast('host')
        if self.id==FLICKER:self.cast('old_aura','host')
        self.cast('source','host')
        if self.id==MASTERY:
            def create():
                for i in range(2):self.token('elemental'+str(i),'Elemental',i,1,1,16,'Elemental')
            self.activate(ZERO,create);self.traits('Elemental',16,'Elemental');self.combat(('elemental0','elemental1'))
            def expire():
                for i in range(2):self.zone('elemental'+str(i),'ceased')
            self.cleanup(expire);return
        if self.id==TWIN:
            self.activate(ZERO,lambda:self.token('copy','Grizzly Bears',1,2,2,8,'Bear'))
            def bounce():
                self.zone('host','hand');self.zone('source','graveyard');self.emit('bind_hand','host',player=0,value=self.rows['Grizzly Bears']['csvid'])
            self.cast('bounce','host',bounce);self.traits('Grizzly Bears',8,'Bear');self.combat(('copy',))
            self.cleanup(lambda:self.zone('copy','ceased'));return
        if self.id==FLICKER:
            def exile():
                for r in('host','old_aura','source'):self.zone(r,'exile')
            self.activate([2,0,0,0,0,2],exile)
            def restore():
                for r in('host','old_aura','source'):self.zone(r,'battlefield');self.bind(r)
            self.cleanup(restore);return
        self.combat(('host',));self.cleanup();self.visit(1)
        def replace():
            self.zone('host','graveyard');self.zone('library0_2','battlefield');self.bind('library0_2');self.attached['source']='library0_2'
            self.emit('assert_offered_count',value=3)
            for i,n in enumerate(('Forest','Forest','Hill Giant')):self.emit('assert_offered_card',index=i,value=self.rows[n]['csvid'])
            # Unrevealed Swamp stays on top; two revealed Forests go below it.
            for i,n in enumerate(('Swamp','Forest','Forest')):self.emit('assert_zone_card',player=0,zone='library',index=i,value=self.rows[n]['csvid'])
        self.visit(0,reveal=True,effect=replace);self.combat(('library0_2',))

# Append distinct supported paths without changing the calibrated four records.
MODES={
 MASTERY:(SCENES[MASTERY],'three_power','zero_power','power_at_resolution','host_removed_pending','source_removed_pending','tapped_denial','offturn_tokens','replay_tokens','exile_not_dies','countered'),
 TWIN:(SCENES[TWIN],'printed_pinger_copy','growth_not_copied','counter_not_copied','source_removed_after_creation','offturn_copy','replay_copy','tapped_denial','foreign_admission','countered'),
 FLICKER:(SCENES[FLICKER],'only_self_and_host','short_generic','short_white','foreign_owner_return','token_host_no_return','repeat_blink','source_removed_pending','offturn_return','countered'),
 SHADOW:(SCENES[SHADOW],'haste_removed_with_source','nonowner_upkeep','indestructible_replacement','creature_top_replacement','source_removed_before_upkeep','host_bounce_before_upkeep','countered')}
MATRIX_GAPS=(
 'Whole Oracle preserved; original four calibrated BODY/FULL and literal Shadow review remain exact. Distinct Human0 gameplay variants add actual power/tap/fees, copying, response source/host loss, true token exile versus dies, owner return, conditional token no-return, real upkeeps and source-removal boundaries.',
 'Original Shadow old-host destruction failure stops at source in_play504; its107 later steps are unexecuted. Do not multiply that identical prerequisite. Indestructible-host and source-absent/upkeep contrasts are independent actual paths, not weaker substitutes for its still-held normal reattachment/haste tail.',
 'Foreign Aura target admission is isolated from foreign granted EXECUTION: only printed admission is queried with a funded legal main and sole legal foreign creature. A failed fatal predicate precedes any target choice; all unexecuted suffix stays held. No foreign execution or AI strategy is claimed.',
 'Mastery creator Oracle overrides modern Elemental alias abilities. Tokens get actual red1/1 Elemental+haste; no modern tap-damage extra is assumed. Token-only matching assertions exclude originals; copy color/printed subtype can be observed for all same-ID permanents independently.',
 'Copying printed simple Bears/Pyromancer is supported; prior real Growth and +1/+1 counters do not alter copiable printed values. Layered/multiface/exotic copying remains held, as does same-ID exile-card identity.',
 'Ordinary real Instant casts above an activation use normal cast/resolve and exact stack2. Counterspell above a pending Aura uses its qualified cast_response bridge with no surplus target intent. No synthetic callback or spell-only response wrapper above an ability.',
 'Atomic cleanup wrapper exercises the next native EOT trigger without exposing after-boundary priority. Token-host no-return uses actual Raise the Alarm; returning tokens cease instead of entering settled exile/grave. Owner return uses actual Act of Treason, not a returning Control Magic continuous effect.',
 'Shifting informational show_deck uses its actual ordinary Cancel pair only on qualified nonempty reveal paths. Homogeneous revealed lands give a lawful independent bottom multiset; random permutation distribution and per-player retained reveal history are not claimed.',
 'Actual pools funding is only a deterministic resource setup. No fake life/damage/counter/history/tap/controller/attachment/keyword setter, unsupported per-ref token/haste getter, generic Aura target probe, forced AI chooser, unoffered ack or inferred prospective Known.')

class Board(ControlBoard):
    def __init__(self,row,owner,mode,rows,oracle):
        if mode not in MODES[row['csvid']]or owner!=0:raise ValueError('reviewed Human0 scene required')
        super().__init__(row,owner,SCENES[row['csvid']],rows,oracle);self.mode=mode;self.buff={};self.plus={};self.token_serial=0
        if mode==SCENES[self.id]:return
        # Additional fixtures are real cards; tokens are never preseeded.
        if mode=='three_power':self.m_replace_host('Hill Giant')
        if mode=='zero_power':self.m_replace_host('Ornithopter')
        if mode=='printed_pinger_copy':self.m_replace_host('Prodigal Pyromancer')
        if mode in('indestructible_replacement','creature_top_replacement'):self.m_replace_host('Darksteel Myr')
        if mode=='foreign_admission':
            self.objects['host']['player']=self.objects['host']['owner']=1
            i=next(i for i,s in enumerate(self.setup)if s['ref']=='host');self.setup[i]=card('Grizzly Bears','host',1)
        if mode=='foreign_owner_return':
            self.objects['host']['player']=self.objects['host']['owner']=1
            i=next(i for i,s in enumerate(self.setup)if s['ref']=='host');self.setup[i]=card('Grizzly Bears','host',1)
            self.add('borrow','Act of Treason',0,'hand')
        if self.id==FLICKER and mode in('only_self_and_host','short_generic','short_white','token_host_no_return','countered'):
            self.setup=[s for s in self.setup if s['ref']!='old_aura'];self.objects.pop('old_aura');self.tapped.pop('old_aura')
        if mode=='token_host_no_return':
            self.setup=[s for s in self.setup if s['ref']!='host'];self.objects.pop('host');self.tapped.pop('host');self.add('alarm','Raise the Alarm',0,'hand')
        if mode in('power_at_resolution','growth_not_copied'):self.add('growth','Giant Growth',0,'hand')
        if mode=='counter_not_copied':self.add('counter_spell','Hunger of the Howlpack',0,'hand')
        if mode in('host_removed_pending','host_bounce_before_upkeep'):self.add('remove_host','Unsummon',0,'hand')
        if mode in('source_removed_pending','source_removed_after_creation','haste_removed_with_source','source_removed_before_upkeep'):self.add('remove_source','Disenchant',0,'hand')
        if mode in('tapped_denial','replay_copy','replay_tokens'):self.add('untap','Twiddle',0,'hand')
        if mode=='exile_not_dies':self.add('dies_witness','Zulaport Cutthroat',0,'hand')
        if mode=='countered':self.add('counter','Counterspell',1,'hand')
        if mode=='creature_top_replacement':
            old=['library0_'+str(i)for i in range(4)]
            for r,n in zip(old,('Hill Giant','Forest','Forest','Swamp')):
                self.objects[r]['name']=n;i=next(i for i,s in enumerate(self.setup)if s['ref']==r);self.setup[i]=card(n,r,0,'library')
    def m_replace_host(self,n):
        self.objects['host']['name']=n;i=next(i for i,s in enumerate(self.setup)if s['ref']=='host');self.setup[i]=card(n,'host',self.objects['host']['player'],self.objects['host']['zone'])
    def stat(self,r,prop):
        # Optional old Aura may be absent in focused Flicker variants.
        if self.id==FLICKER and r=='host'and'old_aura'not in self.objects:n=int(self.oracle[self.objects[r]['name']][prop])if r not in self.tokens else self.tokens[r][prop]
        else:n=super().stat(r,prop)
        return n+self.buff.get(r,0)+self.plus.get(r,0)
    def m_start(self):
        self.emit('turn',player=0,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.state();self.visit(1);self.visit(0)
    def m_zone(self,r,z):
        self.zone(r,z)
        if z!='battlefield':self.buff[r]=self.plus[r]=0
    def m_refresh_refs(self,*rs):
        for r in rs:self.bind(r)
    def m_remove_source(self):self.m_zone('source','graveyard')
    def m_bounce_host(self):
        self.m_zone('host','hand');self.m_zone('source','graveyard')
        if'old_aura'in self.objects and self.live('old_aura'):self.m_zone('old_aura','graveyard')
        self.emit('bind_hand','host',player=self.objects['host']['owner'],value=self.rows[self.objects['host']['name']]['csvid'])
    def m_cast_source(self):self.cast('source','host')
    def m_untap(self):
        self.pool(0,cost_from_oracle(self.oracle['Twiddle']),fund=True);self.emit('choose_target','host',player=0);self.emit('cast','untap',value=1);self.mana[0]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(0)
        self.emit('choose_dialog',player=0,value=1);self.settle();self.zone('untap','graveyard');self.tapped['host']=False;self.state()
    def m_activate(self,fee,effect,*,response=None,response_target=None,response_effect=None):
        self.pool(0,fee,fund=True);self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.mana[0]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(0)
        if self.id in(MASTERY,TWIN):self.tapped['host']=True
        self.emit('assert_card','host',prop='tapped',value=int(self.tapped['host']))
        if response:
            self.pool(0,cost_from_oracle(self.oracle[self.objects[response]['name']]),fund=True)
            if response_target:self.emit('choose_target',response_target,player=0)
            self.emit('cast',response,value=1);self.mana[0]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(0)
        self.settle()
        if response:
            self.zone(response,'graveyard')
            if response_effect:response_effect()
        effect();self.state()
    def m_counter_source(self):
        self.pool(0,cost_from_oracle(self.oracle[self.name]),fund=True);self.emit('choose_target','host',player=0);self.emit('cast','source',value=1);self.mana[0]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(0)
        self.pool(1,cost_from_oracle(self.oracle['Counterspell']),fund=True);self.emit('cast_response','counter',value=1);self.mana[1]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(1);self.emit('resolve_response');self.emit('refresh');self.choices();self.zone('counter','graveyard');self.zone('source','graveyard');self.state()
    def m_tokens(self,qty,n='Elemental',*,printed=None):
        refs=[];existing=sum(self.live(r)and o['name']==n for r,o in self.objects.items())
        if printed is None:power,toughness,color,subtype=1,1,16,'Elemental'
        else:power,toughness,color,subtype=printed
        for i in range(qty):
            r='made'+str(self.token_serial);self.token_serial+=1;self.token(r,n,existing+i,power,toughness,color,subtype);refs.append(r)
        return refs
    def m_expire(self,refs):
        for r in refs:self.zone(r,'ceased')
    def m_cleanup(self,refs=()):
        self.emit('cleanup');self.emit('refresh');self.choices();self.m_expire(refs);self.buff.clear();self.state()
    def m_create_mastery(self,qty,**kw):
        made=[];self.m_activate(ZERO,lambda:made.extend(self.m_tokens(qty)),**kw)
        if qty:self.traits('Elemental',16,'Elemental')
        return made
    def m_create_copy(self,**kw):
        n=self.objects['host']['name'];o=self.oracle[n];printed=(int(o['power']),int(o['toughness']),16 if n=='Prodigal Pyromancer'else 8,'Human'if n=='Prodigal Pyromancer'else'Bear')
        made=[];self.m_activate(ZERO,lambda:made.extend(self.m_tokens(1,n,printed=printed)),**kw)
        self.emit('assert_matching_permanents',player=0,index=self.rows[n]['csvid'],property='color',value=printed[2]);self.emit('assert_matching_permanents',player=0,index=self.rows[n]['csvid'],property='subtype_'+printed[3],value=1)
        return made
    def m_exile_linked(self):
        if self.live('host'):
            for r in('host','old_aura','source'):
                if r in self.objects and self.live(r):self.m_zone(r,'ceased'if r in self.tokens else'exile')
    def m_return_linked(self):
        # A token did not return, so the printed conditional leaves exiled Auras.
        if self.objects['host']['zone']=='ceased':return
        if self.objects['host']['zone']=='exile':
            for r in('host','old_aura','source'):
                if r in self.objects and self.objects[r]['zone']=='exile':self.zone(r,'battlefield');self.bind(r)
    def m_blink(self):self.m_activate([2,0,0,0,0,2],self.m_exile_linked)
    def m_return_cleanup(self):self.cleanup(self.m_return_linked)
    def m_shadow_upkeep(self,top=False):
        self.cleanup();self.visit(1)
        def replace():
            # Original indestructible creature survives; effect has no "if".
            r='library0_0'if top else'library0_2';self.zone(r,'battlefield');self.bind(r);self.attached['source']=r
            revealed=('Hill Giant',)if top else('Forest','Forest','Hill Giant')
            self.emit('assert_offered_count',value=len(revealed))
            for i,n in enumerate(revealed):self.emit('assert_offered_card',index=i,value=self.rows[n]['csvid'])
            remaining=('Forest','Forest','Swamp')if top else('Swamp','Forest','Forest')
            for i,n in enumerate(remaining):self.emit('assert_zone_card',player=0,zone='library',index=i,value=self.rows[n]['csvid'])
        self.visit(0,reveal=True,effect=replace)
        self.combat(('library0_0'if top else'library0_2',))
    def run(self):
        if self.mode==SCENES[self.id]:return super().run()
        self.m_start()
        if self.id==SHADOW:self.cast('host')
        if self.mode=='foreign_admission':
            self.pool(0,cost_from_oracle(self.oracle[self.name]),fund=True)
            # Sole existing creature is an Oracle-legal foreign host. A fatal
            # admission guard precedes any unoffered target or future execution.
            self.emit('require_can_cast','source',value=1);self.emit('choose_target','host',player=0);self.emit('cast','source',value=1);self.mana[0]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(0);self.settle();self.zone('source','battlefield');self.state();return
        if self.mode=='foreign_owner_return':
            def borrow():
                self.objects['host']['player']=0;self.bind('host')
            self.cast('borrow','host',borrow)
        if self.mode=='token_host_no_return':
            def alarm():
                self.token('host','Soldier',0,1,1,32,'Soldier');self.token('other_soldier','Soldier',1,1,1,32,'Soldier')
            self.cast('alarm',effect=alarm);self.traits('Soldier',32,'Soldier')
        if self.id==FLICKER and'old_aura'in self.objects:self.cast('old_aura','host')
        if self.mode=='exile_not_dies':self.cast('dies_witness')
        if self.mode=='countered':self.m_counter_source();return
        self.m_cast_source()
        if self.id==SHADOW:
            if self.mode=='haste_removed_with_source':
                self.cast('remove_source','source',self.m_remove_source);self.emit('begin_attackers');self.emit('attack','host',value=0);self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.emit('refresh');self.choices();self.state();return
            if self.mode in('source_removed_before_upkeep','host_bounce_before_upkeep'):
                if self.mode=='source_removed_before_upkeep':self.cast('remove_source','source',self.m_remove_source)
                else:self.cast('remove_host','host',self.m_bounce_host)
                self.cleanup();self.visit(1);self.visit(0);return
            if self.mode=='nonowner_upkeep':self.cleanup();self.visit(1);return
            self.m_shadow_upkeep(self.mode=='creature_top_replacement');return
        if self.id==FLICKER:
            if self.mode in('short_generic','short_white'):
                fee=[1,0,0,0,0,2]if self.mode=='short_generic'else[3,0,0,0,0,1];self.pool(0,fee,fund=True);self.emit('require_can_activate','source',value=0);self.pool(0,ZERO,fund=True);self.state();return
            if self.mode=='offturn_return':self.cleanup();self.visit(1)
            if self.mode=='source_removed_pending':self.m_activate([2,0,0,0,0,2],self.m_exile_linked,response='remove_source',response_target='source',response_effect=self.m_remove_source)
            else:self.m_blink()
            self.m_return_cleanup()
            if self.mode=='repeat_blink':self.m_blink();self.m_return_cleanup()
            return
        if self.id==MASTERY:
            qty=3 if self.mode=='three_power'else 0 if self.mode=='zero_power'else 5 if self.mode=='power_at_resolution'else 2
            if self.mode=='offturn_tokens':self.cleanup();self.visit(1)
            kwargs={}
            if self.mode=='power_at_resolution':kwargs=dict(response='growth',response_target='host',response_effect=lambda:self.buff.__setitem__('host',3))
            if self.mode=='host_removed_pending':kwargs=dict(response='remove_host',response_target='host',response_effect=self.m_bounce_host)
            if self.mode=='source_removed_pending':kwargs=dict(response='remove_source',response_target='source',response_effect=self.m_remove_source)
            made=self.m_create_mastery(qty,**kwargs)
            if self.mode=='tapped_denial':self.emit('require_can_activate','source',value=0);self.m_untap();more=self.m_create_mastery(2);made+=more
            if self.mode not in('offturn_tokens','zero_power','exile_not_dies'):self.combat(tuple(made))
            self.m_cleanup(made)
            if self.mode=='replay_tokens':self.visit(1);self.visit(0);made=self.m_create_mastery(2);self.combat(tuple(made));self.m_cleanup(made)
            return
        if self.mode=='growth_not_copied':self.cast('growth','host',lambda:self.buff.__setitem__('host',3))
        if self.mode=='counter_not_copied':
            self.cast('counter_spell','host',lambda:self.plus.__setitem__('host',1));self.emit('assert_counter','host',counter_kind='plus1',value=1)
        if self.mode=='offturn_copy':self.cleanup();self.visit(1)
        made=self.m_create_copy()
        if self.mode=='counter_not_copied':self.emit('assert_counter',made[0],counter_kind='plus1',value=0)
        if self.mode=='source_removed_after_creation':self.cast('remove_source','source',self.m_remove_source)
        if self.mode=='tapped_denial':self.emit('require_can_activate','source',value=0);self.m_untap();made+=self.m_create_copy()
        if self.mode=='printed_pinger_copy':
            self.pool(0,ZERO,fund=True);self.emit('require_can_activate',made[0],value=1);self.emit('choose_player',player=0,value=1);self.emit('activate',made[0],value=1);self.choices();self.emit('assert_stack',value=1);self.settle();self.tapped[made[0]]=True;self.life[1]-=1;self.state()
        elif self.mode!='offturn_copy':self.combat(tuple(made))
        self.m_cleanup(made)
        if self.mode=='replay_copy':self.visit(1);self.visit(0);made=self.m_create_copy();self.combat(tuple(made));self.m_cleanup(made)
