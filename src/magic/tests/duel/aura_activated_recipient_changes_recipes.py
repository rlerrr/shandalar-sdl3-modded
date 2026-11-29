"""Private five Human0 Aura activation controls; no engine outcomes inferred."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from recipes import card,step,cost_from_oracle
from counter_condition_recurrence_recipes import exact
FAMILY='aura_activated_recipient_changes'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
BURDEN,TORTURE,DREAM,STASIS,MERSEINE=12144,1651,617,7966,1807
SCENES={BURDEN:'paid_tap_and_natural_untap',TORTURE:'permanent_counters_after_source_loss',DREAM:'multicolor_persists_after_source_loss',STASIS:'paid_move_changes_untap_receiver',MERSEINE:'three_paid_removals_then_real_untap'}
MODES={cid:(mode,)for cid,mode in SCENES.items()}
WITNESSES=frozenset(('Burden of Guilt', 'Counterspell', 'Disenchant', 'Dream Coat', 'Forest', 'Grizzly Bears', 'Hill Giant', 'Island', 'Memnite', 'Merseine', 'Mountain', 'Murder', 'Plains', 'Prodigal Pyromancer', 'Prodigal Sorcerer', 'Robe of Mirrors', 'Stasis Cell', 'Swamp', 'Torture', 'Twiddle', 'Unsummon'))
ZERO=[0]*6;ZONES={'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
CONTROL_ONLY=False
GAPS=(
 'Five real Human0 effect controls only, not complete card acceptance; no observed Native/Wasm outcome or known failure is claimed. Broad boundaries and actor mirrors wait actual calibration.',
 'Whole pinned Oracle and original clause drafts are retained. No artificial state/history/color/counter/tap/attachment setter, guessed raw counter alias, generic target predicate or synthetic callback.',
 'Merseine has no supported net counter getter. Independent entry3 and resolved removal1 ledger predicts actual owner untap after the third payment. bind_internal_effect(0,902) selects the unique actual native activated legacy, never creates or rewrites one; absence or ambiguity hard-fails.',
 'Merseine removal is an effect, not a cost. Printed permission at zero counters remains an independent held matrix intent; this control stops after actual paid three-removal/untap receipts and does not claim zero-net availability.',
 'Dream Coat Human0 chooses Red and Blue then Cancel to finish a nonempty color combination. The printed color effect is indefinite, so source loss and cleanup must not restore original color. Native AI single-color preference is held, never forced or a strategy known.',
 'Ordinary Aura-provider CAN_ACTIVATE/ACTIVATE is the supported nonmana path. granted_mana requires EA_MANA_SOURCE and is not used. Foreign nonmana execution and additional controller-changing/priority paths remain held until qualified.',
 'Every source and witness spell is paid on a real legal owner main turn. Both seats initial pools are cleared, creatures age through actual scheduled turns/untaps/upkeeps, and ordinary visible zones exclude internal effects.',
 'The first Stasis control is same-controller paid movement. The first Merseine control is actual same-controller legacy; foreign construction/receiver changes and unsupported net getter are explicitly unexecuted, not inferred failures.')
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
        out.append(dict(name=f'AuraActivatedRecipientChangesRecipe_{csvid}_{variant}',card=name,fixture='empty_main',seed=9030,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS if mode==SCENES[csvid]else MATRIX_GAPS))))
    return out

class Board:
    def __init__(self,row,owner,mode,rows,oracle):
        if owner!=0 or mode!=SCENES[row['csvid']]:raise ValueError('Human0 positive controls only')
        self.id,self.name,self.owner,self.foe,self.mode=row['csvid'],row['name'],owner,1-owner,mode
        self.rows,self.oracle=rows,oracle;self.setup=[];self.steps=[];self.objects={};self.tapped={};self.attached={};self.mana=[ZERO.copy(),ZERO.copy()];self.life=[20,20];self.active=0;self.minus=0;self.net=3;self.color=8
        self.add('source',self.name,0,'hand')
        self.add('host',('Prodigal Sorcerer'if self.id in(BURDEN,STASIS)else'Hill Giant'if self.id==TORTURE else'Grizzly Bears'),1 if self.id in(BURDEN,TORTURE)else 0)
        if self.id==STASIS:self.add('alternate','Prodigal Pyromancer',0)
        if self.id in(TORTURE,DREAM):self.add('remove','Disenchant',0,'hand')
        if self.id in(TORTURE,MERSEINE):self.add('tap','Twiddle',0,'hand')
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
    def stat(self,r,prop):return int(self.oracle[self.objects[r]['name']][prop])-(self.minus if r=='host'and self.id==TORTURE else 0)
    def pool(self,p,fee=None,*,fund=False):
        if fee is None:fee=self.mana[p]
        for c,n in enumerate(fee):self.emit('set_mana'if fund else'assert_mana',player=p,color=c,value=n)
        if fund:self.mana[p]=list(fee);self.emit('refresh')
    def choices(self):self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
    def state(self):
        self.emit('assert_stack',value=0)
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
                self.emit('assert_card',r,prop='damage',value=0)
        if self.id==TORTURE:self.emit('assert_counter','host',counter_kind='minus1',value=self.minus)
        if self.id==DREAM:self.emit('assert_card','host',prop='color',value=self.color)
    def settle(self,before=()):
        for choice in before:self.steps.append(choice)
        self.emit('resolve');self.emit('refresh');self.choices();self.emit('assert_stack',value=0)
    def cast(self,r,*,target=None,before_resolve=(),effect=None):
        p=self.objects[r]['player'];record=self.oracle[self.objects[r]['name']];self.pool(p,cost_from_oracle(record),fund=True)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast',r,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle(before_resolve)
        self.objects[r]['zone']='graveyard'if any(t in record['type_line']for t in('Instant','Sorcery'))else'battlefield'
        if'Aura'in record['type_line']and target:self.attached[r]=target
        if effect:effect()
        self.state()
    def activate(self,r,*,target=None,player_target=None,fee=None,before_resolve=(),effect=None):
        p=0 if r=='legacy'else self.objects[r]['player'];self.pool(p,ZERO if fee is None else fee,fund=True);self.emit('require_can_activate',r,value=1)
        if target:self.emit('choose_target',target,player=p)
        if player_target is not None:self.emit('choose_player',player=p,value=player_target)
        self.emit('activate',r,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle(before_resolve)
        if r in('host','alternate'):self.tapped[r]=True
        if effect:effect()
        self.state()
    def frozen(self,r):
        return self.live('source')and self.attached.get('source')==r and(self.id==STASIS or(self.id==MERSEINE and self.net>0))
    def visit(self,p):
        assert p==1-self.active and self.mana==[ZERO,ZERO]
        self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('upkeep_step',player=p);self.choices();self.emit('assert_stack',value=0)
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p and not self.frozen(r):self.tapped[r]=False
        self.active=p;self.state();self.emit('turn',player=p,value=0)
    def cycle(self):self.visit(1);self.visit(0)
    def set_zone(self,r,z):self.objects[r]['zone']=z
    def increment_minus(self):self.minus+=1
    def remove_net(self):self.net-=1
    def ping(self,r):self.activate(r,player_target=1,effect=lambda:self.life.__setitem__(1,self.life[1]-1))
    def real_tap(self):self.cast('tap',target='host',before_resolve=(step('choose_dialog',player=0,value=0),),effect=lambda:self.tapped.__setitem__('host',True))
    def run(self):
        self.emit('turn',player=0,value=0);self.emit('present_ai_dialogs',value=1)
        for seat in(0,1):self.pool(seat,ZERO,fund=True)
        self.state();self.cycle()
        if self.id==MERSEINE:self.real_tap()
        self.cast('source',target='host')
        if self.id==BURDEN:
            self.activate('source',fee=[1,0,0,0,0,0],effect=lambda:self.tapped.__setitem__('host',True));self.emit('require_can_activate','host',value=0)
            self.visit(1);self.emit('require_can_activate','host',value=1)
            self.activate('source',fee=[1,0,0,0,0,0],effect=lambda:self.tapped.__setitem__('host',True));return
        if self.id==TORTURE:
            for i in range(2):self.activate('source',fee=[1,1,0,0,0,0],effect=self.increment_minus)
            self.real_tap();self.cast('remove',target='source',effect=lambda:self.set_zone('source','graveyard'));self.visit(1);return
        if self.id==DREAM:
            def recolor():self.color=4|16
            self.activate('source',before_resolve=tuple(step('choose_dialog',player=0,value=v)for v in(3,1,5)),effect=recolor)
            self.emit('require_can_activate','source',value=0)
            self.cast('remove',target='source',effect=lambda:self.set_zone('source','graveyard'))
            self.emit('cleanup');self.emit('refresh');self.state();return
        if self.id==STASIS:
            self.ping('host');self.ping('alternate');self.cycle()
            self.activate('source',target='alternate',fee=[3,0,1,0,0,0],effect=lambda:self.attached.__setitem__('source','alternate'))
            self.ping('alternate');self.cycle();self.emit('require_can_activate','host',value=1);self.emit('require_can_activate','alternate',value=0);return
        self.emit('bind_internal_effect','legacy',player=0,value=902);self.emit('require_card','legacy',prop='in_play',value=1)
        self.cycle()
        # The independent Oracle ledger starts at3. Removal is a resolved effect,
        # never a counter setter or an off-battlefield/specialty-counter getter.
        for i in range(3):
            # Resolution can retire the native effect and the Aura creates a
            # replacement. Rebind its unique actual physical identity, never a callback.
            if i:self.emit('bind_internal_effect','legacy',player=0,value=902)
            self.activate('legacy',fee=cost_from_oracle(self.oracle[self.objects['host']['name']]),effect=self.remove_net);self.cycle()


# Old five exact controls keep their original metadata and operation order.
COMMON=('cast_short','countered','target_lost','host_dies','source_loss','replay')
EXTRA={
 BURDEN:COMMON+('short_ability','foreign_funds','already_tapped','overpay','own_host','shroud_recipient'),
 TORTURE:COMMON+('one_counter','host_tapped','lethal_counters','cleanup_persists','short_black','short_generic','foreign_funds','own_host'),
 DREAM:COMMON+('red','white','all_colors','once_same_turn','next_turn_recolor','foreign_host','color_survives_turn','host_tapped'),
 STASIS:COMMON+('short_blue','short_generic','foreign_funds','move_same','move_foreign','move_target_lost','untapped_entry','foreign_host'),
 MERSEINE:COMMON+('freeze_entry','untapped_entry','one_payment','two_payments','printed_red_cost','free_cost','short_green','short_generic','foreign_funds','foreign_host','cleanup_keeps_freeze')}
MATRIX_GAPS=(
 'All five whole pinned Oracle records remain unchanged. Calibrated control BODY/FULL and exact two rule reviews are reused. New cases are source-qualified expectations, not inferred runtime or known outcomes.',
 'Specialty net counters lack a supported getter. Merseine entry3 minus resolved-removal1 is an independent Oracle ledger; actual printed creature-cost payment and subsequent real owner untap prove effects. Unique actual902 is rebound before every later use after native effect retirement; no callbacks or counters are forged.',
 'The primary chooser is Human0. Dream Coat actual multicolor DIALOG loop is exercised; native AI color preference is not forced or compared with an invented choice. Foreign Dream recipients still have real Human0 Aura-controller choices.',
 'Foreign Merseine uses the actual host-controller native902 created by the Aura, ordinary direct activation on that physical player1 object and that player funds. It does not use a foreign Aura-provider override. Other unsupported foreign nonmana execution and optional AI choices remain held.',
 'Merseine payable zero-net availability is an independent held intent: the tested wrapper may fail to remove counters before such a state can be reached. No unsupported raw net query or outcome-derived counter value is asserted.',
 'Dream color effects have no duration and must survive cleanup and source removal. Latest actual chosen colors replace earlier chosen colors. Zero fee and once each turn are tested through actual paid/legal action and native availability, with real cleanup before next scheduled turn.',
 'Aura wrong-type negative admission is not inferred from the generic creature-target probe. Real creature attachment, legally paid casts, countering, actual target loss and host death provide supported lifecycle coverage. No fabricated keyword/snow/name/type alias or arbitrary AI selector is used.',
 'All successful Creature/Enchantment/Sorcery casts are on the source owner actual legal main turn; Instant responses use the real pending source context. Above a pending ability, the response is an ordinary legal Instant cast, followed by normal resolution, never a spell-only cast_response bypass.',
 'Initial seeded mana is explicitly cleared. Both pools, ordinary physical zones, life, actual tap/untap, minus counters, P/T and supported color receipts are observed. Internal effects are excluded from ordinary card-zone counts. No synthetic life/history/attachment/color/tap setters.')
PilotBoard=Board
class MatrixBoard(PilotBoard):
    def __init__(self,row,owner,mode,rows,oracle):
        if owner!=0 or mode not in EXTRA[row['csvid']]:raise ValueError('qualified Human0 matrix scene required')
        super().__init__(row,0,SCENES[row['csvid']],rows,oracle);self.mode=mode;self.source='source'
        if mode in('own_host','shroud_recipient'):self.relocate('host',player=0)
        if mode=='foreign_host':self.relocate('host',player=1)
        if self.id==MERSEINE and mode=='printed_red_cost':self.relocate('host',name='Hill Giant')
        if self.id==MERSEINE and mode=='free_cost':self.relocate('host',name='Memnite')
        if mode=='move_foreign':self.relocate('alternate',player=1)
        if mode=='countered':self.add('counter','Counterspell',1,'hand')
        if mode in('target_lost','move_target_lost'):self.add('bounce','Unsummon',0,'hand')
        if mode=='host_dies':self.add('kill','Murder',0,'hand')
        if mode in('source_loss','replay')and'remove'not in self.objects:self.add('remove','Disenchant',0,'hand')
        if mode=='replay':self.add('source2',self.name,0,'hand')
        if mode in('already_tapped','host_tapped','source_loss','replay','freeze_entry','one_payment','two_payments','printed_red_cost','free_cost','foreign_host','cleanup_keeps_freeze')and'tap'not in self.objects:self.add('tap','Twiddle',0,'hand')
        if self.id==STASIS and'tap'not in self.objects and mode not in('cast_short','countered','target_lost','host_dies','untapped_entry'):self.add('tap','Twiddle',0,'hand')
        if mode=='shroud_recipient':self.add('shroud','Robe of Mirrors',0,'hand')
    def relocate(self,r,*,name=None,player=None):
        if name is not None:self.objects[r]['name']=name
        if player is not None:self.objects[r]['player']=player
        self.setup=[card(self.objects[r]['name'],r,self.objects[r]['player'],self.objects[r]['zone'])if v['ref']==r else v for v in self.setup]
    def state(self):
        super().state()
        if not self.live('host')and self.id in(TORTURE,DREAM):self.steps.pop()
    def frozen(self,r):return self.live(self.source)and self.attached.get(self.source)==r and(self.id==STASIS or(self.id==MERSEINE and self.net>0))
    def close_turn(self):self.emit('cleanup');self.emit('refresh');self.state()
    def new_turn(self,p):self.close_turn();self.visit(p)
    def bind_legacy(self):
        p=self.objects['host']['player'];self.emit('bind_internal_effect','legacy',player=p,value=902);self.emit('require_card','legacy',prop='in_play',value=1)
    def announce(self):
        self.pool(0,cost_from_oracle(self.oracle[self.name]),fund=True);self.emit('choose_target','host',player=0);self.emit('cast',self.source,value=1);self.mana[0]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(0)
    def response(self,ref,target=None):
        p=self.objects[ref]['player'];self.pool(p,cost_from_oracle(self.oracle[self.objects[ref]['name']]),fund=True)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast_response',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(p);self.emit('resolve_response');self.emit('refresh');self.choices();self.emit('assert_stack',value=0);self.set_zone(ref,'graveyard');self.set_zone(self.source,'graveyard')
        if target:self.set_zone(target,'hand')
        self.state()
    def ability(self,*,fee=None,residue=None,target=None,dialogs=(),effect=None):
        ref='legacy'if self.id==MERSEINE else self.source
        if ref=='legacy':self.bind_legacy()
        p=self.objects['host']['player']if ref=='legacy'else 0
        fee=ZERO if fee is None else fee;self.pool(p,fee,fund=True);self.emit('require_can_activate',ref,value=1)
        if target:self.emit('choose_target',target,player=p)
        self.emit('activate',ref,value=1);self.mana[p]=list(ZERO if residue is None else residue);self.choices();self.emit('assert_stack',value=1);self.pool(p)
        # Removal is an effect, so no counter-driven P/T/tap change is expected
        # while this actual activation remains pending.
        if self.id==TORTURE:self.emit('assert_counter','host',counter_kind='minus1',value=self.minus)
        self.settle(tuple(step('choose_dialog',player=0,value=v)for v in dialogs))
        if effect:effect()
        self.state()
    def merseine_pay(self):
        record=self.oracle[self.objects['host']['name']]
        # The shared printed-cost helper intentionally accepts positive fees only.
        # Exact pinned Memnite{0} is this private zero-fee boundary, not a free-cast setter.
        fee=ZERO.copy()if record['mana_cost']=='{0}'else cost_from_oracle(record)
        self.ability(fee=fee,effect=self.remove_net)
    def choose_color(self,mask,choices):self.ability(dialogs=choices,effect=lambda:setattr(self,'color',mask))
    def source_remove(self):self.cast('remove',target=self.source,effect=lambda:self.set_zone(self.source,'graveyard'))
    def test_unfreeze(self):
        if self.objects['host']['player']==0:self.cycle()
        else:self.visit(1)
    def generic_short(self,own,foe=None):
        ref='legacy'if self.id==MERSEINE else self.source
        if ref=='legacy':self.bind_legacy()
        p=self.objects['host']['player']if ref=='legacy'else 0
        self.pool(p,own,fund=True)
        if foe is not None:self.pool(1-p,foe,fund=True)
        self.emit('require_can_activate',ref,value=0);self.state()
    def run(self):
        m=self.mode;self.emit('turn',player=0,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.state();self.cycle()
        if m=='cast_short':
            fee=cost_from_oracle(self.oracle[self.name]);c=next(i for i in range(1,6)if fee[i]);fee[c]-=1
            self.pool(0,fee,fund=True);self.emit('cast',self.source,value=0);self.choices();self.state();return
        if m in('countered','target_lost'):
            self.announce();self.response('counter'if m=='countered'else'bounce',None if m=='countered'else'host');return
        tap_first=m in('already_tapped','host_tapped')or(self.id in(STASIS,MERSEINE)and m not in('untapped_entry','host_dies'))
        if tap_first and'tap'in self.objects:self.real_tap()
        self.cast(self.source,target='host')
        if m=='host_dies':
            def dead():self.set_zone('host','graveyard');self.set_zone(self.source,'graveyard')
            self.cast('kill',target='host',effect=dead);return
        if m=='source_loss':
            if self.id==TORTURE:self.ability(fee=[1,1,0,0,0,0],effect=self.increment_minus)
            if self.id==DREAM:self.choose_color(16,(3,5))
            self.source_remove()
            if self.id in(STASIS,MERSEINE):self.test_unfreeze()
            else:self.close_turn();self.state()
            return
        if m=='replay':
            if self.id==TORTURE:self.ability(fee=[1,1,0,0,0,0],effect=self.increment_minus)
            if self.id==DREAM:self.choose_color(16,(3,5))
            if self.id==MERSEINE:self.merseine_pay()
            self.source_remove();self.source='source2';self.net=3;self.cast(self.source,target='host')
            if self.id==BURDEN:self.ability(fee=[1,0,0,0,0,0],effect=lambda:self.tapped.__setitem__('host',True))
            elif self.id==TORTURE:self.ability(fee=[1,1,0,0,0,0],effect=self.increment_minus)
            elif self.id==DREAM:self.choose_color(4,(1,5))
            elif self.id==MERSEINE:
                for i in range(3):self.merseine_pay()
                self.cycle()
            else:self.cycle()
            return
        if self.id==BURDEN:
            if m=='short_ability':self.generic_short(ZERO);return
            if m=='foreign_funds':self.generic_short(ZERO,[1,0,0,0,0,0]);return
            if m=='shroud_recipient':self.cast('shroud',target='host')
            self.ability(fee=[2 if m=='overpay'else 1,0,0,0,0,0],residue=[1,0,0,0,0,0]if m=='overpay'else None,effect=lambda:self.tapped.__setitem__('host',True))
            if m=='overpay':self.pool(0,ZERO,fund=True)
            self.test_unfreeze();return
        if self.id==TORTURE:
            if m=='short_black':self.generic_short([1,0,0,0,0,0]);return
            if m=='short_generic':self.generic_short([0,1,0,0,0,0]);return
            if m=='foreign_funds':self.generic_short(ZERO,[1,1,0,0,0,0]);return
            for i in range(3 if m=='lethal_counters'else 1):
                def shrink():
                    self.increment_minus()
                    if self.minus==3:self.set_zone('host','graveyard');self.set_zone(self.source,'graveyard')
                self.ability(fee=[1,1,0,0,0,0],effect=shrink)
            if m=='cleanup_persists':self.close_turn();self.visit(1)
            return
        if self.id==DREAM:
            if m=='white':self.choose_color(32,(4,5));return
            # With all five colors chosen, the native loop has zero legal choices
            # and exits before asking for Cancel. Preserve the full chosen mask.
            if m=='all_colors':self.choose_color(2|4|8|16|32,(0,1,2,3,4));return
            self.choose_color(16,(3,5))
            if m=='once_same_turn':
                self.emit('require_can_activate',self.source,value=0);self.emit('activate',self.source,value=0);self.choices();self.state()
            elif m=='next_turn_recolor':
                self.new_turn(1);self.choose_color(4,(1,5));self.emit('require_can_activate',self.source,value=0);self.state()
            elif m=='color_survives_turn':self.new_turn(1);self.new_turn(0);self.state()
            return
        if self.id==STASIS:
            if m=='short_blue':self.generic_short([4,0,0,0,0,0]);return
            if m=='short_generic':self.generic_short([2,0,1,0,0,0]);return
            if m=='foreign_funds':self.generic_short(ZERO,[3,0,1,0,0,0]);return
            if m=='untapped_entry':self.cycle();return
            if m=='foreign_host':self.visit(1);return
            target='host'if m=='move_same'else'alternate'
            if m=='move_target_lost':
                self.pool(0,[3,0,1,0,0,0],fund=True);self.emit('require_can_activate',self.source,value=1);self.emit('choose_target',target,player=0);self.emit('activate',self.source,value=1);self.mana[0]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(0)
                self.pool(0,cost_from_oracle(self.oracle['Unsummon']),fund=True);self.emit('choose_target',target,player=0);self.emit('cast','bounce',value=1);self.mana[0]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(0);self.settle();self.set_zone('bounce','graveyard');self.set_zone(target,'hand');self.state();self.cycle();return
            self.ability(fee=[3,0,1,0,0,0],target=target,effect=lambda:self.attached.__setitem__(self.source,target))
            if m=='move_foreign':
                self.cast_tap_alternate();self.visit(1);self.visit(0)
            else:self.cycle()
            return
        if m=='short_green':self.generic_short([2,0,0,0,0,0]);return
        if m=='short_generic':self.generic_short([0,0,0,1,0,0]);return
        if m=='foreign_funds':self.generic_short(ZERO,[1,0,0,1,0,0]);return
        if m=='untapped_entry':self.cycle();return
        if m=='cleanup_keeps_freeze':self.close_turn();self.cycle();return
        if m=='freeze_entry':self.cycle();return
        count=1 if m=='one_payment'else 2 if m=='two_payments'else 3
        for i in range(count):self.merseine_pay()
        self.test_unfreeze()
    def cast_tap_alternate(self):
        # A real printed1-damage tap ability gives the new foreign recipient
        # its physical tap before that recipient controller's next untap.
        self.activate('alternate',player_target=0,effect=lambda:self.life.__setitem__(0,self.life[0]-1))
def Board(row,owner,mode,rows,oracle):
    return PilotBoard(row,owner,mode,rows,oracle)if mode==SCENES[row['csvid']]else MatrixBoard(row,owner,mode,rows,oracle)
