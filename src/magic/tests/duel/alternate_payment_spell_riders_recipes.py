"""Real alternate hand-cast payments with independent whole-Oracle effects."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from death_counter_trigger_recipes import exact
from recipes import cost_from_oracle
from end_step_resources_and_conditions_recipes import Board as ResourceBoard
from upkeep_mandatory_payments_recipes import ZONES,ZERO
from activated_graveyard_retrieval_recipes import setup_record,action as ordinary_action
def action(row,zones):
 if row[0]=='end_combat_step':return dict(op=row[0],value=row[5])
 return ordinary_action(row,zones)
FAMILY='alternate_payment_spell_riders'
PREFIX='AlternatePaymentSpellRidersRecipe'
SEED=9009
PROFILE=Path(__file__).with_name('data')/'alternate_payment_spell_riders_wave9_profiles.json'
ABOLISH,GUSH,INVIGORATE,SNUFF,CONTAGION,NOURISH,SIVVI,NEEDLE=4791,4482,4503,4610,2269,7525,4764,10617
SOURCES={ABOLISH:'prophecy.c',GUSH:'mercadian_masques.c',INVIGORATE:'mercadian_masques.c',SNUFF:'mercadian_masques.c',CONTAGION:'alliances.c',NOURISH:'betrayers_of_kamigawa.c',SIVVI:'nemesis.c',NEEDLE:'zendikar.c'}
MODES={ABOLISH:('alternative','paid','dual_pitch','wrong_pitch','countered','fizzle','enchantment'),GUSH:('alternative','paid','dual_islands','one_island','foe_islands','tapped_islands','foreign_owner','countered'),INVIGORATE:('alternative','paid','dual_forest','no_forest','foe_forest','countered','cleanup'),SNUFF:('alternative','paid','dual_swamp','no_swamp','black_target','countered','indestructible'),CONTAGION:('alternative','paid_same','wrong_pitch','own_targets','countered','partial_invalid'),NOURISH:('alternative','pitch_eight','paid_three','paid_zero','wrong_pitch','countered'),SIVVI:('alternative','paid','dual_plains','no_plains','tapped_cost','countered','cleanup'),NEEDLE:('alternative','paid','own_gain','prior_turn','wrong_color','countered','self_target')}
GAPS={str(SNUFF):['Cannot-regenerate is retained in the whole pinned Oracle and actual native bury destruction. The pending-spell driver does not establish a separate proactive regeneration shield on this legacy engine; no fabricated regeneration offer is queued.'],str(NOURISH):['Pitch-color/MV witnesses are real hand cards. Shoal shared helper has player-specific availability/selection restrictions; correct free payment and effect expectations are retained, with no fake alternative selection after actual cast refusal.'],str(GUSH):['Returning lands is a casting cost, including tapped controlled Islands and nonbasic typed Islands. Foreign ownership uses the existing honest opponent_owned setup representation.'],str(CONTAGION):['Persistent -2/-1 counters are independently observed through exact P/T before and after real cleanup; no unavailable counter alias or injected counters.']}
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,cid):
 p=profiles()['sources'].get(record.get('name',''))
 if cid not in SOURCES or not p or p['registry']['csvid']!=cid or not exact(record,p['oracle']):raise ValueError('whole pinned alternate-payment source required')
 return dict(csvid=cid,printed_cost=cost_from_oracle(dict(record,mana_cost=record['mana_cost'].replace('{X}',''))) if '{X}' in record['mana_cost'] else cost_from_oracle(record),oracle_text=record['oracle_text'],keywords=record.get('keywords',[]))
def variants(s):return [m+'_'+str(p) for m in MODES[s['csvid']] for p in (0,1)]
def require_variants(s,v):
 if not exact(v,variants(s)):raise ValueError('complete alternate-payment variants required')
def spec(d,record):
 p=profiles()['sources'].get(record.get('name','')) if record else None
 if not p:raise ValueError('pinned source required')
 s=classify(record,p['registry']['csvid'])
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact version2 whole card required')
 require_variants(s,d.get('variants'));return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or {v['registry']['csvid'] for v in p['sources'].values()}!=set(SOURCES):raise ValueError('complete alternate-payment source set required')
 for n,v in (p['sources']|p['witnesses']).items():
  if not exact(oracle.get(n),v['oracle']) or not exact(rows.get(n),v['registry']) or v['registry']['kind']!='card' or oracle[n]['layout']!=('token' if n in ('Beast','Snake','Soldier') else 'normal'):raise ValueError('alternate-payment witness changed: '+n)
  if n in p['sources']:classify(oracle[n],v['registry']['csvid'])
class Board(ResourceBoard):
 def __init__(self,*args):
  super().__init__(*args);self.damage={};self.rebind=[];self.loss_counters={};self.build()
 def cost(self,r):
  return [0,0,0,2,0,0] if r=='source' and self.csvid==NOURISH else cost_from_oracle(self.oracle[self.objects[r]['name']])
 def deck(self,p,names):
  for i,n in enumerate(names):self.add(f'deck_{p}_{i}',n,p,'library')
 def state(self):
  self.emit('assert_unused_choices',value=0)
  universe={self.rows[o['name']]['csvid'] for o in self.objects.values()}
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);counts=Counter((self.rows[o['name']]['csvid'],o['zone']) for o in self.objects.values() if o['player']==p)
   for cid in sorted(universe):
    for z,k in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=k,index=cid,value=counts[cid,z])
   for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r in self.rebind:self.emit('bind_permanent_copy',ref=r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=0)
  self.rebind=[]
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[o['name']]
   if 'Creature' in rec['type_line']:
    a,b=self.boost.get(r,(0,0));n=self.loss_counters.get(r,0);self.observe(r,'power',int(rec['power'])+a-2*n);self.observe(r,'toughness',int(rec['toughness'])+b-n);self.observe(r,'damage',self.damage.get(r,0))
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  for seat in (0,1):self.deck(seat,('Forest','Island','Plains','Mountain')*2)
  if m=='countered':self.add('counter','Counterspell',q,'hand')
  if m in ('fizzle','partial_invalid'):self.add('bounce','Boomerang',q,'hand')
  if c==ABOLISH:
   self.add('victim','Underworld Dreams' if m=='enchantment' else 'Spellbook',q,'battlefield')
   if m!='paid':self.add('payment','Tundra' if m=='dual_pitch' else 'Island' if m=='wrong_pitch' else 'Plains',p,'hand')
  elif c==GUSH:
   if m!='paid':
    for i in range(1 if m=='one_island' else 2):self.add('island'+str(i),('Tundra','Volcanic Island')[i] if m=='dual_islands' else 'Island',q if m=='foe_islands' else p,'battlefield',opponent_owned=m=='foreign_owner' and i==0)
  elif c in (INVIGORATE,SNUFF,SIVVI):
   self.add('victim','Scathe Zombies' if m=='black_target' else 'Darksteel Myr' if m=='indestructible' else 'Rumbling Baloth',p if c!=SNUFF and not(c==SIVVI and m=='tapped_cost') else q,'battlefield')
   basic,dual=(('Forest','Savannah') if c==INVIGORATE else ('Swamp','Bayou') if c==SNUFF else ('Plains','Tundra'))
   if m not in ('paid','no_forest','no_swamp','no_plains'):self.add('qualifier_land',dual if m in ('dual_forest','dual_swamp','dual_plains') else basic,q if m=='foe_forest' else p,'battlefield')
   if c==SIVVI:
    self.add('tap_cost','Grizzly Bears',p,'battlefield');self.add('bolt1','Lightning Bolt',q,'hand');self.add('bolt2','Lightning Bolt',q,'hand')
    if m=='cleanup':self.add('dart','Lava Dart',q,'hand')
    if m=='tapped_cost':self.add('icy','Icy Manipulator',q,'battlefield')
  elif c==CONTAGION:
   for i in range(1 if m=='paid_same' else 2):self.add('victim'+str(i),'Rumbling Baloth',p if m=='own_targets' else q,'battlefield')
   if m!='paid_same':self.add('payment','Holy Strength' if m=='wrong_pitch' else 'Dark Ritual',p,'hand')
  elif c==NOURISH:
   if not m.startswith('paid_'):
    self.add('payment','Squire' if m=='wrong_pitch' else 'Scaled Wurm' if m=='pitch_eight' else 'Grizzly Bears',p,'hand')
    self.add('spare','Squire' if m=='wrong_pitch' else 'Craw Wurm',p,'hand')
  elif c==NEEDLE:
   if m!='paid':self.add('heal','Rest for the Weary',p,'hand')
 def begin(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1)
  if self.csvid==GUSH and self.mode=='tapped_islands':
   for r in ('island0','island1'):
    self.emit('activate',ref=r,value=1);self.tapped[r]=True;self.resolve()
   self.fund(self.owner,ZERO)
  if self.csvid==SIVVI and self.mode=='tapped_cost':
   self.fund(self.foe,[1,0,0,0,0,0]);self.emit('choose_target',ref='tap_cost',player=self.foe);self.emit('activate',ref='icy',value=1);self.pools[self.foe]=list(ZERO);self.tapped['icy']=True;self.resolve();self.tapped['tap_cost']=True
 def paid_witness(self,r,*,target=None,recipient=None):
  p=self.objects[r]['player'];self.fund(p,self.cost(r))
  if target:self.emit('choose_target',ref=target,player=p)
  if recipient is not None:self.emit('choose_player',player=p,value=recipient)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.emit('assert_stack',value=1);self.pools[p]=list(ZERO);self.mana('assert_mana',p);self.resolve();self.move(r,'graveyard')
 def denied(self,pool):
  self.fund(self.owner,pool);self.emit('cast',ref='source',value=0);self.observe('source','in_hand',1);self.emit('assert_stack',value=0);self.state()
 def plans(self):
  c,m,p=self.csvid,self.mode,self.owner
  if c in (INVIGORATE,SNUFF,SIVVI) and m!='paid':self.emit('choose_dialog',player=p,value=0)
  if c==ABOLISH:
   if m!='paid':self.emit('choose_zone_card',player=p,value=self.rows[self.objects['payment']['name']]['csvid'])
   self.emit('choose_target',ref='victim',player=p)
  elif c==GUSH and m!='paid':
   for r in ('island0','island1'):self.emit('choose_target',ref=r,player=p)
  elif c in (INVIGORATE,SNUFF):self.emit('choose_target',ref='victim',player=p)
  elif c==CONTAGION:
   for r in ('victim0','victim0' if m=='paid_same' else 'victim1'):self.emit('choose_target',ref=r,player=p)
   if m!='paid_same':self.emit('choose_zone_card',player=p,value=self.rows[self.objects['payment']['name']]['csvid'])
  elif c==NOURISH:
   self.emit('choose_dialog',player=p,value=1 if m.startswith('paid_') else 0)
   if m.startswith('paid_'):self.emit('choose_x',player=p,value=0 if m=='paid_zero' else 3)
   else:self.emit('choose_zone_card',player=p,value=self.rows[self.objects['payment']['name']]['csvid'])
  elif c==SIVVI:
   if m!='paid':self.emit('choose_target',ref='tap_cost',player=p)
   self.emit('choose_target',ref='victim',player=p)
  elif c==NEEDLE:self.emit('choose_player',player=p,value=p if m=='self_target' else self.foe)
 def pay_model(self):
  c,m,p=self.csvid,self.mode,self.owner
  if m=='paid' or m.startswith('paid_'):return
  if c==ABOLISH:self.move('payment','graveyard')
  elif c==GUSH:
   for r in ('island0','island1'):self.move(r,'hand')
  elif c==INVIGORATE:self.life[self.foe]+=3
  elif c==SNUFF:self.life[p]-=4
  elif c==CONTAGION:self.move('payment','exile');self.life[p]-=1
  elif c==NOURISH:self.move('payment','exile')
  elif c==SIVVI:self.tapped['tap_cost']=True
 def cast_source(self):
  p=self.owner;paid=self.mode=='paid' or self.mode.startswith('paid_');fee=self.cost('source') if paid else [0,1,0,0,0,0] if self.csvid==NEEDLE else list(ZERO)
  if self.csvid==NOURISH and paid:fee[0]=0 if self.mode=='paid_zero' else 3
  self.fund(p,fee);self.plans();self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.pools[p]=list(ZERO);self.pay_model();self.mana('assert_mana',p);self.emit('announce_spell',ref='source');self.state()
 def counter(self):
  q=self.foe;self.fund(q,self.cost('counter'));self.emit('cast_response',ref='counter',value=1);self.emit('require_card',ref='counter',prop='in_hand',value=0);self.pools[q]=list(ZERO);self.mana('assert_mana',q);self.emit('resolve_response');self.emit('refresh');self.move('source','graveyard');self.move('counter','graveyard');self.emit('assert_stack',value=0);self.state()
 def finish(self):
  c,m=self.csvid,self.mode
  if m=='countered':self.counter();return
  if m in ('fizzle','partial_invalid'):
   r='victim' if m=='fizzle' else 'victim1';q=self.foe;self.fund(q,self.cost('bounce'));self.emit('choose_target',ref=r,player=q);self.emit('cast_response',ref='bounce',value=1);self.pools[q]=list(ZERO);self.mana('assert_mana',q);self.emit('resolve_response');self.emit('refresh');self.move('bounce','graveyard');self.move(r,'hand')
  else:self.resolve()
  self.move('source','graveyard')
  if c==ABOLISH and m!='fizzle':self.move('victim','graveyard')
  elif c==GUSH:self.draw(self.owner,2)
  elif c==INVIGORATE:self.boost['victim']=(4,4)
  elif c==SNUFF and m!='indestructible':self.move('victim','graveyard')
  elif c==CONTAGION:
   if m=='paid_same':self.loss_counters['victim0']=2
   else:
    self.loss_counters['victim0']=1
    if m!='partial_invalid':self.loss_counters['victim1']=1
  elif c==NOURISH:self.life[self.owner]+=0 if m=='paid_zero' else 3 if m=='paid_three' else 8 if m=='pitch_eight' else 2
  elif c==NEEDLE:self.life[self.owner if m=='self_target' else self.foe]-=5;self.life[self.owner]+=5
  self.state()
 def after(self):
  c,m=self.csvid,self.mode
  if c==SIVVI:
   for r in ('bolt1','bolt2'):
    self.paid_witness(r,target='victim');self.life[self.owner]-=3;self.state()
   if m=='cleanup':
    self.emit('advance_turn');self.boost.clear();self.paid_witness('dart',target='victim');self.damage['victim']=1;self.state()
  elif c==INVIGORATE and m=='cleanup':self.emit('advance_turn');self.boost.clear();self.state()
  elif c==CONTAGION and m=='paid_same':self.emit('advance_turn');self.state()
 def run(self):
  self.begin();c,m=self.csvid,self.mode
  if c==NEEDLE and m!='paid':
   recipient=self.owner if m=='own_gain' else self.foe;self.paid_witness('heal',recipient=recipient);self.life[recipient]+=4;self.state()
   if m=='prior_turn':self.emit('advance_turn');self.current=self.foe
  negative=(m in ('wrong_pitch','one_island','foe_islands','no_forest','foe_forest','no_swamp','black_target','no_plains','tapped_cost','own_gain','prior_turn','wrong_color'))
  if negative:self.denied([0,0,0,0,1,0] if m=='wrong_color' else ZERO)
  else:self.cast_source();self.finish();self.after() if m!='countered' else None
  if m==MODES[c][0] and self.owner==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
def trial(cid,name,v,rows,oracle):
 mode,p=v.rsplit('_',1);b=Board(cid,name,mode,int(p),rows,oracle);b.run();return b
def expand(name,cid,d,s,chosen,rows,oracle):
 require_variants(s,chosen);validate_witnesses(oracle,rows)
 if classify(oracle[name],cid)!={k:s[k] for k in ('csvid','printed_cost','oracle_text','keywords')}:raise ValueError('exact registered source required')
 zones={code:n for n,code in ZONES.items()};names={r['csvid']:n for n,r in rows.items()};cases=[]
 for v in chosen:
  b=trial(cid,name,v,rows,oracle);cases.append(dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[setup_record(r,zones,names) for r in b.setup],steps=[action(r,zones) for r in b.steps],_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS.get(str(cid),[]))))
 return cases

# Opt-in follower models; the calibrated eight stay on their original Board.
PILOT_IDS=frozenset(SOURCES)
ARROW,BALOTH,BLAZING,COBRA,DISRUPTING,INFERNO,LANDGRANT,LAVABALL,LETHARGY,MASSACRE,MINDBREAK,NEMESIS,ORIM,SCORN,PITFALL,PYRO,MANTRA,SILENCE,RUNEFLARE,SCARS,SHINING,SICKENING,SNAPBACK,SUMMONING,UNMASK,WHIPLASH=10498,10501,7441,10522,7458,10569,4517,10593,10594,4715,10609,10803,4546,8990,10633,2334,4571,4746,10651,2342,7553,7559,8670,10679,4642,10710
SOURCES.update({ARROW:'zendikar.c',BALOTH:'zendikar.c',BLAZING:'betrayers_of_kamigawa.c',COBRA:'zendikar.c',DISRUPTING:'betrayers_of_kamigawa.c',INFERNO:'zendikar.c',LANDGRANT:'mercadian_masques.c',LAVABALL:'zendikar.c',LETHARGY:'zendikar.c',MASSACRE:'nemesis.c',MINDBREAK:'zendikar.c',NEMESIS:'worldwake.c',ORIM:'mercadian_masques.c',SCORN:'future_sight.c',PITFALL:'zendikar.c',PYRO:'alliances.c',MANTRA:'mercadian_masques.c',SILENCE:'nemesis.c',RUNEFLARE:'zendikar.c',SCARS:'alliances.c',SHINING:'betrayers_of_kamigawa.c',SICKENING:'betrayers_of_kamigawa.c',SNAPBACK:'time_spiral.c',SUMMONING:'zendikar.c',UNMASK:'mercadian_masques.c',WHIPLASH:'zendikar.c'})
MODES.update({PYRO:('alternative','paid','own_target','split','wrong_pitch','countered'),SNAPBACK:('alternative','paid','own_target','foreign_owner','wrong_pitch','countered'),UNMASK:('alternative','paid','own_target','lands_only','wrong_pitch','countered'),MANTRA:('alternative','paid','blue_choice','wrong_pitch','countered'),BLAZING:('alternative','paid_three','paid_zero','own_target','wrong_pitch','countered'),SICKENING:('alternative','paid_three','paid_zero','own_target','wrong_pitch','countered'),DISRUPTING:('paid_match','paid_mismatch','pitch_filter','wrong_pitch'),MINDBREAK:('alternative','paid','uncounterable','zero_spells','own_casts'),ARROW:('alternative','paid','three_attackers','own_attackers','split'),LETHARGY:('alternative','paid','two_attackers','own_attackers','cleanup'),PITFALL:('alternative','paid','extra_attacker','flying_only','own_attackers'),NEMESIS:('alternative','paid','nonwhite_attacker','copy_block','cleanup'),INFERNO:('alternative','paid','noncombat_two','one_creature','own_sources','prevented'),BALOTH:('alternative','paid','two_artifacts','own_artifact','prior_turn'),COBRA:('alternative','paid','own_destroy','creature_destroy','bounce'),MASSACRE:('alternative','paid','dual_types','wrong_owner','cleanup'),SCORN:('alternative','two_white','countered_white','nonwhite','prior_turn'),SILENCE:('alternative','paid','dual_forest','wrong_owner','countered'),LANDGRANT:('alternative','paid','nonbasic','hand_land','foe_land','fail_to_find'),RUNEFLARE:('alternative','paid','two_draws','own_draws','prior_turn','self_target'),WHIPLASH:('alternative','paid','one_entry','token_entries','foreign_owner','partial_invalid'),LAVABALL:('alternative','paid','one_entry','own_entries','indestructible'),SUMMONING:('alternative','paid','decline','no_creature','short_library','own_counter'),ORIM:('alternative','paid','creature','multi_packet','preemptive'),SCARS:('alternative','paid','player','exhausted','countered'),SHINING:('alternative','paid_one','creature','multi_packet','preemptive')})
GAPS.update({str(MINDBREAK):['Real zero-target, ordinary and uncounterable-spell exile plus three genuine prior opponent casts are covered. The substantive callback delegates to one-target Dissipate and offers no arbitrary multi-spell selection; no second target UI is fabricated. The original any-number Oracle remains exact.'],str(ORIM):['Actual damage-packet positives use the established production priority/prevention window. Correct preemptive availability is tested separately because the callback only exposes a pending-damage picker.'],str(SHINING):['Actual pending damage, source attribution and partial/repeated packet redirection are used. Human funded-pitch positives retain the correct zero-mana alternate cost; printed-color funds are a buffer, never normalized as payment. The zero/preemptive printed permission stays an independent correct assertion.'],str(SUMMONING):['Decline is human0 only. Identical unselected Forests make mandatory bottom selectors/order exact without asserting AI ordering strategy; actual selected creature versus no-creature and short windows are distinct.'],str(LANDGRANT):['Real subtype filtering, selection, hand return and shuffle are observed. Reveal visibility itself has no independent observer and is not inferred from final zones.'],str(UNMASK):['The real nonland hand picker and exact discard are observed, with both land/nonland witnesses. Informational reveal visibility is not inferred from zones.']})
_old_variants=variants
def variants(s):return [v for v in _old_variants(s) if not(s['csvid']==SUMMONING and v=='decline_1')]
class FollowerBoard(Board):
 def __init__(self,*args):
  self.dynamic={};self.extra_tough={};self.protected=False;self.attackers=[];self.copy_ordinals={};super().__init__(*args)
 def cost(self,r):
  rec=self.oracle[self.objects[r]['name']];mana=rec.get('mana_cost','').replace('{X}','')
  return list(ZERO) if mana=='{0}' else cost_from_oracle(dict(rec,mana_cost=mana))
 def state(self):
  self.emit('assert_unused_choices',value=0);universe={self.rows[o['name']]['csvid'] for o in self.objects.values()}
  for p in (0,1):
   self.emit('assert_life',player=p,value=self.life[p]);self.mana('assert_mana',p,self.pools[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p]);self.emit('assert_zone',player=p,zone=1,value=sum(o['player']==p and o['zone']=='battlefield' for o in self.objects.values()));counts=Counter((self.rows[o['name']]['csvid'],o['zone']) for o in self.objects.values() if o['player']==p)
   for cid in sorted(universe):
    for z,k in ZONES.items():self.emit('assert_zone_multiplicity',player=p,zone=k,index=cid,value=counts[cid,z])
   if self.ordered[p]:
    for i,r in enumerate(self.library[p]):self.emit('assert_zone_card',player=p,zone=2,index=i,value=self.rows[self.objects[r]['name']]['csvid'])
  for r in self.rebind:
   o=self.objects[r];ordinal=sum(x!=r and y['name']==o['name'] and y['player']==o['player'] and y['zone']=='battlefield' and list(self.objects).index(x)<list(self.objects).index(r) for x,y in self.objects.items());self.emit('bind_permanent_copy',ref=r,player=o['player'],value=self.rows[o['name']]['csvid'],index=self.copy_ordinals.get(r,ordinal))
  self.rebind=[]
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]));rec=self.oracle[o['name']]
   if 'Creature' in rec['type_line']:
    bp,bt=self.dynamic[r]['stats'] if r in self.dynamic else (int(rec['power']),int(rec['toughness']));x,y=self.boost.get(r,(0,0));self.observe(r,'power',bp+x);self.observe(r,'toughness',bt+y+self.extra_tough.get(r,0));self.observe(r,'damage',self.damage.get(r,0))
   if r in self.dynamic:
    self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop='token',value=1);self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop='color',value=self.dynamic[r]['color'])
 def begin(self):
  for p in (0,1):self.fund(p,ZERO)
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.current=self.owner
  # Actual opponent and own turn transitions clear real setup entry histories.
  for _ in range(2):self.emit('advance_turn');self.current=1-self.current
  self.emit('untap_step',player=self.current);self.emit('turn',player=self.current);self.state()
 def to_turn(self,p):
  if self.current==p:return
  self.zero();self.emit('advance_turn');self.current=p;self.boost.clear();self.damage.clear()
  self.emit('untap_step',player=p)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==p:self.tapped[r]=False
  self.emit('turn',player=p)
 def zero(self):
  for p in (0,1):self.fund(p,ZERO)
 def next_turn(self):
  self.zero();self.emit('advance_turn');self.current=1-self.current;self.boost.clear();self.damage.clear()
 def paid(self,r,*,target=None,recipient=None,hold=False):
  p=self.objects[r]['player'];rec=self.oracle[self.objects[r]['name']]
  if any(t in rec['type_line'] for t in ('Creature','Artifact','Enchantment','Sorcery')):self.to_turn(p)
  self.fund(p,self.cost(r))
  if rec['name']=='Healing Salve':self.emit('choose_dialog',player=p,value=1)
  if target:self.emit('choose_target',ref=target,player=p)
  if recipient is not None:self.emit('choose_player',player=p,value=recipient)
  self.emit('cast',ref=r,value=1);self.emit('require_card',ref=r,prop='in_hand',value=0);self.pools[p]=list(ZERO);self.mana('assert_mana',p);self.emit('announce_spell',ref=r)
  if hold:return
  if self.objects[r]['name']=='Twiddle':self.emit('choose_dialog',player=p,value=1)
  self.resolve();self.move(r,'battlefield' if any(t in rec['type_line'] for t in ('Creature','Artifact','Enchantment')) else 'graveyard')
 def token(self,name,stats,color,p=None,count=1):
  p=self.owner if p is None else p;out=[]
  for _ in range(count):
   r='created'+str(len(self.dynamic));self.objects[r]=dict(name=name,player=p,zone='battlefield');self.true_owner[r]=p;self.tapped[r]=False;self.counters[r]=0;self.dynamic[r]=dict(stats=stats,color=color);self.rebind.append(r);out.append(r)
  return out
 def start(self,fee,plans=None,response=False,*,spend=None):
  self.fund(self.owner,fee)
  if plans:plans()
  self.emit('cast_response' if response else 'cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('announce_spell',ref='source');cost=fee if spend is None else spend;self.pools[self.owner]=[a-b for a,b in zip(fee,cost)];self.mana('assert_mana',self.owner);self.emit('assert_stack',value=2 if response else 1)
 def settle_source(self):self.resolve();self.move('source','graveyard')
 def stopped(self,fee):self.denied(fee)
 def pitch(self):self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects['pitch']['name']]['csvid'])
 def counter_source(self):
  self.fund(self.foe,self.cost('counter'));self.emit('cast_response',ref='counter',value=1);self.emit('require_card',ref='counter',prop='in_hand',value=0);self.pools[self.foe]=list(ZERO);self.mana('assert_mana',self.foe);self.emit('resolve_response');self.emit('refresh');self.move('source','graveyard');self.move('counter','graveyard');self.state()
 def add_decks(self):
  for p in (0,1):
   names=('Forest',)*8 if self.csvid in (LANDGRANT,SUMMONING) else ('Forest','Island','Plains','Mountain')*2
   if self.csvid==LANDGRANT and p==self.owner:names=('Savannah' if self.mode=='nonbasic' else 'Forest','Island','Forest','Mountain')*2
   if self.csvid==SUMMONING and p==self.owner:names=('Forest','Forest','Grizzly Bears','Forest','Forest','Forest','Forest','Mountain') if self.mode!='no_creature' else ('Forest',)*7+('Mountain',)
   if self.csvid==SUMMONING and self.mode=='short_library' and p==self.owner:names=('Forest','Grizzly Bears','Mountain')
   self.deck(p,names)
 def build(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.add_decks()
  if m=='countered':self.add('counter','Counterspell',q,'hand')
  if c in (SNAPBACK,PYRO,MANTRA,UNMASK,BLAZING,SICKENING,SCARS):
   if not m.startswith('paid'):
    color={SNAPBACK:'Reach Through Mists',PYRO:'Lightning Bolt',MANTRA:'Healing Salve',UNMASK:'Dark Ritual',BLAZING:'Hill Giant',SICKENING:'Bog Wraith',SCARS:'Healing Salve'}[c];self.add('pitch',('Dark Ritual' if c==MANTRA else 'Squire') if m=='wrong_pitch' else color,p,'hand')
    if c in (BLAZING,SICKENING):self.add('pitch_spare','Squire' if m=='wrong_pitch' else 'Shivan Dragon' if c==BLAZING else 'Sengir Vampire',p,'hand')
   if c==UNMASK:
    actor=p if m=='own_target' else q
    if m!='lands_only':self.add('discard','Lightning Bolt',actor,'hand')
    self.add('land_hand','Forest',actor,'hand')
   elif c in (SNAPBACK,BLAZING,SICKENING):self.add('victim','Spined Wurm' if c==SICKENING and not m.startswith('paid') else 'Rumbling Baloth',p if m=='own_target' else q,'battlefield',opponent_owned=m=='foreign_owner')
   elif c in (PYRO,MANTRA):
    for i in (0,1):self.add('victim'+str(i),'Rumbling Baloth',p if (c==MANTRA and i==0) or (c==PYRO and m=='own_target') else q,'battlefield')
    if c==MANTRA:self.add('red_probe','Lightning Bolt',p,'hand');self.add('blue_probe','Boomerang',q,'hand');self.add('sweep','Pyroclasm',p,'hand')
   elif c==SCARS:
    self.add('victim','Wall of Stone',p,'battlefield')
    for i in range(3):self.add('hurt'+str(i),'Lightning Bolt' if i<2 else 'Shock',q,'hand')
  elif c in (BALOTH,COBRA,MASSACRE,SCORN,SILENCE):
   if c==BALOTH:
    if m!='paid':
     for i in range(2 if m=='two_artifacts' else 1):self.add('history'+str(i),'Spellbook',p if m=='own_artifact' else q,'hand')
   elif c==COBRA:
    self.add('victim','Rumbling Baloth' if m=='creature_destroy' else 'Spellbook',p,'battlefield');self.add('destroy','Boomerang' if m=='bounce' else 'Murder' if m=='creature_destroy' else 'Disenchant',p if m=='own_destroy' else q,'hand')
   else:
    if c==MASSACRE:
     if m!='paid':self.add('swamp','Bayou' if m=='dual_types' else 'Swamp',q if m=='wrong_owner' else p,'battlefield');self.add('plains','Tundra' if m=='dual_types' else 'Plains',q,'battlefield')
     self.add('small','Grizzly Bears',p,'battlefield');self.add('large','Rumbling Baloth',q,'battlefield')
    else:
     self.add('own_enchant','Fervor',p,'battlefield');self.add('foe_enchant','Underworld Dreams',q,'battlefield')
     if c==SILENCE and m!='paid':self.add('forest','Savannah' if m=='dual_forest' else 'Forest',q if m=='wrong_owner' else p,'battlefield')
     if c==SCORN:
      for i in range(2 if m=='two_white' else 1):self.add('history'+str(i),'Shock' if m=='nonwhite' else 'Healing Salve',p,'hand')
      if m=='countered_white':self.add('counter','Counterspell',q,'hand')
  elif c==LANDGRANT:
   if m in ('paid','hand_land'):self.add('land_hand','Forest',p,'hand')
   if m=='foe_land':self.add('foe_land','Forest',q,'hand')
  elif c==RUNEFLARE:self.add('history','Divination' if m=='two_draws' else 'Concentrate',p if m=='own_draws' else q,'hand') if m!='paid' else None
  elif c in (ARROW,LETHARGY,PITFALL,NEMESIS,INFERNO):self.build_combat()
  elif c==WHIPLASH:self.build_whiplash()
  elif c==LAVABALL:self.build_lavaball()
  elif c in (MINDBREAK,DISRUPTING,SUMMONING):self.build_stack()
  elif c in (ORIM,SHINING):self.build_prevention()
  else:raise ValueError(c)
 def common_pitch(self):
  c,m,p=self.csvid,self.mode,self.owner;paid=m.startswith('paid');variable=c in (BLAZING,SICKENING);fee=self.cost('source') if paid else list(ZERO)
  if variable and paid:fee[0]=0 if m=='paid_zero' else 3
  if m=='wrong_pitch':self.stopped(ZERO);return
  def plans():
   if c==PYRO:
    for i in range(4):self.emit('choose_target',ref='victim'+str(i%2 if m=='split' else 0),player=p)
   if variable:
    self.emit('choose_dialog',player=p,value=int(paid))
    if paid:self.emit('choose_x',player=p,value=0 if m=='paid_zero' else 3)
   if not paid:self.pitch()
   if c in (SNAPBACK,BLAZING,SICKENING):self.emit('choose_target',ref='victim',player=p)
   if c==UNMASK:self.emit('choose_player',player=p,value=p if m=='own_target' else self.foe)
  self.start(fee,plans)
  if not paid:self.move('pitch','exile')
  self.state()
  if m=='countered':self.counter_source();return
  if c==MANTRA:self.emit('choose_color',player=p,value=2 if m=='blue_choice' else 4)
  if c==UNMASK:
   if m=='lands_only':self.emit('choose_zone',player=p,value=-1)
   else:self.emit('choose_zone_card',player=p,value=self.rows['Lightning Bolt']['csvid'])
  self.settle_source()
  if c==SNAPBACK:self.move('victim','hand')
  elif c==UNMASK and m!='lands_only':self.move('discard','graveyard')
  elif c==PYRO:
   if m=='split':
    for r in ('victim0','victim1'):self.damage[r]=2
   else:self.move('victim0','graveyard')
  elif variable:
   x=0 if m=='paid_zero' else 3 if paid else 4
   if c==SICKENING and x>=int(self.oracle[self.objects['victim']['name']]['toughness']):self.move('victim','graveyard')
   else:self.boost['victim']=(x,0) if c==BLAZING else (-x,-x)
  self.state()
  if c==MANTRA:
   self.emit('can_target_creature',ref='red_probe',other='victim0',value=int(m=='blue_choice'));self.emit('can_target_creature',ref='red_probe',other='victim1',value=int(m=='blue_choice'));self.emit('can_target_creature',ref='blue_probe',other='victim0',value=int(m!='blue_choice'))
   if m!='blue_choice':self.paid('sweep');self.state()
  if variable or c==MANTRA:
   self.next_turn();self.state()
   if c==MANTRA:self.emit('can_target_creature',ref='red_probe',other='victim0',value=1);self.emit('can_target_creature',ref='blue_probe',other='victim0',value=1)
 def global_and_tokens(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;eligible=m not in ('paid','own_artifact','prior_turn','own_destroy','creature_destroy','bounce','wrong_owner','nonwhite');fee=self.cost('source') if not eligible else [1,0,0,1,0,0] if c==BALOTH else [0,0,0,1,0,0] if c==COBRA else list(ZERO)
  if c==BALOTH:
   for r in [r for r in self.objects if r.startswith('history')]:self.paid(r)
   if m=='prior_turn':self.next_turn()
  elif c==COBRA and m!='paid':
   self.paid('destroy',target='victim');self.move('victim','hand' if m=='bounce' else 'graveyard')
  elif c==SCORN:
   for r in [r for r in self.objects if r.startswith('history')]:
    self.paid(r,recipient=q if m=='nonwhite' else p,hold=m=='countered_white')
    if m=='nonwhite':self.life[q]-=2
    elif m!='countered_white':self.life[p]+=3
   if m=='countered_white':
    self.fund(q,self.cost('counter'));self.emit('cast_response',ref='counter',value=1);self.emit('require_card',ref='counter',prop='in_hand',value=0);self.pools[q]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('counter','graveyard');self.move('history0','graveyard')
   if m=='prior_turn':self.next_turn();self.next_turn()
  self.state()
  if c==COBRA and m in ('own_destroy','creature_destroy','bounce'):fee=self.cost('source')
  self.start(fee)
  if c==SILENCE and eligible:self.life[q]+=6
  self.state()
  if m=='countered':self.counter_source();return
  self.settle_source()
  if c==BALOTH:self.token('Beast',(4,4),8)
  elif c==COBRA:self.token('Snake',(1,1),8,count=4)
  elif c==MASSACRE:self.move('small','graveyard');self.boost['large']=(-2,-2)
  else:self.move('own_enchant','graveyard');self.move('foe_enchant','graveyard')
  self.state()
  if c==MASSACRE:self.next_turn();self.state()
 def grant_land(self):
  p=self.owner;m=self.mode
  if m=='hand_land':self.stopped(ZERO);return
  fee=self.cost('source') if m=='paid' else ZERO;self.start(fee);self.state();self.emit('choose_zone',player=p,value=-1) if m=='fail_to_find' else self.emit('choose_zone_card',player=p,value=self.rows['Savannah' if m=='nonbasic' else 'Forest']['csvid']);self.settle_source()
  if m!='fail_to_find':r=next(r for r in self.library[p] if self.objects[r]['name']==('Savannah' if m=='nonbasic' else 'Forest'));self.move(r,'hand')
  self.shuffles[p]+=1;self.ordered[p]=False;self.state()
 def runeflare(self):
  p,q,m=self.owner,self.foe,self.mode
  if m!='paid':self.paid('history');actor=self.objects['history']['player'];self.draw(actor,2 if m=='two_draws' else 3)
  if m=='prior_turn':self.next_turn();self.next_turn()
  self.state();eligible=m in ('alternative','self_target');fee=[0,0,0,0,1,0] if eligible else self.cost('source');target=p if m=='self_target' else q;n=sum(o['player']==target and o['zone']=='hand' and r!='source' for r,o in self.objects.items());self.start(fee,lambda:self.emit('choose_player',player=p,value=target));self.settle_source();self.life[target]-=n;self.state()

 def build_combat(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe;self.combat_actor=p if m=='own_attackers' else q
  if c==INFERNO:
   self.add('victim','Rumbling Baloth',q,'battlefield')
   if m in ('noncombat_two','one_creature','own_sources'):
    for i in range(1 if m=='one_creature' else 2):self.add('pinger'+str(i),'Prodigal Sorcerer',p if m=='own_sources' else q,'battlefield')
    if m=='one_creature':self.add('untap','Twiddle',p,'hand')
   elif m!='paid':
    for i in range(2):self.add('attacker'+str(i),'Grizzly Bears',q,'battlefield')
    if m=='prevented':self.add('fog','Fog',p,'hand')
   return
  count=4 if c==ARROW and m not in ('paid','three_attackers') else 3 if c==ARROW else 3 if c==LETHARGY and m not in ('paid','two_attackers') else 2 if c==LETHARGY else 1 if c==PITFALL and m not in ('paid','extra_attacker') else 2
  if c==NEMESIS:count=1 if m in ('paid','nonwhite_attacker') else 2
  for i in range(count):
   name='Rumbling Baloth' if c==LETHARGY else 'Suntail Hawk' if m=='flying_only' else 'Squire' if c==NEMESIS and i==1 else 'Grizzly Bears'
   self.add('attacker'+str(i),name,self.combat_actor,'battlefield')
  self.add('idle','Rumbling Baloth',p,'battlefield')
 def attackers_start(self):
  actor=self.combat_actor;self.to_turn(actor);self.attackers=[r for r in self.objects if r.startswith('attacker')];self.emit('begin_attackers')
  for r in self.attackers:self.emit('attack',ref=r,value=1);self.tapped[r]=True
  self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
 def combat_end(self,prevent=False):
  self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat_step',value=0)
  if not prevent:
   for r in self.attackers:
    if self.objects[r]['zone']=='battlefield':self.life[1-self.combat_actor]-=max(0,int(self.oracle[self.objects[r]['name']]['power'])+self.boost.get(r,(0,0))[0])
  self.state()
 def attacking_trap(self):
  c,m,p=self.csvid,self.mode,self.owner;self.attackers_start();target='attacker0'
  if c==ARROW:fee=self.cost('source') if m=='paid' else [1,0,0,0,0,1]
  elif c==LETHARGY:fee=self.cost('source') if m=='paid' else [0,0,1,0,0,0]
  elif c==PITFALL:fee=self.cost('source') if m=='paid' else [0,0,0,0,0,1]
  else:fee=self.cost('source') if m=='paid' else [0,2,0,0,0,0]
  if (c==ARROW and m=='three_attackers') or (c==LETHARGY and m=='two_attackers') or (c==PITFALL and m in ('extra_attacker','flying_only')) or (c==NEMESIS and m=='nonwhite_attacker'):
   self.stopped(fee);return
  def plans():
   if c==ARROW:
    for i in range(5):self.emit('choose_target',ref='attacker'+str(i%2),player=p)
   elif c!=LETHARGY:self.emit('choose_target',ref=target,player=p)
  self.start(fee,plans);self.settle_source()
  if c==ARROW:
   for r,n in (('attacker0',3),('attacker1',2)):
    if int(self.oracle[self.objects[r]['name']]['toughness'])<=n:self.move(r,'graveyard')
    else:self.damage[r]=n
  elif c==LETHARGY:
   for r in self.attackers:self.boost[r]=(-3,0)
  elif c==PITFALL:self.move(target,'graveyard')
  else:
   self.move(target,'exile');copied=self.token('Grizzly Bears',(2,2),8)[0]
  self.state()
  if c==NEMESIS and m=='copy_block':
   self.emit('block',ref=copied,other='attacker1',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat_step',value=0);self.move('attacker1','graveyard');self.damage[copied]=1;self.state()
  else:self.combat_end()
  if m=='cleanup' or c==NEMESIS:
   self.next_turn()
   if c==NEMESIS:self.objects[copied]['zone']='gone'
   self.state()
 def inferno(self):
  m,p,q=self.mode,self.owner,self.foe
  if m in ('noncombat_two','one_creature','own_sources'):
   refs=['pinger0'] if m=='one_creature' else ['pinger0','pinger1']
   for r in refs:
    actor=self.objects[r]['player'];self.emit('choose_player',player=actor,value=p);self.emit('activate',ref=r,value=1);self.tapped[r]=True;self.resolve();self.life[p]-=1
   if m=='one_creature':self.paid('untap',target='pinger0');self.tapped['pinger0']=False;actor=self.objects['pinger0']['player'];self.emit('choose_player',player=actor,value=p);self.emit('activate',ref='pinger0',value=1);self.tapped['pinger0']=True;self.resolve();self.life[p]-=1
  elif m!='paid':
   self.combat_actor=q;self.attackers_start()
   if m=='prevented':self.paid('fog')
   self.combat_end(prevent=m=='prevented')
  self.state();fee=self.cost('source') if m in ('paid','one_creature','prevented') else [0,0,0,0,1,0];self.start(fee,lambda:self.emit('choose_target',ref='victim',player=p));self.settle_source();self.move('victim','graveyard');self.state()
 def build_whiplash(self):
  p,q,m=self.owner,self.foe,self.mode
  if m in ('paid','foreign_owner','partial_invalid'):
   self.add('victim0','Rumbling Baloth',p,'battlefield',opponent_owned=m=='foreign_owner');self.add('victim1','Grizzly Bears',q,'battlefield',opponent_owned=m=='foreign_owner')
  if m=='partial_invalid':self.add('bounce','Boomerang',q,'hand')
  if m=='token_entries':self.add('history','Raise the Alarm',q,'hand')
  elif m!='paid':
   for i in range(1 if m=='one_entry' else 2):self.add('history'+str(i),'Grizzly Bears' if i else 'Elvish Mystic',q,'hand')
 def whiplash(self):
  m,p=self.mode,self.owner
  if m=='token_entries':self.paid('history');targets=self.token('Soldier',(1,1),32,self.foe,count=2);self.state()
  elif m!='paid':
   for r in [r for r in self.objects if r.startswith('history')]:self.paid(r)
   targets=['history0','history1'] if m in ('alternative','one_entry') else ['victim0','victim1']
  else:targets=['victim0','victim1']
  if m=='one_entry':self.stopped([0,0,1,0,0,0]);return
  self.state();fee=self.cost('source') if m=='paid' else [0,0,1,0,0,0]
  def plans():
   for r in targets:self.emit('choose_target',ref=r,player=p)
  self.start(fee,plans)
  if m=='partial_invalid':
   self.fund(self.foe,self.cost('bounce'));self.emit('choose_target',ref=targets[1],player=self.foe);self.emit('cast_response',ref='bounce',value=1);self.pools[self.foe]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('bounce','graveyard');self.move(targets[1],'hand');self.move('source','graveyard')
  else:self.settle_source()
  for r in targets:
   if self.objects[r]['zone']=='battlefield':
    if r in self.dynamic:self.objects[r]['zone']='gone'
    else:self.move(r,'hand')
  self.state()
 def build_lavaball(self):
  p,q,m=self.owner,self.foe,self.mode;actor=p if m=='own_entries' else q;self.land_actor=actor
  if m in ('paid','indestructible'):
   self.add('land0','Darksteel Citadel' if m=='indestructible' else 'Forest',q,'battlefield');self.add('land1','Plains',p,'battlefield')
  else:
   self.add('land0','Forest',actor,'hand')
   if m!='one_entry':self.add('ramp','Rampant Growth',actor,'hand')
   else:self.add('land1','Plains',p,'battlefield')
  self.add('small','Grizzly Bears',p,'battlefield');self.add('large','Rumbling Baloth',q,'battlefield');self.add('wall','Wall of Stone',p,'battlefield')
 def lavaball(self):
  p,m,a=self.owner,self.mode,self.land_actor
  if m not in ('paid','indestructible'):
   self.to_turn(a);self.emit('play_land',ref='land0',value=1);self.move('land0','battlefield');self.rebind.append('land0')
   if m!='one_entry':
    self.fund(a,self.cost('ramp'));self.emit('cast',ref='ramp',value=1);self.emit('require_card',ref='ramp',prop='in_hand',value=0);self.pools[a]=list(ZERO);self.emit('choose_zone_card',player=a,value=self.rows['Forest']['csvid']);self.resolve();self.move('ramp','graveyard');r=next(r for r in self.library[a] if self.objects[r]['name']=='Forest');self.move(r,'battlefield');self.tapped[r]=True;self.rebind.append(r);self.shuffles[a]+=1;self.ordered[a]=False;self.land_second=r;self.copy_ordinals['land0']=0;self.copy_ordinals[r]=1
  targets=['land0',self.land_second] if m in ('alternative','own_entries') else ['land0','land1'];self.state();fee=[3,0,0,0,2,0] if m=='alternative' else self.cost('source')
  def plans():
   for r in targets:self.emit('choose_target',ref=r,player=p)
  self.start(fee,plans);self.settle_source()
  for r in targets:
   if self.objects[r]['name']!='Darksteel Citadel':self.move(r,'graveyard')
  self.move('small','graveyard');self.move('large','graveyard');self.damage['wall']=4;self.state()
 def build_stack(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if c==SUMMONING:
   if m=='short_library':
    for i in range(2):self.add('marker'+str(i),'Spellbook',p,'battlefield')
   self.add('parent','Hill Giant',p,'hand');self.add('counter','Counterspell',p if m=='own_counter' else q,'hand')
  elif c==DISRUPTING:
   self.add('parent','Hill Giant',q,'hand')
   if m in ('pitch_filter','wrong_pitch'):self.add('pitch','Squire' if m=='wrong_pitch' else 'Giant Octopus',p,'hand');self.add('pitch_spare','Squire' if m=='wrong_pitch' else 'Mahamoti Djinn',p,'hand')
  else:
   if m!='zero_spells':self.add('parent','Terra Stomper' if m=='uncounterable' else 'Hill Giant',q,'hand')
   if m in ('alternative','own_casts'):
    for i in range(3):self.add('history'+str(i),'Spellbook',p if m=='own_casts' else q,'hand')
 def stack_spells(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if c==SUMMONING:return self.summoning()
  if c==MINDBREAK and m in ('alternative','own_casts'):
   for r in [r for r in self.objects if r.startswith('history')]:self.paid(r)
  if c==MINDBREAK and m=='zero_spells':
   self.fund(p,self.cost('source'));self.emit('can_cast',ref='source',value=1);self.emit('cast',ref='source',value=1);self.emit('require_card',ref='source',prop='in_hand',value=0);self.pools[p]=list(ZERO);self.settle_source();self.state();return
  self.paid('parent',hold=True);self.state()
  if c==MINDBREAK:
   self.start(ZERO if m=='alternative' else self.cost('source'),response=True);self.emit('resolve_response');self.emit('refresh');self.move('source','graveyard');self.move('parent','exile');self.state();return
  if m=='wrong_pitch':
   self.fund(p,ZERO);self.emit('cast_response',ref='source',value=0);self.observe('source','in_hand',1);self.resolve();self.move('parent','battlefield');self.state();return
  x=3 if m=='paid_mismatch' else 4;paid=m.startswith('paid');fee=[x,0,2,0,0,0] if paid else list(ZERO)
  def plans():
   self.emit('choose_dialog',player=p,value=int(paid))
   if paid:self.emit('choose_x',player=p,value=x)
   else:self.emit('observe_search_filters',value=1);self.emit('choose_zone_card',player=p,value=self.rows['Mahamoti Djinn']['csvid'])
   self.emit('choose_target',ref='parent',player=p)
  self.start(fee,plans,response=True)
  if not paid:self.move('pitch_spare','exile');self.emit('assert_offered_legal_card',index=self.rows['Giant Octopus']['csvid'],value=1)
  self.emit('resolve_response');self.emit('refresh');self.move('source','graveyard');self.move('parent','graveyard' if m=='paid_match' else 'battlefield');self.state()
 def summoning(self):
  m,p,q=self.mode,self.owner,self.foe
  if m!='paid':
   self.paid('parent',hold=True);actor=self.objects['counter']['player'];self.fund(actor,self.cost('counter'));self.emit('cast_response',ref='counter',value=1);self.emit('require_card',ref='counter',prop='in_hand',value=0);self.pools[actor]=list(ZERO);self.emit('resolve_response');self.emit('refresh');self.move('parent','graveyard');self.move('counter','graveyard')
  self.state();self.start(self.cost('source') if m in ('paid','own_counter') else ZERO)
  chosen=next((r for r in self.library[p][:7] if 'Creature' in self.oracle[self.objects[r]['name']]['type_line']),None);decline=m=='decline'
  if chosen and not decline:self.emit('choose_zone_card',player=p,value=self.rows['Grizzly Bears']['csvid'])
  else:self.emit('choose_zone',player=p,value=-1)
  remaining=min(7,len(self.library[p]))-int(bool(chosen and not decline))
  left=[r for r in self.library[p][:7] if r!=chosen or decline]
  for r in left[:-1]:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
  if chosen and not decline:self.emit('choose_optional_zone',player=p,value=self.rows['Forest']['csvid'])
  self.settle_source()
  top=list(self.library[p][:7])
  if chosen and not decline:self.move(chosen,'battlefield');self.rebind.append(chosen);top.remove(chosen)
  for r in top:self.library[p].remove(r);self.library[p].append(r)
  self.state()

 def build_prevention(self):
  p,q,m=self.owner,self.foe,self.mode
  if self.csvid==ORIM:
   if m!='paid':self.add('qualifier','Plains',p,'battlefield');self.add('tap_cost','Grizzly Bears',p,'battlefield')
   self.add('hurt0','Lightning Bolt',q,'hand');self.add('hurt1','Lava Dart',q,'hand')
  else:
   if m!='paid_one':self.add('pitch','Venerable Monk',p,'hand');self.add('pitch_spare','Serra Angel',p,'hand')
   self.add('pinger','Prodigal Sorcerer',q,'battlefield');self.add('untap0','Twiddle',p,'hand');self.add('untap1','Twiddle',p,'hand')
   self.add('bolt','Lightning Bolt',q,'hand')
  self.add('victim','Rumbling Baloth',p,'battlefield');self.add('redirect','Rumbling Baloth',q,'battlefield')
 def scars(self):
  p,q,m=self.owner,self.foe,self.mode;paid=m=='paid';player_target=m=='player';self.start(self.cost('source') if paid else ZERO,lambda:(None if paid else self.pitch(),self.emit('choose_player',player=p,value=p) if player_target else self.emit('choose_target',ref='victim',player=p)))
  if not paid:self.move('pitch','exile')
  self.state()
  if m=='countered':self.counter_source();return
  self.settle_source();remaining=7;prevented=0
  for i in range(3 if m=='exhausted' or player_target else 2):
   amount=3 if i<2 else 2;self.paid('hurt'+str(i),recipient=p if player_target else None,target=None if player_target else 'victim');n=min(amount,remaining);remaining-=n;prevented+=n
   if player_target:self.life[p]-=amount-n
   else:self.damage['victim']=self.damage.get('victim',0)+amount-n
   self.state()
  self.next_turn()
  if not player_target:self.extra_tough['victim']=prevented
  self.state()
 def prevention(self):
  p,q,c,m=self.owner,self.foe,self.csvid,self.mode
  if m=='preemptive':
   self.fund(p,self.cost('source'));self.emit('can_cast',ref='source',value=1);self.state();return
  creature=m=='creature';recipient='victim' if creature else p
  if c==ORIM:
   fee=self.cost('source') if m=='paid' else list(ZERO);self.fund(p,fee);self.fund(q,self.cost('hurt0'));self.emit('choose_target',ref=recipient,player=q) if isinstance(recipient,str) else self.emit('choose_player',player=q,value=recipient);self.emit('cast',ref='hurt0',value=1);self.emit('require_card',ref='hurt0',prop='in_hand',value=0);self.pools[q]=list(ZERO);self.mana('assert_mana',q)
   # Pass the ordinary spell response to use the damage prevention window.
   if p==0:self.emit('choose_priority',player=p,value=-2)
   self.emit('choose_priority',ref='source')
   if m!='paid':self.emit('choose_dialog',player=p,value=0);self.emit('choose_target',ref='tap_cost',player=p)
   self.emit('choose_damage_target',ref='victim',player=p) if creature else self.emit('choose_damage_player',player=p,value=p)
   self.resolve();self.move('hurt0','graveyard');self.move('source','graveyard');self.pools[p]=list(ZERO)
   if m!='paid':self.tapped['tap_cost']=True
   self.state();self.paid('hurt1',target='victim' if creature else None,recipient=None if creature else p);self.state();return
  # Buffer funds let the real packet callback run even when native wrongly
  # charges the colored cost for pitching. Oracle alternate payment is still0.
  paid=m=='paid_one';fee=[1,0,0,0,0,2] if paid else [0,0,0,0,0,2];self.fund(p,fee)
  if paid:
   self.fund(q,self.cost('bolt'));self.emit('choose_player',player=q,value=p);self.emit('cast',ref='bolt',value=1);self.emit('require_card',ref='bolt',prop='in_hand',value=0);self.pools[q]=list(ZERO);source='bolt'
  else:
   self.emit('choose_player',player=q,value=p);self.emit('activate',ref='pinger',value=1);self.tapped['pinger']=True;source='pinger'
  # Shoal can now be cast before damage. Wait for the packet in these reactive cases.
  if p==0:self.emit('choose_priority',player=p,value=-2)
  self.emit('choose_priority',ref='source');self.emit('choose_dialog',player=p,value=int(paid))
  if paid:self.emit('choose_x',player=p,value=1)
  else:self.pitch()
  self.emit('choose_damage_player',player=p,value=p)
  self.emit('choose_target',ref='redirect',player=p) if creature else self.emit('choose_player',player=p,value=q)
  self.resolve();self.move('source','graveyard')
  if paid:self.move('bolt','graveyard');self.pools[p]=list(ZERO);self.life[p]-=2;self.life[q]-=1
  else:
   self.move('pitch','exile')
   if creature:self.damage['redirect']=1
   else:self.life[q]-=1
  self.state()
  if not paid and m=='multi_packet':
   for i in range(2):
    self.paid('untap'+str(i),target='pinger');self.tapped['pinger']=False;self.emit('choose_player',player=q,value=p);self.emit('activate',ref='pinger',value=1);self.tapped['pinger']=True;self.resolve();self.life[q]-=1;self.state()
 def run(self):
  self.begin();c=self.csvid
  if c in (SNAPBACK,UNMASK,PYRO,MANTRA,BLAZING,SICKENING):self.common_pitch()
  elif c in (BALOTH,COBRA,MASSACRE,SCORN,SILENCE):self.global_and_tokens()
  elif c==LANDGRANT:self.grant_land()
  elif c==RUNEFLARE:self.runeflare()
  elif c in (ARROW,LETHARGY,PITFALL,NEMESIS):self.attacking_trap()
  elif c==INFERNO:self.inferno()
  elif c==WHIPLASH:self.whiplash()
  elif c==LAVABALL:self.lavaball()
  elif c in (MINDBREAK,DISRUPTING,SUMMONING):self.stack_spells()
  elif c==SCARS:self.scars()
  elif c in (ORIM,SHINING):self.prevention()
  else:raise ValueError(c)
  if self.mode==MODES[c][0] and self.owner==0:
   run=list(self.steps);blank=('','','',0,0,0,0,0);self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]
def trial(cid,name,v,rows,oracle):
 mode,p=v.rsplit('_',1);b=(Board if cid in PILOT_IDS else FollowerBoard)(cid,name,mode,int(p),rows,oracle);b.run();return b
