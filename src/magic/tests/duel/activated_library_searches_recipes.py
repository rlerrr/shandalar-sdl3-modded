"""Actual paid activated searches, typed offers and complete source riders."""
from functools import lru_cache
from pathlib import Path
from copy import deepcopy
import json
from upkeep_mandatory_payments_recipes import PaidBoard,ZONES,ZERO
from death_counter_trigger_recipes import exact
from recipes import cost_from_oracle
FLUTE,FARM,VERGE,VANGUARD,ARCUM,WAY=3724,5541,5964,4683,8333,6316
FAMILY='activated_library_searches';PREFIX='ActivatedLibrarySearchesRecipe';SEED=9006
SOURCES={FLUTE:'urza_saga.c',FARM:'odissey.c',VERGE:'judgement.c',VANGUARD:'nemesis.c',ARCUM:'coldsnap.c',WAY:'onslaught.c'}
MODES={FLUTE:('zero','exact','below','fail_to_find','no_match','tapped','offturn','repeat'),
 FARM:('basic','short','wrong_color','fail_to_find','no_match','muscle_self','muscle_foe','muscle_live'),
 VERGE:('basic','typed_nonbasic','forest_only','plains_only','no_match','fail_to_find','mana','tapped'),
 VANGUARD:('below','boundary','no_match','fail_to_find','fresh','short','defend','attack'),
 ARCUM:('own','foe','decline','indestructible','wrong_type','fresh','target_lost','foreign_owned'),
 WAY:('nonbasic','fail_to_find','fresh','equal','own_more','short','offturn','condition_lost')}
PROFILE=Path(__file__).with_name('data')/'activated_library_searches_wave9_profiles.json'
GAPS={str(FLUTE):['Reveal visibility is not inferred from hand movement. X0/2/4, printed costs, offered creature/mana-value filters, repeat and exact shuffle counts are observed.'],
 str(FARM):['Muscle Burst is actually paid and resolves using Farmhand in either graveyard, plus a live-only negative. Reveal visibility is not claimed.'],
 str(VERGE):['Basic and nonbasic Forest/Plains entry is observed with physical distinct cards. A single dual-typed card cannot be selected twice; the same-card dual-type split choice is held for a later control.'],
 str(VANGUARD):['The real block trigger is observed after surviving combat damage and before the end-combat destruction. Multi-blocking needs a separate paid grant and is not in this pilot. Noncreature Rebel Aura search/attachment remains uncalibrated.'],
 str(ARCUM):['Own/foe artifact-creature controllers, optional search, indestructible sacrifice, foreign owner and real response invalidation are distinct. Chooser authority follows the actual target controller input and no forged target is used.'],
 str(WAY):['Real activation eligibility and an actual response changing the land comparison are independent; the condition applies at activation, not resolution. Reveal visibility is not inferred from card zones.']}
BEAR,GIANT,FOREST,PLAINS,ISLAND,STONE='Grizzly Bears','Hill Giant','Forest','Plains','Island','Mind Stone'

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,csvid):
 pin=profiles()['sources'].get(record.get('name',''))
 if csvid not in SOURCES or not pin or pin['registry']['csvid']!=csvid or not exact(record,pin['oracle']):raise ValueError('whole pinned search primary required')
 return dict(csvid=csvid,printed_cost=None if 'Land' in record['type_line'] else [3,0,0,1,0,0] if csvid==11566 else cost_from_oracle(record),oracle_text=record['oracle_text'],keywords=record.get('keywords',[]))
HUMAN_ONLY=set()
def variants(shape):return [v+'_'+str(p) for v in MODES[shape['csvid']] for p in (0,1) if not(p==1 and (shape['csvid'],v) in HUMAN_ONLY)]
def require_variants(shape,chosen):
 if not exact(chosen,variants(shape)):raise ValueError('exact complete search variants required')
def spec(declaration,oracle):
 pin=profiles()['sources'].get(oracle.get('name','')) if oracle else None
 if not pin:raise ValueError('pinned source required')
 shape=classify(oracle,pin['registry']['csvid'])
 if declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int or declaration['version']!=2 or not exact(declaration.get('params'),shape) or declaration.get('oracle_text')!=oracle['oracle_text']:raise ValueError('exact version2 search recipe required')
 require_variants(shape,declaration.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 pins=profiles()
 if set(pins)!={'sources','witnesses'} or set(SOURCES)!={p['registry']['csvid'] for p in pins['sources'].values()}:raise ValueError('complete search records required')
 for n,p in (pins['sources']|pins['witnesses']).items():
  if not exact(oracle.get(n),p['oracle']) or not exact(rows.get(n),p['registry']) or p['registry']['kind']!='card' or oracle[n]['layout']!='normal':raise ValueError('search source/witness changed: '+n)
  if n in pins['sources']:classify(oracle[n],p['registry']['csvid'])

class SearchBoard(PaidBoard):
 def __init__(self,*args):super().__init__(*args);self.balances=[list(ZERO),list(ZERO)];self.shuffles=[0,0];self.current=self.owner
 def fund(self,p,pool):super().fund(p,pool);self.balances[p]=list(pool)
 def spend(self,p,pool):
  for c,v in enumerate(pool):self.balances[p][c]-=v
  assert min(self.balances[p])>=0
 def state(self):
  self.emit('assert_unused_choices',value=0);self.emit('assert_forced_zone_choices',value=0);self.receipts(self.balances)
  for p in (0,1):self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);self.emit('assert_zone',player=p,zone=2,value=sum(o['player']==p and o['zone']=='library' for o in self.objects.values()))
 def resolve(self):self.emit('resolve');self.emit('refresh');self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.emit('assert_stack',value=0)
 def advance(self):self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current)
 def mature(self):self.advance();self.advance();self.emit('turn',player=self.owner)
 def play(self):
  self.emit('turn',player=self.owner)
  if self.csvid==VERGE:
   self.emit('play_land',ref='source',value=1);self.move('source','battlefield');self.observe('source','tapped',1)
  else:
   cost=self.cost('source');self.fund(self.owner,cost);self.emit('cast',ref='source',value=1);self.emit('assert_stack',value=1);self.spend(self.owner,cost);self.mana('assert_mana',self.owner,self.balances[self.owner]);self.resolve();self.move('source','battlefield');self.inspect_source()
  self.state()
 def deck(self,p,names,prefix='deck'):
  for i,n in enumerate(names):self.add(f'{prefix}_{i}',n,p,'library')
 def common_foreign(self):self.deck(self.foe,('Spellbook',FOREST,BEAR),'foe_deck')
 def find_ref(self,p,name):return next(r for r,o in self.objects.items() if o==dict(name=name,player=p,zone='library'))
 def choose(self,p,name=None,*,decline=False):
  if name is None:self.emit('choose_zone',player=p,value=-1)
  else:self.emit('choose_optional_zone' if decline else 'choose_zone_card',player=p,value=self.rows[name]['csvid'])
 def selected(self,p,name,zone='hand',*,tapped=False):
  r=self.find_ref(p,name);self.move(r,zone);ref='fetched_'+str(len(self.steps));self.emit('bind_hand_copy' if zone=='hand' else 'bind_permanent_copy',ref=ref,player=p,value=self.rows[name]['csvid'],index=0);self.observe(ref,'in_hand' if zone=='hand' else 'in_play',1)
  if zone=='battlefield':self.observe(ref,'tapped',int(tapped))
  return ref
 def offered(self,name,legal):self.emit('assert_offered_legal_card',index=self.rows[name]['csvid'],value=int(legal))
 def pending(self):self.emit('assert_stack',value=1);self.emit('assert_unused_choices',value=0)
 def tap_activate(self,cost,*,target=None,mode=None):
  self.fund(self.owner,cost);self.emit('can_activate',ref='source',value=1);self.emit('require_can_activate',ref='source',value=1)
  if mode:self.emit('choose_activation_mode',ref='source',player=self.owner,prop=mode,value=1)
  if target:self.emit('choose_target',ref=target,player=self.owner)
  self.emit('activate',ref='source',value=1)
  if mode:self.emit('require_activation_mode',value=1)
  self.spend(self.owner,cost);self.observe('source','tapped',1);self.pending()
 def flute(self):
  self.common_foreign();self.deck(self.owner,(GIANT,STONE,FOREST) if self.mode=='no_match' else ('Memnite',BEAR,GIANT,STONE,FOREST));self.play()
  if self.mode=='offturn':self.advance()
  x=0 if self.mode=='zero' else 4 if self.mode=='below' else 2
  cost=[x,0,0,0,0,0];self.fund(self.owner,[x+(self.mode!='repeat'),0,0,0,0,0]);self.emit('can_activate',ref='source',value=1);self.emit('choose_x',player=self.owner,value=x);self.emit('activate',ref='source',value=1);self.spend(self.owner,cost);self.observe('source','tapped',1);self.pending();self.state()
  chosen='Memnite' if x==0 else BEAR
  if self.mode=='no_match':chosen=None
  self.choose(self.owner,chosen,decline=self.mode=='fail_to_find');self.resolve();self.shuffles[self.owner]+=1
  if chosen and self.mode!='fail_to_find':self.selected(self.owner,chosen)
  self.offered(STONE,False);self.offered(GIANT,x>=4)
  self.state();self.emit('can_activate',ref='source',value=0)
  if self.mode=='tapped':self.emit('activate',ref='source',value=0);self.emit('assert_stack',value=0);self.state()
  if self.mode=='repeat':
   self.mature();self.fund(self.owner,[4,0,0,0,0,0]);self.emit('choose_x',player=self.owner,value=4);self.emit('activate',ref='source',value=1);self.spend(self.owner,[4,0,0,0,0,0]);self.pending();self.choose(self.owner,GIANT);self.resolve();self.shuffles[self.owner]+=1;self.selected(self.owner,GIANT);self.state()
 def farm(self):
  self.common_foreign();self.deck(self.owner,('Savannah',BEAR,STONE) if self.mode=='no_match' else (FOREST,'Savannah',BEAR,STONE))
  if self.mode.startswith('muscle'):self.add('muscle','Muscle Burst',self.owner,'hand');self.add('bear',BEAR,self.owner,'battlefield')
  if self.mode=='muscle_foe':self.add('grave_copy',self.name,self.foe,'graveyard')
  self.play()
  if self.mode in ('short','wrong_color'):
   pool=[1,0,0,0,0,0] if self.mode=='short' else [2,0,0,0,0,0];self.fund(self.owner,pool);self.emit('can_activate',ref='source',value=0);self.state();return
  if self.mode not in ('muscle_foe','muscle_live'):
   self.fund(self.owner,[1,0,0,1,0,0]);self.emit('can_activate',ref='source',value=1);self.emit('activate',ref='source',value=1);self.spend(self.owner,[1,0,0,1,0,0]);self.move('source','graveyard');self.observe('source','in_play',0);self.pending();self.state()
   self.choose(self.owner,None if self.mode=='no_match' else FOREST,decline=self.mode=='fail_to_find');self.resolve();self.shuffles[self.owner]+=1
   if self.mode not in ('no_match','fail_to_find'):self.selected(self.owner,FOREST,'battlefield',tapped=True)
   self.offered('Savannah',False);self.offered(BEAR,False);self.state()
  if self.mode.startswith('muscle'):
   self.fund(self.owner,[1,0,0,1,0,0]);self.emit('choose_target',ref='bear',player=self.owner);self.emit('cast',ref='muscle',value=1);self.spend(self.owner,[1,0,0,1,0,0]);self.resolve();self.move('muscle','graveyard');amount=3+(self.mode!='muscle_live');self.observe('bear','power',2+amount);self.observe('bear','toughness',2+amount);self.state();self.advance();self.observe('bear','power',2);self.observe('bear','toughness',2);self.state()
 def verge(self):
  self.common_foreign();names=('Dryad Arbor','Mistveil Plains',BEAR,ISLAND) if self.mode=='typed_nonbasic' else (FOREST,PLAINS,BEAR,ISLAND)
  if self.mode=='forest_only':names=(FOREST,BEAR,ISLAND)
  if self.mode=='plains_only':names=(PLAINS,BEAR,ISLAND)
  if self.mode=='no_match':names=(BEAR,ISLAND,STONE)
  self.deck(self.owner,names);self.play();self.emit('can_activate',ref='source',value=0)
  if self.mode=='tapped':self.state();return
  self.mature()
  if self.mode=='mana':
   self.emit('choose_activation_mode',ref='source',player=self.owner,prop='Produce mana',value=1);self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.balances[self.owner][0]+=1;self.observe('source','tapped',1);self.emit('assert_stack',value=0);self.state();return
  pool=[3 if self.mode=='typed_nonbasic' else 2,0,0,0,0,0];self.fund(self.owner,pool);self.emit('choose_activation_mode',ref='source',player=self.owner,prop='Search for lands',value=1);self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.spend(self.owner,[2,0,0,0,0,0]);self.move('source','graveyard');self.pending();self.state()
  first='Dryad Arbor' if self.mode=='typed_nonbasic' else None if self.mode in ('plains_only','no_match') else FOREST
  second='Mistveil Plains' if self.mode=='typed_nonbasic' else None if self.mode in ('forest_only','no_match') else PLAINS
  self.choose(self.owner,first,decline=self.mode=='fail_to_find');self.choose(self.owner,second,decline=self.mode=='fail_to_find');self.resolve();self.shuffles[self.owner]+=1
  if self.mode!='fail_to_find':
   for n in (first,second):
    if n:self.selected(self.owner,n,'battlefield',tapped=True)
  self.offered(BEAR,False);self.offered(ISLAND,False);self.state()
 def vanguard(self):
  self.common_foreign();self.deck(self.owner,('Ramosian Sky Marshal',BEAR,STONE) if self.mode=='no_match' else ('Defiant Falcon','Ramosian Commander','Ramosian Sky Marshal',BEAR,STONE))
  if self.mode=='defend':self.add('attacker','Kraken Hatchling',self.foe,'battlefield')
  self.play()
  if self.mode=='fresh':self.emit('can_activate',ref='source',value=0);self.state();return
  self.mature()
  if self.mode in ('defend','attack'):
   if self.mode=='defend':self.advance();self.emit('turn',player=self.foe)
   actor=self.foe if self.mode=='defend' else self.owner;attacker='attacker' if self.mode=='defend' else 'source'
   self.emit('begin_attackers');self.emit('attack',ref=attacker,value=1);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
   if self.mode=='defend':self.emit('block',ref='source',other='attacker',value=1)
   self.emit('advance_combat');self.resolve();self.observe('source','in_play',1)
   self.emit('combat_damage');self.resolve()
   if self.mode=='defend':self.observe('source','in_play',1);self.observe('attacker','in_play',1);self.observe('attacker','damage',2)
   else:self.life[self.foe]-=2
   self.emit('end_combat');self.resolve()
   if self.mode=='defend':self.move('source','graveyard');self.move('attacker','graveyard')
   self.state();return
  if self.mode=='short':self.fund(self.owner,[4,0,0,0,0,0]);self.emit('can_activate',ref='source',value=0);self.state();return
  self.tap_activate([5,0,0,0,0,0]);self.state();chosen='Defiant Falcon' if self.mode=='below' else 'Ramosian Commander'
  self.choose(self.owner,None if self.mode=='no_match' else chosen,decline=self.mode=='fail_to_find');self.resolve();self.shuffles[self.owner]+=1
  if self.mode not in ('no_match','fail_to_find'):self.selected(self.owner,chosen,'battlefield')
  self.offered('Ramosian Sky Marshal',False);self.offered(BEAR,False);self.offered(STONE,False);self.state()
 def arcum(self):
  self.common_foreign();self.deck(self.owner,(STONE,'Manakin',BEAR,FOREST));target_player=self.foe if self.mode=='foe' else self.owner
  if self.mode=='foe':self.deck(self.foe,('Spellbook','Manakin'),prefix='foe_search')
  self.add('victim',BEAR if self.mode=='wrong_type' else 'Darksteel Myr' if self.mode=='indestructible' else 'Manakin',target_player,'battlefield',opponent_owned=self.mode=='foreign_owned')
  if self.mode=='target_lost':self.add('response','Boomerang',self.foe,'hand')
  if self.mode=='indestructible':self.add('destroy_witness','Murder',self.foe,'hand')
  self.play()
  if self.mode!='fresh':self.mature()
  allowed=self.mode not in ('fresh','wrong_type');self.emit('can_activate',ref='source',value=int(allowed))
  if not allowed:self.state();return
  if self.mode=='indestructible':
   fee=self.cost('destroy_witness');self.fund(self.foe,fee);self.emit('choose_target',ref='victim',player=self.foe);self.emit('cast',ref='destroy_witness',value=1);self.spend(self.foe,fee);self.resolve();self.move('destroy_witness','graveyard');self.observe('victim','in_play',1);self.state()
  self.tap_activate(ZERO,target='victim');self.state()
  if self.mode=='target_lost':
   self.fund(self.foe,[0,0,2,0,0,0])
   if self.owner==1:self.emit('choose_priority',ref='response',player=self.foe)
   self.emit('choose_target',ref='victim',player=self.foe)
   if self.owner==0:self.emit('cast',ref='response',value=1);self.emit('assert_stack',value=2)
   self.resolve();self.spend(self.foe,[0,0,2,0,0,0]);self.move('response','graveyard');self.move('victim','hand');self.state();return
  chosen='Spellbook' if self.mode=='foe' else STONE;self.choose(target_player,chosen,decline=self.mode=='decline');self.resolve()
  if self.mode=='foreign_owned':self.objects['victim']['player']=self.foe
  self.move('victim','graveyard');self.shuffles[target_player]+=1
  if self.mode!='decline':self.selected(target_player,chosen,'battlefield')
  self.offered('Manakin',False);self.state()
 def wayfarer(self):
  self.common_foreign();self.deck(self.owner,('Savannah',FOREST,BEAR,STONE));own=2 if self.mode=='own_more' else 1;foe=1 if self.mode in ('equal','own_more') else 2
  for i in range(own):self.add(f'own_land_{i}',FOREST,self.owner,'battlefield')
  for i in range(foe):self.add(f'foe_land_{i}',ISLAND,self.foe,'battlefield')
  if self.mode=='condition_lost':self.add('response','Boomerang',self.foe,'hand')
  self.play()
  if self.mode!='fresh':self.mature()
  if self.mode=='offturn':self.advance()
  pool=[0,0,0,1,0,0] if self.mode=='short' else [0,0,0,0,0,1];self.fund(self.owner,pool);allowed=self.mode not in ('fresh','equal','own_more','short');self.emit('can_activate',ref='source',value=int(allowed))
  if not allowed:self.state();return
  self.emit('activate',ref='source',value=1);self.spend(self.owner,pool);self.observe('source','tapped',1);self.pending();self.state()
  if self.mode=='condition_lost':
   self.fund(self.foe,[0,0,2,0,0,0])
   if self.owner==1:self.emit('choose_priority',ref='response',player=self.foe)
   self.emit('choose_target',ref='foe_land_0',player=self.foe)
   if self.owner==0:self.emit('cast',ref='response',value=1);self.emit('assert_stack',value=2)
  self.choose(self.owner,'Savannah',decline=self.mode=='fail_to_find');self.resolve()
  if self.mode=='condition_lost':self.spend(self.foe,[0,0,2,0,0,0]);self.move('response','graveyard');self.move('foe_land_0','hand')
  self.shuffles[self.owner]+=1
  if self.mode!='fail_to_find':self.selected(self.owner,'Savannah')
  self.offered(BEAR,False);self.offered(STONE,False);self.state()
 def run(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('present_ai_dialogs',value=1);self.emit('observe_search_filters',value=1)
  {FLUTE:self.flute,FARM:self.farm,VERGE:self.verge,VANGUARD:self.vanguard,ARCUM:self.arcum,WAY:self.wayfarer}[self.csvid]()
  if self.mode==MODES[self.csvid][0] and self.owner==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]

def trial(csvid,name,variant,rows,oracle):
 mode,seat=variant.rsplit('_',1);b=SearchBoard(csvid,name,mode,int(seat),rows,oracle);b.run();return b

def expand(name,csvid,declaration,shape,selected,rows,oracle):
 from activated_graveyard_retrieval_recipes import setup_record,action
 require_variants(shape,selected);validate_witnesses(oracle,rows);zones={v:k for k,v in ZONES.items()};names={r['csvid']:n for n,r in rows.items()};cases=[]
 if classify(oracle[name],csvid)!={k:shape[k] for k in ('csvid','printed_cost','oracle_text','keywords')}:raise ValueError('exact search model required')
 for variant in selected:
  b=trial(csvid,name,variant,rows,oracle);recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=GAPS[str(csvid)])
  cases.append(dict(name=f'{PREFIX}_{csvid}_{variant}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=recipe))
 return cases

# Calibrated six-card grammar is immutable above; these new branches are opt-in.
PILOT_IDS=frozenset(SOURCES)
GLACIERS,ZIRILAN,LIN,MOGG,SEA,POACHER,GROVE,HARVESTER,OVERLORD,LIFESPINNER,GHOST,FLESH,KNIGHT,EYE,FORGE,POD,RING,SCOPE,YISAN,LANDSCAPE,WEAPONSMITH,WOODLAND,VANNIFAR=2368,2667,4713,4720,4754,4768,5132,6353,6580,7510,8212,8925,10162,10761,11291,11566,13326,13641,14203,14475,14611,15277,19692
SOURCES.update({GLACIERS:'alliances.c',ZIRILAN:'mirage.c',LIN:'nemesis.c',MOGG:'nemesis.c',SEA:'nemesis.c',POACHER:'nemesis.c',GROVE:'invasion.c',HARVESTER:'legions.c',OVERLORD:'scourge.c',LIFESPINNER:'betrayers_of_kamigawa.c',GHOST:'innistrad.c',FLESH:'future_sight.c',KNIGHT:'conflux.c',EYE:'worldwake.c',FORGE:'scars_of_mirrodin.c',POD:'new_phyrexia.c',RING:'m14.c',SCOPE:'commander_2013.c',YISAN:'m15.c',LANDSCAPE:'commander_2014.c',WEAPONSMITH:'fate_reforged.c',WOODLAND:'battle_for_zendikar.c',VANNIFAR:'ravnica_allegiance.c'})
MODES.update({GLACIERS:('search','fail_to_find','short','foreign_owner','offturn'),ZIRILAN:('dragon_haste','fail_to_find','fresh','short','offturn'),LIN:('search2','search4','recycle','recycle_fresh','recycle_wrong'),MOGG:('search','fail_to_find','fresh','short'),SEA:('search','fail_to_find','fresh','short'),POACHER:('search','fail_to_find','fresh','short'),GROVE:('search_top','decline','shroud','self_target','short'),HARVESTER:('both','kindred_zombie','missing_zombie','missing_swamp','self_cost','short','fresh'),OVERLORD:('search','kindred_search','fail_to_find','control','control_own','short'),LIFESPINNER:('three_others','self_cost','short','fresh','fail_to_find'),GHOST:('foe','own','human_decline','indestructible','basic_probe','mana'),FLESH:('same','fail_to_find','short','offturn','nonempty_stack'),KNIGHT:('forest','plains','typed_nonbasic','grave_stats','wrong_land','fresh'),EYE:('search','fail_to_find','short','eldrazi_discount','floor','noneldrazi','colored','opponent'),FORGE:('three_others','self_cost','short','fresh','fail_to_find'),POD:('green','life','cast_life','offturn','fresh','short_generic'),RING:('one','deplete','short'),SCOPE:('two_behind','one_behind','equal','decline'),YISAN:('one','progress_three','short','fresh'),LANDSCAPE:('two_same','one','decline','mana','tapped'),WEAPONSMITH:('bow','vial','mana_artifact','mana_nonartifact','mana_ability','fresh'),WOODLAND:('two','one','decline','mana','wrong_color_mana'),VANNIFAR:('another','no_other','fresh','offturn','nonempty_stack')})
for _cid in (MOGG,SEA,POACHER):MODES[_cid]=('search','kindred_permanent','fail_to_find','fresh','short')
for _cid in set(SOURCES)-PILOT_IDS:GAPS[str(_cid)]=['Only real paid native actions and actual library offers are used. Reveal display visibility is not inferred from zones.']
GAPS[str(GLACIERS)]+=['The existing cleanup action includes normal end-step/cleanup processing; the final cleanup return is observed, not a separate end-step-versus-cleanup boundary.']
GAPS[str(GROVE)]+=['Shroud is independently probed on enchantment-creature witnesses with a real Murder target definition. Self and enemy noncreature enchantments are tested by real paid Disenchant.']
GAPS[str(OVERLORD)]+=['No game unlock flag is forged if the substantive native callback rejects this source. Both actors use the actual offered control modes. An unoffered automated strategy would need protocol triage after capture, never a rules baseline.']
GAPS[str(RING)]+=['The driver lacks a wish-counter alias. Three real searches followed by actual untap and fourth-cost denial observe depletion without seeded counters.']
GAPS[str(YISAN)]+=['The driver lacks a verse-counter alias. Real paid1/2/3 activations and exact mana-value search offers/results observe progression without seeded counters.']
GAPS[str(WEAPONSMITH)]+=['Restricted colorless mana uses the native artifact-only bucket6; real artifact casts, nonartifact rejection and an artifact activation test permitted use.']
GAPS[str(GHOST)]+=['Native AI has no optional search-decline dialog. Decline is offered only for actual human0 target controllers; the automated search can still legally fail to find. No AI strategy is baselined.']

class AdditionalSearchBoard(SearchBoard):
 def __init__(self,*a):super().__init__(*a);self.artifact_pool=[0,0]
 def inspect_source(self):
  if self.csvid==KNIGHT:
   self.observe('source','in_play',1);self.knight_stats()
  else:super().inspect_source()
 def knight_stats(self):
  n=sum(o['player']==self.owner and o['zone']=='graveyard' and 'Land' in self.oracle[o['name']]['type_line'] for o in self.objects.values());self.observe('source','power',2+n);self.observe('source','toughness',2+n)
 def state(self):
  super().state()
  for pl in (0,1):self.emit('assert_mana',player=pl,color=6,value=self.artifact_pool[pl])
  if self.csvid==KNIGHT and self.objects['source']['zone']=='battlefield':self.knight_stats()
 def play(self):
  if self.csvid in (GLACIERS,GHOST,EYE,LANDSCAPE,WOODLAND):
   self.emit('turn',player=self.owner);self.emit('play_land',ref='source',value=1);self.move('source','battlefield');self.observe('source','tapped',int(self.csvid in (GLACIERS,LANDSCAPE)));self.state();return
  if self.csvid==POD:
   life=self.mode=='cast_life';fee=[3,0,0,0 if life else 1,0,0];self.emit('turn',player=self.owner);self.fund(self.owner,fee);self.emit('choose_number',player=self.owner,value=int(life));self.emit('cast',ref='source',value=1);self.spend(self.owner,fee);self.life[self.owner]-=2*life;self.resolve();self.move('source','battlefield');self.state();return
  super().play()
 def paid(self,ref,p,fee=None,*,target=None):
  fee=self.cost(ref) if fee is None else fee;self.fund(p,fee)
  if target:self.emit('choose_target',ref=target,player=p)
  self.emit('cast',ref=ref,value=1);self.emit('assert_stack',value=1);self.spend(p,fee);self.resolve();self.move(ref,'battlefield' if 'Instant' not in self.oracle[self.objects[ref]['name']]['type_line'] and 'Sorcery' not in self.oracle[self.objects[ref]['name']]['type_line'] else 'graveyard')
 def activate(self,fee=ZERO,*,tap=True,mode=None,sacs=(),automatic=False,exile=False,number=None):
  self.fund(self.owner,fee);self.emit('can_activate',ref='source',value=1);self.emit('require_can_activate',ref='source',value=1)
  if mode:self.emit('choose_activation_mode',ref='source',player=self.owner,prop=mode,value=1)
  if number is not None:self.emit('choose_number',player=self.owner,value=number)
  if self.owner==0 and not automatic:
   for ref in sacs:self.emit('choose_target',ref=ref,player=self.owner)
  self.emit('activate',ref='source',value=1)
  if mode:self.emit('require_activation_mode',value=1)
  self.spend(self.owner,fee)
  for ref in sacs:self.move(ref,'exile' if exile else 'graveyard')
  if tap and self.objects['source']['zone']=='battlefield':self.observe('source','tapped',1)
  self.pending();self.state()
 def deny(self,pool=ZERO):self.fund(self.owner,pool);self.emit('can_activate',ref='source',value=0);self.state()
 def done(self,chosen=None,*,p=None,zone='battlefield',tapped=False,decline=False,selectors=True):
  p=self.owner if p is None else p
  if selectors:self.choose(p,chosen,decline=decline)
  self.resolve();self.shuffles[p]+=1
  result=None
  if chosen and not decline:result=self.selected(p,chosen,zone,tapped=tapped)
  self.state();return result
 def simple(self):
  target={MOGG:'Raging Goblin',SEA:'Merfolk Looter',POACHER:'Elvish Mystic',ZIRILAN:'Shivan Dragon',FLESH:GIANT,EYE:'Manakin'}[self.csvid]
  if self.mode=='kindred_permanent':target={MOGG:'Boggart Shenanigans',SEA:'Merrow Commerce',POACHER:'Prowess of the Fair'}[self.csvid]
  self.common_foreign();self.deck(self.owner,(target,BEAR,STONE,FOREST));self.play()
  if self.csvid!=FLESH:self.mature() if self.mode!='fresh' else None
  if self.mode=='fresh':self.deny([3,0,0,0,0,0]);return
  if self.mode=='offturn':self.advance()
  fee=[1,0,0,0,2,0] if self.csvid==ZIRILAN else [1,2,0,0,0,0] if self.csvid==FLESH else [7,0,0,0,0,0] if self.csvid==EYE else [3,0,0,0,0,0]
  if self.mode=='short':short=list(fee);short[0]-=1;self.deny(short);return
  if self.mode=='offturn' and self.csvid==FLESH:self.deny(fee);return
  self.activate(fee,tap=self.csvid!=FLESH,sacs=('source',) if self.csvid==FLESH else (),automatic=True)
  ref=self.done(target,zone='hand' if self.csvid==EYE else 'battlefield',decline=self.mode=='fail_to_find')
  self.offered(STONE,False)
  if self.csvid==ZIRILAN and self.mode!='fail_to_find':
   if self.mode=='dragon_haste':
    self.emit('begin_attackers');self.emit('attack',ref=ref,value=1);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.life[self.foe]-=5;self.state()
   self.emit('cleanup');self.move(self.find_card(target,self.owner,'battlefield'),'exile');self.resolve();self.state()
 def find_card(self,name,p,zone):return next(r for r,o in self.objects.items() if o==dict(name=name,player=p,zone=zone))
 def glaciers(self):
  self.common_foreign();self.deck(self.owner,(FOREST,'Savannah',BEAR))
  if self.mode=='foreign_owner':ref,pl,z,cid,_=self.setup[0];self.setup[0]=(ref,pl,z,cid,16)
  self.play();self.emit('can_activate',ref='source',value=0);self.mature()
  if self.mode=='short':self.deny();return
  if self.mode=='offturn':self.advance()
  self.activate([1,0,0,0,0,0]);self.done(FOREST,tapped=True,decline=self.mode=='fail_to_find');self.offered('Savannah',False);self.emit('cleanup');self.resolve()
  if self.mode=='foreign_owner':self.objects['source']['player']=self.foe
  self.move('source','hand');self.emit('bind_hand_copy',ref='returned_source',player=self.objects['source']['player'],value=self.csvid);self.state()
 def lin(self):
  self.common_foreign();self.deck(self.owner,('Defiant Falcon','Ramosian Commander',BEAR,STONE))
  if self.mode.startswith('recycle'):self.add('grave',BEAR if self.mode=='recycle_wrong' else 'Defiant Falcon',self.owner,'graveyard');self.add('foreign_grave','Defiant Falcon',self.foe,'graveyard')
  self.play()
  if self.mode=='recycle_wrong':self.deny([3,0,0,0,0,0]);return
  if self.mode.startswith('recycle'):
   if self.mode=='recycle':self.mature()
   self.fund(self.owner,[3,0,0,0,0,0]);self.emit('choose_activation_mode',ref='source',player=self.owner,prop='Rebel recycle',value=1);self.emit('choose_zone_card',player=self.owner,value=self.rows['Defiant Falcon']['csvid']);self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.spend(self.owner,[3,0,0,0,0,0]);self.pending();self.state();self.resolve();self.move('grave','library');self.library[self.owner].append('grave');self.emit('assert_zone_card',player=self.owner,zone=2,index=4,value=self.rows['Defiant Falcon']['csvid']);self.state();return
  self.mature();x=2 if self.mode=='search2' else 4;self.fund(self.owner,[x,0,0,0,0,0]);self.emit('choose_activation_mode',ref='source',player=self.owner,prop='Rebel search',value=1);self.emit('choose_x',player=self.owner,value=x);self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.spend(self.owner,[x,0,0,0,0,0]);self.pending();self.done('Defiant Falcon' if x==2 else 'Ramosian Commander')
 def grove(self):
  self.common_foreign();self.deck(self.owner,('Fervor',BEAR,FOREST))
  if self.mode=='shroud':self.add('friend','Nyx-Fleece Ram',self.owner,'battlefield');self.add('enemy','Nyx-Fleece Ram',self.foe,'battlefield');self.add('probe','Murder',self.foe,'hand')
  if self.mode=='self_target':self.add('disenchant','Disenchant',self.foe,'hand')
  self.play()
  if self.mode=='shroud':self.emit('can_target_creature',ref='probe',other='friend',value=0);self.emit('can_target_creature',ref='probe',other='enemy',value=1);self.state();return
  if self.mode=='self_target':self.paid('disenchant',self.foe,target='source');self.move('source','graveyard');self.state();return
  if self.mode=='short':self.deny();return
  self.activate([1,0,0,0,0,0],tap=False,sacs=('source',),automatic=True);self.choose(self.owner,'Fervor',decline=self.mode=='decline');self.resolve();self.shuffles[self.owner]+=1
  if self.mode!='decline':self.emit('assert_zone_card',player=self.owner,zone=2,index=0,value=self.rows['Fervor']['csvid'])
  self.offered(BEAR,False);self.state()
 def harvester(self):
  target='Nameless Inversion' if self.mode=='kindred_zombie' else 'Walking Corpse';names=[BEAR,FOREST]
  if self.mode!='missing_zombie':names.insert(0,target)
  if self.mode!='missing_swamp':names.insert(0,'Badlands')
  self.common_foreign();self.deck(self.owner,names)
  if self.mode!='self_cost':self.add('fuel',BEAR,self.owner,'battlefield')
  self.play()
  if self.mode=='fresh':self.deny([1,1,0,0,0,0]);return
  self.mature()
  if self.mode=='short':self.deny([0,1,0,0,0,0]);return
  self.activate([1,1,0,0,0,0],sacs=('source' if self.mode=='self_cost' else 'fuel',));first=None if self.mode=='missing_zombie' else target;second=None if self.mode=='missing_swamp' else 'Badlands';self.choose(self.owner,first);self.choose(self.owner,second);self.resolve();self.shuffles[self.owner]+=1
  for n in (first,second):
   if n:self.selected(self.owner,n,'hand')
  self.state()
 def triple_cost(self):
  spirit=self.csvid==LIFESPINNER;fuel='Lantern Kami' if spirit else 'Spellbook';target='Myojin of Cleansing Fire' if spirit else STONE
  self.common_foreign();self.deck(self.owner,(target,BEAR,FOREST));count=1 if self.mode=='short' else 2 if self.mode=='self_cost' else 3
  for i in range(count):self.add(f'fuel_{i}',fuel,self.owner,'battlefield')
  self.play()
  if self.mode=='fresh':self.deny();return
  self.mature()
  if self.mode=='short':self.deny();return
  refs=[f'fuel_{i}' for i in range(count)]
  if self.mode=='self_cost':refs.insert(0,'source')
  self.activate(sacs=refs);fetched=self.done(target,decline=self.mode=='fail_to_find')
  if spirit and fetched:self.emit('assert_counter',ref=fetched,prop='divinity',value=0)
 def knight(self):
  self.common_foreign();self.deck(self.owner,('Savannah',BEAR,STONE));land=PLAINS if self.mode=='plains' else 'Savannah' if self.mode=='typed_nonbasic' else ISLAND if self.mode=='wrong_land' else FOREST
  self.add('fuel',land,self.owner,'battlefield')
  if self.mode=='grave_stats':
   self.add('grave1',FOREST,self.owner,'graveyard');self.add('grave2',PLAINS,self.owner,'graveyard');self.add('foreign_grave',FOREST,self.foe,'graveyard')
  self.play()
  if self.mode=='grave_stats':self.state();return
  if self.mode=='fresh':self.deny();return
  self.mature()
  if self.mode=='wrong_land':self.deny();return
  self.activate(sacs=('fuel',));self.done('Savannah')

 def eye(self):
  if self.mode in ('search','fail_to_find','short'):self.simple();return
  self.common_foreign();self.deck(self.owner,(FOREST,BEAR));name='Eldrazi Mimic' if self.mode=='floor' else GIANT if self.mode=='noneldrazi' else 'Mistform Ultimus' if self.mode=='colored' else 'Eldrazi Devastator';actor=self.foe if self.mode=='opponent' else self.owner;self.add('witness',name,actor,'hand');self.play()
  if actor!=self.current:self.advance();self.emit('turn',player=actor)
  fee=self.cost('witness');fee[0]-=0 if self.mode in ('noneldrazi','colored','opponent') else min(2,fee[0]);self.paid('witness',actor,fee);self.state()
 def overlord(self):
  target='Nameless Inversion' if self.mode=='kindred_search' else 'Sliver Construct';self.common_foreign();self.deck(self.owner,(target,BEAR,STONE));control=self.mode.startswith('control')
  if control:self.add('victim','Sliver Construct',self.owner if self.mode=='control_own' else self.foe,'battlefield')
  if self.mode=='control':self.add('removal','Murder',self.foe,'hand')
  self.play()
  if self.mode=='short':self.deny([2,0,0,0,0,0]);return
  self.fund(self.owner,[3,0,0,0,0,0]);label='Control a Sliver' if control else 'Search for a Sliver';self.emit('choose_activation_mode',ref='source',player=self.owner,prop=label,value=1)
  if control:self.emit('choose_target',ref='victim',player=self.owner)
  self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.spend(self.owner,[3,0,0,0,0,0]);self.pending();self.state()
  if control:
   self.resolve();self.objects['victim']['player']=self.owner;self.emit('bind_permanent_copy',ref='controlled',player=self.owner,value=self.rows['Sliver Construct']['csvid']);self.observe('controlled','in_play',1);self.state()
   if self.mode=='control':self.paid('removal',self.foe,target='source');self.move('source','graveyard');self.observe('controlled','in_play',1);self.state()
  else:self.done(target,zone='hand',decline=self.mode=='fail_to_find');self.offered(BEAR,False)
 def ghost(self):
  self.common_foreign();self.deck(self.owner,(FOREST,'Savannah',BEAR));controller=0 if self.mode=='human_decline' else self.owner if self.mode in ('own','basic_probe') else self.foe
  victim=FOREST if self.mode=='basic_probe' else 'Darksteel Citadel' if self.mode=='indestructible' else 'Savannah';self.add('victim',victim,controller,'battlefield');self.play()
  if self.mode=='mana':self.emit('choose_activation_mode',ref='source',player=self.owner,prop='Produce mana',value=1);self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.balances[self.owner][0]+=1;self.state();return
  if self.mode=='basic_probe':self.emit('probe_activation_target',ref='source',other='victim',index=1,value=1);self.state();return
  self.emit('choose_activation_mode',ref='source',player=self.owner,prop='Kill a land',value=1);self.emit('choose_target',ref='victim',player=self.owner);self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.move('source','graveyard');self.pending();self.state()
  if controller==0:self.emit('choose_dialog',player=0,value=int(self.mode=='human_decline'))
  if self.mode!='human_decline':self.choose(controller,FOREST)
  self.resolve()
  if self.mode!='indestructible':self.move('victim','graveyard')
  if self.mode!='human_decline':self.shuffles[controller]+=1;self.selected(controller,FOREST,'battlefield')
  self.state()
 def evolve(self):
  flesh=self.csvid==FLESH;pod=self.csvid==POD;target=GIANT if flesh else 'Centaur Courser';self.common_foreign();self.deck(self.owner,(target,BEAR,STONE,FOREST))
  if not flesh and self.mode!='no_other':self.add('fuel',BEAR,self.owner,'battlefield')
  if self.mode=='nonempty_stack':self.add('timing_spell','Giant Growth',self.owner,'hand')
  self.play()
  if not flesh and not pod and self.mode!='fresh':self.mature()
  if self.mode=='offturn':self.advance();self.deny([1,2,0,0,0,0] if flesh else [1,0,0,1,0,0] if pod else ZERO);return
  if self.mode=='nonempty_stack':
   t='source' if flesh else 'fuel';self.fund(self.owner,[0,0,0,1,0,0]);self.emit('choose_target',ref=t,player=self.owner);self.emit('cast',ref='timing_spell',value=1);self.spend(self.owner,[0,0,0,1,0,0]);self.emit('assert_stack',value=1);self.fund(self.owner,[1,2,0,0,0,0] if flesh else ZERO);self.emit('can_activate',ref='source',value=0);self.resolve();self.move('timing_spell','graveyard');self.observe(t,'power',6 if flesh else 5);self.state();return
  if self.mode in ('no_other','short_generic') or self.mode=='fresh' and not pod:self.deny();return
  if self.mode=='short':self.deny([0,2,0,0,0,0]);return
  fee=[1,2,0,0,0,0] if flesh else [1,0,0,0 if self.mode=='life' else 1,0,0] if pod else list(ZERO);life=pod and self.mode=='life';self.fund(self.owner,fee);self.emit('can_activate',ref='source',value=1);self.emit('require_can_activate',ref='source',value=1)
  if pod:self.emit('choose_number',player=self.owner,value=int(life))
  if not flesh and self.owner==0:self.emit('choose_target',ref='fuel',player=self.owner)
  self.emit('activate',ref='source',value=1);self.spend(self.owner,fee);self.life[self.owner]-=2*life;self.move('source' if flesh else 'fuel','graveyard')
  if not flesh:self.observe('source','tapped',1)
  self.pending();self.state();self.done(target,decline=self.mode=='fail_to_find');self.offered(STONE,False)
 def ring(self):
  self.common_foreign();self.deck(self.owner,(FOREST,BEAR,STONE,'Spellbook'));self.play()
  if self.mode=='short':self.deny([4,0,0,0,0,0]);return
  for i,n in enumerate((FOREST,BEAR,STONE) if self.mode=='deplete' else (FOREST,)):
   if i:self.mature()
   self.activate([5,0,0,0,0,0]);self.done(n,zone='hand')
  if self.mode=='deplete':self.mature();self.deny([5,0,0,0,0,0])
 def scope_search(self):
  self.common_foreign();self.deck(self.owner,(FOREST,'Savannah',BEAR));self.add('own_land',ISLAND,self.owner,'battlefield');count=1 if self.mode=='equal' else 2 if self.mode=='one_behind' else 3
  for i in range(count):self.add(f'foe_land_{i}',ISLAND,self.foe,'battlefield')
  self.play();self.activate(sacs=('source',),automatic=True,exile=True)
  if self.mode in ('two_behind','decline'):self.choose(self.owner,FOREST,decline=self.mode=='decline')
  self.resolve();self.shuffles[self.owner]+=1
  if self.mode=='two_behind':self.selected(self.owner,FOREST,'battlefield')
  self.state()
 def yisan(self):
  self.common_foreign();self.deck(self.owner,('Elvish Mystic',BEAR,'Centaur Courser',STONE));self.play()
  if self.mode=='fresh':self.deny([2,0,0,1,0,0]);return
  self.mature()
  if self.mode=='short':self.deny([1,0,0,1,0,0]);return
  for i,n in enumerate(('Elvish Mystic',BEAR,'Centaur Courser') if self.mode=='progress_three' else ('Elvish Mystic',)):
   if i:self.mature()
   self.activate([2,0,0,1,0,0]);self.done(n);self.offered(STONE,False)
 def land_pair(self):
  landscape=self.csvid==LANDSCAPE;self.common_foreign();self.deck(self.owner,(FOREST,FOREST,PLAINS,'Savannah',BEAR));self.play()
  if landscape:
   self.emit('can_activate',ref='source',value=0)
   if self.mode=='tapped':self.state();return
   self.mature()
  if self.mode in ('mana','wrong_color_mana'):
   if self.mode=='wrong_color_mana':self.fund(self.owner,[3,0,0,0,0,0])
   if not landscape and self.owner==1:self.emit('choose_dialog',player=1,value=0)
   self.emit('activate',ref='source',value=1);self.balances[self.owner][0]+=1;self.emit('assert_stack',value=0);self.observe('source','tapped',1);self.state();return
  fee=[3,0,0,0,0,0] if landscape else [3,0,0,1,0,0];self.fund(self.owner,fee);self.emit('choose_activation_mode',ref='source',player=self.owner,prop='Tutor lands' if landscape else 'Search for lands',value=1);self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.spend(self.owner,[2,0,0,0,0,0] if landscape else fee);self.move('source','graveyard');self.pending();self.state();self.choose(self.owner,FOREST,decline=self.mode=='decline')
  if self.mode!='decline':self.choose(self.owner,None if self.mode=='one' else FOREST)
  self.resolve();self.shuffles[self.owner]+=1
  for _ in range(0 if self.mode=='decline' else 1 if self.mode=='one' else 2):self.selected(self.owner,FOREST,'battlefield',tapped=True)
  if self.mode!='decline':self.emit('assert_matching_permanents',player=self.owner,index=self.rows[FOREST]['csvid'],prop='tapped',value=1)
  self.state()
 def weaponsmith(self):
  self.common_foreign();self.deck(self.owner,('Heart-Piercer Bow','Vial of Dragonfire',STONE,BEAR))
  mana=self.mode.startswith('mana_')
  if self.mode=='mana_artifact':self.add('witness','Manakin',self.owner,'hand')
  if self.mode=='mana_nonartifact':self.add('witness',BEAR,self.owner,'hand')
  if self.mode=='mana_ability':self.add('witness','Icy Manipulator',self.owner,'battlefield');self.add('victim',BEAR,self.foe,'battlefield')
  self.play()
  if self.mode=='fresh':self.deny([0,0,1,0,0,0]);return
  self.mature()
  if not mana:
   self.activate([0,0,1,0,0,0],mode='Tutor');self.done('Heart-Piercer Bow' if self.mode=='bow' else 'Vial of Dragonfire',zone='hand');self.offered(STONE,False);return
  if self.mode=='mana_nonartifact':self.fund(self.owner,[0,0,0,1,0,0])
  self.emit('activate',ref='source',value=1);self.artifact_pool[self.owner]=2;self.observe('source','tapped',1);self.emit('assert_stack',value=0);self.emit('assert_mana',player=self.owner,color=6,value=2)
  if self.mode=='mana_artifact':
   self.emit('cast',ref='witness',value=1);self.artifact_pool[self.owner]=0;self.resolve();self.move('witness','battlefield')
  elif self.mode=='mana_nonartifact':self.emit('cast',ref='witness',value=0);self.emit('require_card',ref='witness',prop='in_hand',value=1)
  else:
   self.emit('can_activate',ref='witness',value=1);self.emit('require_can_activate',ref='witness',value=1);self.emit('choose_target',ref='victim',player=self.owner);self.emit('activate',ref='witness',value=1);self.artifact_pool[self.owner]=1;self.resolve();self.observe('victim','tapped',1)
  self.state()
 def run(self):
  for pl in (0,1):self.fund(pl,ZERO)
  self.emit('present_ai_dialogs',value=1);self.emit('observe_search_filters',value=1)
  if self.csvid in (MOGG,SEA,POACHER,ZIRILAN):self.simple()
  elif self.csvid==EYE:self.eye()
  elif self.csvid==GLACIERS:self.glaciers()
  elif self.csvid==LIN:self.lin()
  elif self.csvid==GROVE:self.grove()
  elif self.csvid==HARVESTER:self.harvester()
  elif self.csvid==OVERLORD:self.overlord()
  elif self.csvid in (LIFESPINNER,FORGE):self.triple_cost()
  elif self.csvid==GHOST:self.ghost()
  elif self.csvid in (FLESH,POD,VANNIFAR):self.evolve()
  elif self.csvid==KNIGHT:self.knight()
  elif self.csvid==RING:self.ring()
  elif self.csvid==SCOPE:self.scope_search()
  elif self.csvid==YISAN:self.yisan()
  elif self.csvid in (LANDSCAPE,WOODLAND):self.land_pair()
  elif self.csvid==WEAPONSMITH:self.weaponsmith()
  else:raise ValueError(self.csvid)
  if self.mode==MODES[self.csvid][0] and self.owner==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]

def trial(csvid,name,variant,rows,oracle):
 mode,seat=variant.rsplit('_',1);b=(SearchBoard if csvid in PILOT_IDS else AdditionalSearchBoard)(csvid,name,mode,int(seat),rows,oracle);b.run();return b
