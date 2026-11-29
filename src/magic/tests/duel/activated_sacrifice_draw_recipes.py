"""Whole Oracle sacrifice/draw, real granted abilities, Clues and earned rewards."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path
from recipes import card,cost_from_oracle,step
from counter_condition_recurrence_recipes import exact
from activated_damage_self_sacrifice_recipes import LegacyBoard
FAMILY="activated_sacrifice_draw"
PROFILE=Path(__file__).with_name("data")/"activated_sacrifice_draw_wave9_profiles.json"
PREFIX="ActivatedSacrificeDrawRecipe"
SEED=9005
ZERO=[0]*6
ZONES={"hand":0,"battlefield":1,"library":2,"graveyard":3,"exile":4}
SEX,GOOD,SLIVER,BISHOP,GLASS,PRIEST,PURSUIT,OB=1868,3788,3205,15760,15884,19691,3408,14478
MODES={
 SEX:("green_delay","blue_offturn","unfunded","tapped_guard"),
 GOOD:("two_power","six_power","foreign_cost","no_creature","replay"),
 SLIVER:("self_cost","other_cost","opposing_grant","unfunded","non_sliver"),
 BISHOP:("small_creature","three_creature","large_creature","opposing_creature","noncreature","flying"),
 GLASS:("mana","investigate","four_only","clue_unfunded","replay"),
 PRIEST:("foe","foreign_cost","source_only","one_other","fresh_guard","offturn","both_players"),
 PURSUIT:("three_studies","two_studies","draw_instead","replay"),
 OB:("drain","demon","emblem","emblem_unfunded","emblem_foreign","emblem_replay"),
}
HUMAN_ONLY={(PRIEST,"both_players"),(PURSUIT,"draw_instead"),(SLIVER,"other_cost")}
CONTROLS=((SEX,"green_delay",0),(GOOD,"foreign_cost",1),(SLIVER,"opposing_grant",0),
 (BISHOP,"small_creature",1),(GLASS,"investigate",0),(PRIEST,"foe",1),
 (PURSUIT,"three_studies",0),(OB,"emblem",1))
TOKENS={"Clue":(18711,"manalinkeh_card_clue"),"Demon":(18714,"manalinkeh_card_demon_token")}
WITNESSES={"Forest","Island","Plains","Mountain","Swamp","Grizzly Bears","Hill Giant","Muck Rats",
 "Sliver Construct","Howling Mine","Reach Through Mists","Centaur Courser","Giant Growth","Unsummon","Icy Manipulator",*TOKENS}
GAPS={SEX:["No independent mana-payment-source dispatch control; explicit paid activation and real delayed draw are covered."],
 PRIEST:["Zero-target player-selection cancellation is reserved for calibration; target-two is human-only, not an AI strategy expectation."],
 PURSUIT:["AI optional replacement decline is not forced; human draw-instead tests the optional boundary."],
 OB:["Commander designation requires a Commander-game setup and is not asserted in this ordinary duel."],
 SLIVER:["Provider removal and cross-controller stack attribution are reserved; real actor-side linked legacy performs the granted sacrifice/draw."],
 BISHOP:[],GLASS:[],GOOD:[]}

class Board(LegacyBoard):
 def __init__(self,*args):
  super().__init__(*args)
  # A homogeneous, explicitly ordered library makes every discard identity independent of AI preference.
  for ref in list(self.objects):
   if self.objects[ref]["zone"]=="library":del self.objects[ref]
  self.setup=[row for row in self.setup if row[2]!=2]
  for player in (0,1):
   for i in range(12):self.add(f"lib_{player}_{i}","Forest",player,"library")
 def observe(self,ref,prop,value):
  if prop in ("token","artifact"):
   obj=self.objects[ref];self.emit("assert_matching_permanents",prop=prop,player=obj["holder"],index=self.rows[obj["name"]]["csvid"],value=value)
  else:super().observe(ref,prop,value)
 def start(self):
  self.emit("turn",player=self.seat);self.fund(self.foe,ZERO)
  self.paid_cast("source");self.resolve();self.move("source","battlefield")
  self.observe("source","in_play",1)
  if "power" in self.oracle[self.name]:self.printed_pt("source")
  self.state()
 def counter(self,ref,kind,value):self.emit("assert_counter",ref=ref,prop=kind,value=value)
 def tick(self,player):
  self.emit("advance_turn");self.emit("untap_step",player=player)
  self.emit("upkeep_step",player=player);self.resolve()
 def age(self):self.tick(self.foe);self.tick(self.seat);self.emit("turn",player=self.seat)
 def draw(self,player,n):
  refs=[ref for ref,obj in self.objects.items() if obj["zone"]=="library" and obj["holder"]==player]
  assert len(refs)>=n
  for ref in refs[:n]:self.move(ref,"hand")
 def discard(self,player,n):
  refs=[ref for ref,obj in self.objects.items() if obj["zone"]=="hand" and obj["holder"]==player]
  for ref in refs[:n]:self.move(ref,"graveyard")
 def select_cost(self,ref,player=None):
  player=self.seat if player is None else player
  if player==0:self.emit("choose_target",ref=ref,player=player)
 def pending(self,ref="source",pool=ZERO,*,stack=1):
  self.fund(self.seat,pool);self.emit("require_can_activate",ref=ref,value=1)
  self.emit("activate",ref=ref,value=1);self.emit("assert_stack",value=stack)
  self.emit("assert_choices_consumed");self.mana("assert_mana",self.seat)
 def deny(self,ref="source",pool=ZERO):
  self.fund(self.seat,pool);self.emit("require_can_activate",ref=ref,value=0)
  self.emit("activate",ref=ref,value=0);self.emit("assert_choices_consumed");self.emit("assert_stack")
  self.state(pool)
 def real_token(self,ref,name,*,player=None):
  player=self.seat if player is None else player
  self.emit("bind_permanent",ref=ref,player=player,value=self.rows[name]["csvid"],index=-1)
  self.objects[ref]=dict(name=name,controller=player,owner=player,holder=player,zone="battlefield",tapped=0)
  self.observe(ref,"token",1);self.observe(ref,"color",0 if name=="Clue" else 2)
  if name=="Clue":self.observe(ref,"subtype_Clue",1)
  else:self.pt(ref,5);self.observe(ref,"csvid",18714)
 def crack(self,ref="clue",*,unfunded=False):
  if unfunded:self.deny(ref,[1,0,0,0,0,0]);return
  self.pending(ref,[2,0,0,0,0,0]);self.move(ref,"graveyard")
  # A real token ceases to exist after leaving; do not ledger it as a graveyard card.
  del self.objects[ref];self.state();self.resolve();self.draw(self.seat,1);self.state()
 def sextant(self):
  if self.mode=="tapped_guard":self.add("icy","Icy Manipulator",self.foe)
  if self.mode=="blue_offturn":self.add("spend","Reach Through Mists",self.seat,"hand")
  else:self.add("spend","Giant Growth",self.seat,"hand");self.add("recipient","Grizzly Bears",self.seat)
  self.start()
  if self.mode=="unfunded":self.deny();return
  if self.mode=="tapped_guard":
   self.fund(self.foe,[1,0,0,0,0,0]);self.emit("require_can_activate",ref="icy",value=1)
   self.emit("choose_target",ref="source",player=self.foe);self.emit("activate",ref="icy",value=1);self.resolve()
   self.observe("source","tapped",1);self.deny(pool=[1,0,0,0,0,0]);return
  if self.mode=="blue_offturn":self.tick(self.foe)
  self.fund(self.seat,[1,0,0,0,0,0])
  self.emit("choose_color",player=self.seat,value=2 if self.mode=="blue_offturn" else 3)
  self.emit("require_can_activate",ref="source",value=1);self.emit("activate",ref="source",value=1)
  self.emit("assert_stack");self.emit("assert_choices_consumed");self.move("source","graveyard")
  pool=[0]*6;pool[2 if self.mode=="blue_offturn" else 3]=1;self.state(pool)
  self.paid_cast("spend",target=None if self.mode=="blue_offturn" else "recipient",existing_pool=True)
  self.resolve();self.move("spend","graveyard")
  if self.mode=="blue_offturn":self.draw(self.seat,1)
  else:self.pt("recipient",5)
  self.state()
  nextplayer=self.seat if self.mode=="blue_offturn" else self.foe
  self.tick(nextplayer);self.draw(self.seat,1);self.state()
  if self.mode!="blue_offturn":self.pt("recipient",2)
  self.tick(1-nextplayer);self.state()
 def greater(self):
  if self.mode!="no_creature":self.add("fodder","Hill Giant" if self.mode=="six_power" else "Grizzly Bears",self.seat,tapped=True,foreign=self.mode=="foreign_cost")
  if self.mode=="six_power":self.add("growth","Giant Growth",self.seat,"hand")
  self.start()
  if self.mode=="no_creature":self.deny();return
  amount=2
  if self.mode=="six_power":
   # Real four-power source: Courser3/3 is not used to claim four; Giant3 + Growth3 yields six.
   self.paid_cast("growth",target="fodder");self.resolve();self.move("growth","graveyard");self.pt("fodder",6);amount=6
  self.fund(self.seat,ZERO);self.emit("require_can_activate",ref="source",value=1)
  self.select_cost("fodder");self.emit("activate",ref="source",value=1)
  self.emit("assert_choices_consumed");self.emit("assert_stack",value=1);self.move("fodder","graveyard");self.state()
  if self.mode=="replay":self.emit("capture");begin=len(self.steps)
  if self.seat==0:
   for i in range(min(3,amount)):self.emit("choose_zone_card",player=0,value=self.rows["Forest"]["csvid"])
  self.resolve();self.draw(self.seat,amount);self.discard(self.seat,min(3,amount));self.state()
  if self.mode=="replay":
   tail=deepcopy(self.steps[begin:]);self.emit("record_state");self.emit("ai_roundtrip");self.emit("restore");self.steps+=tail;self.emit("assert_recorded_state")
 def mnemonic(self):
  user=self.foe if self.mode in ("opposing_grant","non_sliver") else self.seat
  cost="source" if self.mode=="self_cost" else "fodder"
  if cost!="source":self.add(cost,"Grizzly Bears" if self.mode=="non_sliver" else "Sliver Construct",user,tapped=True,foreign=self.mode=="other_cost")
  self.start();self.fund(user,[1 if self.mode=="unfunded" else 2,0,0,0,0,0])
  allowed=self.mode not in ("unfunded","non_sliver")
  # The non-Sliver control has no Sliver on the other actor, while provider stays live.

  self.emit("can_activate_linked_legacy",ref="source",player=user,index=1,value=int(allowed))
  if not allowed:
   self.emit("activate_linked_legacy",ref="source",player=user,index=1,value=0)
   self.emit("assert_choices_consumed");self.emit("assert_stack");self.fund(user,ZERO);self.state();return
  self.select_cost(cost,user);self.emit("activate_linked_legacy",ref="source",player=user,index=1,value=1)
  self.emit("assert_choices_consumed");self.emit("assert_stack",value=1);self.move(cost,"graveyard")
  self.mana("assert_mana",user);self.state();self.resolve();self.draw(user,1);self.state()
 def bishop(self):
  name="Centaur Courser" if self.mode=="three_creature" else "Hill Giant" if self.mode=="large_creature" else "Howling Mine" if self.mode=="noncreature" else "Grizzly Bears"
  user=self.foe if self.mode=="opposing_creature" else self.seat
  if self.mode!="flying":self.add("witness",name,user,"hand")
  else:self.add("blocker","Grizzly Bears",self.foe)
  self.start()
  if self.mode=="flying":
   self.age();self.emit("begin_attackers");self.emit("attack",ref="source",value=1);self.emit("finish_attackers");self.emit("begin_blockers")
   self.emit("block",ref="blocker",other="source",value=0);self.emit("advance_combat");self.emit("combat_damage");self.resolve();self.emit("end_combat")
   self.life[self.foe]-=2;self.state();return
  if user==self.foe:self.tick(self.foe);self.emit("turn",player=self.foe)
  self.paid_cast("witness",player=user);self.emit("announce_spell",ref="witness");self.resolve();self.move("witness","battlefield")
  productive=self.mode in ("small_creature","three_creature")
  if productive:self.real_token("clue","Clue")
  self.state()
  if productive:self.crack()
 def glass(self):
  self.add("spend","Howling Mine",self.seat,"hand")
  self.start()
  if self.mode=="mana":
   self.fund(self.seat,ZERO);self.emit("require_can_activate",ref="source",value=1);self.emit("activate",ref="source",value=1)
   self.emit("assert_stack");self.emit("assert_choices_consumed");self.observe("source","tapped",1)
   self.state([1,0,0,0,0,0]);self.emit("require_can_activate",ref="source",value=0);return
  pool=[4 if self.mode=="four_only" else 5,0,0,0,0,0]
  self.fund(self.seat,pool);self.emit("require_can_activate",ref="source",value=1)
  self.emit("choose_activation_mode",ref="source",player=self.seat,prop="Investigate",color=0,value=1)
  self.emit("activate",ref="source",value=1);self.emit("assert_unused_choices",value=0);self.emit("require_activation_mode",value=1)
  self.emit("assert_stack",value=1);self.observe("source","tapped",1);self.mana("assert_mana",self.seat,[pool[0]-4,0,0,0,0,0])
  self.resolve();self.real_token("clue","Clue")
  # Clear only explicitly supplied test funding before the independent token activation.
  self.fund(self.seat,ZERO);self.state()
  if self.mode=="replay":self.emit("capture");begin=len(self.steps)
  self.crack(unfunded=self.mode=="clue_unfunded")
  if self.mode=="replay":
   tail=deepcopy(self.steps[begin:]);self.emit("record_state");self.emit("ai_roundtrip");self.emit("restore");self.steps+=tail;self.emit("assert_recorded_state")
 def priest(self):
  n=0 if self.mode=="source_only" else 1 if self.mode=="one_other" else 3 if self.mode=="both_players" else 2
  for i in range(n):self.add(f"cost{i}","Muck Rats",self.seat,tapped=True,foreign=self.mode=="foreign_cost" and i==0)
  self.add("victim","Grizzly Bears",self.foe)
  self.start()
  if self.mode in ("fresh_guard","source_only","one_other"):
   if self.mode!="fresh_guard":self.age()
   self.deny();return
  self.age()
  if self.mode=="offturn":self.tick(self.foe)
  self.emit("require_can_activate",ref="source",value=1)
  self.select_cost("cost0");self.select_cost("cost1")
  self.emit("choose_player",player=self.seat,value=self.foe)
  if self.seat==0:
   if self.mode=="both_players":self.emit("choose_player",player=0,value=self.seat)
   else:self.emit("choose_done_target",player=0)
  self.emit("activate",ref="source",value=1);self.emit("assert_stack",value=1);self.emit("assert_choices_consumed")
  self.move("cost0","graveyard");self.move("cost1","graveyard");self.observe("source","tapped",1);self.state()
  if self.foe==0:self.emit("choose_target",ref="victim",player=0)
  if self.mode=="both_players":self.select_cost("cost2")
  self.resolve();self.move("victim","graveyard");self.life[self.foe]-=2
  if self.mode=="both_players":self.move("cost2","graveyard");self.life[self.seat]-=2
  self.draw(self.seat,1);self.state([0,2,0,0,0,0])
 def study_draw(self,accept):
  self.fund(self.seat,ZERO);self.emit("refresh")
  if accept and self.seat==0:self.emit("choose_trigger_source",ref="source",player=0)
  self.emit("draw_step",player=self.seat);self.resolve()
  if not accept:self.draw(self.seat,1)
 def pursuit(self):
  self.start();self.counter("source","study",0)
  count=0 if self.mode=="draw_instead" else 2 if self.mode=="two_studies" else 3
  for i in range(count or 1):
   self.tick(self.foe);self.tick(self.seat)
   self.study_draw(bool(count));self.counter("source","study",i+1 if count else 0);self.state()
  if count<3:self.deny();return
  self.emit("turn",player=self.seat)
  self.pending();self.move("source","graveyard");self.state()
  if self.mode=="replay":self.emit("capture");begin=len(self.steps)
  self.resolve();self.draw(self.seat,7);self.state()
  if self.mode=="replay":
   tail=deepcopy(self.steps[begin:]);self.emit("record_state");self.emit("ai_roundtrip");self.emit("restore");self.steps+=tail;self.emit("assert_recorded_state")
 def pw(self,choice,counters):
  self.emit("choose_dialog",player=self.seat,value=choice);self.emit("require_can_activate",ref="source",value=1)
  self.emit("activate",ref="source",value=1);self.emit("assert_choices_consumed");self.emit("assert_stack",value=1)
  self.counter("source","loyalty",counters);self.resolve()
 def ob(self):
  if self.mode=="demon":self.add("blocker","Grizzly Bears",self.foe)
  if self.mode.startswith("emblem"):self.add("fodder","Grizzly Bears",self.seat,tapped=True,foreign=self.mode=="emblem_foreign")
  self.start();self.counter("source","loyalty",3)
  if self.mode=="demon":
   self.pw(1,1);self.life[self.seat]-=2;self.real_token("demon","Demon");self.state()
   self.age();self.emit("begin_attackers");self.emit("attack",ref="demon",value=1);self.emit("finish_attackers");self.emit("begin_blockers")
   self.emit("block",ref="blocker",other="demon",value=0);self.emit("advance_combat");self.emit("combat_damage");self.resolve();self.emit("end_combat")
   self.life[self.foe]-=5;self.state();return
  self.pw(0,5);self.life[self.foe]-=1;self.life[self.seat]+=1;self.state()
  if self.mode=="drain":return
  for loyalty in (7,9):
   self.age();self.pw(0,loyalty);self.life[self.foe]-=1;self.life[self.seat]+=1;self.state()
  self.age();self.pw(2,1)
  self.emit("bind_internal_effect",ref="emblem",player=self.seat,value=14479)
  if self.mode=="emblem_unfunded":self.deny("emblem",[2,0,0,0,0,0]);return
  self.fund(self.seat,[1,1,0,0,0,0]);self.emit("require_can_activate",ref="emblem",value=1);self.select_cost("fodder")
  self.emit("activate",ref="emblem",value=1);self.emit("assert_choices_consumed");self.emit("assert_stack",value=1);self.mana("assert_mana",self.seat)
  self.move("fodder","graveyard");self.state()
  if self.mode=="emblem_replay":self.emit("capture");begin=len(self.steps)
  self.resolve();self.draw(self.seat,2);self.life[self.seat]+=2;self.state()
  if self.mode=="emblem_replay":
   tail=deepcopy(self.steps[begin:]);self.emit("record_state");self.emit("ai_roundtrip");self.emit("restore");self.steps+=tail;self.emit("assert_recorded_state")
 def run(self):
  {SEX:self.sextant,GOOD:self.greater,SLIVER:self.mnemonic,BISHOP:self.bishop,GLASS:self.glass,PRIEST:self.priest,PURSUIT:self.pursuit,OB:self.ob}[self.csvid]()

"""Whole-Oracle followers; existing pilot methods and bodies remain untouched."""
HORN,BAUBLE,EDGE,RAG,SCROLL,URZA,PATROL,CONFRONT,GONE,HUMBLE,SCRUTINY,ROOTOUT,MYSTERY,ERA,AURA=1757,7031,8918,8265,12458,2142,15757,15769,15837,15859,15870,15934,16004,16366,16817
MODES.update({
 HORN:("draw_top","offturn","unfunded","replay"),
 BAUBLE:("empty_grave","bottom_card","decline_target","replay"),
 EDGE:("four_lands","five_lands","cycle_land","cycle_no_land"),
 RAG:("self_cost","land_cost","hand_guard","fresh_guard"),
 SCROLL:("no_angel","own_angel","enemy_angel","unfunded","replay"),
 URZA:("opponent_empty","self_empty","offturn","tapped_guard"),
 PATROL:("combat_investigate","three_clues","two_clues","foe_end_step"),
 CONFRONT:("one_clue","two_clues","target_lost","replay"),
 GONE:("enemy_permanent","foreign_top","land_target","target_lost"),
 HUMBLE:("large_creature","three_guard","target_lost","replay"),
 SCRUTINY:("enemy_creature","own_creature","target_lost","replay"),
 ROOTOUT:("artifact","enchantment","creature_guard","target_lost"),
 MYSTERY:("own_death","enemy_death","foreign_death","token_second"),
 ERA:("six_energy","four_energy","decline_payment","enemy_artifact","ordinary_creature","artificer"),
 AURA:("land_blue","land_red","sacrifice_draw","enemy_land","tapped_land_draw"),
})
HUMAN_ONLY.update({(BAUBLE,"decline_target"),(RAG,"land_cost"),(ERA,"decline_payment")})
TOKENS.update({"Human Soldier":(18766,"manalinkeh_card_beast_token")})
WITNESSES.update({"Serra Angel","Wall of Stone","Craw Wurm","Thraben Inspector","Ornithopter","Goblin Welder","Murder","Naturalize","Human Soldier","Boomerang","Shock"})
GAPS.update({
 URZA:["The headless API does not expose the random hand-view list. Empty targeted-hand controls prove lawful target and delayed draw boundaries; no populated-hand information-content claim."],
 PATROL:["Noncombat damage by the Patrol and human decline of the end-step put are reserved for a further typed extension; actual combat damage and real three-Clue end-step eligibility/reward are modeled."],
 BAUBLE:["A chosen graveyard target disappearing in response and graveyard shroud remain subsequent controls; empty and legal optional no-target boundaries are covered."],
 AURA:["Granted land mana is exercised through its real attached-provider bridge; source/provider targeting is never fabricated."],
 ERA:["Source payment is an actual optional trigger/inner payment dialog; AI decline is not forced."],
})

class FullBoard(Board):
 def cost(self,ref):
  record=self.oracle[self.objects[ref]["name"]]
  return ZERO.copy() if record.get("mana_cost")=="{0}" else super().cost(ref)
 def top(self,ref):
  self.move(ref,"library");obj=self.objects.pop(ref);self.objects={ref:obj,**self.objects}
 def token(self,ref,name):
  cid=self.rows[name]["csvid"]
  previous=sum(o['name']==name and o['zone']=='battlefield' and o['holder']==self.seat for o in self.objects.values())
  self.emit("bind_permanent_copy",ref=ref,player=self.seat,index=previous,value=cid)
  self.objects[ref]=dict(name=name,controller=self.seat,owner=self.seat,holder=self.seat,zone="battlefield",tapped=0)
  self.emit("assert_matching_permanents",prop="token",player=self.seat,index=cid,value=1)
  self.observe(ref,"color",0 if name=="Clue" else 32)
  if name=="Clue":self.emit("assert_matching_permanents",prop="subtype_Clue",player=self.seat,index=cid,value=1)
  else:
   self.pt(ref,1);self.emit("assert_matching_permanents",prop="subtype_Human",player=self.seat,index=cid,value=1)
   self.emit("assert_matching_permanents",prop="subtype_Soldier",player=self.seat,index=cid,value=1)
 def source_spell(self,target=None):
  self.emit("turn",player=self.seat);self.fund(self.foe,ZERO)
  self.paid_cast("source",target=target)
 def spell_tail(self,target=None):
  if self.mode=="target_lost":
   self.emit("announce_spell",ref="source");self.fund(self.foe,self.cost('bounce'))
   self.emit("choose_target",ref=target,player=self.foe);self.emit("cast_response",ref="bounce",value=1)
   self.emit("assert_stack",value=2);self.emit("resolve_response");self.emit("refresh");self.emit("assert_choices_consumed");self.emit("assert_stack")
   self.move("source","graveyard");self.move("bounce","graveyard");self.move(target,"hand");self.state();return False
  self.resolve();self.move("source","graveyard");return True
 def inspector(self,ref,clue):
  self.paid_cast(ref);self.resolve();self.move(ref,"battlefield");self.token(clue,"Clue");self.state()
 def horn(self):
  self.start()
  if self.mode=="unfunded":self.deny();return
  if self.mode=="offturn":self.tick(self.foe)
  self.pending(pool=[1,0,0,0,0,0]);self.move("source","graveyard");self.state()
  if self.mode=="replay":self.emit("capture");begin=len(self.steps)
  self.emit("choose_zone_card",player=self.seat,value=self.rows['Forest']['csvid'])
  self.resolve();self.draw(self.seat,2)
  top=next(ref for ref,o in self.objects.items() if o['zone']=='hand' and o['holder']==self.seat)
  self.top(top);self.state()
  if self.mode=="replay":
   tail=deepcopy(self.steps[begin:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps+=tail;self.emit('assert_recorded_state')
 def bauble(self):
  if self.mode!='empty_grave':self.add('grave','Mountain',self.seat,'graveyard')
  self.start()
  if self.mode!='empty_grave':
   if self.mode=='decline_target':self.emit('choose_optional_zone',player=0,value=self.rows['Mountain']['csvid'])
   else:self.emit('choose_zone_card',player=self.seat,value=self.rows['Mountain']['csvid'])
  self.pending();self.move('source','graveyard');self.state()
  if self.mode=='replay':self.emit('capture');begin=len(self.steps)
  self.resolve()
  if self.mode not in ('empty_grave','decline_target'):self.move('grave','library')
  self.draw(self.seat,1);self.state()
  if self.mode=='replay':
   tail=deepcopy(self.steps[begin:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps+=tail;self.emit('assert_recorded_state')
 def edge(self):
  if self.mode.startswith('cycle'):
   if self.mode=='cycle_land':self.add('land','Mountain',self.seat,tapped=True,foreign=True)
   self.emit('turn',player=self.seat);self.fund(self.foe,ZERO);self.fund(self.seat,ZERO)
   self.emit('require_can_activate_hand',ref='source',value=int(self.mode=='cycle_land'))
   if self.mode=='cycle_no_land':self.state();return
   self.emit('choose_dialog',player=self.seat,value=1);self.select_cost('land');self.emit('activate_hand',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('assert_stack',value=1)
   self.move('land','graveyard');self.move('source','graveyard');self.state();self.resolve();self.draw(self.seat,1);self.state();return
  for i in range(4 if self.mode=='four_lands' else 5):self.add(f'land{i}','Mountain',self.seat)
  self.source_spell()
  if self.mode=='four_lands':self.emit('choose_zone_card',player=self.seat,value=self.rows['Forest']['csvid'])
  self.resolve();self.move('source','graveyard')
  if self.mode=='four_lands':
   ref=next(ref for ref,o in self.objects.items() if o['zone']=='library' and o['holder']==self.seat)
   self.move(ref,'battlefield');self.emit('bind_permanent',ref='fetched',player=self.seat,index=-1,value=self.rows['Forest']['csvid'])
   self.observe('fetched','tapped',1);self.emit('assert_shuffle_count',player=self.seat,value=1)
  else:self.emit('assert_shuffle_count',player=self.seat,value=0)
  self.state()
 def rag(self):
  if self.mode=='land_cost':self.add('land','Mountain',self.seat,tapped=True,foreign=True)
  if self.mode=='hand_guard':self.add('hand','Mountain',self.seat,'hand')
  self.start()
  if self.mode!='fresh_guard':self.age()
  if self.mode in ('fresh_guard','hand_guard'):self.deny();return
  cost='land' if self.mode=='land_cost' else 'source'
  self.fund(self.seat,ZERO);self.emit('require_can_activate',ref='source',value=1);self.select_cost(cost)
  self.emit('activate',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('assert_stack',value=1);self.move(cost,'graveyard')
  if cost!='source':self.observe('source','tapped',1)
  self.state();self.resolve();self.draw(self.seat,1);self.state()
 def scroll(self):
  if self.mode in ('own_angel','enemy_angel'):self.add('angel','Serra Angel',self.seat if self.mode=='own_angel' else self.foe)
  self.start()
  if self.mode=='unfunded':self.deny();return
  self.pending(pool=[1,0,0,0,0,0]);self.move('source','graveyard');self.state()
  if self.mode=='replay':self.emit('capture');begin=len(self.steps)
  self.resolve();self.draw(self.seat,1)
  if self.mode=='own_angel':self.life[self.seat]+=5
  self.state()
  if self.mode=='replay':
   tail=deepcopy(self.steps[begin:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps+=tail;self.emit('assert_recorded_state')
 def urza(self):
  if self.mode=='tapped_guard':self.add('icy','Icy Manipulator',self.foe)
  self.start()
  if self.mode=='tapped_guard':
   self.fund(self.foe,[1,0,0,0,0,0]);self.emit('choose_target',ref='source',player=self.foe)
   self.emit('activate',ref='icy',value=1);self.resolve();self.observe('source','tapped',1);self.deny();return
  if self.mode=='offturn':self.tick(self.foe)
  self.emit('choose_player',player=self.seat,value=self.seat if self.mode=='self_empty' else self.foe)
  self.pending();self.move('source','graveyard');self.state();self.resolve();self.state()
  nxt=self.seat if self.mode=='offturn' else self.foe;self.tick(nxt);self.draw(self.seat,1);self.state();self.tick(1-nxt);self.state()
 def investigate_spell(self):
  cid,mode=self.csvid,self.mode
  if cid==CONFRONT and mode=='two_clues':self.add('inspector','Thraben Inspector',self.seat,'hand')
  victim='Craw Wurm' if cid==HUMBLE and mode!='three_guard' else 'Hill Giant' if cid==HUMBLE or cid==SCRUTINY else 'Howling Mine' if cid==ROOTOUT and mode!='creature_guard' else 'Greater Good' if cid==ROOTOUT and mode=='enchantment' else 'Forest' if cid==GONE and mode=='land_target' else 'Grizzly Bears'
  if cid==ROOTOUT and mode=='enchantment':victim='Greater Good'
  player=self.seat if cid==CONFRONT or cid==SCRUTINY and mode=='own_creature' else self.foe
  self.add('victim',victim,player,foreign=cid==GONE and mode=='foreign_top')
  if mode=='target_lost':self.add('bounce','Boomerang' if cid==ROOTOUT else 'Unsummon',self.foe,'hand')
  self.emit('turn',player=self.seat);self.fund(self.foe,ZERO)
  if cid==CONFRONT and mode=='two_clues':self.inspector('inspector','prior_clue')
  if mode in ('three_guard','creature_guard'):
   self.fund(self.seat,self.cost('source'));self.emit('require_can_cast',ref='source',value=0);self.state(self.cost('source'));return
  self.paid_cast('source',target='victim')
  if mode=='replay':self.emit('capture');begin=len(self.steps)
  if not self.spell_tail('victim'):return
  if cid in (HUMBLE,ROOTOUT):self.move('victim','graveyard')
  elif cid==GONE:self.top('victim')
  self.token('clue','Clue')
  if cid==CONFRONT:self.pt('victim',4 if mode=='two_clues' else 3)
  if cid==SCRUTINY:self.pt('victim',-1,3)
  self.state()
  # Existing Clues are tapped-independent sacrifice costs, no token is seeded.
  self.crack('clue')
  if cid in (CONFRONT,SCRUTINY):
   self.emit('cleanup');self.emit('refresh');self.printed_pt('victim');self.state()
  if mode=='replay':
   tail=deepcopy(self.steps[begin:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps+=tail;self.emit('assert_recorded_state')
 def mysteries(self):
  self.add('victim','Muck Rats',self.foe if self.mode=='enemy_death' else self.seat,foreign=self.mode=='foreign_death')
  self.add('kill','Murder',self.seat,'hand')
  if self.mode=='token_second':self.add('second_kill','Murder',self.seat,'hand')
  self.start();self.paid_cast('kill',target='victim');self.resolve();self.move('kill','graveyard');self.move('victim','graveyard')
  if self.mode=='enemy_death':self.state();return
  self.token('clue','Clue');self.state();self.pending('clue',[2,0,0,0,0,0]);del self.objects['clue']
  self.resolve();self.draw(self.seat,1);self.token('soldier','Human Soldier');self.state()
  if self.mode=='token_second':
   self.paid_cast('second_kill',target='soldier');self.resolve();self.move('second_kill','graveyard');del self.objects['soldier'];self.state()
 def patrol(self):
  self.add('wall','Wall of Stone',self.foe)
  if self.mode!='combat_investigate':
   for i in range(2):self.add(f'inspector{i}','Thraben Inspector',self.seat,'hand')
   self.add('reward','Craw Wurm',self.seat,'hand')
  self.start();self.age();self.emit('begin_attackers');self.emit('attack',ref='source',value=1);self.emit('finish_attackers');self.emit('begin_blockers')
  self.emit('block',ref='wall',other='source',value=1);self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
  self.observe('source','damage',0);self.observe('wall','damage',3);self.token('clue0','Clue');self.state()
  if self.mode=='combat_investigate':self.crack('clue0');return
  self.emit('turn',player=self.seat)
  for i in range(2):self.inspector(f'inspector{i}',f'clue{i+1}')
  count=2 if self.mode=='two_clues' else 3
  if self.mode=='foe_end_step':
   self.tick(self.foe);self.observe('wall','damage',0)
  for i in range(count):self.crack(f'clue{i}')
  if count==3:
   if self.seat==0:self.emit('choose_trigger_source',ref='source',player=0)
   self.emit('choose_zone_card',player=self.seat,value=self.rows['Craw Wurm']['csvid'])
  self.emit('cleanup');self.emit('refresh');self.emit('assert_unused_choices',value=0);self.emit('assert_stack')
  if count==3:self.move('reward','battlefield');self.printed_pt('reward');self.observe('reward','sick',1)
  self.observe('wall','damage',0);self.state()
 def era(self):
  n=3 if self.mode=='six_energy' else 2 if self.mode=='four_energy' else 1
  for i in range(n):self.add(f'entry{i}','Goblin Welder' if self.mode=='artificer' else 'Grizzly Bears' if self.mode=='ordinary_creature' else 'Ornithopter',self.foe if self.mode=='enemy_artifact' else self.seat,'hand')
  self.start();energy=0
  for i in range(n):
   ref=f'entry{i}';user=self.foe if self.mode=='enemy_artifact' else self.seat
   if user==self.foe:self.tick(self.foe);self.emit('turn',player=user)
   cost=self.cost(ref);cost[0]+=1 if user==self.seat else 0;self.fund(user,cost)
   self.emit('cast',ref=ref,value=1);self.emit('assert_stack',value=1)
   productive=self.mode not in ('enemy_artifact','ordinary_creature')
   if productive:
    if self.seat==0:self.emit('choose_trigger_source',ref='source',player=0)
    self.emit('choose_dialog',player=self.seat,value=1 if self.mode=='decline_payment' else 0)
   self.resolve();self.move(ref,'battlefield')
   if productive and self.mode!='decline_payment':energy+=2
   self.emit('assert_energy',player=self.seat,value=energy)
   leftover=1 if user==self.seat and (not productive or self.mode=='decline_payment') else 0
   self.mana('assert_mana',user,[leftover,0,0,0,0,0]);self.fund(user,ZERO);self.state()
  if energy<6:self.deny();return
  self.pending();self.move('source','graveyard');self.emit('assert_energy',player=self.seat,value=0);self.state();self.resolve();self.draw(self.seat,3);self.state()
 def aura(self):
  self.add('land','Mountain',self.foe if self.mode=='enemy_land' else self.seat,tapped=self.mode=='tapped_land_draw')
  if self.mode.startswith('land_'):self.add('spend','Reach Through Mists' if self.mode=='land_blue' else 'Shock',self.seat,'hand')
  self.emit('turn',player=self.seat);self.fund(self.foe,ZERO);self.fund(self.seat,self.cost('source'))
  if self.mode=='enemy_land':
   self.emit('require_can_cast',ref='source',value=1);self.state(self.cost('source'));return
  self.paid_cast('source',target='land');self.resolve();self.move('source','battlefield');self.state()
  if self.mode.startswith('land_'):
   color=2 if self.mode=='land_blue' else 4;self.fund(self.seat,ZERO)
   self.emit('require_can_activate',ref='source',value=1)
   self.emit('present_ai_dialogs',value=1);self.emit('choose_activation_mode',ref='source',player=self.seat,prop='Add one mana of any color',color=color,value=1)
   self.emit('choose_color',player=self.seat,value=color);self.emit('activate',ref='source',value=1)
   self.emit('require_activation_mode',value=1);self.emit('present_ai_dialogs',value=0);self.emit('assert_unused_choices',value=0);self.resolve();self.observe('land','tapped',1)
   pool=[0]*6;pool[color]=1;self.state(pool)
   if self.mode=='land_red':self.emit('choose_player',player=self.seat,value=self.foe)
   self.paid_cast('spend',existing_pool=True);self.resolve();self.move('spend','graveyard')
   if color==2:self.draw(self.seat,1)
   else:self.life[self.foe]-=2
   self.state();return
  self.fund(self.seat,ZERO);self.emit('present_ai_dialogs',value=1);self.emit('choose_activation_mode',ref='source',player=self.seat,prop='Sacrifice and draw',color=3,value=1)
  self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.emit('present_ai_dialogs',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
  self.move('source','graveyard');self.state();self.resolve();self.draw(self.seat,1);self.state()
 def run(self):
  if self.csvid in (SEX,GOOD,SLIVER,BISHOP,GLASS,PRIEST,PURSUIT,OB):return super().run()
  if self.csvid==HORN:return self.horn()
  if self.csvid==BAUBLE:return self.bauble()
  if self.csvid==EDGE:return self.edge()
  if self.csvid==RAG:return self.rag()
  if self.csvid==SCROLL:return self.scroll()
  if self.csvid==URZA:return self.urza()
  if self.csvid in (CONFRONT,GONE,HUMBLE,SCRUTINY,ROOTOUT):return self.investigate_spell()
  if self.csvid==MYSTERY:return self.mysteries()
  if self.csvid==PATROL:return self.patrol()
  if self.csvid==ERA:return self.era()
  if self.csvid==AURA:return self.aura()
  raise ValueError('Unreserved draw/sacrifice source')

@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())

def classify(record,csvid):
    if csvid not in MODES or record.get("layout")!="normal" or record.get("card_faces") or record.get("selected_face"):
        raise ValueError("Reserved whole normal sacrifice/draw source required")
    return dict(csvid=csvid,printed_mana=record.get("mana_cost",""),rules=record["oracle_text"])

def variants(shape):
    return [f"{mode}_{seat}" for mode in MODES[shape["csvid"]]
            for seat in ((0,) if (shape["csvid"],mode) in HUMAN_ONLY else (0,1))]

def validate_variants(shape,selected):
    if (type(selected) is not list or not selected or len(set(selected))!=len(selected)
            or any(type(v) is not str for v in selected) or set(selected)-set(variants(shape))):
        raise ValueError("Distinct supported sacrifice/draw scenarios required")

def spec(declaration,record):
    pin=profiles()["sources"].get(record.get("name"))
    if not pin or not exact(pin["oracle"],record):
        raise ValueError("Exact whole pinned primary required")
    shape=classify(record,pin["registry"]["csvid"])
    if (declaration.get("family")!=FAMILY or type(declaration.get("version")) is not int
        or declaration["version"]!=2 or declaration.get("oracle_text")!=record["oracle_text"]
        or not exact(declaration.get("params"),shape)):
        raise ValueError("Versioned whole-Oracle sacrifice/draw declaration required")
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
    if op=="choose_mana_source":
        return step(op,ref=ref)
    if op in {"can_activate_linked_legacy","activate_linked_legacy"}:
        return step(op,ref=ref,player=player,index=index,value=value)
    if op=="bind_internal_effect":
        return step(op,ref=ref,player=player,value=value)
    if op=="choose_done_target":
        return step(op,player=player)
    if op in {"can_activate_granted_mana","activate_granted_mana"}:
        return step(op,ref=ref,other=other,value=value)
    if op=="assert_shuffle_count":
        return step(op,player=player,value=value)
    if op=="choose_optional_zone":
        return step(op,player=player,value=value)
    if op=="choose_activation_mode":
        return step(op,ref=ref,player=player,mode_label=prop,fallback_color=color,allow_auto_nonmana=bool(value))
    if op=="require_activation_mode":
        return step(op,value=value)
    if op=="assert_counter":
        return step(op,ref=ref,counter_kind=prop,value=value)
    if op in {"untap_step","upkeep_step","draw_step"}:
        return step(op,player=player)
    if op in {"choose_trigger_source","choose_optional_target"}:
        return step(op,ref=ref,player=player)
    values={key:v for key,v in dict(ref=ref,other=other,property=prop,player=player,value=value,index=index,color=color).items()
            if v or key=="value"}
    if op in {"set_mana","assert_mana"}:values.update(player=player,color=color)
    if op.startswith("assert_zone"):values.update(player=player,zone={v:k for k,v in ZONES.items()}[zone],index=index)
    if op in {"choose_target","choose_player","choose_dialog","choose_color","choose_x","choose_zone_card","assert_matching_permanents",
              "bind_permanent_copy","bind_hand_copy","bind_permanent","choose_cancel_target","choose_done_target"}:values["player"]=player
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
