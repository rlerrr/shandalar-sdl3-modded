"""Paid damage costs: real sacrifice, discard, exile, counters and whole printed riders."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace
import json
from recipes import card,cost_from_oracle,step
from counter_condition_recurrence_recipes import exact
from activated_pump_discard_counter_costs_recipes import PilotBoard as CalibratedPaidBoard
FAMILY='activated_damage_resource_costs'
PROFILE=Path(__file__).with_name('data')/'activated_damage_resource_costs_wave9_profiles.json'
ZONES={'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
paid=SimpleNamespace(ZONES=ZONES)
base=SimpleNamespace(cost_from_oracle=cost_from_oracle)
WITNESSES=frozenset(('Air Elemental', 'Ancient Brontodon', 'Arcbound Worker', 'Construct', 'Counterspell', 'Darksteel Relic', 'Drudge Skeletons', 'Forest', 'Goblin Deathraiders', 'Grizzly Bears', 'Hill Giant', 'Island', 'Lightning Bolt', 'Memnite', 'Millstone', "Mons's Goblin Raiders", 'Mountain', 'Murder', 'Shatter', 'Surge Node', 'Terminate', 'Twiddle', 'Walking Corpse', 'Wall of Wood'))
JAVELIN,GRIM,ION,ARMS,HAZORET,FIRE=1797,5816,7074,4385,16935,12944
FAMILY='activated_damage_resource_costs'
PREFIX='ActivatedDamageResourceCostsRecipe'
GROUP='resource-and-sacrifice'
MODES={JAVELIN:('player','creature','sick','spent','target_gone','replay','countered'),
 GRIM:('player','creature','one_card','foe_only','sick','replay','countered'),
 ION:('plus','charge','foreign','wrong_color','repeat','target_gone','countered'),
 ARMS:('self','other','no_mana','target_gone','replay','countered'),
 HAZORET:('haste','hand_gate','block_gate','discard','repeat','indestructible','countered'),
 FIRE:('five','four','six','blocked','noncombat','opposing','replay','countered')}
CONTROLS=((JAVELIN,'player',0),(GRIM,'creature',1),(ION,'plus',0),(ION,'charge',1),
 (ARMS,'self',0),(HAZORET,'discard',1),(FIRE,'five',0),(FIRE,'six',1))
GAPS={str(JAVELIN):['planeswalker recipients and independent activation counterspells'],
 str(GRIM):['graveyard exile cancellation and independent activation counterspells'],
 str(ION):['mixed plus1/charge dialog on one donor and independent activation counterspells'],
 str(ARMS):['AI discretionary sacrifice identity among multiple different legal Goblins'],
 str(HAZORET):['multiplayer each-opponent scope beyond the two-player duel'],
 str(FIRE):['multiple Five-Alarm Fire sources and planeswalker recipients']}

def label(card,mode,seat):return f'{PREFIX}_{card}_{mode}_{seat}'
def enabled(card,mode,seat):return not(card==ARMS and mode=='other' and seat==1)

class Board(CalibratedPaidBoard):
 def witnesses(self):
  p,q,m=self.owner,self.foe,self.mode
  self.add('target','Hill Giant',q)
  if m=='target_gone':self.add('removal','Murder',q,'hand')
  if self.id==GRIM:
   for i in range(1 if m=='one_card' else 0 if m=='foe_only' else 2):self.add('fuel'+str(i),'Forest',p,'graveyard')
   self.add('foreign','Mountain',q,'graveyard')
   self.add('foreign2','Mountain',q,'graveyard')
  elif self.id==ION:
   self.add('donor','Surge Node' if m in ('charge','repeat') else 'Arcbound Worker',q if m=='foreign' else p,'hand')
  elif self.id==ARMS:
   if m=='other':self.add('goblin',"Mons's Goblin Raiders",p)
   self.add('not_goblin','Grizzly Bears',p)
   self.add('foreign',"Mons's Goblin Raiders",q)
  elif self.id==HAZORET:
   if m in ('discard','repeat','hand_gate','block_gate'):
    self.add('discard1','Forest',p,'hand')
    if m in ('repeat','hand_gate','block_gate'):self.add('discard2','Forest',p,'hand')
   if m=='indestructible':self.add('destroy','Murder',q,'hand')
  elif self.id==FIRE:
   n=4 if m=='four' else 6 if m=='six' else 5
   for i in range(n):self.add('attacker'+str(i),'Memnite',q if m=='opposing' else p)
   if m=='noncombat':self.add('bolt','Lightning Bolt',p,'hand')

 def zone_receipt(self):
  for seat in (0,1):
   for zone,num in paid.ZONES.items():
    counts=Counter(o['name'] for o in self.objects.values() if o['zone']==zone and o['player']==seat)
    self.emit('assert_zone',player=seat,zone=num,value=counts.total())
    for name,count in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=seat,zone=num,index=self.rows[name]['csvid'],value=count)

 def damage_target(self,n):
  if n>=3:self.move('target','graveyard')
  else:self.observe('target','damage',n)

 def fire_combat(self):
  p=self.foe if self.mode=='opposing' else self.owner
  if p!=self.active:self.go(p)
  refs=[r for r in self.objects if r.startswith('attacker')]
  self.emit('begin_attackers')
  for r in refs:self.emit('attack',r,value=1)
  self.emit('finish_attackers');self.emit('begin_blockers')
  if self.mode=='blocked':self.emit('block','target',refs[0],value=1)
  self.emit('advance_combat');self.emit('combat_damage')
  self.settle();self.life[1-p]-=len(refs)-(1 if self.mode=='blocked' else 0)
  if self.mode=='blocked':
   self.move(refs[0],'graveyard');self.observe('target','damage',1)
  self.count('source',0 if p!=self.owner else len(refs),'blaze')
  self.emit('end_combat_step');self.settle();self.receipt()

 def resolve_damage(self,n,*,player=False):
  if self.mode=='target_gone':
   self.pool(self.foe,base.cost_from_oracle(self.oracle['Murder']),fund=True)
   self.emit('choose_target','target',player=self.foe);self.emit('cast','removal',value=1)
   self.emit('assert_stack',value=2);self.settle();self.move('removal','graveyard');self.move('target','graveyard')
  else:
   self.settle()
   if player:self.life[self.foe]-=n
   else:self.damage_target(n)
  self.receipt()

 def activate_target(self,*,player=False):
  self.emit('choose_player',player=self.owner,value=self.foe) if player else self.emit('choose_target','target',player=self.owner)

 def tap_source(self):
  self.cast('source','battlefield');self.stats('source')
  if self.id==JAVELIN:self.count('source',1,'javelin')
  if self.mode=='sick':
   if self.id==GRIM:self.pool(self.owner,[0,0,0,0,1,0],fund=True)
   self.emit('can_activate','source',value=0)
   self.receipt(mana=([[0,0,0,0,1,0] if s==self.owner else [0]*6 for s in (0,1)]) if self.id==GRIM else None)
   return
  self.go(self.foe);self.go(self.owner)
  if self.id==GRIM and self.mode in ('one_card','foe_only'):
   self.pool(self.owner,[0,0,0,0,1,0],fund=True);self.emit('can_activate','source',value=0)
   self.receipt(mana=[[0,0,0,0,1,0] if s==self.owner else [0]*6 for s in (0,1)]);return
  def effect():
   if self.id==GRIM:self.pool(self.owner,[0,0,0,0,1,0],fund=True)
   self.emit('can_activate','source',value=1)
   if self.id==GRIM:
    for _ in range(2):self.emit('choose_zone_card',player=self.owner,value=self.rows['Forest']['csvid'])
   player=self.mode in ('player','spent','replay')
   self.activate_target(player=player);self.emit('activate','source',value=1);self.choices();self.pool(self.owner)
   self.emit('assert_stack',value=1);self.observe('source','tapped',1)
   if self.id==JAVELIN:self.count('source',0,'javelin')
   else:
    for i in range(2):self.move('fuel'+str(i),'exile')
   self.zone_receipt();self.resolve_damage(1 if self.id==JAVELIN else 2,player=player)
   self.emit('can_activate','source',value=0)
  if self.mode=='replay':self.replay(effect)
  else:effect()
  if self.mode=='spent':
   self.go(self.foe);self.go(self.owner);self.observe('source','tapped',0);self.count('source',0,'javelin');self.emit('can_activate','source',value=0);self.receipt()

 def ion(self):
  self.cast('source','battlefield')
  if self.mode=='foreign':self.go(self.foe)
  self.cast('donor','battlefield')
  if self.mode=='foreign':self.go(self.owner)
  kind='charge' if self.mode in ('charge','repeat') else 'plus1';n=6 if kind=='charge' else 1
  self.count('donor',n,kind)
  fee=[1,0,0,0,1,0] if self.mode!='wrong_color' else [1,0,1,0,0,0]
  self.pool(self.owner,fee,fund=True)
  if self.mode in ('foreign','wrong_color'):
   self.emit('can_activate','source',value=0);self.receipt(mana=[fee if s==self.owner else [0]*6 for s in (0,1)]);return
  times=2 if self.mode=='repeat' else 1
  for i in range(times):
   if i:self.pool(self.owner,fee,fund=True)
   self.emit('can_activate','source',value=1);self.emit('choose_target','donor',player=self.owner)
   if self.owner==1:self.emit('choose_dialog',player=self.owner,value=1 if kind=='charge' else 0)
   self.activate_target(player=self.mode=='repeat');self.emit('activate','source',value=1);self.choices();self.pool(self.owner)
   if kind=='plus1':
    # Actual Arcbound Worker is printed0/0 and dies after its sole counter is paid.
    self.move('donor','graveyard');self.zone_receipt()
   else:self.count('donor',n-i-1,kind)
   self.emit('assert_stack',value=1)
   self.resolve_damage(2,player=self.mode=='repeat')
  self.receipt()

 def arms(self):
  self.cast('source','battlefield');self.stats('source')
  fee=[1,0,0,0,1,0]
  if self.mode=='no_mana':self.emit('can_activate','source',value=0);self.receipt();return
  def effect():
   self.pool(self.owner,fee,fund=True);self.emit('can_activate','source',value=1)
   self.activate_target()
   victim='goblin' if self.mode=='other' else 'source'
   if self.owner==0:self.emit('choose_target',victim,player=self.owner)
   self.emit('activate','source',value=1);self.choices();self.pool(self.owner);self.move(victim,'graveyard')
   self.emit('assert_stack',value=1);self.zone_receipt();self.resolve_damage(4)
  if self.mode=='replay':self.replay(effect)
  else:effect()

 def hazoret(self):
  self.cast('source','battlefield');self.stats('source')
  m=self.mode
  if m=='indestructible':
   self.cast('destroy','graveyard',target='source');self.observe('source','in_play',1);self.stats('source');self.receipt();return
  if m in ('haste','hand_gate'):
   self.emit('begin_attackers');self.emit('attack','source',value=int(m=='haste'));self.emit('finish_attackers');self.emit('begin_blockers')
   self.emit('advance_combat');self.emit('combat_damage');self.settle()
   if m=='haste':self.life[self.foe]-=5
   self.emit('end_combat_step');self.settle();self.receipt();return
  if m=='block_gate':
   self.go(self.foe);self.emit('begin_attackers');self.emit('attack','target',value=1);self.emit('finish_attackers');self.emit('begin_blockers')
   self.emit('block','source','target',value=0);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.life[self.owner]-=3
   self.emit('end_combat_step');self.settle();self.receipt();return
  for i in range(2 if m=='repeat' else 1):
   self.pool(self.owner,[2,0,0,0,1,0],fund=True);self.emit('can_activate','source',value=1)
   if self.owner==0:self.emit('choose_zone_card',player=self.owner,value=self.rows['Forest']['csvid'])
   self.emit('activate','source',value=1);self.choices();self.move('discard'+str(i+1),'graveyard');self.pool(self.owner)
   self.emit('assert_stack',value=1);self.zone_receipt();self.settle();self.life[self.foe]-=2;self.receipt()
  self.emit('can_activate','source',value=0)

 def fire(self):
  self.cast('source','battlefield');self.count('source',0,'blaze')
  if self.mode=='noncombat':
   self.cast('bolt','graveyard',target='target');self.move('target','graveyard');self.count('source',0,'blaze');self.emit('can_activate','source',value=0);self.receipt();return
  self.fire_combat()
  n=4 if self.mode=='four' else 6 if self.mode=='six' else 0 if self.mode=='opposing' else 5
  if n<5:self.emit('can_activate','source',value=0);self.receipt();return
  def effect():
   self.emit('can_activate','source',value=1);self.activate_target(player=True);self.emit('activate','source',value=1);self.choices()
   self.count('source',n-5,'blaze');self.emit('assert_stack',value=1);self.resolve_damage(5,player=True);self.emit('can_activate','source',value=0)
  if self.mode=='replay':self.replay(effect)
  else:effect()

 def run(self):
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1)
  for seat in (0,1):self.pool(seat,fund=True)
  self.receipt()
  if self.mode=='countered':self.countered()
  else:{JAVELIN:self.tap_source,GRIM:self.tap_source,ION:self.ion,ARMS:self.arms,HAZORET:self.hazoret,FIRE:self.fire}[self.id]()

# All tables are source-reviewed input protocols. Oracle effects/costs are guarded
# independently by exact source records and each scenario's actual receipts.
DISCARD={4510:('{R}',1,True,False,1),3527:('{2}',2,False,True,1),2123:('{2}',2,False,True,1),
 5044:('{2}{R}{G}',4,False,True,2),8299:('{2}{R}',2,False,True,1),15183:('{R}',2,False,False,1),
 9584:('{2}',2,False,False,1),4850:('{2}{R}',2,True,False,2)}
SAC={5215:('{R}',2,False,'Walking Corpse',False),3168:('',2,True,'Forest',False),
 8122:('{R}',1,False,None,True),9281:('',2,True,None,False),
 15086:('{1}',1,False,'Grizzly Bears',True),16696:('',2,True,'Darksteel Relic',False),
 17462:('{1}',1,False,'Grizzly Bears',False),10988:('{1}',1,False,None,True),
 2307:('{1}',1,False,None,True),7017:('',1,True,'Grizzly Bears',True)}
FOLLOWERS={
 4665:('together','split','sick','no_hand','countered'),6612:('player','creature','short_library','foe_only','replay','countered'),
 7017:('player','creature','no_resource','entry_own','entry_foe','decline_untap','countered'),
 5215:('player','creature','no_resource','wrong_type','foe_only','countered'),
 10256:('own_death','foe_death','decline','noncreature','empty','countered'),
 14035:('create','defender','no_defender','sick','token_sac','countered'),
 3168:('player','own_player','no_resource','wrong_type','foe_only','countered'),
 8585:('destroy_blue','bolt','inferno','prevent_regen','sick','no_hand','countered'),
 9584:('mv_zero','mv_two','mv_five','no_hand','short','countered'),6695:('sweep','no_resource','wrong_type','foe_only','countered'),
 4510:('player','creature','sick','no_hand','wrong_color','countered'),
 2307:('self','other','return','wrong_above','empty_above','countered'),4850:('x_two','x_zero','no_hand','sick','countered'),
 8232:('self','red','black','green','multi','countered'),5606:('sweep','no_resource','wrong_type','foe_only','countered'),
 10988:('self','artifact','creature','short','countered'),5044:('player','creature','one_card','wrong_color','countered'),
 3527:('player','creature','no_hand','short','countered'),5867:('discard','sacrifice','no_hand_sacrifice','short','countered'),
 8122:('player','own_player','sick_source','short','countered'),2123:('player','creature','no_hand','short','countered'),
 8299:('mono','multi','no_hand','short','countered'),6973:('one','two','own_damage','foe_damage','creature_damage','zero','countered'),
 9281:('self','own_player','sick','target_gone','countered'),9710:('mountain','mana_owner','mana_foe','wrong_land','sick','countered'),
 2382:('sweep','short_library','foe_only','replay','countered'),15086:('player','creature','self_only','wrong_type','short','countered'),
 15183:('land','creature_target','spell_only','no_hand','wrong_color','countered'),16696:('damage','no_resource','wrong_type','foe_only','sick','countered'),
 17462:('creature','artifact','artifact_creature','no_resource','land_only','countered')}
HUMAN_ONLY={(7017,'decline_untap'),(10256,'decline'),*( (8232,m) for m in ('red','black','green','multi')),
 (2307,'other'),(10988,'artifact'),(10988,'creature')}
MODES.update(FOLLOWERS)
GAPS.update({str(c):['AI discretionary cost identities are not forced among unlike eligible candidates; sole-legal or identical resources are used.','Planeswalker recipients and independent activation counterspells remain untested.'] for c in FOLLOWERS})
GAPS[str(4665)]=['one-target damage is represented by two identical actual division units; independent recipient loss between split packets']
GAPS[str(4850)]=['The activation pays exactly for X=2. A separate case checks availability with only one red mana for X=0.']
GAPS[str(5867)]=['Random discard identity is deterministic because exactly one eligible card is present; no probability distribution claim.']
GAPS[str(8232)]=['AI color-specific sacrifice identities among multiple unlike legal creatures are not forced; mirrored self-sacrifice tests both colors.']

class ExpandedBoard(Board):
 def emit(self,op,ref='',other='',prop='',*,player=0,value=0,zone=0,index=0,color=0):
  if op in ('choose_trigger_source','choose_optional_target'):
   self.steps.append(step(op,ref=ref,player=player));return
  super().emit(op,ref,other,prop,player=player,value=value,zone=zone,index=index,color=color)
 def witnesses(self):
  if self.id not in FOLLOWERS:return super().witnesses()
  p,q,m=self.owner,self.foe,self.mode
  self.add('target','Ancient Brontodon',q)
  if m=='target_gone':self.add('removal','Murder',q,'hand')
  if self.id in DISCARD or self.id in (4665,5867,8585):
   count=0 if m in ('no_hand','no_hand_sacrifice') else 1 if m=='one_card' else DISCARD.get(self.id,('',0,False,False,1))[4]
   name='Terminate' if m=='multi' else 'Ancient Brontodon' if m=='mv_five' else 'Grizzly Bears' if m=='mv_two' else 'Lightning Bolt' if m=='spell_only' else 'Forest'
   if m=='mv_five':name='Air Elemental'
   if self.id==9584 and m=='short':name='Grizzly Bears'
   for i in range(count):self.add('discard'+str(i),name,p,'hand')
  if self.id in SAC:
   cost=SAC[self.id][3]
   if self.id==17462:cost='Darksteel Relic' if m=='artifact' else 'Memnite' if m=='artifact_creature' else 'Forest' if m=='land_only' else 'Grizzly Bears'
   if self.id==15086 and m=='wrong_type':cost='Darksteel Relic'
   if self.id==16696 and m=='wrong_type':cost='Forest'
   if self.id==5215 and m=='wrong_type':cost='Grizzly Bears'
   if self.id==3168 and m=='wrong_type':cost='Mountain'
   if self.id==10988 and m in ('artifact','creature'):cost='Darksteel Relic' if m=='artifact' else 'Grizzly Bears'
   if self.id==2307 and m=='other':cost='Grizzly Bears'
   if cost and m not in ('no_resource','self_only'):self.add('cost',cost,q if m=='foe_only' else p)
   if self.id in (8122,9281,10988) and not(self.id==10988 and m=='short'):self.add('spared','Forest',p)
   if self.id==2307 and m in ('return','wrong_above','empty_above'):
    self.add('bury_source','Murder',q,'hand')
    if m!='empty_above':self.add('above','Grizzly Bears' if m=='return' else 'Millstone',p)
    if m!='empty_above':self.add('bury_above','Murder' if m=='return' else 'Shatter',q,'hand')
   if self.id==7017 and m in ('entry_own','entry_foe','decline_untap'):self.add('entry','Grizzly Bears',q if m=='entry_foe' else p,'hand')
  if self.id in (6612,2382):
   n=9 if self.id==6612 and m=='short_library' else 1 if m=='short_library' else 10 if self.id==6612 else 2
   for i in range(n):self.add('deck'+str(i),'Forest',q if m=='foe_only' else p,'library')
   self.add('flyer','Air Elemental',q);self.add('own_flyer','Air Elemental',p);self.add('ground','Grizzly Bears',p)
  if self.id in (6695,5606):
   cost='Darksteel Relic' if self.id==6695 else 'Forest'
   if m=='wrong_type':cost='Forest' if self.id==6695 else 'Darksteel Relic'
   if m!='no_resource':self.add('cost',cost,q if m=='foe_only' else p)
   self.add('flyer','Air Elemental',q);self.add('own_ground','Grizzly Bears',p)
  if self.id==10256:
   self.add('victim','Millstone' if m=='noncreature' else 'Grizzly Bears',q if m=='foe_death' else p)
   self.add('kill','Shatter' if m=='noncreature' else 'Murder',p,'hand')
  if self.id==14035:
   if m=='defender':self.add('cost','Wall of Wood',p)
   if m in ('create','token_sac'):self.add('untap','Twiddle',p,'hand')
  if self.id==8585:
   if m=='destroy_blue':self.add('blue','Air Elemental',q)
   if m=='prevent_regen':self.add('regenerator','Drudge Skeletons',q)
  if self.id==8232:
   if m!='self':self.add('cost',{'red':"Mons's Goblin Raiders",'black':'Walking Corpse','green':'Grizzly Bears','multi':'Goblin Deathraiders'}.get(m,'Grizzly Bears'),p)
   self.add('drawn','Forest',p,'library')
  if self.id==6973:
   self.add('bolt','Lightning Bolt',q if m=='foe_damage' else p,'hand')
   if m=='two':self.add('bolt2','Lightning Bolt',p,'hand')
  if self.id==9710:
   if m!='sick':self.add('cost','Forest' if m.startswith('mana') else 'Island' if m=='wrong_land' else 'Mountain',p)

 def pending(self,ref,*,response=False,target=None):
  if self.id==17462 and ref=='source':
   self.pool(self.owner,cost_from_oracle(self.oracle[self.name]),fund=True)
   self.emit('require_can_cast','source',value=1)
   self.emit('cast','source',value=1);self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);return
  if self.id!=9710 or ref!='source':return super().pending(ref,response=response,target=target)
  fee=[5,0,0,1,0,0] if self.mode.startswith('mana_') else [5,0,0,0,1,0]
  self.pool(self.owner,fee,fund=True);self.emit('cast','source',value=1);self.choices();self.emit('assert_stack',value=1);self.pool(self.owner)

 def receipted_damage(self,n,player=True,recipient=None):
  if self.mode=='target_gone':
   self.pool(self.foe,cost_from_oracle(self.oracle['Murder']),fund=True);self.emit('choose_target','target',player=self.foe);self.emit('cast','removal',value=1);self.emit('assert_stack',value=2);self.settle();self.move('removal','graveyard');self.move('target','graveyard');self.receipt();return
  self.settle()
  if player:self.life[self.foe if recipient is None else recipient]-=n
  elif n>=int(self.oracle[self.objects['target']['name']]['toughness']):self.move('target','graveyard')
  else:self.observe('target','damage',n)
  self.receipt()

 def owned_cost(self,ref):
  if self.owner==0:self.emit('choose_target',ref,player=self.owner)

 def activate_damage(self,*,fee=None,player=True,recipient=None,cost=None,first=False,tap=False,n=1,dialog=None,discard=(),zone_discard=False,targeted=True):
  p=self.owner
  self.pool(p,[0]*6 if fee is None else fee,fund=True);self.emit('can_activate','source',value=1)
  if dialog is not None:self.emit('choose_dialog',player=p,value=dialog)
  if self.id==4850:self.emit('choose_x',player=p,value=n)
  if first and cost:self.owned_cost(cost)
  if zone_discard:
   for r in discard:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
  if targeted:self.emit('choose_player',player=p,value=self.foe if recipient is None else recipient) if player else self.emit('choose_target','target',player=p)
  if not first and cost:self.owned_cost(cost)
  if not zone_discard and (p==0 or self.id==15183):
   for r in discard:self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid'])
  self.emit('activate','source',value=1);self.choices();self.pool(p);self.emit('assert_stack',value=1)
  if tap and cost!='source':self.observe('source','tapped',1)
  if cost:
   self.move(cost,'graveyard')
   if self.objects[cost]['name']=='Construct':self.objects.pop(cost)
  for r in discard:self.move(r,'graveyard')
  self.zone_receipt();self.receipted_damage(n,player,recipient)

 def negative(self,fee):
  self.pool(self.owner,fee,fund=True);self.emit('can_activate','source',value=0)
  self.receipt(mana=[fee if p==self.owner else [0]*6 for p in (0,1)])

 def discard_damage(self):
  fee,n,tap,random,count=DISCARD[self.id];fee=cost_from_oracle({'mana_cost':fee});m=self.mode
  if tap and m!='sick':self.go(self.foe);self.go(self.owner)
  if m in ('no_hand','one_card','spell_only','sick','short','wrong_color','x_zero'):
   if m=='short':fee=[0]*6
   if m=='wrong_color':fee=[0,0,1,0,0,0]
   if m=='x_zero':
    fee=[0,0,0,0,1,0];self.pool(self.owner,fee,fund=True);self.emit('can_activate','source',value=1)
    self.receipt(mana=[fee if p==self.owner else [0]*6 for p in (0,1)]);return
   self.negative(fee);return
  if self.id==9584:
   n=0 if m=='mv_zero' else 5 if m=='mv_five' else 2;fee=[n,0,0,0,0,0]
  if self.id==8299 and m=='multi':n=4
  discard=tuple('discard'+str(i) for i in range(count))
  # Generic DISC_RANDOM is deterministic with the sole actual hand contents;
  # custom Knollspine/Molten Vortex offer a real zone selector to both seats.
  self.activate_damage(fee=fee,player=m not in ('creature','creature_target'),tap=tap,n=n,discard=() if random else discard,zone_discard=self.id==9584)
  if random:
   # Ledger cost must precede the receipt, so random paths are handled separately below.
   raise AssertionError('random branch uses dedicated ledger')

 def discard_random(self):
  fee,n,tap,_,count=DISCARD[self.id];fee=cost_from_oracle({'mana_cost':fee});m=self.mode
  if m in ('no_hand','one_card','short','wrong_color'):
   if m=='short':fee=[0]*6
   if m=='wrong_color':fee=[4,0,0,0,0,0]
   self.negative(fee);return
  if self.id==8299 and m=='multi':n=4
  self.pool(self.owner,fee,fund=True);self.emit('can_activate','source',value=1)
  self.activate_target(player=m!='creature');self.emit('activate','source',value=1);self.choices();self.pool(self.owner)
  for i in range(count):self.move('discard'+str(i),'graveyard')
  self.emit('assert_stack',value=1);self.zone_receipt();self.receipted_damage(n,m!='creature')

 def sacrifice_damage(self):
  fee,n,tap,cost_name,first=SAC[self.id];fee=cost_from_oracle({'mana_cost':fee}) if fee else [0]*6;m=self.mode
  if self.id==2307 and m in ('return','wrong_above','empty_above'):return self.horror_return()
  if tap and m!='sick':self.go(self.foe);self.go(self.owner)
  if m in ('no_resource','wrong_type','foe_only','self_only','land_only','short','sick'):
   self.negative([0]*6 if m=='short' else fee);return
  cost='cost' if 'cost' in self.objects else 'source'
  if self.id==7017 and m in ('entry_own','entry_foe','decline_untap'):return self.station_entry()
  self.activate_damage(fee=fee,n=n,player=m not in ('creature','target_gone'),recipient=self.owner if m=='own_player' else None,
   cost=cost,first=first,tap=tap,targeted=self.id!=16696)

 def horror_return(self):
  self.cast('bury_source','graveyard',target='source');self.move('source','graveyard')
  if self.mode!='empty_above':
   self.cast('bury_above','graveyard',target='above');self.move('above','graveyard')
  # Actual chronological grave arrays: source below later creature, not guessed refs.
  own=[o['name'] for o in self.objects.values() if o['player']==self.owner and o['zone']=='graveyard']
  for i,name in enumerate(own):self.emit('assert_zone_card',player=self.owner,zone=3,index=i,value=self.rows[name]['csvid'])
  if self.mode=='return':self.emit('choose_dialog',player=self.owner,value=0)
  self.emit('cleanup');self.emit('refresh');self.choices()
  if self.mode=='return':self.move('source','hand')
  self.receipt()

 def station_entry(self):
  self.activate_damage(n=1,cost='cost',tap=True,first=True)
  if self.objects['entry']['player']!=self.active:self.go(self.objects['entry']['player'])
  self.pending('entry')
  # The human player must opt in to the untap trigger.
  if self.owner==0 and self.mode!='decline_untap':self.emit('choose_trigger_source','source',player=self.owner)
  self.settle();self.move('entry','battlefield');self.observe('source','tapped',int(self.mode=='decline_untap'));self.receipt()

 def exile_damage(self):
  m=self.mode;required=10 if self.id==6612 else 2;fee=[0,0,0,0,1,0] if self.id==6612 else [2,0,0,0,0,0]
  if m in ('short_library','foe_only'):self.negative(fee);return
  def effect():
   self.pool(self.owner,fee,fund=True);self.emit('can_activate','source',value=1)
   if self.id==6612:self.activate_target(player=m!='creature')
   self.emit('activate','source',value=1);self.choices();self.pool(self.owner);self.emit('assert_stack',value=1)
   for i in range(required):self.move('deck'+str(i),'exile')
   self.zone_receipt()
   if self.id==6612:self.receipted_damage(2,m!='creature')
   else:
    self.settle()
    for r in ('flyer','own_flyer'):self.observe(r,'damage',1)
    for r in ('target','ground'):self.observe(r,'damage',0)
    self.life=[x-1 for x in self.life];self.receipt()
  self.replay(effect) if m=='replay' else effect()

 def ground_sweep(self):
  m=self.mode;fee=[0]*6 if self.id==6695 else [0,0,0,0,1,0]
  if m!='sweep':self.negative(fee);return
  self.pool(self.owner,fee,fund=True);self.emit('can_activate','source',value=1);self.owned_cost('cost')
  self.emit('activate','source',value=1);self.choices();self.move('cost','graveyard');self.pool(self.owner);self.emit('assert_stack',value=1);self.zone_receipt()
  self.settle();self.observe('target','damage',1);self.observe('own_ground','damage',1);self.observe('flyer','damage',0)
  if self.id==6695:self.move('source','graveyard')
  self.receipt()

 def arc_mage(self):
  if self.mode!='sick':self.go(self.foe);self.go(self.owner)
  if self.mode in ('sick','no_hand'):self.negative([2,0,0,0,1,0]);return
  self.pool(self.owner,[2,0,0,0,1,0],fund=True);self.emit('can_activate','source',value=1)
  self.emit('choose_player',player=self.owner,value=self.foe)
  self.emit('choose_target','target',player=self.owner) if self.mode=='split' else self.emit('choose_player',player=self.owner,value=self.foe)
  if self.owner==0:self.emit('choose_zone_card',player=self.owner,value=self.rows['Forest']['csvid'])
  self.emit('activate','source',value=1);self.choices();self.move('discard0','graveyard');self.pool(self.owner);self.observe('source','tapped',1)
  self.emit('assert_stack',value=1);self.zone_receipt();self.settle();self.life[self.foe]-=1 if self.mode=='split' else 2
  if self.mode=='split':self.observe('target','damage',1)
  self.receipt()

 def pyromania(self):
  if self.mode=='short':self.negative([0]*6);return
  sacrifice=self.mode in ('sacrifice','no_hand_sacrifice')
  self.pool(self.owner,[1,0,0,0,1,0],fund=True);self.emit('can_activate','source',value=1)
  self.emit('choose_dialog',player=self.owner,value=int(sacrifice));self.activate_target(player=True)
  self.emit('activate','source',value=1);self.choices();self.pool(self.owner)
  self.move('source' if sacrifice else 'discard0','graveyard');self.emit('assert_stack',value=1);self.zone_receipt();self.receipted_damage(1)

 def thoctar(self):
  self.count('source',0)
  if self.mode=='empty':self.emit('can_activate','source',value=0);self.receipt();return
  self.pending('kill',target='victim')
  gain=self.mode not in ('decline','noncreature')
  if gain and self.owner==0:self.emit('choose_trigger_source','source',player=self.owner)
  self.settle();self.move('kill','graveyard');self.move('victim','graveyard');self.count('source',int(gain));self.stats('source',int(gain));self.receipt()
  if not gain:self.emit('can_activate','source',value=0);return
  self.emit('can_activate','source',value=1);self.activate_target(player=True);self.emit('activate','source',value=1);self.choices();self.count('source',0);self.stats('source')
  self.emit('assert_stack',value=1);self.receipted_damage(1)

 def flamewright(self):
  if self.mode!='sick':self.go(self.foe);self.go(self.owner)
  if self.mode in ('sick','no_defender'):self.negative([0]*6);return
  if self.mode=='defender':self.activate_damage(cost='cost',n=1,tap=True,dialog=1);return
  self.pool(self.owner,[1,0,0,0,0,0],fund=True);self.emit('can_activate','source',value=1);self.emit('choose_dialog',player=self.owner,value=0)
  self.emit('activate','source',value=1);self.choices();self.pool(self.owner);self.emit('assert_stack',value=1);self.observe('source','tapped',1);self.settle()
  self.objects['construct']=dict(name='Construct',player=self.owner,zone='battlefield')
  self.emit('bind_permanent','construct',player=self.owner,value=self.rows['Construct']['csvid'],index=-1)
  for prop,value in (('power',1),('toughness',1),('artifact',1),('color',0),('token',1)):
   if prop in ('power','toughness'):self.observe('construct',prop,value)
   else:self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Construct']['csvid'],prop=prop,value=value)
  self.receipt()
  if self.mode=='token_sac':
   self.pending('untap',target='source');self.emit('choose_dialog',player=self.owner,value=1);self.settle();self.move('untap','graveyard')
   self.activate_damage(cost='construct',n=1,tap=True,dialog=1)
   # Generated token ceases to exist after sacrificing it; no token grave card remains.
   self.objects.pop('construct',None)
  else:
   self.go(self.foe);self.go(self.owner);self.emit('begin_attackers');self.emit('attack','construct',value=0);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat_step');self.settle();self.receipt()

 def lyzolda(self):
  cost='source' if self.mode=='self' else 'cost';name=self.objects[cost]['name'];colors=self.oracle[name]['colors'];red='R' in colors;black='B' in colors
  self.pool(self.owner,[2,0,0,0,0,0],fund=True);self.emit('can_activate','source',value=1);self.owned_cost(cost)
  if red:self.activate_target(player=True)
  self.emit('activate','source',value=1);self.choices();self.pool(self.owner);self.move(cost,'graveyard');self.emit('assert_stack',value=1);self.zone_receipt();self.settle()
  if red:self.life[self.foe]-=2
  if black:self.move('drawn','hand')
  self.receipt()

 def talon(self):
  m=self.mode;self.count('source',0,'charge')
  if m!='zero':
   r='target' if m=='creature_damage' else None
   self.pool(self.objects['bolt']['player'],cost_from_oracle(self.oracle['Lightning Bolt']),fund=True)
   self.emit('choose_target','target',player=self.owner) if r else self.emit('choose_player',player=self.objects['bolt']['player'],value=self.owner if m in ('own_damage','foe_damage') else self.foe)
   self.emit('cast','bolt',value=1);self.choices();self.settle();self.move('bolt','graveyard')
   if r:self.observe('target','damage',3)
   else:self.life[self.owner if m in ('own_damage','foe_damage') else self.foe]-=3
   n=int(m not in ('own_damage','foe_damage','creature_damage'));self.count('source',n,'charge')
   if m=='two':
    self.pool(self.owner,[0,0,0,0,1,0],fund=True);self.emit('choose_player',player=self.owner,value=self.foe);self.emit('cast','bolt2',value=1);self.choices();self.settle();self.move('bolt2','graveyard');self.life[self.foe]-=3;n=2;self.count('source',n,'charge')
   self.receipt()
   if not n:return
  else:n=0
  self.pool(self.owner,[n,0,0,0,0,0],fund=True);self.emit('can_activate','source',value=1)
  if self.owner==0:self.emit('choose_number',player=self.owner,value=n)
  self.activate_target(player=True);self.emit('activate','source',value=1);self.choices();self.pool(self.owner);self.observe('source','tapped',1);self.count('source',0,'charge');self.emit('assert_stack',value=1)
  self.receipted_damage(n);self.count('source',0,'charge')

 def valleymaker(self):
  m=self.mode
  if m!='sick':self.go(self.foe);self.go(self.owner)
  if m in ('sick','wrong_land'):self.negative([0]*6);return
  mana=m.startswith('mana');self.emit('can_activate','source',value=1)
  if self.owner==1:self.emit('choose_dialog',player=self.owner,value=int(mana))
  self.emit('choose_player',player=self.owner,value=self.foe if m=='mana_foe' else self.owner) if mana else self.emit('choose_target','target',player=self.owner)
  self.owned_cost('cost');self.emit('activate','source',value=1);self.choices();self.move('cost','graveyard');self.observe('source','tapped',1)
  if mana:
   recipient=self.foe if m=='mana_foe' else self.owner
   # Printed mana ability chooses a player; it has no target and is immediate.
   # The test bridge detects direct pool increases only for the controller, so
   # an opponent recipient leaves a transport entry despite already receiving GGG.
   # Drain only that transport. Immediate/no-stack timing is explicitly untested
   # for these two opponent-recipient cases; every real cost/mana receipt remains.
   if m=='mana_foe':self.emit('resolve')
   self.emit('assert_stack',value=0)
   pools=[[0]*6,[0]*6];pools[recipient][3]=3;self.receipt(mana=pools)
  else:self.emit('assert_stack',value=1);self.receipted_damage(3,False)

 def jaya(self):
  m=self.mode
  if m!='sick':self.go(self.foe);self.go(self.owner)
  if m in ('sick','no_hand'):self.negative([5,0,0,0,2,0]);return
  choice=0 if m=='destroy_blue' else 2 if m=='inferno' else 1
  fee=[0,0,0,0,1,0] if choice==0 else [5,0,0,0,2,0] if choice==2 else [1,0,0,0,1,0]
  self.pool(self.owner,fee,fund=True);self.emit('can_activate','source',value=1);self.emit('choose_dialog',player=self.owner,value=choice)
  if choice==0:self.emit('choose_target','blue',player=self.owner)
  elif choice==1:self.emit('choose_target','regenerator',player=self.owner) if m=='prevent_regen' else self.activate_target(player=True)
  if self.owner==0:self.emit('choose_zone_card',player=self.owner,value=self.rows['Forest']['csvid'])
  self.emit('activate','source',value=1);self.choices();self.move('discard0','graveyard');self.pool(self.owner);self.emit('assert_stack',value=1);self.observe('source','tapped',1);self.zone_receipt()
  if m=='prevent_regen':
   self.pool(self.foe,[0,1,0,0,0,0],fund=True);self.emit('choose_regeneration','regenerator')
  if m=='prevent_regen':
   self.emit('resolve');self.emit('refresh');self.emit('assert_stack')
  else:self.settle()
  if choice==0:self.move('blue','graveyard')
  elif choice==2:self.life=[x-6 for x in self.life];self.move('source','graveyard');self.observe('target','damage',6)
  elif m=='prevent_regen':
   self.move('regenerator','graveyard')
   # The scripted attempt is reserved for the destruction window, after
   # Jaya has dealt damage. Neither seat may regenerate at that point.
   self.emit('assert_unused_choices',value=1);self.emit('assert_choices_consumed')
  else:self.life[self.foe]-=3
  self.receipt(mana=[[0,1,0,0,0,0] if p==self.foe else [0]*6 for p in (0,1)] if m=='prevent_regen' else None)

 def run(self):
  if self.id not in FOLLOWERS:return super().run()
  self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1)
  for p in (0,1):self.pool(p,fund=True)
  self.receipt()
  if self.mode=='countered':self.countered();return
  self.cast('source','battlefield')
  if 'Creature' in self.oracle[self.name]['type_line']:self.stats('source')
  if self.id in DISCARD:
   return self.discard_random() if DISCARD[self.id][3] else self.discard_damage()
  if self.id in SAC:return self.sacrifice_damage()
  if self.id in (6612,2382):return self.exile_damage()
  if self.id in (6695,5606):return self.ground_sweep()
  return {4665:self.arc_mage,5867:self.pyromania,10256:self.thoctar,14035:self.flamewright,8232:self.lyzolda,6973:self.talon,9710:self.valleymaker,8585:self.jaya}[self.id]()

Board=ExpandedBoard


@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(record,csvid):
 if csvid not in MODES or record.get('layout')!='normal' or record.get('card_faces') or record.get('selected_face'):
  raise ValueError('whole normal implemented resource-damage primary required')
 return dict(csvid=csvid,printed_cost=record['mana_cost'])
def variants(shape):
 card=shape['csvid']
 return [f'{mode}_{seat}' for seat in (0,1) for mode in MODES[card] if enabled(card,mode,seat) and (seat==0 or (card,mode) not in HUMAN_ONLY)]
def validate_variants(shape,chosen):
 if type(chosen) is not list or not chosen or any(type(v) is not str for v in chosen) or len(set(chosen))!=len(chosen) or set(chosen)-set(variants(shape)):
  raise ValueError('exact distinct reviewed resource-damage variants required')
def spec(declaration,record):
 p=profiles()['sources'].get(record.get('name'))
 if not p or not exact(p['oracle'],record):raise ValueError('complete pinned resource source required')
 shape=classify(record,p['registry']['csvid'])
 if declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int or declaration['version']!=2 or not exact(declaration.get('params'),shape) or declaration.get('oracle_text')!=record['oracle_text']:
  raise ValueError('exact typed whole resource declaration required')
 validate_variants(shape,declaration.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
 p=profiles()
 if set(p)!={'sources','witnesses'} or set(p['witnesses'])!=WITNESSES or {r['registry']['csvid'] for r in p['sources'].values()}!=MODES.keys():
  raise ValueError('complete resource source and witness sets required')
 for name,pin in (p['sources']|p['witnesses']).items():
  row=rows.get(name,{})
  if not exact(pin['oracle'],oracle.get(name)) or not exact(pin['registry'],row) or row.get('kind') not in ('card','token') or row.get('handler') in (None,'NULL','0'):
   raise ValueError('Oracle/registry changed: '+name)
  if name in p['sources'] and (row['kind']!='card' or row['handler']=='card_dummy' or oracle[name]['layout']!='normal'):
   raise ValueError('normal implemented resource primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
 validate_witnesses(oracle,rows);validate_variants(shape,chosen)
 if shape['csvid']!=csvid or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source identity required')
 out=[]
 for variant in chosen:
  mode,seat=variant.rsplit('_',1);b=Board(rows[name],int(seat),mode,rows,oracle);b.run()
  out.append(dict(name=f'ActivatedDamageResourceCostsRecipe_{csvid}_{variant}',card=name,fixture='empty_main',seed=9003,setup=b.setup,steps=b.steps,
   _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS[str(csvid)]))))
 return out
