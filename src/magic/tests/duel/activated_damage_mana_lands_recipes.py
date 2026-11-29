"""Six exact paid activated-damage pilots. Author-only, no engine execution."""
from contextlib import closing
from copy import deepcopy
from hashlib import sha256
import argparse
import json
from pathlib import Path
import re
import sys

from case_archive import CaseArchiveReader,CaseArchiveWriter
from generate_cases import OPS,registry
from upkeep_mandatory_payments_recipes import PaidBoard,ZERO,ZONES

FAMILY='activated_damage_mana_lands';PREFIX='ActivatedDamageManaLandsRecipe';SEED=9004
RATS,CANNON,DESERT,RESERVOIR,KYREN,WORDS=1410,7062,407,16274,4514,6327
MODES={RATS:('one','two','zero','mixed_pool','removed_pending','replay'),
 CANNON:('player','creature','planeswalker','multiple_pending','target_lost','replay'),
 DESERT:('mana','end_lethal','end_nonlethal','tapped','own_attacker','target_removed','replay'),
 RESERVOIR:('player','creature','planeswalker','forty_nine','fifty_one','spells'),
 KYREN:('player','planeswalker','fresh_cost','deplete','no_own_creature','replay'),
 WORDS:('next_draw','foreign_draw','expiry','twice','replay','unfunded')}
CONTROLS=((RATS,'removed_pending',0),(RATS,'removed_pending',1),(CANNON,'target_lost',0),(CANNON,'target_lost',1))
GAPS={RATS:['Positive X with red-only funds and unavailable-payment cancellation are untested. X0 is funded with one real black mana, preserving that unspent mana, so AI positive-mana availability does not suppress the offered numeric X0 choice.'],
 CANNON:['Multiple actual activations before resolution and target loss are tested; multiplayer targets and damage replacement/prevention are untested.'],
 DESERT:['Damage uses the actual production end-of-combat trigger interface, not a fabricated direct activation window. AI declines nonlethal or own-attacker uses as its legal strategy; these omissions are input-policy annotations, not Oracle targeting/timing restrictions. Human exercises both.'],
 RESERVOIR:['Exactly50 life would pay the full printed cost and then lose by state-based action; terminal activation exit is untested. Positive51 and negative49 life boundaries are tested.'],
 KYREN:['The selected untapped own creature is a cost recipient and need not be able to use a tap-symbol ability. An arbitrary ineligible creature target attempt is not forced into the native player/planeswalker selector.'],
 WORDS:['Current handler implements a draw-time replacement shortcut instead of the printed prepaid activation. Correct funded permission1 is required before target or dependent choices; a failure stops safely. No substitute draw-time payment expectation is used.']}

def read(p):return json.loads(p.read_bytes())
def sha(p):return sha256(p.read_bytes()).hexdigest()
def write(name,v):(HERE/name).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def label(c,m,p):return f'Behavior.{PREFIX}_{c}_{m}_{p}'

class PilotBoard(PaidBoard):
 def __init__(self,*args):
  super().__init__(*args);self.wallet=[[0]*6,[0]*6]
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if c==RATS:
   self.add('weak','Elvish Mystic',p,'battlefield');self.add('wall','Dazzling Ramparts',q,'battlefield');self.add('metal','Darksteel Myr',q,'battlefield')
   if m=='removed_pending':self.add('bounce','Unsummon',q,'hand')
  if c in (CANNON,RESERVOIR):
   if m in ('creature','target_lost'):self.add('victim','Darksteel Myr' if c==RESERVOIR else 'Elvish Mystic',q,'battlefield')
   if m=='target_lost':self.add('bounce','Unsummon',q,'hand')
   if m=='planeswalker':self.add('walker','Jace Beleren',q,'hand')
  if c==RESERVOIR and m=='spells':
   self.add('first','Elvish Mystic',p,'hand');self.add('second','Spellbook',p,'hand');self.add('foreign','Spellbook',q,'hand');self.add('later','Sol Ring',p,'hand')
  if c==KYREN:
   if m!='no_own_creature':self.add('cost','Elvish Mystic',p,'hand' if m=='fresh_cost' else 'battlefield')
   else:self.add('noncreature','Sol Ring',p,'battlefield')
   self.add('foreign_cost','Elvish Mystic',q,'battlefield')
   if m=='planeswalker':self.add('walker','Jace Beleren',q,'hand')
  if c==WORDS:
   self.add('draw','Divination' if m=='twice' else 'Reach Through Mists',p,'hand')
   self.deck(p,('Forest','Forest') if m=='twice' else ('Forest',))
   if m=='foreign_draw':self.add('foreign_draw','Reach Through Mists',q,'hand');self.deck(q,('Forest',))
  if c==DESERT and m!='mana':
   self.attacker=p if m=='own_attacker' else q
   self.add('attacker','Goblin Tinkerer' if m=='end_nonlethal' else 'Elvish Mystic',self.attacker,'battlefield')
   if m=='tapped':self.add('spend','Sol Ring',p,'hand')
   if m=='target_removed':self.add('bounce','Unsummon',self.attacker,'hand')

 def cost(self,ref):
  cost=self.oracle[self.objects[ref]['name']].get('mana_cost','');symbols=re.findall(r'\{(\d+|[BUGRW])\}',cost)
  assert ''.join('{'+s+'}' for s in symbols)==cost and symbols
  fee=[0]*6
  for s in symbols:fee[0 if s.isdigit() else 'CBUGRW'.index(s)]+=int(s) if s.isdigit() else 1
  return fee

 def fund(self,seat,values):
  super().fund(seat,values);self.wallet[seat]=list(values)

 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)

 def cast(self,ref,*,target=None,response=False,announce=False,destination='graveyard'):
  p=self.objects[ref]['player'];self.fund(p,self.cost(ref))
  if target:self.emit('choose_target',ref=target,player=p)
  # This is a real Instant above an activation, not a pending-spell response context.
  self.emit('cast',ref=ref,value=1)
  self.wallet[p]=[0]*6;self.mana('assert_mana',p)
  self.emit('assert_stack',value=2 if response else 1)
  if announce:self.emit('announce_spell',ref=ref)
  self.resolve();self.move(ref,destination)

 def start(self):
  self.emit('turn',player=self.owner)
  self.fund(0,ZERO);self.fund(1,ZERO)
  if 'walker' in self.objects:
   self.emit('turn',player=self.foe);self.cast('walker',destination='battlefield')
   self.emit('assert_counter',ref='walker',prop='loyalty',value=3)
   self.emit('turn',player=self.owner)
  if self.csvid==DESERT:
   self.emit('play_land',ref='source',value=1);self.move('source','battlefield')
   self.observe('source','tapped',0)
  else:self.cast('source',destination='battlefield',announce=self.csvid==RESERVOIR)
  self.observe('source','in_play',1)
  if self.csvid==RATS:self.inspect_source()
  self.state()

 def target(self,ref=None):
  if ref:self.emit('choose_target',ref=ref,player=self.owner)
  else:self.emit('choose_player',player=self.owner,value=self.foe)

 def activate(self,fee=ZERO,*,target=None,stack=1,life=0):
  self.fund(self.owner,fee);self.emit('require_can_activate',ref='source',value=1)
  self.target(target);self.emit('activate',ref='source',value=1)
  self.wallet[self.owner]=[0]*6;self.life[self.owner]-=life
  self.mana('assert_mana',self.owner);self.emit('assert_life',player=self.owner,value=self.life[self.owner])
  self.emit('assert_stack',value=stack)

 def rats(self):
  x=0 if self.mode=='zero' else 2 if self.mode in ('two','mixed_pool','replay') else 1
  pool=[0,max(x,1),0,0,2 if self.mode=='mixed_pool' else 0,0]
  self.fund(self.owner,pool);self.emit('require_can_activate',ref='source',value=1)
  self.emit('choose_x',player=self.owner,value=x);self.emit('activate',ref='source',value=1)
  self.wallet[self.owner][1]-=x;self.mana('assert_mana',self.owner,self.wallet[self.owner])
  self.emit('assert_stack',value=1);self.inspect_source()
  if self.mode=='removed_pending':self.cast('bounce',target='source',response=True);self.move('source','hand')
  else:self.resolve()
  for p in (0,1):self.life[p]-=x
  if x:
   self.move('weak','graveyard')
   if self.mode!='removed_pending':self.move('source','graveyard')
  self.observe('wall','damage',x);self.observe('metal','damage',x)
  self.state()

 def cannon(self):
  target='walker' if self.mode=='planeswalker' else 'victim' if self.mode in ('creature','target_lost') else None
  self.activate([2,0,0,0,0,0],target=target)
  self.observe('source','in_play',1) # Sacrifice is an effect, not an activation cost.
  if self.mode=='multiple_pending':
   self.activate([2,0,0,0,0,0],stack=2);self.observe('source','in_play',1)
  if self.mode=='target_lost':
   self.cast('bounce',target='victim',response=True);self.move('victim','hand')
  else:
   self.resolve();self.move('source','graveyard')
   if target=='walker':self.emit('assert_counter',ref='walker',prop='loyalty',value=2)
   elif target=='victim':self.move('victim','graveyard')
   else:self.life[self.foe]-=2 if self.mode=='multiple_pending' else 1
  self.state()

 def reservoir(self):
  if self.mode=='spells':
   self.cast('first',announce=True,destination='battlefield');self.life[self.owner]+=2;self.state()
   self.cast('second',announce=True,destination='battlefield');self.life[self.owner]+=3;self.state()
   self.cast('foreign',announce=True,destination='battlefield');self.state()
   self.emit('advance_turn');self.emit('advance_turn')
   self.cast('later',announce=True,destination='battlefield');self.life[self.owner]+=1;self.state();return
  self.life[self.owner]=49 if self.mode=='forty_nine' else 51 if self.mode=='fifty_one' else 60
  self.emit('set_life',player=self.owner,value=self.life[self.owner])
  self.life[self.foe]=80;self.emit('set_life',player=self.foe,value=80)
  if self.mode=='forty_nine':self.emit('require_can_activate',ref='source',value=0);self.state();return
  target='walker' if self.mode=='planeswalker' else 'victim' if self.mode=='creature' else None
  self.activate(target=target,life=50);self.resolve()
  if target=='walker':self.move('walker','graveyard')
  elif target=='victim':self.observe('victim','damage',50)
  else:self.life[self.foe]-=50
  self.state()

 def kyren(self):
  if self.mode=='fresh_cost':
   self.cast('cost',destination='battlefield');self.observe('cost','sick',1)
  if self.mode=='no_own_creature':self.emit('require_can_activate',ref='source',value=0);self.state();return
  self.emit('require_can_activate',ref='source',value=1)
  self.emit('choose_target',ref='cost',player=self.owner)
  self.target('walker' if self.mode=='planeswalker' else None)
  self.emit('activate',ref='source',value=1);self.emit('assert_stack',value=1)
  self.observe('cost','tapped',1);self.observe('foreign_cost','tapped',0)
  self.state();self.resolve()
  if self.mode=='planeswalker':self.emit('assert_counter',ref='walker',prop='loyalty',value=2)
  else:self.life[self.foe]-=1
  if self.mode=='deplete':self.emit('require_can_activate',ref='source',value=0)
  self.state()

 def words(self):
  if self.mode=='unfunded':self.emit('require_can_activate',ref='source',value=0);self.state();return
  for _ in range(2 if self.mode=='twice' else 1):
   # No dependent target intent is queued until the real activation gate passes.
   self.activate([1,0,0,0,0,0]);self.resolve();self.state()
  if self.mode=='expiry':self.emit('advance_turn');self.emit('advance_turn')
  if self.mode=='foreign_draw':self.cast('foreign_draw');self.draw(self.foe,1);self.state()
  self.cast('draw')
  if self.mode=='expiry':self.draw(self.owner,1)
  else:self.life[self.foe]-=4 if self.mode=='twice' else 2
  self.state()

 def desert(self):
  m,p=self.mode,self.owner
  if m in ('mana','tapped'):
   self.emit('require_can_activate',ref='source',value=1);self.emit('activate',ref='source',value=1)
   self.emit('assert_stack',value=0);self.wallet[p][0]=1;self.observe('source','tapped',1);self.state()
   if m=='mana':return
   self.cast('spend',destination='battlefield')
  actor=self.attacker
  if actor!=p:self.emit('advance_turn');self.emit('untap_step',player=actor)
  self.emit('turn',player=actor);self.emit('begin_attackers');self.emit('attack',ref='attacker',value=1)
  self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat')
  self.emit('combat_damage');self.resolve();self.life[1-actor]-=1;self.state()
  if m=='target_removed':self.cast('bounce',target='attacker');self.move('attacker','hand')
  used=m not in ('tapped','target_removed') and (p==0 or (actor!=p and m!='end_nonlethal'))
  if used:
   if p==0:self.emit('choose_trigger_source',ref='source',player=p)
   self.emit('choose_target',ref='attacker',player=p)
  self.emit('end_combat_step',value=0);self.resolve()
  if used:
   if m!='end_nonlethal':self.move('attacker','graveyard')
   else:self.observe('attacker','damage',1)
  self.observe('source','tapped',int(used or m=='tapped'));self.state()

 def run(self):
  self.start();cut=len(self.steps)
  {RATS:self.rats,CANNON:self.cannon,DESERT:self.desert,RESERVOIR:self.reservoir,KYREN:self.kyren,WORDS:self.words}[self.csvid]()
  if self.mode=='replay':
   tail=deepcopy(self.steps[cut:]);self.steps[cut:]=[('capture','','','',0,0,0,0,0)]+tail+[
    ('record_state','','','',0,0,0,0,0),('ai_roundtrip','','','',0,0,0,0,0),('restore','','','',0,0,0,0,0)]+deepcopy(tail)+[('assert_recorded_state','','','',0,0,0,0,0)]

PILOTS=set(MODES)
from functools import lru_cache
from recipes import step
from library_search_recipes import wave6_exact as exact
from upkeep_damage_and_life_recipes import operations as base_operations
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'

# The six calibrated boards above are retained byte-for-byte as PilotBoard.
POST,EFREET,SQUAD,PERIMETER=2260,2420,6081,12914
SATYR,MEGALITHS,NECROPOLIS,KUMANO=13442,8954,5029,7290
MARJHAN,MOUTH,BOSK,GIANT=2224,8415,9392,14141
PYRO,EDGE,ROCKET,GORGE=8827,4740,523,3897
WIND,BLOODHALL,WUMPUS,URAMI=2357,12087,1259,7759
TREE,GORGE2,GRID,WISPS=389,15275,15135,2160
NAHIRI,AUTOMATON,RUINS,HELLKITE=15899,16824,17202,19741
FOLLOWERS={
 POST:('mana','attacker','entry_no_mountain','entry_tapped_mountain'),
 EFREET:('flying','ground_denied','expiry','target_lost'),
 SQUAD:('attacker','blocker','one_soldier','foreign_soldier','replay'),
 PERIMETER:('gate','foreign_gate','tapped_gate','repeat','replay'),
 SATYR:('pump','repeat','reflected','cleanup','wrong_color'),
 MEGALITHS:('mana','player','creature','hand_nonempty','entry_tapped'),
 NECROPOLIS:('mana','player','creature','no_creature','replay'),
 KUMANO:('player','creature','marked_exile','marker_expiry','target_lost'),
 MARJHAN:('no_island','upkeep_untap','wrong_turn','attack_no_island','attacker'),
 MOUTH:('mana','creature','no_snow','replay'),
 BOSK:('green','white','black','reveal','entry_tapped'),
 GIANT:('player','creature','mountain','no_mountain','mountain_lost'),
 PYRO:('one','repeat','end_empty','end_creature','replay'),
 EDGE:('mana','player','creature','replay'),
 ROCKET:('fresh','offturn_early','player','multiple_pending','end_destroy','indestructible'),
 GORGE:('mana','opponent','replay'),
 WIND:('creature','backlash','creator_leaves','upkeep_pay','upkeep_decline','flying'),
 BLOODHALL:('mana','player','planeswalker','replay'),
 WUMPUS:('one','repeat','replay'),
 URAMI:('mana','ogre_mana','token','foreign_land','flying'),
 TREE:('forestwalk','swampwalk','no_walk','cleanup'),
 GORGE2:('mana','player','creature','replay'),
 GRID:('player','creature','one_artifact','foreign_artifact','replay'),
 WISPS:('one','limit','next_turn','no_snow_swamp','end_empty','end_creature'),
 AUTOMATON:('opponent','repeat','wrong_color','replay'),
 RUINS:('colorless','red','opponent','foreign_desert','replay'),
 HELLKITE:('single','split','haste','flying','counter_required','replay'),
 NAHIRI:('fresh_shield','cleanup','foreign_combat','blocking_damage'),
}
MODES.update(FOLLOWERS)
LANDS={POST,MEGALITHS,NECROPOLIS,MOUTH,BOSK,EDGE,GORGE,BLOODHALL,URAMI,GORGE2,RUINS}
LAND_MODE={POST:('Damage an attacker',0),MEGALITHS:('Damage creature or player',4),
 NECROPOLIS:('Sac & damage',0),MOUTH:('Sac, Deal 4',0),EDGE:('Sac a land & damage target',0),
 GORGE:('Damage opponent',0),BLOODHALL:('Damage player/planeswalker',0),URAMI:('Summon Urami',1),
 GORGE2:('Deal damage',0),RUINS:('Sac a desert and damage opponent',0)}
FEES={POST:[1,0,0,0,0,0],EFREET:[1,0,0,0,2,0],SQUAD:ZERO,PERIMETER:ZERO,
 SATYR:[1,0,0,0,1,0],MEGALITHS:[1,0,0,0,1,0],NECROPOLIS:[4,0,0,0,1,0],KUMANO:[1,0,0,0,1,0],
 MARJHAN:[0,0,2,0,0,0],MOUTH:[4,0,0,0,0,0],GIANT:[4,0,0,0,1,0],PYRO:[0,0,0,0,1,0],
 EDGE:[4,0,0,0,0,0],ROCKET:[2,0,0,0,0,0],GORGE:[2,0,0,0,1,0],WIND:[2,0,0,1,0,0],
 BLOODHALL:[3,1,0,0,1,0],WUMPUS:[0,1,0,0,0,0],URAMI:[2,2,0,0,0,0],
 GORGE2:[4,0,0,0,1,0],GRID:ZERO,WISPS:[0,1,0,0,0,0],AUTOMATON:[3,0,0,0,1,0],RUINS:[2,0,0,0,2,0],HELLKITE:[3,0,0,0,1,0],NAHIRI:[1,0,0,0,1,0]}
for c in FOLLOWERS:
 GAPS[c]=['Multiplayer and replacement effects other than the explicit printed riders exercised here remain untested.']
GAPS[BOSK]+=['Revealed-card public presentation is acknowledged through the real human dialog, not independently observed by an opponent.']
GAPS[WIND]+=['The current observer has no direct Splinter subtype alias; token identity, creator-derived green 1/1, flying combat, real cumulative upkeep and departure damage are exercised.']
GAPS[URAMI]+=['The current observer has no Demon alias or direct legendary-supertype property; native Urami identity, black 5/5, Spirit and flying are exercised. A simultaneous second Urami legend-rule selection is untested.']
GAPS[MARJHAN]+=['The mandatory no-Island sacrifice and attack prohibition are exercised. An Island gained during the trigger response is not exercised. In AI upkeep the only eligible own creature is the source itself: its legal sacrifice leaves no permanent to untap. Human upkeep exercises untapping a surviving source with another real creature sacrificed.']
GAPS[ROCKET]+=['Fresh, intervening opponent turn and next own turn distinguish continuous-control timing. Destroy at next end step is also tested against real indestructibility.']
GAPS[NAHIRI]+=['The genuine beginning-of-combat edge is reached through production EA_FORCE_ATTACK with a freshly cast sole own creature. Mature legal-attacker flag behavior remains unobserved; this is not an Oracle timing restriction.']

class Board(PilotBoard):
 def __init__(self,*a):
  super().__init__(*a)
  if self.csvid in PILOTS:return
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if m!='end_empty':self.add('victim','Dazzling Ramparts',q,'battlefield')
  self.add('bounce','Unsummon',q,'hand') if m=='target_lost' else None
  if c in (POST,SQUAD,MARJHAN):self.add('attacker','Elvish Mystic',q,'battlefield')
  if c==POST and m!='entry_no_mountain':self.add('mountain','Mountain',p,'battlefield')
  if c==POST and m=='entry_tapped_mountain':self.setup[-1]=(*self.setup[-1][:-1],1)
  if c==EFREET:
   # Serra Angel survives two damage; its printed vigilance stays dormant here.
   self.add('flyer','Serra Angel',p if m=='flying' else q,'battlefield');self.add('ground','Elvish Mystic',q if m=='flying' else p,'battlefield')
  if c==SQUAD:
   if m not in ('one_soldier','foreign_soldier'):self.add('cost','Boros Elite',p,'battlefield')
   self.add('foreign_cost','Boros Elite',q,'battlefield')
  if c==PERIMETER:
   self.add('gate','Izzet Guildgate',q if m=='foreign_gate' else p,'battlefield')
   if m=='tapped_gate':self.setup[-1]=(*self.setup[-1][:-1],1)
   else:self.setup[-1]=(*self.setup[-1][:-1],8)
   self.add('nongate','Mountain',p,'battlefield')
  if c==SATYR and m=='reflected':self.add('dart','Lava Dart',q,'hand')
  if c==MEGALITHS:
   if m=='hand_nonempty':self.add('held','Forest',p,'hand')
   if m!='entry_tapped':self.add('ready','Twiddle',p,'hand')
  if c==NECROPOLIS and m!='no_creature':self.add('cost','Elvish Mystic',p,'battlefield')
  if c==KUMANO:
   self.add('weak','Furnace Whelp',q,'battlefield')
   if m in ('marked_exile','marker_expiry'):self.add('dart','Shock' if m=='marker_expiry' else 'Lava Dart',p,'hand')
  if c==MARJHAN:
   if m!='no_island':self.add('island','Island',p,'battlefield')
   if m=='upkeep_untap':
    if p==0:self.add('cost','Elvish Mystic',p,'battlefield')
    self.add('tap','Twiddle',p,'hand')
  if c==MOUTH and m!='no_snow':self.add('snow','Snow-Covered Mountain',p,'battlefield')
  if c==BOSK:
   if m=='reveal':self.add('tree','Bosk Banneret',p,'hand')
   elif m!='entry_tapped':self.add('ready','Twiddle',p,'hand')
  if c==GIANT and m!='no_mountain':self.add('mountain','Mountain',p,'battlefield')
  if c==GIANT and m=='mountain_lost':self.add('landkill','Stone Rain',q,'hand')
  if c in (PYRO,WISPS,WUMPUS):
   if m not in ('end_empty',):self.add('metal','Darksteel Myr',p,'battlefield')
   self.add('weak','Elvish Mystic',q,'battlefield') if m not in ('end_empty','end_creature') else None
  if c==WISPS:
   self.add('snow_swamp','Swamp' if m=='no_snow_swamp' else 'Snow-Covered Swamp',p,'battlefield')
   self.add('foreign_snow','Snow-Covered Swamp',q,'battlefield')
  if c==ROCKET and m=='indestructible':self.add('shield','Indestructibility',p,'hand')
  if c==WIND:
   self.add('metal','Darksteel Myr',p,'battlefield')
   self.add('blast','Shock',q,'hand')
   if m=='creator_leaves':self.add('remove','Disenchant',q,'hand')
   if m=='upkeep_pay':self.add('forest','Forest',p,'battlefield')
   if m=='flying':self.add('ground','Elvish Mystic',q,'battlefield')
  if c==BLOODHALL and m=='planeswalker':self.add('walker','Jace Beleren',q,'hand')
  if c==URAMI:
   self.add('land','Forest',p,'battlefield')
   if m=='foreign_land':self.add('foreign_land','Forest',q,'battlefield')
   if m=='ogre_mana':self.add('ogre','Ogre Taskmaster',p,'battlefield')
   if m=='flying':self.add('ground','Elvish Mystic',q,'battlefield')
  if c==TREE:
   self.add('ground','Dazzling Ramparts',q,'battlefield')
   if m!='no_walk':self.add('matching','Swamp' if m=='swampwalk' else 'Forest',q,'battlefield')
  if c==GRID:
   self.add('cost1','Darksteel Relic',p,'battlefield')
   if m not in ('one_artifact','foreign_artifact'):self.add('cost2','Darksteel Relic',p,'battlefield')
   self.add('foreign_cost','Darksteel Relic',q,'battlefield')
  if c==RUINS and m=='foreign_desert':self.add('foreign_desert','Desert',q,'battlefield')
  if c==HELLKITE:
   self.add('second','Darksteel Myr',q,'battlefield');self.add('ground','Elvish Mystic',q,'battlefield')
  if c==NAHIRI:
   self.add('fresh','Elvish Mystic',p,'hand');self.add('kill','Murder',q,'hand')
   if m in ('foreign_combat','blocking_damage'):self.add('attacker','Elvish Mystic',q,'battlefield')

 def cast(self,ref,**kwargs):
  # Real Twiddle asks Tap/Untap at resolution for either controller.
  start=len(self.steps);super().cast(ref,**kwargs)
  if self.csvid not in PILOTS and self.objects[ref]['name']=='Twiddle':
   resolve=next(i for i in range(start,len(self.steps)) if self.steps[i][0]=='resolve')
   self.steps.insert(resolve,('choose_dialog','','','',self.objects[ref]['player'],0 if self.csvid==MARJHAN else 1,0,0,0))

 def start(self):
  if self.csvid in PILOTS:return super().start()
  c,m,p=self.csvid,self.mode,self.owner
  self.emit('turn',player=p);self.fund(0,ZERO);self.fund(1,ZERO)
  if 'walker' in self.objects:
   self.emit('turn',player=self.foe);self.cast('walker',destination='battlefield');self.emit('assert_counter',ref='walker',prop='loyalty',value=3);self.emit('turn',player=p)
  if c in LANDS:
   if c==POST and m not in ('entry_no_mountain','entry_tapped_mountain') and p==0:self.emit('choose_target',ref='mountain',player=p)
   if c==BOSK and m=='reveal':
    self.emit('choose_zone_card',player=p,value=self.rows['Bosk Banneret']['csvid'])
    if p==0:self.emit('choose_dialog',player=p,value=0)
   self.emit('play_land',ref='source',value=1)
   self.move('source','graveyard' if c==POST and m.startswith('entry_') else 'battlefield')
   if c==POST and not m.startswith('entry_'):self.move('mountain','graveyard')
   if self.objects['source']['zone']=='battlefield':self.observe('source','tapped',int(c==MEGALITHS or (c==BOSK and m!='reveal')))
   self.resolve()
   if 'ready' in self.objects:self.cast('ready',target='source');self.observe('source','tapped',0)
  else:
   self.fund(p,self.cost('source'));self.emit('cast',ref='source',value=1);self.wallet[p]=[0]*6;self.mana('assert_mana',p);self.emit('assert_stack',value=1)
   if c==HELLKITE:self.emit('choose_dialog',player=p,value=int(m in ('haste','counter_required')))
   self.resolve();self.move('source','graveyard' if c==MARJHAN and m=='no_island' else 'battlefield')
  if self.objects['source']['zone']=='battlefield':
   self.observe('source','in_play',1)
   if c not in (GIANT,HELLKITE):self.inspect_source()
   elif c==GIANT:self.stats(5 if 'mountain' in self.objects else 4,4 if 'mountain' in self.objects else 3)
   else:self.stats(4 if m in ('haste','counter_required') else 5,4 if m in ('haste','counter_required') else 5);self.emit('assert_counter',ref='source',prop='plus1',value=0 if m in ('haste','counter_required') else 1)
  self.state()

 def stats(self,power,toughness):
  self.observe('source','power',power);self.observe('source','toughness',toughness)

 def attack_start(self,ref='attacker',actor=None,age=True):
  actor=self.foe if actor is None else actor
  if age:self.emit('advance_turn');self.emit('advance_turn')
  self.emit('turn',player=actor);self.emit('begin_attackers');self.emit('attack',ref=ref,value=1);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')

 def attack_end(self,ref,power,blocker=None,legal=False):
  if blocker:self.emit('block',ref=blocker,other=ref,value=int(legal))
  self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
  if not legal:self.life[1-self.objects[ref]['player']]-=power

 def activate_new(self,*,target=None,fee=None,before=None,stack=1,land=True):
  c,p=self.csvid,self.owner;self.fund(p,FEES[c] if fee is None else fee)
  self.emit('require_can_activate',ref='source',value=1)
  named=c in LAND_MODE and land
  if named:
   text,color=LAND_MODE[c];self.emit('choose_activation_mode',ref='source',player=p,prop=text,color=color,value=1)
  if before:before()
  if target is False:pass
  else:self.target(target)
  self.emit('activate',ref='source',value=1)
  if named:self.emit('require_activation_mode',value=1)
  self.wallet[p]=[0]*6;self.mana('assert_mana',p);self.emit('assert_stack',value=stack)

 def mana_source(self,color=0,damage=0,extra=None):
  self.fund(self.owner,ZERO);self.emit('require_can_activate',ref='source',value=1)
  if self.csvid==GORGE2 and self.owner==1:self.emit('choose_dialog',player=self.owner,value=0)
  if self.csvid in (BOSK,RUINS):self.emit('choose_color',player=self.owner,value=color)
  self.emit('activate',ref='source',value=1);self.emit('assert_stack',value=0);self.observe('source','tapped',1)
  self.wallet[self.owner][color]+=1
  if extra:self.wallet[self.owner][extra[0]]+=extra[1]
  self.life[self.owner]-=damage;self.resolve();self.state()

 def token(self,name,power,toughness,color):
  self.objects['token']=dict(name=name,player=self.owner,zone='battlefield')
  self.emit('bind_permanent_copy',ref='token',player=self.owner,value=self.rows[name]['csvid'],index=0)
  self.emit('assert_matching_permanents',player=self.owner,index=self.rows[name]['csvid'],prop='token',value=1)
  for prop,val in (('power',power),('toughness',toughness),('color',color)):self.observe('token',prop,val)

 def follower(self):
  c,m,p,q=self.csvid,self.mode,self.owner,self.foe
  if c==POST:
   if m.startswith('entry_'):self.state();return
   if m=='mana':self.mana_source(extra=(4,1));return
   self.attack_start();self.activate_new(target='attacker');self.observe('source','tapped',1);self.resolve();self.move('attacker','graveyard');self.state();return
  if c==EFREET:
   if m=='ground_denied':
    self.fund(p,FEES[c]);self.emit('probe_activation_target',ref='source',other='ground',player=p,value=0);self.state();return
   self.activate_new(target='flyer');self.observe('flyer','damage',0)
   if m=='target_lost':self.cast('bounce',target='flyer',response=True);self.move('flyer','hand')
   else:
    self.resolve();self.observe('flyer','damage',2)
    if m=='expiry':self.emit('advance_turn');self.emit('advance_turn')
    if m=='flying':self.attack_start('flyer',p,age=False)
    else:self.attack_start('flyer',q)
    self.emit('block',ref='ground',other='flyer',value=int(m!='expiry'))
   self.state();return
  if c==SQUAD:
   if m in ('one_soldier','foreign_soldier'):
    self.attack_start();self.emit('require_can_activate',ref='source',value=0);self.state();return
   self.attack_start()
   if m=='blocker':self.emit('block',ref='source',other='attacker',value=1);target='source'
   else:target='attacker'
   def costs():
    self.emit('choose_target',ref='source',player=p);self.emit('choose_target',ref='cost',player=p)
   self.activate_new(target=target,before=costs);self.observe('source','tapped',1);self.observe('cost','tapped',1);self.observe('foreign_cost','tapped',0);self.state();self.resolve()
   self.move(target,'graveyard');self.state();return
  if c==PERIMETER:
   if m in ('foreign_gate','tapped_gate'):self.emit('require_can_activate',ref='source',value=0);self.state();return
   self.activate_new(target=False,before=lambda:self.emit('choose_target',ref='gate',player=p));self.observe('gate','tapped',1);self.observe('nongate','tapped',0);self.resolve();self.life[q]-=1
   if m=='repeat':self.emit('require_can_activate',ref='source',value=0)
   self.state();return
  if c==SATYR:
   if m=='wrong_color':self.fund(p,[1,0,1,0,0,0]);self.emit('require_can_activate',ref='source',value=0);self.state();return
   if m=='reflected':self.cast('dart',target='source');self.move('source','graveyard');self.life[p]-=1;self.state();return
   for i in range(2 if m=='repeat' else 1):
    self.activate_new(target=False);self.stats(2+i,1);self.resolve();self.life[p]-=1;self.stats(3+i,1);self.state()
   if m=='cleanup':self.emit('advance_turn');self.stats(2,1);self.state()
   return
  if c in (MEGALITHS,NECROPOLIS,MOUTH,EDGE,GORGE,BLOODHALL,GORGE2,RUINS):
   if m=='entry_tapped':self.observe('source','tapped',1);self.state();return
   if m in ('mana','colorless','red'):
    self.mana_source(4 if c==MEGALITHS or m=='red' else 0,1 if m=='red' else 0);return
   if m in ('hand_nonempty','no_creature','no_snow'):
    # Global mana permission is legal even when the selected damage mode is unavailable.
    self.fund(p,ZERO);self.emit('require_can_activate',ref='source',value=1);self.state();return
   target='victim' if m=='creature' else 'walker' if m=='planeswalker' else False if c in (GORGE,RUINS) else None
   def costs():
    if c==MOUTH:self.emit('choose_target',ref='snow',player=p)
    if c in (NECROPOLIS,EDGE,RUINS) and p==0:self.emit('choose_target',ref='cost' if c==NECROPOLIS else 'source',player=p)
   self.activate_new(target=target,before=costs)
   if c in (MOUTH,EDGE,GORGE2,RUINS):self.move('source','graveyard')
   else:self.observe('source','tapped',1)
   if c==NECROPOLIS:self.move('cost','graveyard')
   if c==MOUTH:self.observe('snow','tapped',1)
   self.state();self.resolve()
   damage=4 if c==MOUTH else 2 if c in (NECROPOLIS,BLOODHALL,GORGE2,RUINS) else 1
   if target=='victim':self.observe('victim','damage',damage)
   elif target=='walker':self.emit('assert_counter',ref='walker',prop='loyalty',value=3-damage)
   else:self.life[q]-=damage
   self.state();return
  if c==BOSK:
   if m in ('entry_tapped','reveal'):self.observe('source','tapped',int(m=='entry_tapped'));self.state();return
   self.mana_source({'green':3,'white':5,'black':1}[m],int(m!='green'));return
  if c==GIANT:
   if m=='mountain_lost':self.emit('advance_turn');self.cast('landkill',target='mountain');self.move('mountain','graveyard');self.stats(4,3);self.state();return
   if m in ('mountain','no_mountain'):self.state();return
   self.activate_new(target='victim' if m=='creature' else None);self.resolve()
   if m=='creature':self.observe('victim','damage',2)
   else:self.life[q]-=2
   self.state();return
  if c==KUMANO:
   target='victim' if m=='creature' else 'weak' if m in ('marked_exile','marker_expiry','target_lost') else None
   self.activate_new(target=target)
   if m=='target_lost':self.cast('bounce',target='weak',response=True);self.move('weak','hand');self.state();return
   self.resolve()
   if target:self.observe(target,'damage',1)
   else:self.life[q]-=1
   if m in ('marked_exile','marker_expiry'):
    if m=='marker_expiry':self.emit('advance_turn');self.emit('advance_turn')
    if m=='marker_expiry':
     self.cast('dart',target='weak');self.move('weak','graveyard')
    else:self.cast('dart',target='weak');self.move('weak','exile')
   self.state();return
  if c in (PYRO,WUMPUS,WISPS):
   if m in ('end_empty','end_creature'):
    self.emit('advance_turn');self.move('source','graveyard') if m=='end_empty' else None;self.state();return
   if m=='no_snow_swamp':self.fund(p,FEES[c]);self.emit('require_can_activate',ref='source',value=0);self.state();return
   count=2 if m=='repeat' else 1
   for n in range(count):
    self.activate_new(target=False);self.resolve();self.life[p]-=1;self.life[q]-=1
    if 'weak' in self.objects:self.move('weak','graveyard')
    self.observe('metal','damage',n+1)
    if c==WUMPUS:self.observe('source','damage',n+1)
    self.state()
   if m in ('limit','next_turn'):
    self.fund(p,FEES[c]);self.emit('require_can_activate',ref='source',value=0)
    if m=='next_turn':self.emit('advance_turn');self.fund(p,FEES[c]);self.emit('require_can_activate',ref='source',value=1)
   return
  if c==AUTOMATON:
   if m=='wrong_color':self.fund(p,[3,0,0,1,0,0]);self.emit('require_can_activate',ref='source',value=0);self.state();return
   for _ in range(2 if m=='repeat' else 1):self.activate_new(target=False);self.resolve();self.life[q]-=1;self.state()
   return
  if c==ROCKET:
   if m=='fresh':self.fund(p,FEES[c]);self.emit('require_can_activate',ref='source',value=0);self.state();return
   self.emit('advance_turn')
   if m=='offturn_early':self.fund(p,FEES[c]);self.emit('require_can_activate',ref='source',value=0);self.state();return
   self.emit('advance_turn')
   if m=='indestructible':self.cast('shield',target='source',destination='battlefield')
   self.activate_new()
   if m=='multiple_pending':self.activate_new(stack=2)
   self.resolve();self.life[q]-=2 if m=='multiple_pending' else 1;self.state()
   if m in ('end_destroy','indestructible'):
    self.emit('advance_turn')
    if m=='end_destroy':self.move('source','graveyard')
    self.state()
   return
  if c==GRID:
   if m in ('one_artifact','foreign_artifact'):self.emit('require_can_activate',ref='source',value=0);self.state();return
   def costs():
    for ref in ('cost1','cost2'):self.emit('choose_target',ref=ref,player=p)
   self.activate_new(target='victim' if m=='creature' else None,before=costs)
   for ref in ('cost1','cost2'):self.observe(ref,'tapped',1)
   self.observe('foreign_cost','tapped',0);self.resolve()
   if m=='creature':self.observe('victim','damage',1)
   else:self.life[q]-=1
   self.state();return
  if c==TREE:
   if m in ('forestwalk','swampwalk'):self.emit('advance_turn');self.emit('advance_turn')
   self.activate_new(target=False,fee=[0,2,0,0,0,0] if m=='swampwalk' else [0,0,0,2,0,0]);self.resolve();self.life[p]-=2;self.state()
   if m=='cleanup':self.emit('advance_turn')
   self.attack_start('source',p,age=m not in ('forestwalk','swampwalk'));self.emit('block',ref='ground',other='source',value=int(m in ('no_walk','cleanup')));return
  if c==MARJHAN:
   if m=='no_island':self.state();return
   if m=='attack_no_island':self.emit('advance_turn');self.emit('advance_turn');self.emit('begin_attackers');self.emit('attack',ref='source',value=0);self.state();return
   if m=='wrong_turn':self.fund(p,FEES[c]);self.emit('require_can_activate',ref='source',value=0);self.state();return
   if m=='upkeep_untap':
    self.cast('tap',target='source');self.observe('source','tapped',1)
    self.emit('advance_turn');self.emit('advance_turn');self.emit('untap_step',player=p);self.observe('source','tapped',1);self.emit('upkeep_step',player=p);self.resolve()
    def costs():
     self.emit('choose_dialog',player=p,value=0)
     if p==0:self.emit('choose_target',ref='cost',player=p)
    self.activate_new(target=False,before=costs);self.move('cost' if p==0 else 'source','graveyard');self.state();self.resolve()
    if p==0:self.observe('source','tapped',0)
    self.state();return
   self.attack_start();self.activate_new(target='attacker',before=lambda:self.emit('choose_dialog',player=p,value=1));self.resolve();self.move('attacker','graveyard');self.stats(7,8);self.state();self.emit('advance_turn');self.stats(8,8);return
  if c==HELLKITE:
   if m=='counter_required':self.fund(p,FEES[c]);self.emit('require_can_activate',ref='source',value=0);self.state();return
   if m in ('haste','flying'):
    self.attack_start('source',p,age=m!='haste');self.emit('block',ref='ground',other='source',value=0);self.attack_end('source',4 if m=='haste' else 5);self.state();return
   def second():self.target('second' if m=='split' else 'victim')
   # divide_damage assigns one point for each actual target occurrence.
   self.activate_new(target=False,before=lambda:(self.target('victim'),second()));self.resolve();self.observe('victim','damage',1 if m=='split' else 2)
   if m=='split':self.observe('second','damage',1)
   self.state();return
  if c==URAMI:
   if m in ('mana','ogre_mana'):self.mana_source(1,int(m=='mana'));return
   self.activate_new(target=False);self.move('source','graveyard');self.move('land','graveyard');self.state();self.resolve();self.token('Urami',5,5,2);self.emit('assert_matching_permanents',player=p,index=self.rows['Urami']['csvid'],prop='subtype_Spirit',value=1);self.state()
   if m=='flying':self.attack_start('token',p);self.emit('block',ref='ground',other='token',value=0);self.attack_end('token',5);self.state()
   return
  if c==WIND:
   self.activate_new(target='victim');self.resolve();self.observe('victim','damage',1);self.token('Splinter Token',1,1,8);self.state()
   if m=='creature':return
   if m=='flying':self.attack_start('token',p);self.emit('block',ref='ground',other='token',value=0);self.attack_end('token',1);self.state();return
   if m in ('upkeep_pay','upkeep_decline'):
    self.emit('advance_turn');self.emit('advance_turn');self.emit('untap_step',player=p)
    # Without any payable green source, the human AUTOCHOOSE_IF_1 branch
    # selects the sole legal Decline. AI still presents the observed menu.
    if m!='upkeep_decline' or p==1:self.emit('choose_dialog',player=p,value=int(m=='upkeep_decline'))
    if m=='upkeep_pay' and p==0:self.emit('choose_mana_source',ref='forest')
    self.emit('upkeep_step',player=p);self.resolve()
    if m=='upkeep_pay':self.emit('assert_counter',ref='token',prop='age',value=1);self.observe('forest','tapped',1);self.state();return
   else:
    if m=='creator_leaves':self.cast('remove',target='source');self.move('source','graveyard')
    self.cast('blast',target='token')
   self.move('token','gone');self.life[p]-=1;self.observe('metal','damage',1);self.state();return
  if c==NAHIRI:
   self.cast('fresh',destination='battlefield');self.observe('fresh','sick',1)
   if m in ('fresh_shield','cleanup'):
    self.emit('refresh');self.emit('choose_target',ref='fresh',player=p);self.emit('begin_required_attackers');self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
    if m=='cleanup':self.emit('advance_turn')
    self.cast('kill',target='fresh')
    if m=='cleanup':self.move('fresh','graveyard')
    else:self.observe('fresh','in_play',1)
   else:
    self.attack_start()
    self.emit('block',ref='fresh',other='attacker',value=1)
    if m=='blocking_damage':self.activate_new(target='fresh');self.resolve();self.move('fresh','graveyard')
    else:self.cast('kill',target='fresh');self.move('fresh','graveyard')
   self.state();return
  raise ValueError(('Unimplemented follower',c,m))

 def run(self):
  if self.csvid in PILOTS:return super().run()
  self.start();cut=len(self.steps);self.follower()
  if self.mode=='replay':
   tail=deepcopy(self.steps[cut:]);self.steps[cut:]=[('capture','','','',0,0,0,0,0)]+tail+[('record_state','','','',0,0,0,0,0),('ai_roundtrip','','','',0,0,0,0,0),('restore','','','',0,0,0,0,0)]+deepcopy(tail)+[('assert_recorded_state','','','',0,0,0,0,0)]

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,csvid):
 pin=profiles()['sources'].get(record.get('name'))
 if not pin or csvid not in MODES or pin['registry']['csvid']!=csvid or not exact(record,pin['oracle']):raise ValueError('Whole pinned damage source required')
 return dict(csvid=csvid)
def variants(shape):return [f'{m}_{p}' for m in MODES[shape['csvid']] for p in (0,1)]
def spec(d,record):
 pin=profiles()['sources'].get((record or {}).get('name'))
 if not pin:raise ValueError('Pinned primary required')
 p=classify(record,pin['registry']['csvid']);v=d.get('variants')
 if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or d.get('params')!=p or d.get('oracle_text')!=record['oracle_text'] or not isinstance(v,list) or not v or any(type(x)is not str for x in v) or len(set(v))!=len(v) or set(v)-set(variants(p)):raise ValueError('Exact damage declaration required')
 return dict(p,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))) or rows[n]['handler'] in (None,'card_dummy','NULL','0'):raise ValueError('Changed implemented pin: '+n)
 for n,p in profiles().get('tokens',{}).items():
  if rows.get(n)!=p['registry'] or p['creator_oracle']!=oracle[p['creator']]:raise ValueError('Changed creator-derived token')
def operations(steps):
 for s in steps:
  op,r,o,prop,p,v,z,i,c=s
  if op=='choose_activation_mode':yield step(op,ref=r,player=p,mode_label=prop,fallback_color=c,allow_auto_nonmana=bool(v))
  elif op=='begin_required_attackers':yield step(op)
  elif op in ('play_land','require_activation_mode','end_combat_step'):yield step(op,**({'ref':r,'value':v} if op=='play_land' else {'value':v}))
  else:yield from base_operations([s])
def expand(name,csvid,d,shape,selected,rows,oracle):
 validate_witnesses(oracle,rows);ids={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  m,p=v.rsplit('_',1);b=Board(csvid,name,m,int(p),rows,oracle);b.run()
  setup=[]
  for ref,seat,z,c,flags in b.setup:
   entry=dict(name=ids[c],ref=ref,player=seat,zone=zones[z])
   if flags:entry['state']=['tapped' if flags==1 else 'untapped'];assert flags in (1,8)
   setup.append(entry)
  out.append(dict(name=label(csvid,m,int(p)).removeprefix('Behavior.'),card=name,fixture='empty_main',seed=SEED,setup=setup,steps=list(operations(b.steps)),
   _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[csvid])))
 return out
