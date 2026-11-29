"""Whole printed discard actions with actual payments, chooser seats and real timing."""
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import card,cost_from_oracle,step
from counter_condition_recurrence_recipes import exact
from activated_damage_self_sacrifice_recipes import LegacyBoard
FAMILY='activated_discard_receipts'
PREFIX='ActivatedDiscardReceiptsRecipe'
SEED=9006
PROFILE=Path(__file__).with_name('data')/'activated_discard_receipts_wave9_profiles.json'
ZERO=[0]*6
ZONES={'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
CAO,TRADERS,DIMIR,GWEN,SURGEON,WAND=4269,12333,7816,663,3577,384
MODES={
 CAO:('two_cards','one_card','empty','fresh_guard','offturn_guard','after_attackers'),
 TRADERS:('self_cost','foreign_cost','empty','unfunded','offturn_guard','replay'),
 DIMIR:('draw_self','draw_opponent','discard_opponent','discard_self','black_cast','unfunded','offturn_guard','replay'),
 GWEN:('opponent_three','self_three','empty','fresh_guard','offturn_guard','replay'),
 SURGEON:('choose_opponent','choose_self','empty','wrong_resource','offturn_guard','stack_guard','replay'),
 WAND:('land_pay','land_discard','nonland_pay','nonland_discard','zero_pay','self_pay','empty','offturn_guard'),
}
HUMAN_ONLY={(TRADERS,'foreign_cost')}
CONTROLS=((CAO,'two_cards',1),(TRADERS,'self_cost',0),(DIMIR,'draw_self',0),(DIMIR,'discard_opponent',1),
 (GWEN,'opponent_three',0),(SURGEON,'choose_opponent',1),(WAND,'land_pay',0),(WAND,'nonland_discard',1))
WITNESSES={'Forest','Island','Plains','Mountain','Swamp','Grizzly Bears','Muck Rats','Hill Giant','Memnite','Reach Through Mists'}
GAPS={CAO:['No separate self-player target probe; only the printed opponent is selected. The real pre/post declaration and own-turn gates are covered.'],
 TRADERS:['The headless hand-view widget is not independently inspected; the controller chooses a known card through the actual opponent-hand selector and exact retained/discarded identities. Other-creature cost selection is human-only rather than an AI sacrifice-subset expectation.'],
 SURGEON:['The headless hand-view widget is not independently inspected; actual chosen identity/chooser and destinations are observed.'],
 GWEN:['Random outcomes use three identical legal Forest cards, or an empty hand; multiplicities are seed-independent. No assertion selects a particular random slot or claims a distribution test.'],
 WAND:['Random reveal uses one genuine hand card, making identity certain independently of RNG. The actual payment dialog carries its printed mana-value/land life price; the UI thumbnail itself is not independently inspected.'],
 DIMIR:[]}

class Board(LegacyBoard):
 def __init__(self,*args):
  super().__init__(*args)
  self.target=self.foe
 def cost(self,ref):
  if ref=='source' and self.csvid==DIMIR:return [0,2,0,0,0,0] if self.mode=='black_cast' else [0,0,2,0,0,0]
  return super().cost(ref)
 def start(self):
  self.emit('turn',player=self.seat);self.fund(self.foe,ZERO)
  self.paid_cast('source');self.resolve();self.move('source','battlefield');self.observe('source','in_play',1)
  if 'power' in self.oracle[self.name]:self.printed_pt('source')
  self.state()
 def tick(self,who):
  self.emit('advance_turn');self.emit('untap_step',player=who);self.emit('upkeep_step',player=who);self.resolve()
 def age(self):self.tick(self.foe);self.tick(self.seat);self.emit('turn',player=self.seat)
 def hand(self,n,who=None,*,mixed=False):
  who=self.foe if who is None else who
  for i in range(n):self.add(f'hand_{who}_{i}','Grizzly Bears' if mixed and i==1 else 'Forest',who,'hand')
 def draw(self,who,n=1):
  refs=[r for r,o in self.objects.items() if o['zone']=='library' and o['holder']==who]
  for r in refs[:n]:self.move(r,'hand')
 def discarded(self,who,n=1,name='Forest'):
  refs=[r for r,o in self.objects.items() if o['zone']=='hand' and o['holder']==who and o['name']==name]
  for r in refs[:n]:self.move(r,'graveyard')
 def deny(self,pool=ZERO,*,depth=0):
  self.fund(self.seat,pool);self.emit('require_can_activate',ref='source',value=0)
  self.emit('activate',ref='source',value=0);self.emit('assert_choices_consumed');self.emit('assert_stack',value=depth)
  if depth:self.mana('assert_mana',self.seat,pool);self.observe('source','in_play',1);self.printed_pt('source')
  else:self.state(pool)
 def activate(self,pool=ZERO,*,cost=None,mode=None):
  self.fund(self.seat,pool);self.emit('require_can_activate',ref='source',value=1)
  if mode:
   self.emit('choose_activation_mode',ref='source',player=self.seat,prop=mode,color=0,value=1)
  if cost and self.csvid==TRADERS and self.seat==0:self.emit('choose_target',ref=cost,player=0)
  if self.csvid!=CAO:self.emit('choose_player',player=self.seat,value=self.target)
  self.emit('activate',ref='source',value=1)
  if mode:self.emit('require_activation_mode',value=1)
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=1);self.mana('assert_mana',self.seat)
  if cost:self.move(cost,'graveyard')
  if self.csvid in (CAO,GWEN,WAND):self.observe('source','tapped',1)
  self.state()
 def discard_choices(self,quantity,*,controller_chooses=False,name='Forest'):
  chooser=self.seat if controller_chooses else self.target
  if controller_chooses or chooser==0:
   for i in range(quantity):self.emit('choose_zone_card',player=chooser,value=self.rows[name]['csvid'])
 def replay_begin(self):
  if self.mode=='replay':self.emit('capture');return len(self.steps)
  return None
 def replay_end(self,start):
  if start is not None:
   tail=deepcopy(self.steps[start:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps+=tail;self.emit('assert_recorded_state')
 def cao(self):
  n=0 if self.mode=='empty' else 1 if self.mode=='one_card' else 2;self.hand(n)
  self.start()
  if self.mode=='fresh_guard':self.deny();return
  self.age()
  if self.mode=='offturn_guard':self.tick(self.foe);self.deny();return
  if self.mode=='after_attackers':
   self.emit('begin_attackers');self.emit('finish_attackers');self.deny();return
  self.activate();self.discard_choices(min(2,n));self.resolve();self.discarded(self.foe,min(2,n));self.state()
 def traders(self):
  n=0 if self.mode=='empty' else 2;self.hand(n,mixed=True)
  if self.mode=='foreign_cost':self.add('fodder','Muck Rats',self.seat,tapped=True,foreign=True)
  self.start();fee=[2,1,0,0,0,0]
  if self.mode=='unfunded':self.deny([3,0,0,0,0,0]);return
  if self.mode=='offturn_guard':self.tick(self.foe);self.deny(fee);return
  cost='fodder' if self.mode=='foreign_cost' else 'source';self.activate(fee,cost=cost)
  begin=self.replay_begin()
  if n:self.discard_choices(1,controller_chooses=True)
  self.resolve();self.discarded(self.foe,1);self.state();self.replay_end(begin)
 def dimir(self):
  draw=self.mode in ('draw_self','draw_opponent','black_cast','replay')
  self.target=self.seat if self.mode in ('draw_self','black_cast','replay','discard_self') else self.foe
  if not draw or self.mode in ('unfunded','offturn_guard'):self.hand(1,self.target)
  self.start();fee=[3,0,1,0,0,0] if draw else [3,1,0,0,0,0]
  if self.mode=='unfunded':self.deny([3,0,0,1,0,0]);return
  if self.mode=='offturn_guard':self.tick(self.foe);self.deny(fee);return
  self.activate(fee,mode='Target player draws' if draw else 'Target player discard');begin=self.replay_begin()
  if not draw:self.discard_choices(1)
  self.resolve()
  if draw:self.draw(self.target)
  else:self.discarded(self.target)
  self.state();self.replay_end(begin)
 def gwen(self):
  self.target=self.seat if self.mode=='self_three' else self.foe;n=0 if self.mode=='empty' else 3;self.hand(n,self.target)
  self.start()
  if self.mode=='fresh_guard':self.deny();return
  self.age()
  if self.mode=='offturn_guard':self.tick(self.foe);self.deny();return
  self.activate();begin=self.replay_begin();self.resolve();self.discarded(self.target,min(1,n));self.state();self.replay_end(begin)
 def surgeon(self):
  self.target=self.seat if self.mode=='choose_self' else self.foe;n=0 if self.mode=='empty' else 2;self.hand(n,self.target,mixed=True)
  if self.mode=='stack_guard':self.add('pending','Reach Through Mists',self.foe,'hand')
  self.start();fee=[1,1,0,0,0,0]
  if self.mode=='wrong_resource':self.deny([2,0,0,0,0,0]);return
  if self.mode=='offturn_guard':self.tick(self.foe);self.deny(fee);return
  if self.mode=='stack_guard':
   self.paid_cast('pending',player=self.foe);self.deny(fee,depth=1);self.resolve();self.move('pending','graveyard');self.draw(self.foe);self.state(fee);return
  self.activate(fee,cost='source');begin=self.replay_begin()
  if n:self.discard_choices(1,controller_chooses=True)
  self.resolve();self.discarded(self.target);self.state();self.replay_end(begin)
 def wand(self):
  self.target=self.seat if self.mode=='self_pay' else self.foe
  name='Forest' if self.mode.startswith('land') or self.mode=='self_pay' else 'Memnite' if self.mode=='zero_pay' else 'Hill Giant'
  if self.mode!='empty':self.add('chosen',name,self.target,'hand')
  self.start()
  if self.mode=='offturn_guard':self.tick(self.foe);self.deny([3,0,0,0,0,0]);return
  self.activate([3,0,0,0,0,0])
  discard=self.mode in ('land_discard','nonland_discard')
  if self.mode!='empty':self.emit('choose_dialog',player=self.target,value=int(discard))
  self.resolve()
  if self.mode!='empty':
   if discard:self.move('chosen','graveyard')
   else:self.life[self.target]-=1 if name=='Forest' else int(self.oracle[name]['cmc'])
  self.state()
 def run(self):
  {CAO:self.cao,TRADERS:self.traders,DIMIR:self.dimir,GWEN:self.gwen,SURGEON:self.surgeon,WAND:self.wand}[self.csvid]()

"""Whole-Oracle additive discard followers; calibrated pilot methods stay exact."""
NEB,RAG,WHIP,GREEL,RESEARCH,WORDS,CABAL,HUNGERS,LASH,GRIXIS,SHRINE,SCROLL,NIVIX,LOCUST=731,943,3202,4835,5456,6328,6487,7229,8605,9980,11681,12459,12778,17237
MODES.update({
 NEB:('named_match','named_miss','zero','offturn_guard','fresh_guard','replay'),
 RAG:('creature_random','no_creature','unfunded','offturn_guard'),
 WHIP:('self_cost','opposing_grant','offturn_guard','unfunded'),
 GREEL:('two_random','zero','one_cost_guard','offturn','replay'),
 RESEARCH:('enchantment','instant','wrong_resource','replay'),
 WORDS:('one_draw','two_draws','expired','unfunded'),
 CABAL:('one_revealed','two_revealed','zero','unfunded','offturn_guard'),
 HUNGERS:('self_cost','nonspirit_guard','soulshift','flying','offturn_guard'),
 LASH:('self_cost','opposing_grant','empty_opponent','unfunded'),
 GRIXIS:('loot','block_denial','fresh_guard','unfunded'),
 SHRINE:('own_upkeep','own_black','enemy_black','zero','unfunded'),
 SCROLL:('no_demon','own_demon','enemy_demon','empty','unfunded'),
 NIVIX:('loot','copy_same','copy_retarget','unfunded'),
 LOCUST:('loot','haste_flying','source_flying','return_owner','return_foreign'),
})
HUMAN_ONLY.update({(NEB,m) for m in ('named_match','named_miss','zero','replay')})
WITNESSES.update({'Sliver Construct','Pacifism','Divination','Lantern Kami','Murder','Shock','Rakshasa Deathdealer','Insect','Ego Erasure'})
TOKENS={'Insect':(18770,'manalinkeh_card_insect')}
GAPS.update({
 NEB:['AI named-card outcomes are held: callback autonomously chooses a name from a random deck card instead of exposing the card-name chooser. Human actual-name cases cover hit/miss/X0/replay; AI retains real timing/fresh guards. Only X1 below the three-card hand is used for a productive random sample; no uninitialized off-by-one slot is intentionally requested.'],
 RAG:['Headless full-hand reveal widget has no independent receipt. Exact random creature removal versus retained noncreature identities is observed.'],
 HUNGERS:['Human Spirit/non-Spirit target-subset guards and soulshift use actual eligibility/selection. No information widget contents are inferred from native choice.'],
 RESEARCH:['The sole searched card is the only card in hand before mandatory random discard; this removes RNG/AI preference from expected identity. Reveal widget itself is unobserved.'],
 NIVIX:['Real own-spell copy and retargeting are covered. An isolated copy-only negative against a foreign spell is held because legal loot remains independently activatable and the native callback chooses its mode without a menu.'],
 LOCUST:['Creator-defined 1/1 blue-red flying/haste Insect is bound after a real draw. No generic Insect Oracle face is used to select its characteristics.'],
})

class FullBoard(Board):
 def __init__(self,*args):
  super().__init__(*args)
  if self.csvid==RESEARCH:
   name='Reach Through Mists' if self.mode=='instant' else 'Pacifism'
   for ref,obj in self.objects.items():
    if obj['zone']=='library' and obj['holder']==self.seat:obj['name']=name
   self.setup=[(ref,p,z,self.rows[name]['csvid'] if z==2 and p==self.seat else cid,f) for ref,p,z,cid,f in self.setup]
  if self.csvid==LOCUST and self.mode=='return_foreign':
   self.setup=[(ref,p,z,cid,f|16 if ref=='source' else f) for ref,p,z,cid,f in self.setup];self.objects['source']['owner']=self.foe
 def charge(self,n):self.emit('assert_counter',ref='source',prop='charge',value=n)
 def pending_plain(self,pool,*,target=None,player=None,label=None):
  self.fund(self.seat,pool);self.emit('require_can_activate',ref='source',value=1)
  if label:self.emit('choose_activation_mode',ref='source',player=self.seat,prop=label,color=0,value=1)
  if target:self.emit('choose_target',ref=target,player=self.seat)
  if player is not None:self.emit('choose_player',player=self.seat,value=player)
  self.emit('activate',ref='source',value=1)
  if label:self.emit('require_activation_mode',value=1)
  self.emit('assert_choices_consumed');self.emit('assert_stack',value=1);self.mana('assert_mana',self.seat)
 def hand_all(self,n,player,name):
  for i in range(n):self.add(f'cards_{player}_{i}',name,player,'hand')
 def neb(self):
  self.hand(3);self.start()
  if self.mode=='fresh_guard':self.deny([1,0,0,0,0,0]);return
  self.age()
  if self.mode=='offturn_guard':self.tick(self.foe);self.deny([1,0,0,0,0,0]);return
  x=0 if self.mode=='zero' else 1;self.fund(self.seat,[x,0,0,0,0,0]);self.emit('require_can_activate',ref='source',value=1)
  self.emit('choose_x',player=self.seat,value=x);self.emit('activate',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('assert_stack',value=1);self.observe('source','tapped',1);self.mana('assert_mana',self.seat)
  begin=self.replay_begin();self.emit('choose_card_name',player=self.seat,value=self.rows['Island' if self.mode=='named_miss' else 'Forest']['csvid']);self.emit('choose_zone',player=0,value=-1)
  self.resolve()
  if x and self.mode!='named_miss':self.discarded(self.foe)
  self.state();self.replay_end(begin)
 def ragman(self):
  self.hand_all(2,self.foe,'Grizzly Bears' if self.mode=='creature_random' else 'Forest');self.start();self.age()
  fee=[0,3,0,0,0,0]
  if self.mode=='unfunded':self.deny([3,0,0,0,0,0]);return
  if self.mode=='offturn_guard':self.tick(self.foe);self.deny(fee);return
  self.pending_plain(fee);self.observe('source','tapped',1);self.resolve()
  if self.mode=='creature_random':self.discarded(self.foe,name='Grizzly Bears')
  self.state()
 def sliver(self):
  both=self.csvid==LASH;user=self.foe if self.mode=='opposing_grant' else self.seat
  if user!=self.seat:self.add('fodder','Sliver Construct',user,tapped=True)
  for p in (0,1):self.hand(0 if self.mode=='empty_opponent' and p==self.foe else 2,p)
  self.start();fee=[1 if both else 2,0,0,0,0,0]
  if not both and self.mode=='opposing_grant':self.tick(self.foe);self.emit('turn',player=self.foe)
  if self.mode=='offturn_guard':self.tick(self.foe)
  if self.mode=='unfunded':fee=[0]*6
  self.fund(user,fee)
  allowed=self.mode not in ('offturn_guard','unfunded');self.emit('can_activate_linked_legacy',ref='source',player=user,index=1,value=int(allowed))
  if not allowed:
   self.fund(user,ZERO);self.state();return
  cost='fodder' if user!=self.seat else 'source'
  self.emit('choose_target',ref=cost,player=user)
  if not both:self.emit('choose_player',player=user,value=1-user)
  self.emit('activate_linked_legacy',ref='source',player=user,index=1,value=1);self.emit('assert_choices_consumed');self.emit('assert_stack',value=1);self.move(cost,'graveyard');self.mana('assert_mana',user);self.state()
  if both:
   if any(o['holder']==0 and o['zone']=='hand' for o in self.objects.values()):self.emit('choose_zone_card',player=0,value=self.rows['Forest']['csvid'])
  self.emit('resolve');self.emit('refresh');self.emit('assert_unused_choices',value=0);self.emit('assert_stack')
  if both:
   for p in (0,1):self.discarded(p)
  else:self.discarded(1-user)
  self.state()
 def greel(self):
  self.hand_all(1 if self.mode=='one_cost_guard' else 2,self.seat,'Mountain');self.hand(3)
  self.start();self.age();x=0 if self.mode=='zero' else 2;fee=[x,1,0,0,0,0]
  if self.mode=='one_cost_guard':self.deny(fee);return
  if self.mode=='offturn':self.tick(self.foe)
  self.fund(self.seat,fee);self.emit('require_can_activate',ref='source',value=1);self.emit('choose_x',player=self.seat,value=x);self.emit('choose_player',player=self.seat,value=self.foe)
  if self.seat==0:
   for i in range(2):self.emit('choose_zone_card',player=0,value=self.rows['Mountain']['csvid'])
  self.emit('activate',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('assert_stack',value=1);self.observe('source','tapped',1);self.mana('assert_mana',self.seat);self.discarded(self.seat,2,'Mountain');self.state()
  begin=self.replay_begin();self.resolve();self.discarded(self.foe,x);self.state();self.replay_end(begin)
 def research(self):
  self.start();instant=self.mode=='instant';fee=[1,0,int(instant),0,0,int(not instant)]
  if self.mode=='wrong_resource':self.deny([1,1,0,0,0,0]);return
  self.pending_plain(fee);begin=self.replay_begin();name='Reach Through Mists' if instant else 'Pacifism'
  self.emit('choose_zone_card',player=self.seat,value=self.rows[name]['csvid']);self.resolve()
  ref=next(r for r,o in self.objects.items() if o['holder']==self.seat and o['zone']=='library');self.move(ref,'graveyard');self.emit('assert_shuffle_count',player=self.seat,value=1);self.state();self.replay_end(begin)
 def words(self):
  n=2 if self.mode=='two_draws' else 1;self.hand(n);self.add('draw_spell','Divination' if n==2 else 'Reach Through Mists',self.seat,'hand');self.start()
  if self.mode=='unfunded':self.deny();return
  for i in range(n):self.pending_plain([1,0,0,0,0,0]);self.resolve();self.state()
  if self.mode=='expired':self.emit('cleanup');self.emit('turn',player=self.seat)
  self.paid_cast('draw_spell')
  if self.mode!='expired' and self.foe==0:
   for i in range(n):self.emit('choose_zone_card',player=0,value=self.rows['Forest']['csvid'])
  self.resolve();self.move('draw_spell','graveyard')
  if self.mode=='expired':self.draw(self.seat,n)
  else:self.discarded(self.foe,n)
  self.state()
 def cabal(self):
  self.hand(3);self.start();self.age();x=2 if self.mode=='two_revealed' else 0 if self.mode=='zero' else 1;fee=[x,1,0,0,0,0]
  if self.mode=='unfunded':self.deny([2,0,0,0,0,0]);return
  if self.mode=='offturn_guard':self.tick(self.foe);self.deny(fee);return
  self.fund(self.seat,fee);self.emit('require_can_activate',ref='source',value=1);self.emit('choose_x',player=self.seat,value=x);self.emit('choose_player',player=self.seat,value=self.foe);self.emit('activate',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('assert_stack',value=1);self.observe('source','tapped',1);self.mana('assert_mana',self.seat)
  if x:
   for i in range(x):self.emit('choose_zone_card',player=self.foe,value=self.rows['Forest']['csvid'])
   self.emit('choose_zone_card',player=self.seat,value=self.rows['Forest']['csvid'])
  self.resolve()
  if x:self.discarded(self.foe)
  self.state()
 def combat_fly(self,ref,power):
  self.emit('begin_attackers');self.emit('attack',ref=ref,value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block',ref='ground',other=ref,value=0);self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.life[self.foe]-=power;self.state()
 def hungers(self):
  if self.mode=='flying':self.add('ground','Grizzly Bears',self.foe)
  if self.mode=='soulshift':self.add('spirit','Lantern Kami',self.seat,'graveyard');self.add('foil','Grizzly Bears',self.seat,'graveyard');self.add('kill','Murder',self.seat,'hand')
  if self.mode=='nonspirit_guard':self.add('fodder','Muck Rats',self.seat);self.add('erase','Ego Erasure',self.seat,'hand')
  if self.mode in ('self_cost','offturn_guard','nonspirit_guard'):self.hand(1)
  self.start()
  if self.mode=='flying':self.age();self.combat_fly('source',3);return
  if self.mode=='soulshift':
   self.paid_cast('kill',target='source');self.emit('choose_zone_card',player=self.seat,value=self.rows['Lantern Kami']['csvid']);self.resolve();self.move('kill','graveyard');self.move('source','graveyard');self.move('spirit','hand');self.state();return
  fee=[1,0,0,0,0,0]
  if self.mode=='offturn_guard':self.tick(self.foe);self.deny(fee);return
  if self.mode=='nonspirit_guard':
   self.fund(self.seat,self.cost('erase'));self.emit('choose_player',player=self.seat,value=self.seat);self.emit('cast',ref='erase',value=1);self.emit('assert_stack',value=1);self.mana('assert_mana',self.seat);self.resolve();self.move('erase','graveyard')
   self.pt('source',1,2);self.pt('fodder',-1,1);self.emit('assert_matching_permanents',prop='subtype_Spirit',player=self.seat,index=self.csvid,value=0);self.deny(fee);return

  self.fund(self.seat,fee);self.emit('require_can_activate',ref='source',value=1)
  if self.seat==0:self.emit('choose_target',ref='source',player=0)
  self.emit('activate',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('assert_stack',value=1);self.mana('assert_mana',self.seat);self.move('source','graveyard');self.discard_choices(1,controller_chooses=True);self.resolve();self.discarded(self.foe);self.state()
 def grixis(self):
  if self.mode=='block_denial':self.add('attacker','Hill Giant',self.seat);self.add('ground','Grizzly Bears',self.foe)
  self.start()
  if self.mode=='fresh_guard':self.deny([0,0,1,0,0,0]);return
  self.age()
  if self.mode=='unfunded':self.deny();return
  block=self.mode=='block_denial';fee=[0,0,int(not block),0,int(block),0]
  self.pending_plain(fee,target='ground' if block else None,label='Target creature cannot block' if block else 'Draw & discard');self.observe('source','tapped',1)
  if not block:
   if self.seat==0:self.emit('choose_zone_card',player=0,value=self.rows['Forest']['csvid'])
   self.resolve();self.draw(self.seat);self.discarded(self.seat);self.state();return
  self.resolve();self.emit('begin_attackers');self.emit('attack',ref='attacker',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block',ref='ground',other='attacker',value=0);self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.life[self.foe]-=3;self.state()
  self.emit('cleanup');self.tick(self.foe);self.tick(self.seat);self.emit('turn',player=self.seat)
  self.emit('begin_attackers');self.emit('attack',ref='attacker',value=1);self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block',ref='ground',other='attacker',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.move('ground','graveyard');self.observe('attacker','damage',2);self.state()
 def shrine(self):
  self.hand(3)
  if self.mode in ('own_black','enemy_black'):self.add('black','Muck Rats',self.seat if self.mode=='own_black' else self.foe,'hand')
  self.start();self.charge(0);count=0
  if self.mode=='own_upkeep':self.age();count=1
  if self.mode=='own_black':
   self.paid_cast('black');self.emit('announce_spell',ref='black');self.resolve();self.move('black','battlefield');count=1
  if self.mode=='enemy_black':
   self.tick(self.foe);self.emit('turn',player=self.foe);self.paid_cast('black',player=self.foe);self.emit('announce_spell',ref='black');self.resolve();self.move('black','battlefield')
  self.charge(count)
  if self.mode=='unfunded':self.deny([3,0,0,0,0,0]);return
  self.pending_plain([4,0,0,0,0,0],player=self.foe);self.move('source','graveyard');self.discard_choices(count);self.resolve();self.discarded(self.foe,count);self.state()
 def scroll(self):
  if self.mode in ('own_demon','enemy_demon'):self.add('demon','Rakshasa Deathdealer',self.seat if self.mode=='own_demon' else self.foe)
  n=0 if self.mode=='empty' else 1;self.hand(n);self.start()
  if self.mode=='unfunded':self.deny();return
  self.pending_plain([1,0,0,0,0,0],player=self.foe);self.move('source','graveyard')
  if n:self.discard_choices(1)
  self.resolve();self.discarded(self.foe)
  if self.mode=='own_demon':self.life[self.foe]-=3
  self.state()
 def nivix(self):
  copy=self.mode.startswith('copy_')
  if copy:self.add('spell','Shock',self.seat,'hand')
  self.start();fee=[2 if copy else 1,0,1,0,1,0]
  if self.mode=='unfunded':self.deny([2,0,0,0,0,0]);return
  if not copy:
   self.pending_plain(fee)
   if self.seat==0:self.emit('choose_zone_card',player=0,value=self.rows['Forest']['csvid'])
   self.resolve();self.draw(self.seat);self.discarded(self.seat);self.state();return
  self.fund(self.seat,[0,0,0,0,1,0]);self.emit('choose_player',player=self.seat,value=self.foe);self.emit('cast',ref='spell',value=1);self.emit('announce_spell',ref='spell');self.emit('assert_stack',value=1);self.mana('assert_mana',self.seat)
  self.fund(self.seat,fee);self.emit('require_can_activate',ref='source',value=1);self.emit('activate_response',ref='source',value=1);self.emit('assert_stack',value=2);self.emit('assert_choices_consumed');self.mana('assert_mana',self.seat)
  recipient=self.seat if self.mode=='copy_retarget' else self.foe;self.emit('choose_player',player=self.seat,value=recipient);self.emit('resolve_response');self.emit('refresh');self.emit('assert_choices_consumed');self.emit('assert_stack');self.move('spell','graveyard');self.life[self.foe]-=2;self.life[recipient]-=2;self.state()
 def locust(self):
  if self.mode in ('haste_flying','source_flying'):self.add('ground','Grizzly Bears',self.foe)
  if self.mode.startswith('return_'):self.add('kill','Murder',self.seat,'hand')
  self.start()
  if self.mode=='source_flying':self.age();self.combat_fly('source',4);return
  if self.mode.startswith('return_'):
   self.paid_cast('kill',target='source');self.resolve();self.move('kill','graveyard');self.move('source','graveyard');self.state();self.emit('cleanup');self.resolve();self.move('source','hand');self.state();return
  self.pending_plain([2,0,1,0,1,0])
  if self.seat==0:self.emit('choose_zone_card',player=0,value=self.rows['Forest']['csvid'])
  self.resolve();self.draw(self.seat);self.discarded(self.seat)
  self.emit('bind_permanent',ref='insect',player=self.seat,index=-1,value=18770);self.objects['insect']=dict(name='Insect',controller=self.seat,owner=self.seat,holder=self.seat,zone='battlefield',tapped=0)
  self.pt('insect',1);self.observe('insect','color',20);self.emit('assert_matching_permanents',prop='token',player=self.seat,index=18770,value=1);self.observe('insect','subtype_Insect',1);self.state()
  if self.mode=='haste_flying':self.combat_fly('insect',1)
 def run(self):
  if self.csvid in (CAO,TRADERS,DIMIR,GWEN,SURGEON,WAND):return super().run()
  if self.csvid==NEB:return self.neb()
  if self.csvid==RAG:return self.ragman()
  if self.csvid in (WHIP,LASH):return self.sliver()
  if self.csvid==GREEL:return self.greel()
  if self.csvid==RESEARCH:return self.research()
  if self.csvid==WORDS:return self.words()
  if self.csvid==CABAL:return self.cabal()
  if self.csvid==HUNGERS:return self.hungers()
  if self.csvid==GRIXIS:return self.grixis()
  if self.csvid==SHRINE:return self.shrine()
  if self.csvid==SCROLL:return self.scroll()
  if self.csvid==NIVIX:return self.nivix()
  if self.csvid==LOCUST:return self.locust()
  raise ValueError('Unreserved discard source')

@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())

def classify(record,csvid):
    if csvid not in MODES or record.get("layout")!="normal" or record.get("card_faces") or record.get("selected_face"):
        raise ValueError("Reserved whole normal discard action source required")
    return dict(csvid=csvid,printed_mana=record.get("mana_cost",""),rules=record["oracle_text"])

def variants(shape):
    return [f"{mode}_{seat}" for mode in MODES[shape["csvid"]]
            for seat in ((0,) if (shape["csvid"],mode) in HUMAN_ONLY else (0,1))]

def validate_variants(shape,selected):
    if (type(selected) is not list or not selected or len(set(selected))!=len(selected)
            or any(type(v) is not str for v in selected) or set(selected)-set(variants(shape))):
        raise ValueError("Distinct supported discard action scenarios required")

def spec(declaration,record):
    pin=profiles()["sources"].get(record.get("name"))
    if not pin or not exact(pin["oracle"],record):
        raise ValueError("Exact whole pinned primary required")
    shape=classify(record,pin["registry"]["csvid"])
    if (declaration.get("family")!=FAMILY or type(declaration.get("version")) is not int
        or declaration["version"]!=2 or declaration.get("oracle_text")!=record["oracle_text"]
        or not exact(declaration.get("params"),shape)):
        raise ValueError("Versioned whole-Oracle discard action declaration required")
    validate_variants(shape,declaration.get("variants"))
    return dict(shape,family=FAMILY)

def validate_witnesses(oracle,rows):
    pins=profiles()
    if set(pins)!={"sources","witnesses","tokens"} or set(pins["witnesses"])!=WITNESSES-set(TOKENS) or set(pins["tokens"])!=set(TOKENS):
        raise ValueError("Exact source/witness/token pins required")
    if {p["registry"]["csvid"] for p in pins["sources"].values()}!=set(MODES):
        raise ValueError("Exact reserved cohort required")
    for group in ("sources","witnesses","tokens"):
        for name,pin in pins[group].items():
            if (not exact(pin["oracle"],oracle.get(name)) or not exact(pin["registry"],rows.get(name))
                    or pin["registry"]["kind"]!="card" or pin["oracle"].get("layout")!=("token" if group=="tokens" else "normal")):
                raise ValueError("Changed whole source/witness: "+name)
            if group=="sources" and not pin["registry"]["handler"].startswith("manalinkeh_card_"):
                raise ValueError("Implemented callback required")

def as_step(raw):
    op,ref,other,prop,player,value,zone,index,color=raw
    if op in {"can_activate_linked_legacy","activate_linked_legacy"}:
        return step(op,ref=ref,player=player,index=index,value=value)
    if op in {"choose_card_name","assert_shuffle_count"}:
        return step(op,player=player,value=value)
    if op=="choose_activation_mode":
        return step(op,ref=ref,player=player,mode_label=prop,fallback_color=color,allow_auto_nonmana=bool(value))
    if op=="require_activation_mode":
        return step(op,value=value)
    if op=="assert_counter":
        return step(op,ref=ref,counter_kind=prop,value=value)
    if op in {"untap_step","upkeep_step","draw_step"}:
        return step(op,player=player)
    if op=="choose_trigger_source":
        return step(op,ref=ref,player=player)
    values={key:v for key,v in dict(ref=ref,other=other,property=prop,player=player,value=value,index=index,color=color).items()
            if v or key=="value"}
    if op in {"set_mana","assert_mana"}:values.update(player=player,color=color)
    if op.startswith("assert_zone"):values.update(player=player,zone={v:k for k,v in ZONES.items()}[zone],index=index)
    if op in {"choose_target","choose_player","choose_dialog","choose_color","choose_x","choose_zone_card","assert_matching_permanents",
              "bind_permanent_copy","bind_hand_copy","bind_permanent"}:values["player"]=player
    if op in {"bind_permanent_copy","bind_hand_copy","bind_permanent","probe_activation_target"}:values["index"]=index
    return step(op,**values)

def expand(name,csvid,declaration,shape,selected,rows,oracle):
    validate_variants(shape,selected);validate_witnesses(oracle,rows)
    if profiles()["sources"][name]["registry"]["csvid"]!=csvid:
        raise ValueError("Exact source identity required")
    output=[]
    for variant in selected:
        mode,seat=variant.rsplit("_",1)
        game=FullBoard(csvid,name,mode,int(seat),rows,oracle);game.run()
        setup=[]
        by_id={r["csvid"]:r["name"] for r in rows.values()}
        for ref,player,zone,index,state in game.setup:
            fixture=card(by_id[index],ref,player,{v:k for k,v in ZONES.items()}[zone])
            flags=[name for name,bit in (("tapped",1),("sick",2),("opponent_owned",16),("token",32)) if state&bit]
            if flags:fixture["state"]=flags
            setup.append(fixture)
        output.append(dict(name=f"{PREFIX}_{csvid}_{variant}",card=name,fixture="empty_main",seed=SEED,
                           setup=setup,steps=[as_step(s) for s in game.steps],
                           _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration["params"],
                                        oracle_text=declaration["oracle_text"],untested_components=GAPS.get(csvid,[]))))
    return output
