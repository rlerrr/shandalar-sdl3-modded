"""Whole pinned self-sacrifice damage, timing and printed-rider tests."""
from collections import Counter
from contextlib import closing
from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path
from recipes import card,cost_from_oracle,step
from counter_condition_recurrence_recipes import exact
FAMILY="activated_damage_self_sacrifice"
PROFILE=Path(__file__).with_name("data")/"activated_damage_self_sacrifice_wave9_profiles.json"
FOREST,ISLAND,PLAINS,MOUNTAIN,SWAMP="Forest","Island","Plains","Mountain","Swamp"
ZERO=[0]*6
ZONES={"hand":0,"battlefield":1,"library":2,"graveyard":3,"exile":4}
COLOSSUS,AUGUR,MINE,SWORD,CRATER=5335,8919,11611,802,14874
MODES={
 COLOSSUS:("global","protection","indestructible","unfunded"),
 AUGUR:("opponent_player","planeswalker","main_guard","opposing_upkeep","creature_guard","tapped_upkeep"),
 MINE:("artifact_survive","remove_five","remove_zero","partial_human","unfunded"),
 SWORD:("enters_tapped","zero","two","foreign","grown","creature_target"),
 CRATER:("fresh_denied","damage_survive","formidable_eight","formidable_seven","formidable_lost"),
}
HUMAN_ONLY={(MINE,"partial_human")}
CONTROLS=((COLOSSUS,"global",0),(COLOSSUS,"protection",1),
 (AUGUR,"opponent_player",0),(AUGUR,"planeswalker",1),
 (MINE,"artifact_survive",1),(MINE,"remove_five",0),
 (SWORD,"zero",1),(SWORD,"two",0),
 (CRATER,"formidable_eight",0),(CRATER,"damage_survive",1))
PREFIX="ActivatedDamageSelfSacrificeRecipe"
FAMILY="activated_damage_self_sacrifice"
SEED=9004
BEAR,GIANT,WURM,RAT="Grizzly Bears","Hill Giant","Craw Wurm","Muck Rats"
HEXPLATE,MASTODON,MYR="Hexplate Golem","Siege Mastodon","Darksteel Myr"
KNIGHT,WALL,DRAKE="Silver Knight","Wall of Stone","Wind Drake"
ICY,WALKER,REACTOR="Icy Manipulator","Jace Beleren","Darksteel Reactor"
MINE_WITNESS,GROWTH,BOUNCE="Howling Mine","Giant Growth","Unsummon"
WITNESSES={BEAR,GIANT,WURM,RAT,HEXPLATE,MASTODON,MYR,KNIGHT,WALL,DRAKE,ICY,
 WALKER,REACTOR,MINE_WITNESS,GROWTH,BOUNCE,"Forest","Island","Plains","Mountain","Swamp"}

class LegacyBoard:
    def __init__(self, csvid, name, mode, seat, rows, oracle):
        self.csvid, self.name, self.mode = csvid, name, mode
        self.seat, self.foe, self.rows, self.oracle = seat, 1-seat, rows, oracle
        self.setup, self.steps, self.objects, self.life = [], [], {}, [20, 20]
        self.add("source", name, seat, "hand")
        for player, cards in ((seat, (FOREST, ISLAND, PLAINS)), (1-seat, (MOUNTAIN, SWAMP))):
            for index, card in enumerate(cards):
                self.add(f"library_{player}_{index}", card, player, "library")

    def add(self, ref, name, seat, zone="battlefield", *, tapped=False, foreign=False):
        self.setup.append((ref, seat, ZONES[zone], self.rows[name]["csvid"], int(tapped) | (16 if foreign else 0)))
        self.objects[ref] = dict(name=name, controller=seat, owner=1-seat if foreign else seat,
                                 holder=seat, zone=zone, tapped=int(tapped))

    def emit(self, op, ref="", other="", prop="", *, player=0, value=0, zone=0, index=0, color=0):
        self.steps.append((op, ref, other, prop, player, value, zone, index, color))

    def mana(self, op, player, pool=ZERO):
        for color, amount in enumerate(pool):
            self.emit(op, player=player, color=color, value=amount)

    def fund(self, player, pool):
        self.mana("set_mana", player, pool)
        self.emit("refresh")

    def cost(self, ref):
        return cost_from_oracle(self.oracle[self.objects[ref]["name"]])

    def move(self, ref, zone):
        obj = self.objects[ref]
        obj["zone"] = zone
        obj["holder"] = obj["controller"] if zone == "battlefield" else obj["owner"]

    def observe(self, ref, prop, value):
        if prop.startswith("subtype_"):
            obj = self.objects[ref]
            assert obj["zone"] == "battlefield"
            # The raw assert_card property dispatcher cannot read subtype_*.
            # These fixtures have one matching CSVID on this controller's board.
            assert sum(other["zone"] == "battlefield" and other["holder"] == obj["holder"]
                       and other["name"] == obj["name"] for other in self.objects.values()) == 1
            self.emit("assert_matching_permanents", prop=prop, player=obj["holder"],
                      index=self.rows[obj["name"]]["csvid"], value=value)
        else:
            self.emit("assert_card", ref=ref, prop=prop, value=value)

    def pt(self, ref, power, toughness=None):
        self.observe(ref, "power", power)
        self.observe(ref, "toughness", power if toughness is None else toughness)

    def printed_pt(self, ref, bonus=0):
        record = self.oracle[self.objects[ref]["name"]]
        self.pt(ref, int(record["power"])+bonus, int(record["toughness"])+bonus)

    def state(self, owner_pool=ZERO):
        for player in (0, 1):
            self.emit("assert_life", player=player, value=self.life[player])
            self.mana("assert_mana", player, owner_pool if player == self.seat else ZERO)
            counts = Counter((obj["name"], obj["zone"]) for obj in self.objects.values() if obj["holder"] == player)
            for name in sorted({obj["name"] for obj in self.objects.values()}):
                for zone, number in ZONES.items():
                    self.emit("assert_zone_multiplicity", player=player, zone=number,
                              index=self.rows[name]["csvid"], value=counts[name, zone])
            library = [obj for obj in self.objects.values() if obj["holder"] == player and obj["zone"] == "library"]
            self.emit("assert_zone", player=player, zone=2, value=len(library))
            for index, obj in enumerate(library):
                self.emit("assert_zone_card", player=player, zone=2, index=index, value=self.rows[obj["name"]]["csvid"])

    def resolve(self):
        self.emit("resolve")
        self.emit("refresh")
        self.emit("assert_choices_consumed")
        self.emit("assert_stack")

    def paid_cast(self, ref, *, player=None, target=None, pending_activation=False, existing_pool=False):
        player = self.seat if player is None else player
        if not existing_pool:
            self.fund(player, self.cost(ref))
        if target is not None:
            self.emit("choose_target", ref=target, player=player)
        # cast_response deliberately rejects an activation parent. Ordinary
        # paid cast supports the actual instant/Flash actions used here.
        self.emit("cast", ref=ref, value=1)
        self.emit("assert_stack", value=2 if pending_activation else 1)
        self.mana("assert_mana", player)

    def start(self):
        self.emit("turn", player=self.seat)
        self.fund(self.foe, ZERO)
        self.paid_cast("source")
        self.resolve()
        self.move("source", "battlefield")
        self.observe("source", "in_play", 1)
        self.printed_pt("source")
        self.state()

    def activate(self, victim, *, target=None, pool=ZERO):
        self.fund(self.seat, pool)
        self.emit("require_can_activate", ref="source", value=1)
        # These cards choose the pump target before their subtype-filtered
        # sacrifice. Generic creature sacrifice (Bairn/Maw) has no target.
        if target is not None:
            self.emit("choose_target", ref=target, player=self.seat)
        if self.seat == 0:
            self.emit("choose_target", ref=victim, player=self.seat)
        self.emit("activate", ref="source", value=1)
        self.emit("assert_stack", value=1)
        self.emit("assert_choices_consumed")
        self.mana("assert_mana", self.seat)
        self.move(victim, "graveyard")
        self.state()

    def cleanup(self, refs):
        self.emit("cleanup")
        self.emit("refresh")
        self.emit("assert_choices_consumed")
        for ref in refs:
            self.printed_pt(ref)
        self.state()


class Board(LegacyBoard):
 def start(self):
  self.emit("turn",player=self.seat);self.fund(self.foe,ZERO)
  self.paid_cast("source");self.resolve();self.move("source","battlefield")
  self.observe("source","in_play",1)
  if "power" in self.oracle[self.name]:self.printed_pt("source")
  if self.csvid==SWORD:self.observe("source","tapped",1)
  self.state()

 def tick(self,player,*,reactor=False):
  self.emit("advance_turn");self.emit("untap_step",player=player)
  if reactor and player==self.seat and player==0:
   self.emit("choose_trigger",ref="reactor",player=0)
  self.emit("upkeep_step",player=player);self.resolve()

 def own_upkeep(self,*,reactor=False):
  self.tick(self.foe,reactor=reactor);self.tick(self.seat,reactor=reactor)

 def age(self):
  self.own_upkeep();self.emit("turn",player=self.seat)

 def counter(self,ref,kind,value):
  self.emit("assert_counter",ref=ref,prop=kind,value=value)

 def deny(self,pool=ZERO):
  self.fund(self.seat,pool)
  self.emit("require_can_activate",ref="source",value=0)
  self.emit("activate",ref="source",value=0)
  self.emit("assert_choices_consumed");self.emit("assert_stack");self.state(pool)

 def pending(self,pool=ZERO,*,target=None,player_target=None,mode=None):
  self.fund(self.seat,pool)
  self.emit("require_can_activate",ref="source",value=1)
  if mode is not None:self.emit("choose_dialog",player=self.seat,value=mode)
  if target is not None:self.emit("choose_target",ref=target,player=self.seat)
  if player_target is not None:self.emit("choose_player",player=self.seat,value=player_target)
  self.emit("activate",ref="source",value=1)
  self.emit("assert_stack",value=1);self.emit("assert_choices_consumed")
  self.mana("assert_mana",self.seat)
  self.move("source","graveyard");self.state()

 def finish_damage(self,ref,amount,*,prevent=False,indestructible=False):
  if prevent:self.observe(ref,"damage",0);return
  if amount>=int(self.oracle[self.objects[ref]["name"]]["toughness"]) and not indestructible:
   self.move(ref,"graveyard")
  else:self.observe(ref,"damage",amount)

 def colossus(self):
  self.add("artifact",MINE_WITNESS,self.foe)
  if self.mode!="unfunded":
   self.add("own",BEAR,self.seat);self.add("wall",WALL,self.foe);self.add("flyer",DRAKE,self.foe)
  if self.mode=="protection":self.add("special",KNIGHT,self.foe)
  if self.mode=="indestructible":self.add("special",MYR,self.foe)
  self.start()
  if self.mode=="unfunded":self.deny();return
  self.pending([0,0,0,0,1,0]);self.resolve()
  self.life=[14,14]
  self.finish_damage("own",6);self.finish_damage("wall",6);self.finish_damage("flyer",6)
  if self.mode=="protection":self.finish_damage("special",6,prevent=True);self.printed_pt("special")
  if self.mode=="indestructible":self.finish_damage("special",6,indestructible=True);self.printed_pt("special")
  self.state()
  self.emit("cleanup");self.emit("refresh")
  self.observe("wall","damage",0)
  if "special" in self.objects:self.observe("special","damage",0)
  self.state()

 def augur(self):
  if self.mode=="planeswalker":self.add("walker",WALKER,self.foe,"hand")
  if self.mode=="creature_guard":self.add("guard",BEAR,self.foe)
  if self.mode=="tapped_upkeep":self.add("icy",ICY,self.foe)
  self.start()
  if self.mode=="main_guard":self.deny();return
  if self.mode=="opposing_upkeep":
   self.tick(self.foe);self.deny();return
  if self.mode=="planeswalker":
   self.tick(self.foe);self.emit("turn",player=self.foe)
   self.paid_cast("walker",player=self.foe);self.resolve();self.move("walker","battlefield")
   self.counter("walker","loyalty",3);self.state()
   self.tick(self.seat)
  else:self.own_upkeep()
  if self.mode=="creature_guard":
   self.emit("require_can_activate",ref="source",value=1)
   self.emit("probe_activation_target",ref="source",other="guard",index=-1,value=0)
   self.state();return
  if self.mode=="tapped_upkeep":
   self.fund(self.foe,[1,0,0,0,0,0])
   self.emit("require_can_activate",ref="icy",value=1)
   self.emit("choose_target",ref="source",player=self.foe)
   self.emit("activate",ref="icy",value=1);self.emit("assert_stack",value=1)
   self.mana("assert_mana",self.foe);self.resolve()
   self.observe("icy","tapped",1);self.observe("source","tapped",1);self.state()
  self.pending(target="walker" if self.mode=="planeswalker" else None,
               player_target=None if self.mode=="planeswalker" else self.foe)
  self.resolve()
  if self.mode=="planeswalker":self.move("walker","graveyard")
  else:self.life[self.foe]-=3
  self.state()

 def gremlin(self):
  charge=self.mode in ("remove_five","partial_human")
  if charge:self.add("reactor",REACTOR,self.foe)
  # Charge production belongs to the reactor's controller. Keep it controlled
  # by the activating player while preparing its five actual optional upkeeps.
  if charge:
   self.setup.pop();self.objects.pop("reactor")
   self.add("reactor",REACTOR,self.seat)
  if self.mode=="remove_zero":self.add("artifact",MINE_WITNESS,self.foe)
  if self.mode in ("artifact_survive","unfunded"):self.add("victim",HEXPLATE,self.foe)
  self.start()
  if self.mode=="unfunded":self.deny();return
  if charge:
   self.counter("reactor","charge",0)
   for count in range(1,6):
    self.own_upkeep(reactor=True);self.counter("reactor","charge",count)
   self.state()
  remove=self.mode in ("remove_five","remove_zero","partial_human")
  target="reactor" if charge else "artifact" if remove else "victim"
  if remove:self.counter(target,"charge",5 if charge else 0)
  self.pending([1,0,0,0,0,0],target=target,mode=1 if remove else 0)
  if self.mode=="partial_human":
   # Real human quantity intent, after the actual activation and legal target.
   # A native missing quantity choice is measured ordinarily, not forced.
   self.emit("choose_number",player=0,value=1)
   self.emit("resolve");self.emit("refresh")
   self.emit("assert_unused_choices",value=0);self.emit("assert_stack")
   self.counter(target,"charge",4)
  else:
   self.resolve()
   if remove:self.counter(target,"charge",1 if charge else 0)
   else:self.finish_damage(target,4);self.printed_pt(target)
  self.state()
  if not remove:
   self.emit("cleanup");self.emit("refresh");self.observe(target,"damage",0);self.state()

 def sword(self):
  donors=[]
  if self.mode in ("two","foreign"):
   self.add("first",BEAR,self.seat,tapped=True,foreign=self.mode=="foreign")
   self.add("second",GIANT,self.seat);donors=["first","second"]
  elif self.mode in ("grown","creature_target"):
   self.add("first",BEAR if self.mode=="grown" else GIANT,self.seat,tapped=True);donors=["first"]
  if self.mode=="grown":self.add("growth",GROWTH,self.seat,"hand")
  if self.mode=="creature_target":self.add("victim",WURM,self.foe)
  self.start()
  self.emit("require_can_activate",ref="source",value=0)
  if self.mode=="enters_tapped":
   self.emit("activate",ref="source",value=0);self.state();return
  self.age();self.observe("source","tapped",0)
  if self.mode=="grown":
   self.paid_cast("growth",target="first");self.resolve();self.move("growth","graveyard")
   self.pt("first",5);self.state()
  self.emit("require_can_activate",ref="source",value=1)
  if self.mode=="creature_target":self.emit("choose_target",ref="victim",player=self.seat)
  else:self.emit("choose_player",player=self.seat,value=self.foe)
  if self.seat==0:
   for donor in donors:self.emit("choose_target",ref=donor,player=0)
  self.emit("activate",ref="source",value=1);self.emit("assert_stack",value=1)
  self.emit("assert_choices_consumed");self.mana("assert_mana",self.seat)
  for ref in ["source"]+donors:self.move(ref,"graveyard")
  self.state()
  self.resolve()
  amount=5 if self.mode=="grown" else sum(int(self.oracle[self.objects[r]["name"]]["power"]) for r in donors)
  if self.mode=="creature_target":self.finish_damage("victim",amount)
  else:self.life[self.foe]-=amount
  for ref in ["source"]+donors:self.move(ref,"exile")
  self.state()

 def crater(self):
  self.add("victim",MASTODON,self.foe)
  if self.mode in ("formidable_eight","formidable_lost","formidable_seven"):
   self.add("large",WURM,self.seat)
   self.add("small",RAT if self.mode=="formidable_seven" else BEAR,self.seat)
  if self.mode=="formidable_lost":self.add("bounce",BOUNCE,self.foe,"hand")
  self.start()
  if self.mode=="fresh_denied":self.deny([0,0,0,0,1,0]);return
  if self.mode=="formidable_seven":self.deny([2,0,0,0,1,0]);return
  if self.mode=="damage_survive":
   self.age();self.observe("source","tapped",0)
   self.pending([0,0,0,0,1,0],target="victim",mode=0)
   self.resolve();self.finish_damage("victim",4);self.printed_pt("victim");self.state()
   self.emit("cleanup");self.emit("refresh");self.observe("victim","damage",0);self.state();return
  self.fund(self.seat,[2,0,0,0,1,0])
  self.emit("require_can_activate",ref="source",value=1)
  self.emit("choose_dialog",player=self.seat,value=1)
  self.emit("activate",ref="source",value=1);self.emit("assert_stack",value=1)
  self.emit("assert_choices_consumed");self.mana("assert_mana",self.seat)
  if self.mode=="formidable_eight":
   self.emit("capture");replay_start=len(self.steps)
  if self.mode=="formidable_lost":
   self.paid_cast("bounce",player=self.foe,target="large",pending_activation=True)
   self.resolve();self.move("bounce","graveyard");self.move("large","hand")
  else:self.resolve()
  self.pt("source",8,6);self.state()
  self.emit("cleanup");self.emit("refresh")
  self.pt("source",0,6);self.state()
  if self.mode=="formidable_eight":
   replay=deepcopy(self.steps[replay_start:])
   self.emit("record_state");self.emit("ai_roundtrip");self.emit("restore")
   self.steps+=replay;self.emit("assert_recorded_state")

 def run(self):
  {COLOSSUS:self.colossus,AUGUR:self.augur,MINE:self.gremlin,SWORD:self.sword,CRATER:self.crater}[self.csvid]()

DWARF,KAVU,CINDER,DOWNDRAFT,ASSAILANT,BOWMAN,ZOMBIES,FIRESTARTER,SKYCUTTER,ASHES,PAIN,GNOMES,VINES=(
 5336,5338,4430,2964,9771,4310,1944,3653,8564,8409,7341,4072,19575)
FOLLOWERS=(DWARF,KAVU,CINDER,DOWNDRAFT,ASSAILANT,BOWMAN,ZOMBIES,FIRESTARTER,SKYCUTTER,ASHES,PAIN,GNOMES,VINES)
MODES.update({
 DWARF:("global","protection","unfunded"),KAVU:("global","protection","unfunded"),
 CINDER:("zero","four","player","unfunded"),PAIN:("zero","four","offturn","unfunded"),
 DOWNDRAFT:("sac_flyers","lose_then_sac","expiry","ground_target"),
 ASSAILANT:("attacker_red","blocker_white","idle_guard"),
 BOWMAN:("player","creature","late","offturn"),FIRESTARTER:("player","creature","late","offturn"),
 ZOMBIES:("ordinary","snow_swamp","enemy_snow","snow_island"),
 SKYCUTTER:("ground_block","expiry","ground_guard"),
 ASHES:("zero_reveal","two_red","unfunded"),
 GNOMES:("fresh_damage","echo_unfunded","echo_paid","echo_decline"),
 VINES:("cast_trigger","artifact","indestructible","foreign","self_target"),
})
AIR,SNOW_SWAMP,SNOW_ISLAND,BOLT,ART,INGOT,NOURISH=(
 "Air Elemental","Snow-Covered Swamp","Snow-Covered Island","Lightning Bolt",
 "Bonesplitter","Darksteel Ingot","Nourish")
WITNESSES|={AIR,SNOW_SWAMP,SNOW_ISLAND,BOLT,ART,INGOT,NOURISH}
GAPS={
 ASHES:["Public reveal display is acknowledged through its real player0 Done notice; the actual hand, cost, X and damage remain independently observed."],
}

class FullBoard(Board):
 def cost(self,ref):
  if ref=="source" and self.csvid==ASSAILANT:
   assert self.oracle[self.name]["mana_cost"]=="{R/W}"
   return [0,0,0,0,0,1] if self.mode=="blocker_white" else [0,0,0,0,1,0]
  return super().cost(ref)

 def fight_start(self,actor,attacker):
  self.emit("turn",player=actor)
  self.emit("begin_attackers");self.emit("attack",ref=attacker,value=1)
  self.emit("finish_attackers");self.resolve();self.emit("begin_blockers")

 def fight_end(self):
  self.emit("advance_combat");self.emit("combat_damage");self.resolve();self.emit("end_combat")

 def burn_all(self):
  self.add("small",RAT,self.seat);self.add("large",GIANT,self.foe)
  self.add("flyer",DRAKE,self.foe);self.add("artifact",MINE_WITNESS,self.foe)
  if self.mode=="protection":self.add("protected",KNIGHT,self.foe)
  self.start()
  if self.mode=="unfunded":self.deny();return
  amount=1 if self.csvid==DWARF else 2
  self.pending([0,0,0,0,1,0]);self.resolve()
  self.finish_damage("small",amount);self.finish_damage("large",amount)
  self.finish_damage("flyer",0 if self.csvid==DWARF else amount)
  if self.mode=="protection":self.finish_damage("protected",amount,prevent=True)
  self.state();self.emit("cleanup");self.emit("refresh")
  self.observe("large","damage",0);self.observe("flyer","damage",0);self.state()

 def variable_damage(self):
  self.add("victim",MASTODON,self.foe)
  self.start()
  if self.csvid==CINDER:self.age()
  if self.mode=="offturn":
   self.tick(self.foe);self.emit("turn",player=self.foe)
  if self.mode=="unfunded":self.deny();return
  amount=0 if self.mode=="zero" else 2 if self.mode=="offturn" else 4
  self.fund(self.seat,[amount,0,0,0,1,0])
  self.emit("require_can_activate",ref="source",value=1)
  self.emit("choose_x",player=self.seat,value=amount)
  if self.mode=="player":self.emit("choose_player",player=self.seat,value=self.foe)
  else:self.emit("choose_target",ref="victim",player=self.seat)
  self.emit("activate",ref="source",value=1);self.emit("assert_stack",value=1)
  self.emit("assert_unused_choices",value=0);self.mana("assert_mana",self.seat)
  self.move("source","graveyard");self.state();self.resolve()
  if self.mode=="player":self.life[self.foe]-=amount
  else:self.finish_damage("victim",amount)
  self.state();self.emit("cleanup");self.emit("refresh");self.observe("victim","damage",0);self.state()

 def firestarter(self):
  self.add("victim",GIANT,self.foe)
  if self.mode=="late":self.add("attacker",BEAR,self.seat)
  self.start()
  if self.mode=="offturn":
   self.tick(self.foe);self.deny();return
  if self.mode=="late":
   self.fight_start(self.seat,"attacker");self.deny();return
  self.pending(target="victim" if self.mode=="creature" else None,
               player_target=self.foe if self.mode=="player" else None)
  self.resolve()
  if self.mode=="player":self.life[self.foe]-=1
  else:self.finish_damage("victim",1)
  self.state();self.emit("cleanup");self.emit("refresh");self.observe("victim","damage",0);self.state()

 def zombies(self):
  self.add("small",RAT,self.seat);self.add("large",GIANT,self.foe);self.add("flyer",DRAKE,self.foe)
  self.add("land",SNOW_SWAMP if self.mode in ("snow_swamp","enemy_snow") else
           SNOW_ISLAND if self.mode=="snow_island" else "Swamp",
           self.foe if self.mode=="enemy_snow" else self.seat)
  self.start();self.age()
  self.pending();self.resolve()
  amount=2 if self.mode=="snow_swamp" else 1
  self.life=[20-amount,20-amount]
  self.finish_damage("small",amount);self.finish_damage("large",amount);self.finish_damage("flyer",amount)
  self.state();self.emit("cleanup");self.emit("refresh")
  self.observe("large","damage",0)
  if amount==1:self.observe("flyer","damage",0)
  self.state()

 def ashes(self):
  self.add("small",RAT,self.seat);self.add("large",GIANT,self.foe);self.add("flyer",DRAKE,self.foe)
  self.add("blue",BOUNCE,self.seat,"hand")
  if self.mode=="two_red":
   self.add("red0",BOLT,self.seat,"hand");self.add("red1",BOLT,self.seat,"hand")
  self.start()
  if self.mode=="unfunded":self.deny();return
  self.fund(self.seat,[2,0,0,0,0,0])
  self.emit("require_can_activate",ref="source",value=1)
  if self.seat==0:self.emit("choose_dialog",player=0,value=0)
  if self.mode=="two_red":self.emit("choose_zone",player=0,value=-1)
  self.emit("activate",ref="source",value=1);self.emit("assert_stack",value=1)
  self.emit("assert_unused_choices",value=0);self.mana("assert_mana",self.seat)
  self.move("source","graveyard");self.state();self.resolve()
  amount=2 if self.mode=="two_red" else 0
  self.finish_damage("small",amount);self.finish_damage("large",amount)
  self.finish_damage("flyer",0)
  self.state();self.emit("cleanup");self.emit("refresh")
  self.observe("large","damage",0);self.observe("flyer","damage",0);self.state()

 def skycutter(self):
  self.add("flyer",AIR,self.foe);self.add("ground",BEAR,self.seat)
  self.start()
  if self.mode=="ground_guard":
   self.emit("require_can_activate",ref="source",value=1)
   self.emit("probe_activation_target",ref="source",other="ground",index=-1,value=0)
   self.state();return
  if self.mode=="ground_block":
   self.tick(self.foe);self.fight_start(self.foe,"flyer")
  self.pending(target="flyer");self.resolve();self.finish_damage("flyer",2);self.state()
  if self.mode=="expiry":
   self.emit("cleanup");self.emit("refresh");self.observe("flyer","damage",0)
   self.tick(self.foe);self.fight_start(self.foe,"flyer")
   self.emit("block",ref="ground",other="flyer",value=0)
   self.fight_end();self.life[self.seat]-=4
   self.printed_pt("flyer");self.printed_pt("ground");self.state();return
  self.emit("block",ref="ground",other="flyer",value=1)
  self.fight_end()
  self.move("ground","graveyard");self.move("flyer","graveyard");self.state()

 def downdraft(self):
  self.add("own_flyer",AIR,self.seat);self.add("flyer",AIR,self.foe)
  self.add("ground",BEAR,self.foe)
  self.start()
  if self.mode=="ground_target":
   self.fund(self.seat,[0,0,0,1,0,0])
   self.emit("require_can_activate",ref="source",value=1)
   self.emit("probe_activation_target",ref="source",other="ground",index=0,value=1)
   self.state([0,0,0,1,0,0]);return
  if self.mode in ("lose_then_sac","expiry"):
   self.fund(self.seat,[0,0,0,1,0,0])
   self.emit("require_can_activate",ref="source",value=1)
   self.emit("choose_dialog",player=self.seat,value=0)
   self.emit("choose_target",ref="own_flyer",player=self.seat)
   self.emit("activate",ref="source",value=1);self.emit("assert_stack",value=1)
   self.emit("assert_choices_consumed");self.mana("assert_mana",self.seat);self.resolve();self.state()
  if self.mode=="expiry":
   self.emit("cleanup");self.emit("refresh");self.tick(self.foe);self.emit("turn",player=self.foe)
  self.pending(mode=1);self.resolve()
  self.finish_damage("flyer",2)
  self.finish_damage("own_flyer",0 if self.mode=="lose_then_sac" else 2)
  self.finish_damage("ground",0)
  self.state();self.emit("cleanup");self.emit("refresh")
  for ref in ("own_flyer","flyer","ground"):self.observe(ref,"damage",0)
  self.state()

 def assailant(self):
  self.add("enemy",GIANT if self.mode=="attacker_red" else BEAR,self.foe)
  self.add("own",BEAR if self.mode=="attacker_red" else GIANT,self.seat)
  self.start()
  if self.mode=="idle_guard":self.deny();return
  if self.mode=="attacker_red":
   self.tick(self.foe);self.fight_start(self.foe,"enemy")
   self.pending(target="enemy");self.resolve();self.finish_damage("enemy",1)
   self.emit("block",ref="own",other="enemy",value=1)
   self.fight_end();self.move("own","graveyard");self.move("enemy","graveyard");self.state()
  else:
   self.fight_start(self.seat,"own")
   self.emit("block",ref="enemy",other="own",value=1)
   self.emit("advance_combat")
   self.pending(target="enemy");self.resolve();self.finish_damage("enemy",1)
   self.emit("combat_damage");self.resolve();self.emit("end_combat")
   self.move("enemy","graveyard");self.finish_damage("own",2);self.state()

 def gnomes(self):
  funded=self.mode in ("echo_paid","echo_decline")
  if funded:
   for i in range(3):self.add("echo_land"+str(i),"Mountain",self.seat,tapped=True)
  self.start()
  if funded:
   for i in range(3):self.observe("echo_land"+str(i),"tapped",1)
  if self.mode=="fresh_damage":
   self.pending(player_target=self.foe);self.resolve();self.life[self.foe]-=1;self.state();return
  self.tick(self.foe)
  self.emit("advance_turn");self.emit("untap_step",player=self.seat)
  if funded:
   for i in range(3):self.observe("echo_land"+str(i),"tapped",0)
   self.emit("choose_dialog",player=self.seat,value=int(self.mode=="echo_decline"))
   if self.mode=="echo_paid" and self.seat==0:
    for i in range(3):self.emit("choose_mana_source",ref="echo_land"+str(i))
  self.emit("upkeep_step",player=self.seat);self.resolve()
  if funded:
   for i in range(3):self.observe("echo_land"+str(i),"tapped",int(self.mode=="echo_paid"))
  if self.mode!="echo_paid":
   self.move("source","graveyard")
   self.state();return
  self.observe("source","in_play",1);self.printed_pt("source");self.state()
  self.own_upkeep();self.observe("source","in_play",1)
  for i in range(3):self.observe("echo_land"+str(i),"tapped",0)
  self.state()
  self.pending(player_target=self.foe);self.resolve();self.life[self.foe]-=1;self.state()

 def vines(self):
  if self.mode=="cast_trigger":
   self.add("opponent_spell",NOURISH,self.foe,"hand");self.add("creature",RAT,self.foe,"hand")
   self.add("own_spell",GROWTH,self.seat,"hand")
  elif self.mode!="self_target":
   self.add("victim",INGOT if self.mode=="indestructible" else ART,
            self.seat if self.mode=="foreign" else self.foe,foreign=self.mode=="foreign")
  self.start()
  if self.mode=="cast_trigger":
   self.tick(self.foe);self.emit("turn",player=self.foe)
   self.paid_cast("opponent_spell",player=self.foe)
   self.emit("announce_spell",ref="opponent_spell");self.resolve();self.move("opponent_spell","graveyard")
   self.life[self.foe]+=5;self.state()
   self.paid_cast("creature",player=self.foe)
   self.emit("announce_spell",ref="creature");self.resolve();self.move("creature","battlefield");self.state()
   self.paid_cast("own_spell",target="creature")
   self.emit("announce_spell",ref="own_spell");self.resolve();self.move("own_spell","graveyard")
   self.pt("creature",4);self.state();self.emit("cleanup");self.emit("refresh");self.pt("creature",1);self.state();return
  self.pending([1,0,0,0,0,0],target="source" if self.mode=="self_target" else "victim")
  self.resolve()
  if self.mode!="self_target":
   controller=self.seat if self.mode=="foreign" else self.foe
   self.life[controller]-=2
   if self.mode!="indestructible":self.move("victim","graveyard")
  self.state()

 def run(self):
  if self.csvid in (COLOSSUS,AUGUR,MINE,SWORD,CRATER):return super().run()
  if self.csvid in (DWARF,KAVU):return self.burn_all()
  if self.csvid in (CINDER,PAIN):return self.variable_damage()
  if self.csvid in (BOWMAN,FIRESTARTER):return self.firestarter()
  if self.csvid==ZOMBIES:return self.zombies()
  if self.csvid==ASHES:return self.ashes()
  if self.csvid==SKYCUTTER:return self.skycutter()
  if self.csvid==DOWNDRAFT:return self.downdraft()
  if self.csvid==ASSAILANT:return self.assailant()
  if self.csvid==GNOMES:return self.gnomes()
  if self.csvid==VINES:return self.vines()
  raise ValueError("Unreserved self-sacrifice source")

@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())

def classify(record,csvid):
    if csvid not in MODES or record.get("layout")!="normal" or record.get("card_faces") or record.get("selected_face"):
        raise ValueError("Reserved whole normal self-sacrifice damage source required")
    return dict(csvid=csvid,printed_mana=record.get("mana_cost",""),rules=record["oracle_text"])

def variants(shape):
    return [f"{mode}_{seat}" for mode in MODES[shape["csvid"]]
            for seat in ((0,) if (shape["csvid"],mode) in HUMAN_ONLY else (0,1))]

def validate_variants(shape,selected):
    if (type(selected) is not list or not selected or len(set(selected))!=len(selected)
            or any(type(v) is not str for v in selected) or set(selected)-set(variants(shape))):
        raise ValueError("Distinct supported self-sacrifice damage scenarios required")

def spec(declaration,record):
    pin=profiles()["sources"].get(record.get("name"))
    if not pin or not exact(pin["oracle"],record):
        raise ValueError("Exact whole pinned primary required")
    shape=classify(record,pin["registry"]["csvid"])
    if (declaration.get("family")!=FAMILY or type(declaration.get("version")) is not int
        or declaration["version"]!=2 or declaration.get("oracle_text")!=record["oracle_text"]
        or not exact(declaration.get("params"),shape)):
        raise ValueError("Versioned whole-Oracle self-sacrifice damage declaration required")
    validate_variants(shape,declaration.get("variants"))
    return dict(shape,family=FAMILY)

def validate_witnesses(oracle,rows):
    pins=profiles()
    if set(pins)!={"sources","witnesses"} or set(pins["witnesses"])!=WITNESSES:
        raise ValueError("Exact source/witness/token pins required")
    if {p["registry"]["csvid"] for p in pins["sources"].values()}!=set(MODES):
        raise ValueError("Exact reserved cohort required")
    for group in ("sources","witnesses"):
        for name,pin in pins[group].items():
            if (not exact(pin["oracle"],oracle.get(name)) or not exact(pin["registry"],rows.get(name))
                    or pin["registry"]["kind"]!="card" or pin["oracle"].get("layout")!="normal"):
                raise ValueError("Changed whole source/witness: "+name)
            if group=="sources" and not pin["registry"]["handler"].startswith("manalinkeh_card_"):
                raise ValueError("Implemented callback required")

def as_step(raw):
    op,ref,other,prop,player,value,zone,index,color=raw
    if op=="choose_mana_source":
        return step(op,ref=ref)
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
              "bind_permanent_copy","bind_hand_copy"}:values["player"]=player
    if op in {"bind_permanent_copy","bind_hand_copy","probe_activation_target"}:values["index"]=index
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
