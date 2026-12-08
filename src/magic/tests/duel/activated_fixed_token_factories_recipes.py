"""Whole-record paid fixed-token factories; only actual engine creation."""
from collections import Counter
from functools import lru_cache
import copy
import json
from pathlib import Path
import re
from generate_cases import OPS,TOKEN_PROPERTIES
from recipes import cost_from_oracle
from activated_damage_tap_costs_recipes import Board as BaseBoard

FAMILY,PREFIX,SEED='activated_fixed_token_factories','ActivatedFixedTokenFactoriesRecipe',906
PROFILE=Path(__file__).with_name('data')/'activated_fixed_token_factories_wave9_profiles.json'
ENGINE,CASTLE,SPARK,NEST,APP,PACK=1331,10418,9024,5714,12089,9318
MODES={ENGINE:('create','short_mana','tapped','offturn','source_removed','zero_power','replay'),
 CASTLE:('create','mana','tapped','offturn','flying','land_quota','replay'),
 SPARK:('create','fresh','empty_hand','haste_trample','offturn_expiry','source_removed','replay'),
 NEST:('create','host_tapped','host_mana','foreign_land_legal','host_removed','replay'),
 APP:('keep_token','sac_token','fresh','short_mana','source_removed','replay'),
 PACK:('create','source_leaves','deathtouch','foreign_wolf','no_elf','replay')}
CONTROLS=((ENGINE,'create',0),(ENGINE,'short_mana',1),(CASTLE,'create',0),(CASTLE,'mana',1),
 (SPARK,'haste_trample',0),(SPARK,'create',1),(NEST,'create',0),(NEST,'foreign_land_legal',1),
 (APP,'keep_token',0),(APP,'sac_token',1),(PACK,'source_leaves',0),(PACK,'deathtouch',1))
FILES={ENGINE:'mirrodin',CASTLE:'m10',SPARK:'future_sight',NEST:'odyssey',APP:'innistrad',PACK:'lorwyn'}
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5)
GONE=-1;ZERO=(0,)*6
BEAR,WURM,FOREST='Grizzly Bears','Scaled Wurm','Forest'
TWIDDLE,BOUNCE,BOOM,DISENCHANT='Twiddle','Unsummon','Boomerang','Disenchant'
ELF,WATCHWOLF,SPHERE,FOG='Elvish Warrior','Watchwolf','Chromatic Sphere','Fog'
TOKEN_NAMES={ENGINE:'Pest',CASTLE:'Gargoyle',SPARK:'Spark Elemental',NEST:'Squirrel',APP:'Homunculus',PACK:'Wolf'}
WITNESSES={BEAR,WURM,FOREST,TWIDDLE,BOUNCE,BOOM,DISENCHANT,ELF,WATCHWOLF,SPHERE,FOG,*TOKEN_NAMES.values()}
FEES={ENGINE:(2,0,0,0,0,0),CASTLE:(5,0,0,0,0,0),SPARK:(0,0,0,0,1,0),NEST:ZERO,APP:(1,0,1,0,0,0),PACK:(2,0,0,1,0,0)}
GAPS={c:['Finite paid activation values, real creation and exact token identity/P/T/color/artifact/token receipts. Two-player scope; no token constructors, counter setters or synthetic callbacks.'] for c in MODES}
for c,sub in ((ENGINE,'Pest'),(CASTLE,'Gargoyle'),(APP,'Homunculus')):
    GAPS[c].append(f'Direct subtype_{sub} observer alias is unavailable. The independently pinned native identity/name is checked, but direct subtype is explicitly untested.')
GAPS[ENGINE].append('The modern pinned Pest witness has different printed stats/colors/ability. Generated token expectations come exclusively from Nuisance Engine\'s fully specified0/1 colorless artifact Pest clause; no modern Pest rules are imported.')
GAPS[NEST]+=['Real same-controller Aura-provider callbacks are covered. Foreign-land legality is a correct raw target-availability regression with no illegal cast. Cross-controller granted activation lacks a nonmana host/provider bridge and is not claimed executed.']
GAPS[APP]+=['Human chooses existing fodder or the actual freshly created token using the deferred native-CSVID target receipt. Native actor1 sacrifice auto-policy is modeled as its legal newly-created-token sacrifice, not a card bug. Thus retained Homunculus properties are directly observed in human controls; AI terminal creation/sacrifice is a lawful zero-token result.']
GAPS[PACK]+=['Champion uses a real other Elf, real exile/return and departed-source linkage. Optional refusal while another legal Elf exists is not claimed; no-Elf mandatory self-sacrifice is covered. Wolves-you-control deathtouch is proved in actual combat, including a normal opposing Watchwolf negative.']

def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def token_model(record,cid):
    m=re.search(r'Create a (\d+)/(\d+) (colorless|white|blue|black|red|green) ([A-Za-z ]+?) creature token',record['oracle_text'])
    if not m:raise ValueError('complete fixed-token Create clause required')
    subtype=m[4].removesuffix(' artifact')
    return dict(name=TOKEN_NAMES[cid],power=int(m[1]),toughness=int(m[2]),color={'colorless':0,'white':32,'blue':4,'black':2,'red':16,'green':8}[m[3]],artifact=m[4].endswith(' artifact'),subtype=subtype)
def classify(record,cid):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(record,pin['oracle']) or cid!=pin['registry']['csvid'] or cid not in MODES or record.get('layout')!='normal' or record.get('card_faces'):raise ValueError('whole pinned normal factory primary required')
    return dict(csvid=cid,mana_cost=record['mana_cost'],token=token_model(record,cid))
def variants(shape):return [f'{m}_{p}' for m in MODES[shape['csvid']] for p in (0,1)]
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!= {'sources','witnesses'} or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid'] for x in p['sources'].values()}!=set(MODES):raise ValueError('complete independent profiles required')
    for group in ('sources','witnesses'):
        for n,pin in p[group].items():
            if not exact(pin['oracle'],oracle.get(n)) or not exact(pin['registry'],rows.get(n)):raise ValueError('changed whole record or native identity: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin:raise ValueError('pinned factory required')
    shape=classify(record,pin['registry']['csvid'])
    if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or d.get('oracle_text')!=record['oracle_text'] or d.get('params')!=shape:raise ValueError('exact complete factory declaration required')
    v=d.get('variants')
    if type(v) is not list or not v or len(v)!=len(set(v)) or set(v)-set(variants(shape)):raise ValueError('distinct calibrated variants required')
    return dict(shape,family=FAMILY)

class Board(BaseBoard):
    def emit(self,op,*args,**kw):
        if op=='untap_step':kw.pop('value',None)
        return super().emit(op,*args,**kw)
    def add(self,*args,**kw):
        super().add(*args,**kw)
        ref=args[0]
        if 'power' in self.entities[ref]:self.entities[ref]['damage']=0
    def build(self):
        self.loyalty={};p,q,c,m=self.owner,self.foe,self.id,self.mode
        self.token_spec=token_model(self.oracle[self.name],c)
        self.add('enemy',WATCHWOLF if c==PACK and m=='foreign_wolf' else BEAR if c==SPARK and m=='haste_trample' else WURM,q)
        self.add('foreign_land',FOREST,q)
        if c==NEST:
            if m!='foreign_land_legal':self.add('host',FOREST,p)
            if m=='host_mana':self.add('spend',FOG,p,HAND)
            if m=='host_removed':self.add('response',BOOM,q,HAND)
        if c==CASTLE:
            if m in ('mana','tapped'):self.add('spend',SPHERE,p,HAND)
            if m=='land_quota':self.add('extra_land',FOREST,p,HAND)
        if c==SPARK and m!='empty_hand':self.add('discard',FOREST,p,HAND)
        if c==PACK and m!='no_elf':self.add('champion',ELF,p)
        if c==APP:self.add('fodder',BEAR,p)
        if m in ('tapped','host_tapped'):self.add('tap_spell',TWIDDLE,q,HAND)
        if m=='source_removed':self.add('response',DISENCHANT if c==ENGINE else BOUNCE,q,HAND)
        if c==PACK and m=='source_leaves':self.add('response',BOUNCE,q,HAND)
    def resolve(self):
        self.emit('resolve');self.emit('refresh');self.emit('assert_unused_choices');self.emit('assert_stack')
    def state(self):
        super().state()
        if 'made' in self.cards and self.cards['made'][2]==FIELD:
            cid=self.rows[self.token_spec['name']]['csvid']
            self.at('made','csvid',cid) # native identity; primary-only name API is inapplicable
            for prop,value in (('token',1),('artifact',int(self.token_spec['artifact'])),('color',self.token_spec['color'])):
                self.emit('assert_matching_permanents',player=self.owner,index=cid,prop=prop,value=value)
            prop='subtype_'+self.token_spec['subtype']
            if prop in TOKEN_PROPERTIES:self.emit('assert_matching_permanents',player=self.owner,index=cid,prop=prop,value=1)
    def cleanup(self):
        self.emit('cleanup');self.emit('refresh');self.clear_damage()
        if self.id==SPARK and 'made' in self.cards and self.cards['made'][2]==FIELD:self.vanish()
        self.state()
    def vanish(self):
        self.cards['made'][2]=GONE;self.at('made','in_play',0)
    def created(self):
        t=self.token_spec;p=self.owner
        # Python expected ledger only: actual token is already created by the
        # native resolve callback, then bound through its real native identity.
        self.cards['made']=[t['name'],p,FIELD];self.owners['made']=p
        self.entities['made']=dict(power=t['power'],toughness=t['toughness'],tapped=0,sick=0 if self.id==SPARK else 1,damage=0)
        self.emit('bind_permanent_copy','made',player=p,value=self.rows[t['name']]['csvid'],index=0)
    def start(self):
        p,c,m=self.owner,self.id,self.mode
        self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1)
        self.fund(0,ZERO);self.fund(1,ZERO)
        if c==NEST and m=='foreign_land_legal':
            self.fund(p,cost_from_oracle(self.oracle[self.name]));self.emit('require_can_cast','source',value=1);self.state();return False
        if c==CASTLE:
            self.emit('play_land','source',value=1);self.move('source',FIELD)
        elif c==PACK:
            self.cast('source',resolve=False)
            if m!='no_elf':self.emit('choose_target','champion',player=p)
            self.resolve();self.move('source',GRAVE if m=='no_elf' else FIELD)
            if m!='no_elf':self.entities['source']['sick']=1;self.move('champion',EXILE)
        else:self.cast('source','host' if c==NEST else None)
        self.state();return True
    def token_activation(self):
        p,c=self.owner,self.id;self.fund(p,FEES[c]);self.emit('require_can_activate','source',value=1)
        if c==CASTLE:self.emit('choose_activation_mode','source',prop='Generate a Gargoyle',player=p,color=0,value=0)
        if c==SPARK:self.emit('discard_policy',value=1)
        self.emit('activate','source',value=1)
        if c==CASTLE:self.emit('require_activation_mode',value=1)
        self.pools[p]=list(ZERO)
        if c==CASTLE:self.move('source',GRAVE)
        elif c==NEST:self.entities['host']['tapped']=1
        elif c!=PACK:self.entities['source']['tapped']=1
        if c==SPARK:self.move('discard',GRAVE)
        self.emit('assert_stack',value=1);self.observe_mana()
    def response(self,target):
        self.cast('response',target,resolve=False);self.emit('assert_stack',value=2)
    def response_ledger(self,target):
        name=self.cards['response'][0];self.move('response',GRAVE)
        self.move(target,GRAVE if name==DISENCHANT else HAND)
        if self.id==NEST:self.move('source',GRAVE)
        if self.id==PACK:
            self.move('champion',FIELD);self.entities['champion'].update(tapped=0,sick=1,damage=0)
            self.emit('bind_permanent_copy','champion',player=self.owner,value=self.rows[ELF]['csvid'],index=0)
    def tap(self,ref):
        self.cast('tap_spell',ref,resolve=False);self.emit('choose_dialog',player=self.foe,value=0)
        self.resolve();self.move('tap_spell',GRAVE);self.entities[ref]['tapped']=1
    def mana_action(self,host):
        p=self.owner;self.emit('require_can_activate',host,value=1)
        self.emit('activate',host,value=1)
        self.entities[host]['tapped']=1;self.pools[p][3 if self.id==NEST else 0]=1
        self.emit('assert_stack');self.observe_mana();self.state()
        self.cast('spend',fund=False);self.state()
    def combat(self,*,keyword=False):
        c=self.id
        if c!=SPARK:self.age()
        self.begin('made');self.emit('begin_blockers')
        if c==CASTLE:self.emit('block','enemy',other='made',value=0)
        elif keyword:self.emit('block','enemy',other='made',value=1)
        self.emit('advance_combat');self.emit('combat_damage');self.emit('end_combat');self.entities['made']['tapped']=1
        if c==SPARK and keyword:
            self.hit('enemy',2);self.entities['made']['damage']=2;self.vanish();self.life[self.foe]-=1
        elif c==PACK and keyword:
            self.entities['enemy']['damage']=2;self.move('enemy',GRAVE);self.entities['made']['damage']=7;self.vanish()
        else:self.life[self.foe]-=self.token_spec['power']
        self.state();self.cleanup()
    def run(self):
        if not self.start():return
        c,m,p=self.id,self.mode,self.owner
        if c==PACK and m=='no_elf':return
        if c in (SPARK,APP) and m!='fresh':self.age()
        if m=='fresh':self.fund(p,FEES[c]);self.emit('require_can_activate','source',value=0);self.state();return
        if m=='short_mana':
            fee=list(FEES[c]);fee[0]-=1;self.fund(p,fee);self.emit('require_can_activate','source',value=0);self.state();return
        if m=='empty_hand':self.fund(p,FEES[c]);self.emit('require_can_activate','source',value=0);self.state();return
        if m=='tapped' and c==ENGINE:
            self.tap('source');self.fund(p,FEES[c]);self.emit('require_can_activate','source',value=0);self.state();return
        if m=='host_tapped':self.tap('host');self.emit('require_can_activate','source',value=0);self.state();return
        if m in ('mana','host_mana') or m=='tapped' and c==CASTLE:
            self.mana_action('host' if c==NEST else 'source')
            self.emit('require_can_activate','source',value=0);self.state();return
        if m=='land_quota':self.emit('play_land','extra_land',value=0);self.state();return
        if m=='foreign_wolf':
            self.advance();self.begin('enemy');self.emit('begin_blockers');self.emit('block','source',other='enemy',value=1)
            self.complete();self.hit('enemy',5);self.hit('source',3);self.state();self.cleanup();return
        if m in ('offturn','offturn_expiry'):self.advance()
        replay=m=='replay'
        if replay:self.emit('capture');cut=len(self.steps)
        self.token_activation()
        if m=='source_removed':self.response('source')
        if m=='host_removed':self.response('host')
        if c==APP and p==0:
            if m=='sac_token':self.emit('choose_target_card',player=p,index=p,value=self.rows['Homunculus']['csvid'])
            else:self.emit('choose_target','fodder',player=p)
        self.resolve()
        if m=='source_removed':self.response_ledger('source')
        if m=='host_removed':self.response_ledger('host')
        retained=not(c==APP and (p==1 or m=='sac_token'))
        if retained:
            if c==APP:self.move('fodder',GRAVE)
            self.created()
        else:self.emit('assert_zone_multiplicity',player=p,zone=FIELD,index=self.rows['Homunculus']['csvid'],value=0)
        self.state()
        if m=='source_leaves':
            self.cast('response','source',resolve=False);self.resolve();self.response_ledger('source');self.state()
        if m in ('zero_power','flying'):self.combat()
        elif m in ('haste_trample','deathtouch'):self.combat(keyword=True)
        else:self.cleanup()
        if replay:
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

ZONES=('hand','battlefield','library','graveyard','exile')
INDEXED={'assert_matching_permanents','assert_zone_multiplicity','bind_permanent_copy','assert_zone_card','choose_target_card'}
SEATED=INDEXED|{'turn','set_mana','assert_mana','assert_zone','assert_life','choose_target','choose_dialog','choose_zone','choose_zone_card','untap_step'}
VALUED=INDEXED|{'turn','set_mana','assert_mana','assert_zone','assert_life','choose_dialog','choose_zone','choose_zone_card','present_ai_dialogs','discard_policy',
 'play_land','cast','activate','require_can_activate','require_can_cast','require_activation_mode','assert_stack','assert_card','assert_card_name','assert_unused_choices','attack','block'}
def operation(s):
    op,ref,other,prop,p,v,z,index,color=s;d={'op':op}
    if ref:d['ref']=ref
    if other:d['other']=other
    if prop:d['mode_label' if op=='choose_activation_mode' else 'property']=prop
    if op=='choose_activation_mode':d.update(player=p,fallback_color=color,allow_auto_nonmana=bool(v))
    if op in SEATED:d['player']=p
    if op in VALUED:d['value']=v
    if op in INDEXED:d['index']=index
    if op in ('set_mana','assert_mana'):d['color']=color
    if op in ('assert_zone','assert_zone_multiplicity','assert_zone_card'):d['zone']=ZONES[z]
    return d
def expand(name,cid,declaration,shape,selected,rows,oracle):
    spec(declaration,oracle[name]);validate_witnesses(oracle,rows);names={rows[n]['csvid']:n for n in WITNESSES|{name}};result=[]
    for variant in selected:
        mode,seat=variant.rsplit('_',1);b=Board(rows[name],mode,int(seat),rows,oracle);b.run()
        result.append(dict(name=label(cid,mode,seat),card=name,fixture='empty_main',seed=SEED,
            setup=[dict(ref=r,name=names[c],player=p,zone=ZONES[z]) for r,p,z,c,_ in b.setup],steps=[operation(s) for s in b.steps],
            _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=GAPS[cid])))
    return result

# Additive whole-Oracle models; calibrated six retain their exact implementation.
PILOT_IDS=frozenset(MODES)
PilotBoard=Board
pilot_token_model=token_model
BORIS,HUNT,SERPENT,OUTPOST,JUNGLE,DIAMOND,PEGASUS,TOOTH,KEEPER,METRO,WAND,TRANSLUM,COIL=586,724,784,2305,2517,2690,3226,3316,3501,3826,6994,7990,8163
IB,KHER,FACTORY,LOOKOUT,MENTOR,EXHUMER,SLIVERSMITH,WEIRD,GROVE,HAMMER,HELIOD,GROUNDS,DRANA,CALL,SANCT,VARINA=8578,8590,8717,8935,8961,9017,9021,9463,12740,13453,13454,13639,15586,15762,16176,19128
NATIVE_ONLY={'Minor Demon','Wolves of the Hunt','Poison Snake','Wood','Prism'}
TOKEN_NAMES.update({BORIS:'Minor Demon',HUNT:'Wolves of the Hunt',SERPENT:'Poison Snake',OUTPOST:'Soldier',JUNGLE:'Wood',DIAMOND:'Prism',
 PEGASUS:'Pegasus',TOOTH:'Carnivore',KEEPER:'Beast',METRO:'Gnome',WAND:'Elemental',TRANSLUM:'Spirit',COIL:'Wurm',IB:'Goblin',KHER:'Kobolds of Kher Keep',FACTORY:'Assembly-Worker',
 LOOKOUT:'Goldmeadow Harrier',MENTOR:'Llanowar Elves',EXHUMER:'Festering Goblin',SLIVERSMITH:'Metallic Sliver',WEIRD:'Goblin Rogue',GROVE:'Elemental',HAMMER:'Golem',HELIOD:'Cleric',GROUNDS:'Beast',DRANA:'Zombie',CALL:'Vampire Knight',SANCT:'Spirit',VARINA:'Zombie'})
DISCARDERS={PEGASUS,LOOKOUT,MENTOR,EXHUMER,SLIVERSMITH,CALL}
LAND_FACTORIES={OUTPOST,KHER,FACTORY,GROVE}
UNTAPPED={BORIS,SERPENT,JUNGLE,DIAMOND,METRO,WAND,LOOKOUT,MENTOR,EXHUMER,SLIVERSMITH,DRANA,HAMMER,KEEPER}
SAC_SELF={TRANSLUM,COIL,GROVE}
FEES.update({BORIS:(2,1,0,0,1,0),HUNT:(2,0,0,2,0,0),SERPENT:(4,0,0,0,0,0),OUTPOST:(1,0,0,0,0,1),JUNGLE:(1,0,0,1,0,0),DIAMOND:(3,0,0,0,0,0),PEGASUS:(2,0,0,0,0,0),TOOTH:ZERO,KEEPER:(0,0,0,1,0,0),METRO:(4,0,0,0,0,0),WAND:ZERO,TRANSLUM:(0,0,0,0,0,1),COIL:(0,0,0,3,0,0),IB:ZERO,KHER:(1,0,0,0,1,0),FACTORY:(7,0,0,0,0,0),LOOKOUT:(0,0,0,0,0,1),MENTOR:(0,0,0,1,0,0),EXHUMER:(0,1,0,0,0,0),SLIVERSMITH:(1,0,0,0,0,0),WEIRD:(3,1,0,0,0,0),GROVE:(3,0,0,1,0,1),HAMMER:(2,0,0,0,1,0),HELIOD:(2,0,0,0,0,2),GROUNDS:ZERO,DRANA:ZERO,CALL:(1,0,0,0,0,0),SANCT:(2,0,0,0,0,1),VARINA:(2,0,0,0,0,0)})
MODES.update({
 BORIS:('create','short_mana','fresh','offturn','replay'),HUNT:('create','short_mana','fresh','offturn','replay'),SERPENT:('create','poison','short_mana','tapped','replay'),
 OUTPOST:('create','mana','no_plains','offturn','replay'),JUNGLE:('create','wood_mana','defender','short_mana','replay'),DIAMOND:('create','mana_black','mana_blue','mana_green','mana_red','mana_white','short_mana','replay'),
 PEGASUS:('create','flying','empty_hand','short_mana','replay'),TOOTH:('create','short_sacrifice','offturn','replay'),KEEPER:('create','equal','fewer','short_mana','replay'),
 METRO:('create','forced_discard','self_discard','short_mana','replay'),WAND:('blue','red','flying','no_land','replay'),TRANSLUM:('create','delayed','offturn','short_mana','replay'),COIL:('create','host_stats','foreign_green','wrong_color','short_mana','replay'),
 IB:('create','blocked','self_block','short_sacrifice','replay'),KHER:('create','mana','offturn','replay'),FACTORY:('create','mana','plain_token','offturn','replay'),
 LOOKOUT:('create','token_tap','fresh','empty_hand','replay'),MENTOR:('create','token_mana','fresh','empty_hand','replay'),EXHUMER:('create','dies','fresh','empty_hand','replay'),SLIVERSMITH:('create','fresh','empty_hand','short_mana','replay'),
 WEIRD:('create','sacrifice_self','offturn','replay'),GROVE:('create','mana','vigilance','short_creatures','replay'),HAMMER:('create','haste','token_enchantment','short_mana','replay'),
 HELIOD:('create','vigilance','high_devotion','indestructible','token_enchantment','replay'),GROUNDS:('create','trample','foreign_land_legal','host_tapped','replay'),
 DRANA:('create','fresh','no_ally','tapped_ally','replay'),CALL:('create','once','lifelink','empty_hand','replay'),SANCT:('create','own_entry','foreign_entry','noncreature_entry','grave_short','replay'),VARINA:('create','attack_two','nonzombie','foreign_zombie','grave_short','replay')})
FILES.update({BORIS:'legends',HUNT:'legends',SERPENT:'legends',OUTPOST:'alliances',JUNGLE:'mirage',DIAMOND:'visions',PEGASUS:'tempest',TOOTH:'tempest',KEEPER:'exodus',METRO:'urza_saga',WAND:'darksteel',TRANSLUM:'ravnica',COIL:'guildpact',IB:'time_spiral',KHER:'time_spiral',FACTORY:'time_spiral',LOOKOUT:'future_sight',MENTOR:'future_sight',EXHUMER:'future_sight',SLIVERSMITH:'future_sight',WEIRD:'morningtide',GROVE:'return_to_ravnica',HAMMER:'theros',HELIOD:'theros',GROUNDS:'commander_2013',DRANA:'oath_of_the_gatewatch',CALL:'shadows_over_innistrad',SANCT:'eldritch_moon',VARINA:'commander_2018'})
MANA_SPENDERS={'black':'Vampire Lacerator','blue':'Merfolk of the Pearl Trident','green':'Elvish Mystic','red':"Mons's Goblin Raiders",'white':'Savannah Lions'}
WITNESSES.update(set(TOKEN_NAMES.values())-NATIVE_ONLY)
WITNESSES.update({'Plains','Island','Mountain','Shock','Demystify','Erase','White Knight','Stonework Puma','Walking Corpse','Duress','Merfolk Looter','Hill Giant',*MANA_SPENDERS.values()})
for _c in set(MODES)-PILOT_IDS:
    GAPS[_c]=['Actual native creation only; printed token fields derive from the whole producing-primary Oracle, not a potentially different modern token template. Native CSVID bindings and available typed properties are exact. Dynamic separate-name-string and unsupported subtype/type aliases are untested. Two-player scope.']
GAPS[HUNT]+=['Bands-with-other-named-creatures declaration, grouped blocking and damage-allocation DSL are unavailable. Exact named native identity, printed1/1 green Wolf creation and paid repeat/offturn controls are covered; no band execution is claimed.']
GAPS[METRO]+=['Opponent-caused versus self-caused discard use actual paid Duress/real Merfolk Looter. The four-token discard branch uses exact native-CSVID counts without binding nonexistent expected tokens, so genuine missing creation remains an ordinary game-state assertion.']
GAPS[HELIOD]+=['Real white permanent mana symbols establish low versus five devotion; native creature-target eligibility proves type. Other-creature vigilance and source exclusion are real attacks. Indestructibility is a paid destroy spell; enchantment token type is a paid source-exile then ordinary Demystify target-availability query.']
GAPS[GROUNDS]+=['Same-controller actual Aura callback only; foreign Enchant land legality is a separate faithful query. No foreign granted activation is claimed.']
GAPS[FACTORY]+=['Native named Assembly-Worker identity is pinned as a normal-card witness but the fully specified token has no copied tap-pump ability; a separate negative activation query checks that boundary.']

def fixed_cost(record):
    tokens=re.findall(r'\{([^}]+)\}',record.get('mana_cost',''));pool=[0]*6
    for t in tokens:
        if t.isdigit():pool[0]+=int(t)
        elif t in 'BUGRW' and len(t)==1:pool['CBUGRW'.index(t)]+=1
        elif t=='C':pool[0]+=1
        else:raise ValueError('unreviewed fixed source cost')
    return tuple(pool)
def token_options(record,cid):
    colors={'colorless':0,'black':2,'blue':4,'green':8,'red':16,'white':32};result=[]
    pattern=r'Create (an?|two|four) (tapped )?(\d+)/(\d+) ((?:colorless|white|blue|black|red|green)(?: and (?:white|blue|black|red|green))?) ([A-Za-z -]+?) creature tokens?'
    for m in re.finditer(pattern,record['oracle_text']):
        words=m[6].split();sub=[w for w in words if w not in ('artifact','enchantment')]
        result.append(dict(name=TOKEN_NAMES[cid],power=int(m[3]),toughness=int(m[4]),color=sum(colors[c] for c in m[5].split(' and ')),artifact='artifact' in words,subtype=' '.join(sub),enchantment='enchantment' in words,tapped=bool(m[2])))
    if not result:raise ValueError('exact printed fixed-token clause required')
    return result
def token_model(record,cid):
    if cid in PILOT_IDS:return pilot_token_model(record,cid)
    options=token_options(record,cid)
    return options[-1] if cid==METRO else options[0]
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!= {'sources','witnesses','native_tokens','native_forms'} or set(p['witnesses'])!=WITNESSES or {v['registry']['csvid'] for v in p['sources'].values()}!=set(MODES) or set(p['native_tokens'])!=NATIVE_ONLY:raise ValueError('complete whole sources and honest native token identities required')
    for group in ('sources','witnesses'):
        for n,pin in p[group].items():
            if not exact(pin['oracle'],oracle.get(n)) or not exact(pin['registry'],rows.get(n)):raise ValueError('changed whole source/witness: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])
    for n,pin in p['native_tokens'].items():
        if 'oracle' in pin or not exact(pin['registry'],rows[n]) or not pin['oracle_record_absent']:raise ValueError('no fabricated token Oracle allowed')
        for producer in pin['producers']:
            if not exact(producer['oracle'],oracle[producer['name']]) or not exact(producer['expected'],token_model(oracle[producer['name']],rows[producer['name']]['csvid'])):raise ValueError('changed producing-primary token clause')
    form=p['native_forms']['Heliod, God of the Sun Incarnate']
    if not exact(form['registry'],rows['Heliod, God of the Sun Incarnate']) or form['registry']['csvid']!=13455 or not exact(form['primary_oracle'],oracle['Heliod, God of the Sun']):raise ValueError('changed native devotion form')

class Board(PilotBoard):
    def source_cost(self):return super().source_cost() if self.id in PILOT_IDS else fixed_cost(self.oracle[self.name])
    def build(self):
        if self.id in PILOT_IDS:return super().build()
        c,m,p,q=self.id,self.mode,self.owner,self.foe;self.loyalty={};self.poison=[0,0];self.made=[];self.token_spec=token_model(self.oracle[self.name],c)
        if c==WAND and m=='red':self.token_spec=token_options(self.oracle[self.name],c)[1]
        self.add('enemy','Walking Corpse' if c==VARINA and m=='foreign_zombie' else BEAR if (c in (GROUNDS,IB) and m in ('trample','blocked')) else WURM,q)
        self.add('foreign_land',FOREST,q)
        if c in (GROUNDS,COIL):self.add('host',BEAR if c==COIL else FOREST,p)
        if c==COIL and m=='wrong_color':
            for r in ('enemy','host'):
                n='Hill Giant';self.cards[r][0]=n;self.setup=[(a,b,z,self.rows[n]['csvid'] if a==r else i,f) for a,b,z,i,f in self.setup];self.entities[r].update(power=3,toughness=3)
        if c in DISCARDERS and m!='empty_hand':
            self.add('discard',FOREST,p,HAND)
            if c==CALL and m=='once':self.add('discard1',FOREST,p,HAND)
        if c in (OUTPOST,) and m!='no_plains':self.add('land_cost','Plains',p)
        if c==WAND and m!='no_land':self.add('land_cost','Mountain' if m=='red' else 'Island',p)
        if c==HAMMER:self.add('land_cost',FOREST,p)
        if c in (TOOTH,GROVE):
            self.add('cost0',BEAR,p)
            if m not in ('short_sacrifice','short_creatures'):self.add('cost1',BEAR,p)
        if c==IB:
            self.add('cost0','Mountain',p)
            if m!='short_sacrifice':self.add('cost1','Mountain',p)
        if c==WEIRD and m!='sacrifice_self':self.add('cost0',"Mons's Goblin Raiders",p)
        if c==KEEPER:
            if m not in ('equal','fewer'):self.add('enemy1',BEAR,q)
            if m=='fewer':self.add('own0',BEAR,p)
        if c==DRANA and m!='no_ally':self.add('partner','Stonework Puma',p)
        if c in (SANCT,VARINA):
            if m!='grave_short':self.add('grave0',BEAR,p,GRAVE)
            self.add('grave1',FOREST,p,GRAVE)
        if c==SANCT and m in ('own_entry','foreign_entry','noncreature_entry'):self.add('rider',SPHERE if m=='noncreature_entry' else BEAR,q if m=='foreign_entry' else p,HAND)
        if c==VARINA:
            self.add('deck0',FOREST,p,LIBRARY);self.add('deck1','Island',p,LIBRARY)
            if m=='nonzombie':self.add('rider',BEAR,p)
        if c==HELIOD:
            self.add('probe',BOUNCE,q,HAND)
            if m=='high_devotion':self.add('white0','White Knight',p);self.add('white1','White Knight',p)
            if m=='indestructible':self.add('response',DISENCHANT,q,HAND)
            if m=='token_enchantment':self.add('response','Erase',q,HAND)
        if c==HAMMER and m=='token_enchantment':self.add('response',DISENCHANT,q,HAND)
        if c in (HAMMER,HELIOD) and m=='token_enchantment':self.add('check','Demystify',q,HAND)
        if m in ('tapped','tapped_ally') or (c==HAMMER and m=='short_mana'):self.add('tap_spell',TWIDDLE,q,HAND)
        if c in LAND_FACTORIES and m=='mana':self.add('spend','Savannah Lions' if c==OUTPOST else SPHERE,p,HAND)
        if c==MENTOR and m=='token_mana':self.add('spend',FOG,p,LIBRARY if p==1 else HAND)
        if c==GROUNDS and m=='host_tapped':self.add('spend',FOG,p,HAND)
        if c in (JUNGLE,DIAMOND) and (m=='wood_mana' or m.startswith('mana_')):self.add('spend',MANA_SPENDERS['red' if c==JUNGLE else m[5:]],p,HAND)
        if c==METRO and m in ('forced_discard','self_discard'):
            self.add('discarder','Duress' if m=='forced_discard' else 'Merfolk Looter',q if m=='forced_discard' else p,HAND if m=='forced_discard' else FIELD)
            if m=='self_discard':self.add('deck0',FOREST,p,LIBRARY)
    def advance(self):
        super().advance()
        if self.id==SANCT:self.entities['source'].update(power=2,toughness=3)
    def cleanup(self):
        if self.id in PILOT_IDS:return super().cleanup()
        self.emit('cleanup');self.emit('refresh');self.clear_damage()
        if self.id==SANCT:self.entities['source'].update(power=2,toughness=3)
        if self.id==TRANSLUM and not self.made:self.make_tokens()
        if self.id==EXHUMER and self.mode=='dies':self.entities['enemy']['power']+=1;self.entities['enemy']['toughness']+=1
        self.state()
    def state(self):
        if self.id in PILOT_IDS:return super().state()
        if self.id==HELIOD and self.mode=='high_devotion' and self.cards['source'][2]==FIELD:
            original=self.rows;self.rows=dict(self.rows);self.rows[self.name]=dict(profiles()['native_forms']['Heliod, God of the Sun Incarnate']['registry'])
            BaseBoard.state(self);self.rows=original
        else:BaseBoard.state(self)
        for seat in (0,1):
            if self.id==SERPENT:self.emit('assert_poison',player=seat,value=self.poison[seat])
        for ref in self.made:
            if self.cards[ref][2]!=FIELD:continue
            t=self.token_spec;cid=self.rows[t['name']]['csvid'];self.at(ref,'csvid',cid)
            for prop,v in (('token',1),('color',t['color']),('artifact',int(t['artifact']))):self.emit('assert_matching_permanents',player=self.owner,index=cid,prop=prop,value=v)
            for sub in t['subtype'].split():
                if 'subtype_'+sub in TOKEN_PROPERTIES:self.emit('assert_matching_permanents',player=self.owner,index=cid,prop='subtype_'+sub,value=1)
    def make_tokens(self,qty=1,*,count_only=False):
        t=self.token_spec;p=self.owner
        for k in range(qty):
            i=len(self.made);ref='made' if i==0 else f'made_{i}';self.made.append(ref);self.cards[ref]=[t['name'],p,FIELD];self.owners[ref]=p
            if count_only:continue
            self.entities[ref]=dict(power=t['power'],toughness=t['toughness'],tapped=int(t['tapped']),sick=0 if self.id==HAMMER else 1,damage=0)
            self.emit('bind_permanent_copy',ref,player=p,value=self.rows[t['name']]['csvid'],index=i)
    def state_count_only(self):BaseBoard.state(self)
    def start_new(self):
        p,c,m=self.owner,self.id,self.mode;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if c==GROUNDS and m=='foreign_land_legal':
            self.cards.pop('host');self.entities.pop('host');self.setup=[s for s in self.setup if s[0]!='host']
            self.fund(p,self.source_cost());self.emit('require_can_cast','source',value=1);self.state();return False
        if c==COIL and m=='wrong_color':self.fund(p,self.source_cost());self.emit('require_can_cast','source',value=0);self.state();return False
        if c==METRO and m in ('forced_discard','self_discard'):return True
        if c in LAND_FACTORIES:
            if c==OUTPOST and m!='no_plains' and p==0:self.emit('choose_target','land_cost',player=p)
            self.emit('play_land','source',value=1);self.move('source',GRAVE if c==OUTPOST and m=='no_plains' else FIELD)
            if c==OUTPOST and m!='no_plains':self.move('land_cost',GRAVE)
        elif c in (GROUNDS,COIL):
            host='enemy' if c==COIL and m=='foreign_green' else 'host';self.cast('source',host)
            if c==COIL:self.entities[host]['power']+=6;self.entities[host]['toughness']+=6;self.coil_host=host
        else:self.cast('source')
        if c==HELIOD:
            if m!='high_devotion':
                for prop in ('power','toughness','sick','damage'):self.entities['source'].pop(prop,None)
            self.emit('can_target_creature','probe',other='source',value=int(m=='high_devotion'))
        self.state();return True
    def mature(self):
        self.age();self.emit('untap_step',player=self.owner);self.emit('turn',player=self.owner,value=0)
        for ref,(n,p,z) in self.cards.items():
            if p==self.owner and z==FIELD:self.entities.get(ref,{}).update(tapped=0)
    def take_costs(self):
        c,m,p=self.id,self.mode,self.owner
        if c in DISCARDERS:self.move('discard' if self.cards['discard'][2]==HAND else 'discard1',GRAVE)
        if c in (TOOTH,IB):self.move('cost0',GRAVE);self.move('cost1',GRAVE)
        if c==WEIRD:self.move('source' if m=='sacrifice_self' else 'cost0',GRAVE)
        if c in (WAND,HAMMER):self.move('land_cost',GRAVE)
        if c in SAC_SELF:self.move('source',GRAVE)
        if c==COIL:
            h=self.coil_host;self.entities[h]['power']-=6;self.entities[h]['toughness']-=6
        if c==GROVE:self.entities['cost0']['tapped']=self.entities['cost1']['tapped']=1
        if c==DRANA:self.entities['partner']['tapped']=1
        if c==SANCT:self.move('grave0',EXILE)
        if c==VARINA:self.move('grave0',EXILE);self.move('grave1',EXILE)
    def activate_new(self):
        c,m,p=self.id,self.mode,self.owner;self.fund(p,FEES[c]);self.emit('require_can_activate','source',value=1)
        labels={OUTPOST:'Generate a Soldier',KHER:'Generate a Kobolds of Kher Keep',FACTORY:'Create an Assembly Worker',GROVE:'Create an Elemental',JUNGLE:'Create Wood',DIAMOND:'Create a Prism',WAND:'Sacrifice a Mountain' if m=='red' else 'Sacrifice an Island'}
        if c==WAND:self.emit('choose_dialog',player=p,value=int(m=='red'))
        elif c in labels:self.emit('choose_activation_mode','source',prop=labels[c],player=p,value=1)
        if c in DISCARDERS:self.emit('discard_policy',value=2 if c==MENTOR and m=='token_mana' else 1)
        if c in (WAND,HAMMER) and p==0:self.emit('choose_target','land_cost',player=p)
        if c in (TOOTH,IB) and p==0:self.emit('choose_target','cost0',player=p);self.emit('choose_target','cost1',player=p)
        if c==WEIRD and p==0:self.emit('choose_target','source' if m=='sacrifice_self' else 'cost0',player=p)
        if c==GROVE:self.emit('choose_target','cost0',player=p);self.emit('choose_target','cost1',player=p)
        if c==DRANA:self.emit('choose_target','partner',player=p)
        if c in (SANCT,VARINA):
            self.emit('choose_zone_card',player=p,value=self.rows[BEAR]['csvid'])
            if c==VARINA:self.emit('choose_zone_card',player=p,value=self.rows[FOREST]['csvid'])
        self.emit('activate','source',value=1)
        if c in labels and c!=WAND:self.emit('require_activation_mode',value=1)
        self.pools[p]=list(ZERO)
        if c in UNTAPPED or c in LAND_FACTORIES:self.entities['source']['tapped']=1
        if c==GROUNDS:self.entities['host']['tapped']=1
        self.take_costs();self.observe_mana();self.emit('assert_stack',value=1);self.resolve()
        if c!=TRANSLUM:self.make_tokens(2 if c in (IB,WEIRD) else 1)
        if c==SANCT:self.entities['source']['power']+=1;self.entities['source']['toughness']+=1
        self.state()
    def vanish_ref(self,ref):self.cards[ref][2]=GONE;self.at(ref,'in_play',0)
    def token_combat(self,kind):
        p,c=self.owner,self.id
        if c!=HAMMER:self.mature()
        if c==JUNGLE:
            self.emit('begin_attackers');self.emit('attack','made',value=0);self.emit('finish_attackers');self.emit('begin_blockers');self.complete();self.state();return
        attacker='source' if kind in ('source','ib_self') else 'made'
        vigilance=c in (GROVE,HELIOD) and attacker!='source'
        self.emit('begin_attackers');self.emit('attack',attacker,value=1)
        self.entities[attacker]['tapped']=0 if vigilance else 1;self.emit('finish_attackers');self.emit('begin_blockers')
        blocked=kind in ('trample','ib_block','ib_self')
        if blocked:self.emit('block','enemy',other=attacker,value=1)
        if kind=='flying':self.emit('block','enemy',other=attacker,value=0)
        self.emit('advance_combat')
        if kind=='ib_block':self.vanish_ref('made');self.hit('enemy',4)
        self.emit('combat_damage');self.emit('end_combat')
        power=self.entities[attacker]['power']
        if kind=='ib_self':self.hit('enemy',3);self.hit('source',7)
        elif kind=='trample':
            self.hit('enemy',2);self.entities['made']['damage']=2;self.life[self.foe]-=power-2
        elif not blocked:
            self.life[self.foe]-=power
            if kind=='poison':self.poison[self.foe]+=1
            if kind=='lifelink':self.life[p]+=power
        self.state();self.cleanup()
    def token_ability(self):
        c,m,p=self.id,self.mode,self.owner
        if c in (LOOKOUT,MENTOR):
            if c==MENTOR and p==1:
                self.age();self.emit('untap_step',player=p)
                for ref,(n,who,z) in self.cards.items():
                    if who==p and z==FIELD:self.entities.get(ref,{}).update(tapped=0)
                self.emit('upkeep_step',player=p);self.emit('draw_step',player=p);self.move('spend',HAND);self.emit('bind_hand','spend',player=p,value=self.rows[FOG]['csvid'],index=-1);self.emit('turn',player=p,value=0)
            else:self.mature()
            fee=(0,0,0,0,0,1) if c==LOOKOUT else ZERO;self.fund(p,fee);self.emit('require_can_activate','made',value=1)
            if c==LOOKOUT:self.emit('choose_target','enemy',player=p)
            self.emit('activate','made',value=1);self.entities['made']['tapped']=1;self.pools[p]=list(ZERO)
            if c==MENTOR:
                self.pools[p][3]=1;self.emit('assert_stack');self.observe_mana();self.cast('spend',fund=False)
            else:self.resolve();self.entities['enemy']['tapped']=1
        elif c==EXHUMER:
            self.emit('choose_target','enemy',player=p)
            self.emit('destroy','made',value=0);self.emit('refresh');self.vanish_ref('made')
            self.entities['enemy']['power']-=1;self.entities['enemy']['toughness']-=1
        self.state();self.cleanup()
    def recycle_mana(self):
        c,m,p=self.id,self.mode,self.owner;color='red' if c==JUNGLE else m[5:];index={'black':1,'blue':2,'green':3,'red':4,'white':5}[color]
        self.fund(p,ZERO);self.emit('require_can_activate','source',value=1)
        if c==JUNGLE and p==0:self.emit('choose_activation_mode','source',prop='Get mana from Wood',player=p,value=0)
        if c==DIAMOND and p==1:self.emit('choose_activation_mode','source',prop='Sac prism & get mana',player=p,value=0)
        if p==0:self.emit('choose_target','made',player=p)
        if c==DIAMOND:self.emit('choose_color',player=p,value=index)
        self.emit('activate','source',value=1)
        if (c==JUNGLE and p==0) or (c==DIAMOND and p==1):self.emit('require_activation_mode',value=1)
        self.vanish_ref('made');self.pools[p][index]=1;self.emit('assert_stack');self.observe_mana();self.cast('spend',fund=False);self.state()
    def metro_discard(self):
        p,m=self.owner,self.mode
        if m=='forced_discard':
            q=self.foe;self.fund(q,(0,1,0,0,0,0));self.emit('cast','discarder',value=1);self.pools[q]=list(ZERO)
            self.emit('choose_zone_card',player=q,value=self.id)
            self.resolve();self.move('discarder',GRAVE);self.move('source',GRAVE);self.make_tokens(4,count_only=True);self.state_count_only()
        else:
            self.emit('discard_policy',value=2);self.emit('activate','discarder',value=1);self.entities['discarder']['tapped']=1;self.resolve();self.move('source',GRAVE);self.move('deck0',HAND);self.state()
    def varina_attack(self):
        p,m=self.owner,self.mode;self.mature();self.emit('discard_policy',value=1)
        if m=='foreign_zombie':self.advance();refs=['enemy']
        else:refs=['source','made'] if m=='attack_two' else ['rider']
        self.emit('begin_attackers')
        for ref in refs:self.emit('attack',ref,value=1);self.entities[ref]['tapped']=1
        self.emit('finish_attackers')
        if m=='attack_two':self.move('deck0',GRAVE);self.move('deck1',GRAVE);self.life[p]+=2
        self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.emit('end_combat')
        self.life[p if m=='foreign_zombie' else self.foe]-=2 if m!='attack_two' else 6;self.state();self.cleanup()
    def run(self):
        if self.id in PILOT_IDS:return super().run()
        if not self.start_new():return
        c,m,p=self.id,self.mode,self.owner
        if c==METRO and m in ('forced_discard','self_discard'):self.metro_discard();return
        if c==OUTPOST and m=='no_plains':return
        if c in UNTAPPED and 'Creature' in self.oracle[self.name]['type_line'] and m!='fresh':self.age()
        if m in ('fresh','empty_hand','equal','fewer','no_land','short_sacrifice','no_ally','grave_short'):
            self.fund(p,FEES[c]);self.emit('require_can_activate','source',value=0 if m!='fresh' or c in UNTAPPED else 1)
            if m!='fresh' or c in UNTAPPED:self.state();return
            self.fund(p,ZERO)
        if m=='short_mana':
            if c==HAMMER:self.tap('land_cost')
            pool=list(FEES[c]);i=next(i for i,n in enumerate(pool) if n);pool[i]-=1;self.fund(p,pool);self.emit('require_can_activate','source',value=0);self.state();return
        if m=='short_creatures':
            # The ordinary mana mode remains available; only its legal result
            # is invoked when the second printed creature tap cost is absent.
            self.emit('activate','source',value=1);self.entities['source']['tapped']=1;self.pools[p][0]=1;self.observe_mana();self.state();return
        if m=='tapped':self.tap('source');self.fund(p,FEES[c]);self.emit('require_can_activate','source',value=0);self.state();return
        if m=='tapped_ally':self.tap('partner');self.emit('require_can_activate','source',value=0);self.state();return
        if m=='host_tapped':
            # Spawning Grounds uses the actual enchanted land's tap state.
            self.emit('activate','host',value=1);self.entities['host']['tapped']=1;self.pools[p][3]=1;self.observe_mana();self.cast('spend',fund=False);self.emit('require_can_activate','source',value=0);self.state();return
        if m=='mana':
            self.emit('activate','source',value=1);self.entities['source']['tapped']=1;self.pools[p][5 if c==OUTPOST else 0]=1;self.observe_mana();self.cast('spend',fund=False);self.state();return
        if m=='offturn':self.advance()
        if c==COIL and m=='host_stats':
            self.begin('host');self.emit('begin_blockers');self.complete(damage=8);self.state()
        replay=m=='replay'
        if replay:self.emit('capture');cut=len(self.steps)
        self.activate_new()
        if c==TRANSLUM:
            self.emit('assert_zone_multiplicity',player=p,zone=FIELD,index=self.rows['Spirit']['csvid'],value=0)
            self.cleanup()
        elif c in (JUNGLE,DIAMOND) and (m=='wood_mana' or m.startswith('mana_')):self.recycle_mana()
        elif m in ('token_tap','token_mana','dies'):self.token_ability()
        elif m in ('poison','defender','flying','trample','lifelink','vigilance','haste'):
            self.token_combat('flying' if m=='flying' else 'trample' if m=='trample' else m)
        elif c==IB and m in ('blocked','self_block'):self.token_combat('ib_block' if m=='blocked' else 'ib_self')
        elif c==CALL and m=='once':
            self.fund(p,FEES[c]);self.emit('require_can_activate','source',value=0);self.fund(p,ZERO);self.advance();self.activate_new();self.state()
        elif c==SANCT and m in ('own_entry','foreign_entry','noncreature_entry'):
            self.cleanup()
            if m=='foreign_entry':self.advance()
            self.cast('rider')
            if m=='own_entry':self.entities['source']['power']+=1;self.entities['source']['toughness']+=1
            self.state();self.cleanup()
        elif c==VARINA and m in ('attack_two','nonzombie','foreign_zombie'):self.varina_attack()
        elif c==HELIOD and m=='high_devotion':self.token_combat('source')
        elif c==HELIOD and m=='indestructible':self.cast('response','source');self.state()
        elif c in (HAMMER,HELIOD) and m=='token_enchantment':
            self.cast('response','source');self.move('source',EXILE if c==HELIOD else GRAVE)
            if c==HAMMER:self.entities['made']['sick']=1
            self.fund(self.foe,(0,0,0,0,0,1));self.emit('require_can_cast','check',value=1);self.state()
        elif c==FACTORY and m=='plain_token':self.mature();self.emit('require_can_activate','made',value=0);self.state()
        else:self.cleanup()
        if replay:
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

INDEXED.add('bind_hand');SEATED.add('bind_hand');VALUED.add('bind_hand')
SEATED.update({'choose_player','choose_color','assert_poison','upkeep_step','draw_step'})
VALUED.update({'choose_player','choose_color','assert_poison','can_target_creature','destroy'})
