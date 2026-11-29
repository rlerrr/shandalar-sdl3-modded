"""Whole-Oracle variable damage: paid power/X/counters, grants and loyalty."""
from collections import Counter
from functools import lru_cache
import copy
import json
from pathlib import Path
from generate_cases import OPS
from recipes import cost_from_oracle
from activated_damage_tap_costs_recipes import Board as BaseBoard

FAMILY,PREFIX,SEED='activated_variable_damage','ActivatedVariableDamageRecipe',905
PROFILE=Path(__file__).with_name('data')/'activated_variable_damage_wave9_profiles.json'
HUNTER,BANSHEE,BELCHER,FLAILER,MINE,SARKHAN,SLAUGHTER,TRIDENT=2386,296,6673,12745,2741,11034,15341,6969
MODES={HUNTER:('own_base','foreign_grown','power_changes','source_removed','target_removed','fresh','tapped'),
 BANSHEE:('x_zero','x_one','x_even','x_odd','self','walker','fresh'),
 BELCHER:('forest','mountain','nonbasic_mountain','first_land','no_land','empty','target_removed'),
 FLAILER:('no_counter','counter','power_changes','unleash_blocks','normal_blocks','short_mana','walker'),
 MINE:('zero','one','two','tapped_add','short_charge','offturn_charge','replay'),
 SARKHAN:('reveal_four','reveal_zero','empty','sac_own','sac_foreign','dragon_one','dragon_two','dragon_walker'),
 TRIDENT:('player','walker','power_changes','host_removed','first_strike','fresh_host','offturn_equip'),
 SLAUGHTER:('own_golem','own_devoid','power_changes','colored_illegal','foreign_illegal','fresh_provider','expiry','replay')}
CONTROLS=((HUNTER,'power_changes',0),(HUNTER,'target_removed',1),(BANSHEE,'x_odd',0),(BANSHEE,'walker',1),
 (BELCHER,'mountain',0),(BELCHER,'first_land',1),(FLAILER,'unleash_blocks',0),(FLAILER,'walker',1),
 (MINE,'two',0),(MINE,'one',1),(SARKHAN,'reveal_four',0),(SARKHAN,'sac_foreign',1),
 (TRIDENT,'first_strike',0),(TRIDENT,'power_changes',1),(SLAUGHTER,'own_devoid',0),(SLAUGHTER,'replay',1))
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5)
ZERO=(0,)*6
WURM,GIANT,BEAR,GOLEM,DEVOID='Scaled Wurm','Hill Giant','Grizzly Bears','Obsianus Golem','Benthic Infiltrator'
FOREST,ISLAND,MOUNTAIN,BLOOD='Forest','Island','Mountain','Blood Crypt'
GROW,BOUNCE,TWIDDLE,DONATE='Giant Growth','Unsummon','Twiddle','Donate'
GOBLIN,WALKER,MYR,DRAGON,TOKEN="Mons's Goblin Raiders",'Jace Beleren','Darksteel Myr','Shivan Dragon','Dragon'
WITNESSES={WURM,GIANT,BEAR,GOLEM,DEVOID,FOREST,ISLAND,MOUNTAIN,BLOOD,GROW,BOUNCE,TWIDDLE,DONATE,GOBLIN,WALKER,MYR,DRAGON,TOKEN}
FILES={HUNTER:'mirage',BANSHEE:'the_dark',BELCHER:'mirrodin',FLAILER:'return_to_ravnica',MINE:'visions',
 SARKHAN:'rise_of_the_eldrazi',SLAUGHTER:'battle_for_zendikar',TRIDENT:'darksteel'}
GAPS={HUNTER:['Finite power values 1/4; real Growth/Unsummon change source before resolution, with correct last-known-power expectations.'],
 BANSHEE:['Finite X=0/1/4/5; player, creature and planeswalker recipients remain distinct.'],
 BELCHER:['No-land case includes one legal extra reorder probe expected unused on the correct two-card window; numeric receipt clears it without a strict unused-choice marker. Multiplayer is not represented.'],
 FLAILER:['Unleash accept/decline and actual blocking are covered; no counter is manufactured.'],
 MINE:['Native actor1 hardwires Explode and never offers the charge choice. Human-paid accrual followed by real Donate exposes actor1 detonation and actual original-owner graveyard return. The unoffered AI charge strategy is not a known rules failure.'],
 SARKHAN:['The 0 ability checks resulting loyalty and revealed-card movement. Replacement/prevention effects distinguishing damage from direct counter removal remain outside this pilot.'],
 SLAUGHTER:['Binds the one real activated legacy created by the paid spell, native identity902, and invokes the actual callback through ordinary activation. No synthetic grant or source substitution. Late-entering objects are a later fixture delta.'],
 TRIDENT:['Uses the actual native Equipment provider and its attached same-controller host. Cross-controller attachment routing remains outside this pilot.']}

def label(cid,mode,seat):return f'{PREFIX}_{cid}_{mode}_{seat}'

class Board(BaseBoard):
    def emit(self,op,*args,**kwargs):
        if op=='untap_step':kwargs.pop('value',None) # canonical inert tuple value is zero
        return super().emit(op,*args,**kwargs)

    def build(self):
        p,q,c,m=self.owner,self.foe,self.id,self.mode
        self.loyalty={};self.pressure=0;self.unleashed=False
        self.add('ally',BEAR if c==SARKHAN and m=='sac_own' and p==1 else GIANT if c==TRIDENT else WURM,p)
        self.add('enemy',GIANT if c==TRIDENT else BEAR if c==FLAILER else WURM,q)
        self.add('land',FOREST,q)
        if m in ('foreign_grown','power_changes','source_removed'):self.add('growth',GROW,p,HAND)
        if m in ('source_removed','target_removed','host_removed'):self.add('bounce',BOUNCE,q,HAND)
        if m in ('tapped','short_charge','tapped_add'):self.add('tap_spell',TWIDDLE,q,HAND)
        if m in ('walker','dragon_walker'):self.add('walker',WALKER,q,HAND)
        if c==BELCHER:
            names=[] if m=='empty' else [GIANT,GOBLIN] if m=='no_land' else [FOREST,ISLAND] if m=='first_land' else [GIANT,GOBLIN,MOUNTAIN if m=='mountain' else BLOOD if m=='nonbasic_mountain' else FOREST,ISLAND]
            for i,n in enumerate(names):self.add(f'deck_{i}',n,p,LIBRARY)
        if c==MINE and p==1 and m not in ('zero','short_charge'):
            # Honest original owner/controller0. Actor1 receives the actually
            # charged permanent through Donate and owns no invented counters.
            self.cards['source'][1]=0;self.owners['source']=0
            self.setup=[(r,0 if r=='source' else s,z,i,f) for r,s,z,i,f in self.setup]
            self.active=0;self.add('donate',DONATE,0,HAND)
        if c==SARKHAN:
            if m in ('reveal_four','reveal_zero'):self.add('top',GIANT if m=='reveal_four' else FOREST,p,LIBRARY)
            if m=='sac_own':self.add('sacrifice',MYR,p)
            if m.startswith('dragon_'):
                self.add('dragon_0',DRAGON,p);self.add('foreign_dragon',DRAGON,q)
                if m=='dragon_two':self.add('dragon_1',DRAGON,p)
        if c==TRIDENT and m=='fresh_host':
            self.cards['ally'][2]=HAND;self.setup=[(r,s,HAND if r=='ally' else z,i,f) for r,s,z,i,f in self.setup]
        if c==SLAUGHTER:
            # Global availability is distinct from damage-target eligibility.
            # Negative controls contain no eligible own colorless provider.
            if m not in ('colored_illegal','foreign_illegal'):
                self.add('golem',GOLEM,p,HAND if m=='fresh_provider' else FIELD)
                if m!='fresh_provider':self.add('devoid',DEVOID,p)
            if m!='colored_illegal':self.add('foreign_golem',GOLEM,q)

    def state(self,stack=0):
        cut=len(self.steps);super().state();s=self.steps[cut]
        self.steps[cut]=tuple(s[:5])+(stack,)+tuple(s[6:])
        if self.id==MINE and self.cards['source'][2]==FIELD:self.emit('assert_counter','source',prop='pressure',value=self.pressure)
        if self.id==FLAILER and self.cards['source'][2]==FIELD:self.at('source','plus1_counters',int(self.unleashed))

    def resolve(self,unused=0):
        self.emit('resolve');self.emit('refresh');self.emit('assert_unused_choices',value=unused);self.emit('assert_stack')

    def cleanup(self):
        self.emit('cleanup');self.emit('refresh');self.clear_damage()
        for ref,(name,_,zone) in self.cards.items():
            if zone!=FIELD or 'Creature' not in self.oracle[name]['type_line']:continue
            if ref=='token':self.entities[ref].update(power=5,toughness=5)
            else:
                bonus=int(self.unleashed) if ref=='source' and self.id==FLAILER else 0
                self.entities[ref].update(power=int(self.oracle[name]['power'])+bonus,toughness=int(self.oracle[name]['toughness'])+bonus)
        self.state()

    def start(self):
        self.active=self.cards['source'][1]
        self.emit('turn',player=self.active);self.emit('present_ai_dialogs',value=1)
        self.fund(0,ZERO);self.fund(1,ZERO)
        if self.id==SLAUGHTER and self.mode=='fresh_provider':self.cast('golem')
        if self.id==FLAILER:
            self.unleashed=self.mode in ('counter','unleash_blocks','walker')
            self.emit('choose_dialog',player=self.owner,value=0 if self.unleashed else 1)
        self.cast('source')
        if self.id==FLAILER and self.unleashed:
            self.entities['source']['power']+=1;self.entities['source']['toughness']+=1
        if self.id==SARKHAN:self.loyalty['source']=7
        if self.mode in ('walker','dragon_walker'):self.cast('walker')
        if self.id==TRIDENT and self.mode=='fresh_host':self.cast('ally')
        if self.id==SLAUGHTER:
            for ref in ('golem','devoid'):
                if ref in self.cards:self.emit('assert_matching_permanents',player=self.owner,index=self.rows[self.cards[ref][0]]['csvid'],prop='color',value=0)
            self.emit('bind_internal_effect','grant',player=self.owner,value=902)
        self.state()

    def act(self,target=None,*,pool=ZERO,x=None,mode=None,taps=True,sacrifice=False,ref='source',mode_auto=False,loyalty=None):
        p=self.cards[ref][1] if ref in self.cards else self.owner
        self.fund(p,pool);self.emit('require_can_activate',ref,value=1)
        if mode:self.emit('choose_activation_mode',ref,prop=mode,player=p,value=int(mode_auto))
        if x is not None:self.emit('choose_x',player=p,value=x)
        self.choose(target,p);self.emit('activate',ref,value=1)
        if mode:self.emit('require_activation_mode',value=1)
        self.pools[p]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1)
        if ref in self.entities and taps:self.entities[ref]['tapped']=1
        if loyalty is not None:self.loyalty[ref]+=loyalty
        if sacrifice:self.move(ref,GRAVE)

    def growth(self,ref):
        self.cast('growth',ref);self.entities[ref]['power']+=3;self.entities[ref]['toughness']+=3

    def bounce_pending(self,ref):
        self.cast('bounce',ref,resolve=False);self.emit('assert_stack',value=2)
        self.resolve();self.move('bounce',GRAVE);self.move(ref,HAND)

    def hunter(self):
        m,p=self.mode,self.owner
        if m=='fresh':
            self.fund(p,(0,1,0,0,0,0));self.emit('require_can_activate','source',value=0);self.state();return
        self.age()
        if m=='tapped':
            self.tap_source();self.fund(p,(0,1,0,0,0,0));self.emit('require_can_activate','source',value=0);self.state();return
        if m in ('foreign_grown','source_removed'):self.growth('source')
        target='ally' if m=='own_base' else 'enemy'
        power=self.entities['source']['power'];self.act(target,pool=(0,1,0,0,0,0))
        if m=='power_changes':
            self.cast('growth','source',resolve=False);self.emit('assert_stack',value=2)
            self.resolve();self.move('growth',GRAVE);self.entities['source']['power']+=3;self.entities['source']['toughness']+=3;power+=3
        elif m=='source_removed':self.bounce_pending('source')
        elif m=='target_removed':self.bounce_pending(target);self.state();self.cleanup();return
        else:self.resolve()
        self.entities[target]['tapped']=1;self.hit(target,power);self.state();self.cleanup()

    def banshee(self):
        m,p,q=self.mode,self.owner,self.foe
        if m=='fresh':self.fund(p,(5,0,0,0,0,0));self.emit('require_can_activate','source',value=0);self.state();return
        self.age();x={'x_zero':0,'x_one':1,'x_even':4,'x_odd':5,'self':5,'walker':5}[m]
        target=p if m=='self' else 'walker' if m=='walker' else 'enemy' if m=='x_even' else q
        self.act(target,pool=(x,0,0,0,0,0),x=x);self.resolve()
        self.hit(target,x//2);self.hit(p,(x+1)//2);self.state();self.cleanup()

    def belcher(self):
        m,p=self.mode,self.owner
        target='enemy' if m=='target_removed' else self.foe
        self.act(target,pool=(3,0,0,0,0,0))
        if m=='target_removed':self.bounce_pending(target);self.state();return
        refs=[r for r,(_,s,z) in self.cards.items() if s==p and z==LIBRARY]
        if not refs:self.resolve();self.state();return
        n=0 if m=='first_land' else 2
        if m!='no_land':self.emit('choose_zone',player=0,value=-1) # actual reveal display
        if n:
            self.emit('choose_zone_card',player=p,value=self.rows[GIANT]['csvid'])
            # Correct two-card no-land ordering auto-places its final card.
            # This extra legal probe remains unused on that correct path.
            self.emit('choose_zone_card',player=p,value=self.rows[GOBLIN]['csvid'])
        self.resolve(unused=int(m=='no_land'))
        self.hit(target,n*(2 if m in ('mountain','nonbasic_mountain') else 1))
        revealed=len(refs) if m=='no_land' else n+1
        expected=refs[revealed:]+refs[:revealed]
        for i,r in enumerate(expected):self.emit('assert_zone_card',player=p,zone=LIBRARY,index=i,value=self.rows[self.cards[r][0]]['csvid'])
        self.state();self.cleanup()

    def flailer(self):
        m,p,q=self.mode,self.owner,self.foe
        if m in ('normal_blocks','unleash_blocks'):
            self.advance();self.begin('enemy');self.emit('begin_blockers')
            can=not self.unleashed;self.emit('block','source',other='enemy',value=int(can))
            self.complete(damage=0 if can else 2)
            if can:self.hit('source',2);self.hit('enemy',3)
            self.state();self.cleanup();return
        if m=='short_mana':self.fund(p,(1,1,0,0,1,0));self.emit('require_can_activate','source',value=0);self.state();return
        if m=='power_changes':self.growth('source')
        power=self.entities['source']['power'];target='walker' if m=='walker' else q
        self.act(target,pool=(2,1,0,0,1,0),taps=False,sacrifice=True);self.resolve();self.hit(target,power);self.state();self.cleanup()

    def transfer_mine(self):
        if self.owner==0:return
        if self.active!=0:self.advance()
        self.fund(0,(2,0,1,0,0,0));self.emit('choose_player',player=0,value=1);self.emit('choose_target','source',player=0)
        self.emit('cast','donate',value=1);self.pools[0]=list(ZERO);self.observe_mana();self.resolve();self.move('donate',GRAVE)
        self.cards['source'][1]=1;self.emit('bind_permanent_copy','source',player=1,value=MINE,index=0)
        self.state()

    def mine(self):
        m,p=self.mode,self.owner
        if m=='short_charge':
            self.tap_source();self.fund(p,(3,0,0,0,0,0));self.emit('require_can_activate','source',value=0);self.state();return
        amount=0 if m=='zero' else 2 if m in ('two','replay') else 1
        if m=='tapped_add':self.tap_source()
        if m=='offturn_charge':self.advance()
        for i in range(amount):
            tapped=self.entities['source']['tapped']
            self.act(pool=(4,0,0,0,0,0),mode='Add a pressure counter',taps=False,mode_auto=True)
            self.resolve();self.pressure+=1;self.at('source','tapped',tapped);self.state()
        if amount:self.transfer_mine()
        if self.entities['source']['tapped']:
            while True:
                self.untap()
                if self.active==self.cards['source'][1]:break
            self.entities['source']['tapped']=0
        if m=='replay':self.emit('capture');cut=len(self.steps)
        self.act(self.foe,taps=True,sacrifice=True);self.resolve();self.hit(self.foe,self.pressure);self.state();self.cleanup()
        if m=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

    def dragon_token(self,seat):
        ref='token';self.cards[ref]=[TOKEN,seat,FIELD];self.owners[ref]=seat
        self.entities[ref]=dict(power=5,toughness=5,tapped=0,sick=1)
        cid=self.rows[TOKEN]['csvid'];self.emit('bind_permanent_copy',ref,player=seat,value=cid,index=0)
        for prop,n in [('token',1),('color',16),('subtype_Dragon',1)]:self.emit('assert_matching_permanents',player=seat,index=cid,prop=prop,value=n)

    def sarkhan(self):
        m,p,q=self.mode,self.owner,self.foe
        reveal=m in ('reveal_four','reveal_zero','empty');sac=m.startswith('sac_')
        target='sacrifice' if m=='sac_own' else 'enemy' if sac else 'walker' if m=='dragon_walker' else q
        self.act(None if reveal else target,mode='Reveal & damage Sarkhan' if reveal else 'Impose sacrifice' if sac else 'Dragon Power',taps=False,
                 loyalty=0 if reveal else -2 if sac else -4)
        if reveal and m!='empty':self.emit('choose_zone',player=q,value=-1)
        self.resolve()
        if reveal and m!='empty':self.move('top',HAND);self.loyalty['source']-=4 if m=='reveal_four' else 0
        elif sac:
            seat=self.cards[target][1];self.move(target,GRAVE);self.dragon_token(seat)
        elif not reveal:self.hit(target,10 if m=='dragon_two' else 5)
        self.state();self.emit('require_can_activate','source',value=0)
        if sac:
            if self.active!=self.cards['token'][1]:self.advance()
            else:self.advance();self.advance()
            self.begin('token');self.emit('begin_blockers')
            blocker='enemy' if self.cards['token'][1]==p else 'ally'
            self.emit('block',blocker,other='token',value=0);self.complete(damage=5);self.state()
        self.cleanup()

    def equip(self):
        self.act('ally',pool=(4,0,0,0,0,0),mode='Equip',taps=False);self.resolve();self.state()

    def trident(self):
        m,p,q=self.mode,self.owner,self.foe
        if m=='offturn_equip':
            self.advance();self.fund(p,(4,0,0,0,0,0));self.emit('require_can_activate','source',value=0);self.state();return
        self.equip()
        if m=='fresh_host':self.emit('require_can_activate','source',value=0);self.state();return
        if m=='first_strike':
            self.begin('ally');self.emit('begin_blockers');self.emit('block','enemy',other='ally',value=1)
            self.complete();self.hit('enemy',3);self.at('ally','damage',0);self.state();self.cleanup();return
        target='walker' if m=='walker' else q;power=self.entities['ally']['power']
        self.act(target,mode='Tap, unattach and damage target',taps=False);self.entities['ally']['tapped']=1
        self.emit('require_can_activate','source',value=0) # detached and cannot afford equip
        if m=='power_changes':
            self.cast('growth','ally',resolve=False);self.resolve();self.move('growth',GRAVE)
            self.entities['ally']['power']+=3;self.entities['ally']['toughness']+=3;power+=3
        elif m=='host_removed':self.bounce_pending('ally')
        else:self.resolve()
        self.hit(target,power);self.state();self.cleanup()

    def slaughter(self):
        m,p=self.mode,self.owner
        if m=='fresh_provider':self.emit('require_can_activate','grant',value=0);self.state();return
        if m in ('colored_illegal','foreign_illegal'):
            self.emit('require_can_activate','grant',value=0);self.state();return
        if m=='expiry':
            self.cleanup();self.emit('require_can_activate','grant',value=0);self.state();return
        provider='devoid' if m=='own_devoid' else 'golem';power=self.entities[provider]['power']
        if m=='replay':self.emit('capture');cut=len(self.steps)
        self.emit('require_can_activate','grant',value=1);self.emit('choose_target',provider,player=p);self.emit('choose_target','enemy',player=p)
        self.emit('activate','grant',value=1);self.entities[provider]['tapped']=1;self.emit('assert_stack',value=1)
        if m=='power_changes':
            self.cast('growth',provider,resolve=False);self.resolve();self.move('growth',GRAVE)
            self.entities[provider]['power']+=3;self.entities[provider]['toughness']+=3;power+=3
        else:self.resolve()
        self.hit('enemy',power);self.state();self.cleanup()
        if m=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

    def run(self):
        self.start()
        {HUNTER:self.hunter,BANSHEE:self.banshee,BELCHER:self.belcher,FLAILER:self.flailer,MINE:self.mine,SARKHAN:self.sarkhan,TRIDENT:self.trident,SLAUGHTER:self.slaughter}[self.id]()

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def classify(record,cid):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(record,pin['oracle']) or pin['registry']['csvid']!=cid or cid not in MODES or record.get('layout')!='normal' or record.get('card_faces') or record.get('selected_face'):raise ValueError('whole pinned normal variable-damage primary required')
    return dict(csvid=cid,mana_cost=record['mana_cost'])
def variants(shape):return [f'{m}_{s}' for m in MODES[shape['csvid']] for s in (0,1)]

def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses','native_effects'} or set(p['witnesses'])!=WITNESSES or {r['registry']['csvid'] for r in p['sources'].values()}!=set(MODES):raise ValueError('complete independent identity ledger required')
    for group in ('sources','witnesses'):
        for name,pin in p[group].items():
            if not exact(oracle.get(name),pin['oracle']) or not exact(rows.get(name),pin['registry']):raise ValueError('changed whole record or registry: '+name)
            if group=='sources':classify(oracle[name],rows[name]['csvid'])
    if not any(r['csvid']==902 and r['handler']=='manalinkeh_legacy_effect_activated' for r in p['native_effects']['activated_legacy_rows']):raise ValueError('actual native activated legacy identity required')

def spec(declaration,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin:raise ValueError('pinned source required')
    shape=classify(record,pin['registry']['csvid'])
    if declaration.get('family')!=FAMILY or declaration.get('version')!=2 or type(declaration['version']) is not int or declaration.get('oracle_text')!=record['oracle_text'] or declaration.get('params')!=shape:raise ValueError('exact whole Oracle declaration required')
    chosen=declaration.get('variants')
    if type(chosen) is not list or not chosen or len(set(chosen))!=len(chosen) or set(chosen)-set(variants(shape)):raise ValueError('distinct supported scenarios required')
    return dict(shape,family=FAMILY)

ZONES=('hand','battlefield','library','graveyard','exile')
INDEXED={'probe_activation_target','bind_permanent_copy','assert_zone_multiplicity','assert_zone_card','assert_matching_permanents'}
SEATED=INDEXED|{'set_mana','assert_mana','set_life','assert_life','turn','untap_step','choose_target','choose_player','choose_dialog','choose_zone','choose_zone_card','choose_x','bind_internal_effect','assert_zone'}
VALUED=INDEXED|{'set_mana','assert_mana','set_life','assert_life','turn','choose_player','choose_dialog','choose_zone','choose_zone_card','choose_x',
    'bind_internal_effect','assert_zone','assert_stack','assert_card','assert_counter','assert_unused_choices','require_can_activate','activate','cast','attack','block','present_ai_dialogs','require_activation_mode'}

def operation(s):
    op,ref,other,prop,p,v,z,index,color=s;d={'op':op}
    if ref:d['ref']=ref
    if other:d['other']=other
    if prop:d['mode_label' if op=='choose_activation_mode' else 'counter_kind' if op=='assert_counter' else 'property']=prop
    if op=='choose_activation_mode':d.update(player=p,fallback_color=color,allow_auto_nonmana=bool(v))
    if op in SEATED:d['player']=p
    if op in VALUED:d['value']=v
    if op in INDEXED:d['index']=index
    if op in ('assert_zone','assert_zone_multiplicity','assert_zone_card'):d['zone']=ZONES[z]
    if op in ('assert_mana','set_mana'):d['color']=color
    return d

def expand(name,cid,declaration,shape,selected,rows,oracle):
    spec(declaration,oracle[name]);validate_witnesses(oracle,rows)
    result=[];names={rows[n]['csvid']:n for n in WITNESSES|{name}}
    for variant in selected:
        mode,seat=variant.rsplit('_',1);b=Board(rows[name],mode,int(seat),rows,oracle);b.run()
        result.append(dict(name=label(cid,mode,seat),card=name,fixture='empty_main',seed=SEED,
            setup=[dict(ref=r,name=names[c],player=p,zone=ZONES[z]) for r,p,z,c,_ in b.setup],steps=[operation(s) for s in b.steps],
            _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=GAPS[cid])))
    return result

# Appended privately to the exact calibrated module. The first eight branches
# retain their unchanged implementation and data; new cards share paid models.
PILOT_IDS=frozenset(MODES)
PilotBoard=Board
def fixed_mana_value(record):
    cost=record.get('mana_cost','');tokens=cost.replace('}','').split('{')[1:]
    assert all(t.isdigit() or t in ('W','U','B','R','G','C') for t in tokens)
    return sum(int(t) if t.isdigit() else 1 for t in tokens)
ASHLING,BENBEN,FIERY,SUPPLICANT,TINKER,HIDETSUGU,ARCHERS,KIKU,KILNMOUTH=9063,7163,9784,1935,2493,7482,9186,7277,6405
PYROMANCY,SHRINE,ELDER,GOBLINSHOT,TIBALT,TRACKER,SLING,VEIN,HERETIC,YETI=4040,11680,11367,6792,12488,380,2643,10093,4081,1996
RECIPROCAL={TRACKER,YETI,VEIN}
SPIKESHOTS={ELDER,GOBLINSHOT}
MODES.update({
 ASHLING:('one','two','third','split_turn','replay'),
 BENBEN:('zero','mixed_mountains','idle_illegal','target_removed','replay'),
 FIERY:('zero_red','one_red','two_red','target_removed','walker','replay'),
 SUPPLICANT:('red_odd','white_even','wrong_color','target_removed','walker','replay'),
 TINKER:('zero_value','large_value','indestructible','nonartifact','target_removed','replay'),
 HIDETSUGU:('even','odd','asymmetric','fresh','replay'),
 ARCHERS:('self_only','own_elves','foreign_elves','nonflying','power_changes','replay'),
 KIKU:('foreign','own','power_changes','target_removed','fresh','replay'),
 KILNMOUTH:('zero','one_dragon','two_dragons','wrong_subtype','flying','replay'),
 PYROMANCY:('zero_value','four_value','empty_hand','target_removed','walker','replay'),
 SHRINE:('zero','own_upkeep','foe_upkeep','own_red','foe_red','own_nonred','replay'),
 ELDER:('player','creature','power_changes','target_removed','fresh','replay'),
 GOBLINSHOT:('player','creature','power_changes','target_removed','fresh','replay'),
 TIBALT:('draw_discard','hand_damage','mass_control','replay'),
 TRACKER:('small','large','power_changes','target_removed','fresh','replay'),
 YETI:('small','large','power_changes','target_removed','fresh','replay'),
 VEIN:('small','large','power_changes','target_removed','fresh','flying','replay'),
 HERETIC:('zero_value','large_value','indestructible','nonartifact','target_removed','replay'),
 SLING:('attacker','blocker','idle_illegal','nonflying','short_mana','replay')})
FILES.update({ASHLING:'lorwyn',BENBEN:'champions_of_kamigawa',FIERY:'eventide',SUPPLICANT:'ice_age',
 TINKER:'mirage',HIDETSUGU:'betrayers_of_kamigawa',ARCHERS:'lorwyn',KIKU:'champions_of_kamigawa',
 KILNMOUTH:'legions',PYROMANCY:'urza_legacy',SHRINE:'new_phyrexia',ELDER:'scars_of_mirrodin',
 GOBLINSHOT:'mirrodin',TIBALT:'avacyn_restored',TRACKER:'the_dark',SLING:'mirage',VEIN:'shards_of_alara',HERETIC:'urza_legacy',YETI:'ice_age'})
ELF,RELIC,CITADEL,WHITE,SHOCK='Llanowar Elves','Darksteel Relic','Darksteel Citadel','Silvercoat Lion','Shock'
WITNESSES.update({ELF,RELIC,CITADEL,WHITE,SHOCK,'Badlands'})
for _cid in set(MODES)-PILOT_IDS:
    GAPS[_cid]=['Finite printed-power, mana-value, life or counter values; actual paid source and activations. Two-seat controller semantics only. No fabricated counter, targeting or priority state.']
GAPS[KILNMOUTH]+=['Human uses offered Auto reveal and AI uses native automatic reveal; declining individual legal Dragon cards in Manual mode remains outside this bounded matrix.']
GAPS[TIBALT]+=['Draw/random discard uses a singleton real hand for deterministic identity; multi-card random sampling remains outside scope. Actual four +1 activations acquire ultimate loyalty without setters.']
GAPS[SLING]+=['Both attacking and blocking Flying recipients are real combat participants. No manufactured attack/block flags.']
GAPS[SHRINE]+=['Actual announce_spell dispatch establishes own red versus opposing red and own nonred cast triggers; no synthetic charge counters.']
GAPS[ASHLING]+=['Paid activations resolve individually; a one-then-two sequence on different turns distinguishes resolution count from total counters. Queued multiple pending activations are not represented.']

class Board(PilotBoard):
    def add(self,ref,name,p,z=FIELD,*,borrowed=False):
        if name!='Jagged-Scar Archers':return super().add(ref,name,p,z,borrowed=borrowed)
        # Printed */* is not an integer base stat; derive its actual Elf CDA.
        assert ref not in self.cards
        self.setup.append((ref,p,z,self.rows[name]['csvid'],0));self.cards[ref]=[name,p,z];self.owners[ref]=p
        self.entities[ref]=dict(power=1,toughness=1,tapped=0,sick=0)

    def build(self):
        if self.id in PILOT_IDS:return super().build()
        p,q,c,m=self.owner,self.foe,self.id,self.mode
        self.loyalty={};self.pressure=0;self.unleashed=False;self.pc={};self.charge=0
        if c not in (FIERY,PYROMANCY):self.add('ally',WURM,p)
        enemy=BEAR if c in RECIPROCAL and m in ('small','replay') else DRAGON if c in (ARCHERS,SLING) and m!='nonflying' else WURM
        self.add('enemy',enemy,q);self.add('land',FOREST,q)
        if m=='power_changes':self.add('growth',GROW,p,HAND)
        if m in ('target_removed','source_removed'):self.add('bounce',BOUNCE,q,HAND)
        if c in (TINKER,HERETIC):self.add('artifact',RELIC if m=='zero_value' else CITADEL if m=='indestructible' else GOLEM,q)
        if c in (FIERY,SUPPLICANT):
            fodder=GOLEM if c==FIERY and m=='zero_red' else DRAGON if c==FIERY and m=='two_red' else WHITE if m=='white_even' else GIANT
            if m!='wrong_color':self.add('fodder',fodder,p)
        if c==PYROMANCY and m!='empty_hand':self.add('discard',FOREST if m=='zero_value' else GIANT,p,HAND)
        if c==ARCHERS:
            if m in ('own_elves','power_changes'):self.add('elf',ELF,p)
            if m=='foreign_elves':self.add('foreign_elf',ELF,q)
        if c==KILNMOUTH:
            if m in ('one_dragon','two_dragons','replay'):self.add('dragon_hand0',DRAGON,p,HAND)
            if m=='two_dragons':self.add('dragon_hand1',DRAGON,p,HAND)
            if m=='wrong_subtype':self.add('wrong_hand',BEAR,p,HAND)
        if c==BENBEN and m in ('mixed_mountains','replay'):
            self.add('mountain',MOUNTAIN,p);self.add('nonbasic_mountain','Badlands',p);self.add('other_land',FOREST,p)
            self.add('foreign_mountain',MOUNTAIN,q)
            self.add('tap_spell',TWIDDLE,p,HAND)
        if c==SLING:self.add('cost_creature',WURM,p)
        if c==SHRINE and m in ('own_red','foe_red','own_nonred','replay'):
            who=q if m=='foe_red' else p
            self.add('rider_spell',GROW if m=='own_nonred' else SHOCK,who,HAND)
        if c==TIBALT:
            for i in range(5):self.add(f'top_{i}',FOREST,p,LIBRARY)
            self.add('hand_foe0',FOREST,q,HAND);self.add('hand_foe1',ISLAND,q,HAND)
            self.add('hand_foe2',MOUNTAIN,q,HAND)
            if m=='mass_control':self.add('fresh_enemy',BEAR,q,HAND)
        if m=='walker':self.add('walker',WALKER,q,HAND)

    def source_power(self):
        if self.id==ARCHERS:
            return sum('Elf' in self.oracle[n]['type_line'] and p==self.owner and z==FIELD for n,p,z in self.cards.values())+getattr(self,'archer_boost',0)
        return int(self.oracle[self.name]['power'])+self.pc.get('source',0)

    def state(self,stack=0):
        if self.id not in PILOT_IDS and self.id==ARCHERS and self.cards['source'][2]==FIELD:
            self.entities['source'].update(power=self.source_power(),toughness=self.source_power())
        super().state(stack)
        if self.id not in PILOT_IDS and self.cards['source'][2]==FIELD:
            if 'Creature' in self.oracle[self.name]['type_line']:self.at('source','plus1_counters',self.pc.get('source',0))
            if self.id==SHRINE:self.emit('assert_counter','source',prop='charge',value=self.charge)

    def cleanup(self):
        if self.id in PILOT_IDS:return super().cleanup()
        self.emit('cleanup');self.emit('refresh');self.clear_damage()
        self.archer_boost=0
        for ref,e in self.entities.items():
            if self.cards[ref][2]!=FIELD or 'power' not in e:continue
            n=self.cards[ref][0];power=self.source_power() if ref=='source' else int(self.oracle[n]['power'])
            tough=power if self.id==ARCHERS and ref=='source' else int(self.oracle[n]['toughness'])+self.pc.get(ref,0)
            e.update(power=power,toughness=tough)
        self.state()

    def hit(self,target,n):
        # Damage marked below lethal survives until actual cleanup. Indestructible
        # artifact land is handled separately in artifact destruction scenarios.
        return super().hit(target,n)

    def start_new(self):
        self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1)
        self.fund(0,ZERO);self.fund(1,ZERO)
        if self.id==KILNMOUTH:
            self.cast('source',resolve=False)
            if self.owner==0:self.emit('choose_dialog',player=0,value=0) # actual Auto reveal
            amount=3*sum(r.startswith('dragon_hand') for r in self.cards)
            if amount:self.emit('choose_zone',player=0,value=-1) # actual reveal display for either actor
            self.resolve();self.move('source',FIELD);self.entities['source']['sick']=1
            self.pc['source']=amount;self.entities['source']['power']+=amount;self.entities['source']['toughness']+=amount
        else:self.cast('source')
        if self.mode=='walker':self.cast('walker')
        self.state()

    def age_new(self):
        if 'Creature' in self.oracle[self.name]['type_line'] and self.mode!='fresh':self.age()

    def damage_power(self):
        c,m,p=self.id,self.mode,self.owner
        pool=(1,0,0,0,2,0) if c==ELDER else (0,0,0,0,1,0)
        taps=c!=ELDER
        if m=='fresh' and taps:
            self.fund(p,pool);self.emit('require_can_activate','source',value=0);self.state();return
        target=self.foe if m in ('player','fresh','replay') else 'enemy'
        power=self.entities['source']['power'];self.act(target,pool=pool,taps=taps)
        if m=='power_changes':
            self.cast('growth','source',resolve=False);self.resolve();self.move('growth',GRAVE)
            self.entities['source']['power']+=3;self.entities['source']['toughness']+=3;power+=3
        elif m=='target_removed':self.bounce_pending(target);self.state();return
        else:self.resolve()
        self.hit(target,power);self.state();self.cleanup()

    def reciprocal(self):
        c,m,p=self.id,self.mode,self.owner
        pool=(0,0,0,2,0,0) if c==TRACKER else (0,0,0,0,1,0) if c==VEIN else ZERO
        if m=='fresh':self.fund(p,pool);self.emit('require_can_activate','source',value=0);self.state();return
        if m=='flying':self.flying_control();return
        self.act('enemy',pool=pool)
        if m=='power_changes':
            self.cast('growth','source',resolve=False);self.resolve();self.move('growth',GRAVE)
            self.entities['source']['power']+=3;self.entities['source']['toughness']+=3
        elif m=='target_removed':self.bounce_pending('enemy');self.state();return
        else:self.resolve()
        power=self.entities['source']['power'];other=self.entities['enemy']['power']
        self.hit('enemy',power);self.hit('source',other)
        if c==VEIN and self.cards['source'][2]==FIELD and self.cards['enemy'][2]==GRAVE:
            self.pc['source']=1;self.entities['source']['power']+=1;self.entities['source']['toughness']+=1
        self.state();self.cleanup()

    def kiku(self):
        p,m=self.owner,self.mode;pool=(2,2,0,0,0,0)
        if m=='fresh':self.fund(p,pool);self.emit('require_can_activate','source',value=0);self.state();return
        target='ally' if m=='own' else 'enemy';self.act(target,pool=pool)
        if m=='power_changes':
            self.cast('growth',target,resolve=False);self.resolve();self.move('growth',GRAVE)
            self.entities[target]['power']+=3;self.entities[target]['toughness']+=3
        elif m=='target_removed':self.bounce_pending(target);self.state();return
        else:self.resolve()
        self.hit(target,self.entities[target]['power']);self.state();self.cleanup()

    def artifact_damage(self):
        c,m,p=self.id,self.mode,self.owner
        pool=(1,0,0,0,1,0) if c==HERETIC else (0,0,0,0,1,0)
        if m=='nonartifact':self.fund(p,pool);self.probe('enemy',0);self.state();return
        self.act('artifact',pool=pool)
        if m=='target_removed':self.bounce_pending('artifact');self.state();return
        self.resolve();mv=fixed_mana_value(self.oracle[self.cards['artifact'][0]])
        if 'Indestructible' not in self.oracle[self.cards['artifact'][0]]['keywords']:self.move('artifact',GRAVE)
        self.hit(self.foe if c==HERETIC else 'source',mv);self.state();self.cleanup()

    def sacrifice_damage(self):
        c,m,p=self.id,self.mode,self.owner
        if m=='wrong_color':self.emit('require_can_activate','source',value=0);self.state();return
        pool=(2,0,0,0,0,0) if c==FIERY else ZERO
        self.fund(p,pool);self.emit('require_can_activate','source',value=1)
        if p==0:self.emit('choose_target','fodder',player=p)
        target='walker' if m=='walker' else self.foe
        if m=='target_removed':target='enemy'
        self.choose(target,p);self.emit('activate','source',value=1);self.pools[p]=list(ZERO)
        n=self.cards['fodder'][0];power=self.entities['fodder']['power'];self.move('fodder',GRAVE)
        if c==SUPPLICANT:self.entities['source']['tapped']=1
        self.emit('assert_stack',value=1);self.observe_mana()
        if m=='target_removed':self.bounce_pending(target);self.state();return
        self.resolve();amount=self.oracle[n]['mana_cost'].count('{R}') if c==FIERY else power//2
        self.hit(target,amount);self.state();self.cleanup()

    def hidetsugu(self):
        m,p=self.mode,self.owner
        if m=='fresh':self.emit('require_can_activate','source',value=0);self.state();return
        values=(19,15) if m=='odd' else (7,20) if m=='asymmetric' else (20,20)
        for seat,value in zip((p,self.foe),values):self.emit('set_life',player=seat,value=value);self.life[seat]=value
        self.act();self.resolve()
        for seat in (0,1):self.hit(seat,self.life[seat]//2)
        self.state();self.cleanup()

    def archers(self):
        if self.mode=='nonflying':self.probe('ally',0);self.state();return
        self.act('enemy');amount=self.source_power()
        if self.mode=='power_changes':
            self.cast('growth','source',resolve=False);self.resolve();self.move('growth',GRAVE)
            self.entities['source']['power']+=3;self.entities['source']['toughness']+=3;amount+=3
            # CDA is +3/+3 while Growth remains active; state keeps that receipt.
            self.archer_boost=3
        else:self.resolve()
        self.hit('enemy',amount);self.state();self.cleanup()

    def flying_control(self):
        self.begin('source');self.emit('begin_blockers');self.emit('block','enemy',other='source',value=0)
        power=self.entities['source']['power'];self.complete(damage=power);self.state();self.cleanup()

    def kiln(self):
        if self.mode=='flying':self.flying_control();return
        self.act(self.foe);self.resolve();self.hit(self.foe,self.pc.get('source',0));self.state();self.cleanup()

    def pyromancy(self):
        p,m=self.owner,self.mode;pool=(3,0,0,0,0,0)
        if m=='empty_hand':self.fund(p,pool);self.emit('require_can_activate','source',value=0);self.state();return
        target='walker' if m=='walker' else 'enemy' if m=='target_removed' else self.foe
        self.act(target,pool=pool,taps=False);amount=fixed_mana_value(self.oracle[self.cards['discard'][0]]);self.move('discard',GRAVE)
        if m=='target_removed':self.bounce_pending(target);self.state();return
        self.resolve();self.hit(target,amount);self.state();self.cleanup()

    def shrine(self):
        p,m=self.owner,self.mode
        if m in ('own_upkeep','foe_upkeep'):
            self.advance()
            if m=='own_upkeep':self.advance()
            self.emit('untap_step',player=self.active);self.emit('upkeep_step',player=self.active);self.emit('refresh')
            if m=='own_upkeep':self.charge+=1
            self.emit('turn',player=self.active,value=0)
        elif m in ('own_red','foe_red','own_nonred','replay'):
            ref='rider_spell';name,actor,_=self.cards[ref];self.fund(actor,cost_from_oracle(self.oracle[name]))
            self.choose('ally' if m=='own_nonred' else self.foe,actor);self.emit('cast',ref,value=1);self.pools[actor]=list(ZERO)
            self.emit('announce_spell',ref);self.resolve();self.move(ref,GRAVE)
            if m=='own_nonred':self.entities['ally']['power']+=3;self.entities['ally']['toughness']+=3
            else:self.hit(self.foe,2)
            if m in ('own_red','replay'):self.charge+=1
        self.state();self.act(self.foe,pool=(3,0,0,0,0,0),sacrifice=True);self.resolve();self.hit(self.foe,self.charge);self.state();self.cleanup()

    def ashling(self):
        count=1 if self.mode=='one' else 2 if self.mode=='two' else 3
        for i in range(count):
            if self.mode=='split_turn' and i==1:self.age()
            self.act(pool=(1,0,0,0,1,0),taps=False);self.resolve();self.pc['source']=self.pc.get('source',0)+1
            self.entities['source']['power']+=1;self.entities['source']['toughness']+=1
            if i==2 and self.mode!='split_turn':
                n=self.pc['source'];self.pc['source']=0;self.entities['source'].update(power=1,toughness=1)
                for ref,(_,_,z) in list(self.cards.items()):
                    if z==FIELD and 'power' in self.entities[ref]:self.hit(ref,n)
                for seat in (0,1):self.hit(seat,n)
            self.state()
        self.cleanup()

    def benben(self):
        m,p=self.mode,self.owner
        if m=='idle_illegal':self.emit('require_can_activate','source',value=0);self.state();return
        self.advance();self.begin('enemy');self.emit('begin_blockers')
        if 'mountain' in self.cards:
            # An actual tap action reduces the Oracle untapped-Mountain count.
            self.cast('tap_spell','mountain',resolve=False)
            self.emit('choose_dialog',player=p,value=0);self.resolve();self.move('tap_spell',GRAVE)
            self.entities['mountain']['tapped']=1
        self.act('enemy',pool=ZERO)
        if m=='target_removed':self.bounce_pending('enemy');self.complete();self.state();return
        self.resolve();amount=int('nonbasic_mountain' in self.cards)
        self.hit('enemy',amount);self.complete(damage=7);self.state();self.cleanup()

    def sling(self):
        p,m=self.owner,self.mode;pool=(3,0,0,0,0,0)
        if m in ('idle_illegal','nonflying'):
            if m=='nonflying':
                self.advance();self.begin('enemy');self.emit('begin_blockers');self.fund(p,pool);self.emit('require_can_activate','source',value=0)
                self.complete(damage=7)
            else:self.fund(p,pool);self.emit('require_can_activate','source',value=0);self.fund(p,ZERO)
            self.state();return
        if m=='blocker':
            self.begin('ally');self.emit('begin_blockers');self.emit('block','enemy',other='ally',value=1);self.emit('advance_combat')
        else:self.advance();self.begin('enemy');self.emit('begin_blockers')
        self.fund(p,(2,0,0,0,0,0) if m=='short_mana' else pool)
        if m=='short_mana':
            self.emit('require_can_activate','source',value=0);self.fund(p,ZERO);self.complete(damage=5);self.state();return
        self.emit('require_can_activate','source',value=1)
        self.emit('choose_target','cost_creature',player=p);self.emit('choose_target','enemy',player=p);self.emit('activate','source',value=1)
        self.pools[p]=list(ZERO);self.entities['source']['tapped']=1;self.entities['cost_creature']['tapped']=1;self.emit('assert_stack',value=1)
        self.resolve();self.hit('enemy',7)
        
        if m=='blocker':self.emit('combat_damage');self.emit('end_combat')
        else:self.complete(damage=0)
        self.state();self.cleanup()

    def tibalt(self):
        p,m=self.owner,self.mode
        charges=4 if m=='mass_control' else 2 if m=='hand_damage' else 1
        for i in range(charges):
            if i:self.age()
            self.act(mode='Draw & discard',taps=False,loyalty=1);self.resolve()
            self.move(f'top_{i}',GRAVE);self.state()
        if m=='hand_damage':
            self.age() # a loyalty ability was already used on the charging turn
            self.act(self.foe,mode='Damage player',taps=False,loyalty=-4);self.move('source',GRAVE)
            self.resolve();self.hit(self.foe,3);self.state()
        elif m=='mass_control':
            self.advance();self.cast('fresh_enemy');self.advance()
            self.act(mode='Emblem',taps=False,loyalty=-6);self.move('source',GRAVE);self.resolve()
            refs=['enemy','fresh_enemy']
            for ref in refs:
                n=self.cards[ref][0];self.cards[ref][1]=p;self.entities[ref]['tapped']=0;self.entities[ref]['sick']=0
                self.emit('bind_permanent_copy',ref,player=p,value=self.rows[n]['csvid'],index=1 if ref=='enemy' else 0)
            self.begin('fresh_enemy');self.emit('begin_blockers');self.complete(damage=2);self.state()
            self.emit('cleanup');self.emit('refresh')
            for ref in refs:
                n=self.cards[ref][0];self.cards[ref][1]=self.foe;self.entities[ref]['sick']=1;self.emit('bind_permanent_copy',ref,player=self.foe,value=self.rows[n]['csvid'],index=0)
            self.clear_damage();self.state()
        self.cleanup()

    def run(self):
        if self.id in PILOT_IDS:return super().run()
        self.start_new();self.age_new()
        replay=self.mode=='replay'
        if replay:
            self.emit('capture');cut=len(self.steps)
            ledger=copy.deepcopy((self.cards,self.entities,self.life,self.pools,self.loyalty,self.pc,self.charge,self.active))
        if self.id in SPIKESHOTS:self.damage_power()
        elif self.id in RECIPROCAL:self.reciprocal()
        else:{KIKU:self.kiku,TINKER:self.artifact_damage,HERETIC:self.artifact_damage,FIERY:self.sacrifice_damage,
            SUPPLICANT:self.sacrifice_damage,HIDETSUGU:self.hidetsugu,ARCHERS:self.archers,KILNMOUTH:self.kiln,
            PYROMANCY:self.pyromancy,SHRINE:self.shrine,ASHLING:self.ashling,BENBEN:self.benben,SLING:self.sling,TIBALT:self.tibalt}[self.id]()
        if replay:
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

SEATED.add('upkeep_step')
