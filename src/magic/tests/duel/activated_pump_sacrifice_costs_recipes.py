"""Whole pinned activated pump costs and resource/rider compositions."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path
from recipes import card, cost_from_oracle, step
from counter_condition_recurrence_recipes import exact
FAMILY="activated_pump_sacrifice_costs"
PROFILE=Path(__file__).with_name("data")/"activated_pump_sacrifice_costs_wave9_profiles.json"
BAIRN, RAIDER, COMMANDER, MAW = 13265, 3209, 6474, 13171
MODES = {
    BAIRN: ("tapped_cost", "foreign_cost", "source_only", "enemy_only", "noncreature_guard", "repeat_cleanup"),
    RAIDER: ("self_cost_cleanup", "target_removed", "other_cost", "kindred_cost"),
    COMMANDER: ("animation", "self_cost_cleanup", "unfunded", "wrong_color", "forest_cost"),
    MAW: ("self_cost_late_team", "self_only", "other_cost_team", "tapped_cost_team"),
}
# The existing native sacrifice chooser autonomously chooses for seat 1.
# These four controls deliberately test a particular OTHER permanent, rather
# than pretending that a player-1 cost-target dialog is offered.
HUMAN_ONLY = {(RAIDER, "other_cost"), (RAIDER, "kindred_cost"),
              (COMMANDER, "forest_cost"), (MAW, "other_cost_team"), (MAW, "tapped_cost_team")}
CONTROLS = (
    (BAIRN, "tapped_cost", 0), (BAIRN, "repeat_cleanup", 1),
    (RAIDER, "self_cost_cleanup", 1), (RAIDER, "kindred_cost", 0),
    (COMMANDER, "animation", 1), (COMMANDER, "forest_cost", 0),
    (MAW, "self_cost_late_team", 1), (MAW, "other_cost_team", 0),
)
PREFIX = "ActivatedPumpSacrificeCostsRecipe"
SEED = 9003
ZERO = [0] * 6
ZONES = {"hand": 0, "battlefield": 1, "library": 2, "graveyard": 3, "exile": 4}
BEAR, GIANT, RAT = "Grizzly Bears", "Hill Giant", "Muck Rats"
FOREST, MOUNTAIN, ISLAND, PLAINS, SWAMP = "Forest", "Mountain", "Island", "Plains", "Swamp"
GOBLIN, KINDRED, MINE = "Mons's Goblin Raiders", "Boggart Shenanigans", "Howling Mine"
FLASH_BEAR, GROWTH, BOUNCE, MURDER = "Ashcoat Bear", "Giant Growth", "Unsummon", "Murder"
WITNESSES = {BEAR, GIANT, RAT, FOREST, MOUNTAIN, ISLAND, PLAINS, SWAMP,
             GOBLIN, KINDRED, MINE, FLASH_BEAR, GROWTH, BOUNCE, MURDER}

class Board:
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

    def bairn(self):
        mode = self.mode
        if mode in ("tapped_cost", "foreign_cost", "repeat_cleanup"):
            self.add("fodder", RAT, self.seat, tapped=mode == "tapped_cost", foreign=mode == "foreign_cost")
        elif mode == "enemy_only":
            self.add("fodder", RAT, self.foe)
        elif mode == "noncreature_guard":
            self.add("fodder", MINE, self.seat)
        if mode == "repeat_cleanup":
            self.add("second", RAT, self.seat, "hand")
        self.start()
        self.observe("source", "subtype_Goblin", 0)
        if mode in ("source_only", "enemy_only", "noncreature_guard"):
            self.emit("require_can_activate", ref="source", value=0)
            self.emit("activate", ref="source", value=0)
            self.emit("assert_stack")
            self.emit("assert_choices_consumed")
            self.printed_pt("source")
            self.state()
            return
        if mode == "tapped_cost":
            self.observe("fodder", "tapped", 1)
        self.activate("fodder")
        self.printed_pt("source")
        self.resolve()
        self.pt("source", 4)
        self.state()
        if mode == "repeat_cleanup":
            self.paid_cast("second")
            self.resolve()
            self.move("second", "battlefield")
            self.pt("source", 4)
            self.state()
            self.emit("capture")
            tail_start = len(self.steps)
            self.activate("second")
            self.pt("source", 4)
            self.resolve()
            self.pt("source", 6)
            self.state()
            self.cleanup(["source"])
            tail = deepcopy(self.steps[tail_start:])
            self.emit("record_state")
            self.emit("ai_roundtrip")
            self.emit("restore")
            self.steps += tail
            self.emit("assert_recorded_state")
        else:
            self.cleanup(["source"])

    def raider(self):
        mode = self.mode
        self.add("recipient", BEAR, self.foe)
        self.add("untargeted", GIANT, self.seat)
        victim = "source"
        target = "recipient"
        if mode in ("other_cost", "kindred_cost"):
            victim = "fodder"
            self.add(victim, KINDRED if mode == "kindred_cost" else GOBLIN, self.seat,
                     tapped=mode == "kindred_cost")
            if mode == "other_cost":
                target = "source"
        if mode == "target_removed":
            self.add("bounce", BOUNCE, self.foe, "hand")
        self.start()
        self.observe("source", "subtype_Goblin", 1)
        if mode == "kindred_cost":
            self.observe("fodder", "subtype_Goblin", 1)
            self.observe("fodder", "tapped", 1)
            # A Kindred Enchantment is a Goblin but not a creature.
            self.add_probe_creature_check("fodder", 0)
        self.activate(victim, target=target)
        self.printed_pt("recipient")
        self.printed_pt("untargeted")
        if mode == "target_removed":
            self.paid_cast("bounce", player=self.foe, target="recipient", pending_activation=True)
            self.resolve()
            self.move("bounce", "graveyard")
            self.move("recipient", "hand")
            self.printed_pt("untargeted")
            self.state()
            return
        self.resolve()
        self.printed_pt(target, 1)
        self.printed_pt("untargeted")
        if target != "recipient":
            self.printed_pt("recipient")
        self.state()
        self.cleanup([target, "untargeted"] + ([] if target == "recipient" else ["recipient"]))

    def add_probe_creature_check(self, ref, expected):
        # Probe is a pinned spell in hand; no card-state type fabrication.
        self.emit("can_target_creature", ref="probe", other=ref, value=expected)

    def commander(self):
        mode = self.mode
        self.add("recipient", BEAR, self.foe)
        self.add("opposing_forest", FOREST, self.foe)
        if mode in ("animation", "forest_cost"):
            self.add("forest", FOREST, self.seat, tapped=mode == "forest_cost")
        if mode == "animation":
            self.add("mountain", MOUNTAIN, self.seat)
            self.add("growth", GROWTH, self.seat, "hand")
            self.add("bounce", BOUNCE, self.foe, "hand")
        self.start()
        self.observe("source", "subtype_Elf", 1)
        self.add_probe_creature_check("opposing_forest", 0)
        if mode == "animation":
            self.pt("forest", 1)
            self.observe("forest", "color", 8)
            self.observe("forest", "subtype_Elf", 1)
            self.add_probe_creature_check("forest", 1)
            self.add_probe_creature_check("mountain", 0)
            self.emit("advance_turn")
            self.emit("advance_turn")
            self.emit("turn", player=self.seat)
            self.emit("require_can_activate", ref="forest", value=1)
            self.emit("activate", ref="forest", value=1)
            self.emit("assert_stack")
            self.observe("forest", "tapped", 1)
            self.mana("assert_mana", self.seat, [0,0,0,1,0,0])
            self.paid_cast("growth", target="source", existing_pool=True)
            self.resolve()
            self.move("growth", "graveyard")
            self.pt("source", 5)
            self.paid_cast("bounce", player=self.foe, target="source")
            self.resolve()
            self.move("bounce", "graveyard")
            self.move("source", "hand")
            self.observe("forest", "subtype_Elf", 0)
            self.observe("forest", "color", 0)
            self.add_probe_creature_check("forest", 0)
            self.add_probe_creature_check("opposing_forest", 0)
            self.state()
            return
        if mode in ("unfunded", "wrong_color"):
            pool = ZERO if mode == "unfunded" else [2,0,0,0,0,0]
            self.fund(self.seat, pool)
            self.emit("require_can_activate", ref="source", value=0)
            self.emit("activate", ref="source", value=0)
            self.emit("assert_choices_consumed")
            self.printed_pt("source")
            self.printed_pt("recipient")
            self.state(pool)
            return
        victim = "forest" if mode == "forest_cost" else "source"
        if victim == "forest":
            self.pt("forest", 1)
            self.observe("forest", "subtype_Elf", 1)
            self.observe("forest", "tapped", 1)
        self.activate(victim, target="recipient", pool=[1,0,0,1,0,0])
        self.printed_pt("recipient")
        self.resolve()
        self.pt("recipient", 5)
        if victim == "forest":
            self.printed_pt("source")
        self.add_probe_creature_check("opposing_forest", 0)
        self.state()
        self.cleanup(["recipient"] + (["source"] if victim == "forest" else []))

    def maw(self):
        mode = self.mode
        self.add("enemy", BEAR, self.foe)
        self.add("noncreature", MINE, self.seat)
        if mode in ("other_cost_team", "tapped_cost_team"):
            self.add("fodder", RAT, self.seat, tapped=mode == "tapped_cost_team")
            self.add("team0", BEAR, self.seat)
            self.add("team1", GIANT, self.seat)
        elif mode == "self_cost_late_team":
            self.add("late", FLASH_BEAR, self.seat, "hand")
        self.start()
        victim = "fodder" if mode in ("other_cost_team", "tapped_cost_team") else "source"
        if mode == "tapped_cost_team":
            self.observe("fodder", "tapped", 1)
        self.activate(victim)
        if mode == "self_cost_late_team":
            self.paid_cast("late", pending_activation=True)
            self.resolve()
            self.move("late", "battlefield")
            self.pt("late", 3)
            kept = ["late"]
        else:
            self.resolve()
            kept = ["source", "team0", "team1"] if victim == "fodder" else []
            for ref in kept:
                self.printed_pt(ref, 1)
        self.printed_pt("enemy")
        self.state()
        self.cleanup(kept + ["enemy"])

    def run(self):
        if self.csvid == COMMANDER or (self.csvid == RAIDER and self.mode == "kindred_cost"):
            self.add("probe", MURDER, self.seat, "hand")
        {BAIRN:self.bairn, RAIDER:self.raider, COMMANDER:self.commander, MAW:self.maw}[self.csvid]()

GROODION, BLOODBOILER, FACE, SHEPHERD, LOOKOUT, SOOTHSAYER = 7830,5931,9127,13618,6394,2492
ASCENDANCY, MARTYR, GENERAL, PROSSH, SAND, CATHAR, ASCETIC, HERALD, OASIS, DUNES = (
    14314,8413,349,13634,2760,12064,1366,16717,17148,17220)
FOLLOWERS = (GROODION,BLOODBOILER,FACE,SHEPHERD,LOOKOUT,SOOTHSAYER,ASCENDANCY,MARTYR,
             GENERAL,PROSSH,SAND,CATHAR,ASCETIC,HERALD,OASIS,DUNES)
MODES.update({
    GROODION:("paid_self","unfunded","single_target"),
    BLOODBOILER:("self_tap","other_tap","tapped_only"),
    FACE:("other_cost","self_cost","unfunded"),
    SHEPHERD:("paid_debuff","combat_return","unfunded"),
    LOOKOUT:("self_global","other_global","fresh_denied"),
    SOOTHSAYER:("self_global","other_global","unfunded"),
    ASCENDANCY:("attack_mixed","team"),
    MARTYR:("zero_reveal","two_reveal","unfunded"),
    GENERAL:("other_cost","source_only","tapped_denied"),
    PROSSH:("cast_six","sacrifice_combat","countered"),
    SAND:("mana","trap","flying_guard"),
    CATHAR:("team","late_entry","unfunded"),
    ASCETIC:("self_tap","other_tap","tapped_only"),
    HERALD:("artifact_cost","end_discard","improvise"),
    OASIS:("colorless","colored","exact_sac"),
    DUNES:("colorless","colored","exact_sac"),
})
HUMAN_ONLY |= {(FACE,"other_cost"),(LOOKOUT,"other_global"),(SOOTHSAYER,"other_global"),
               (HERALD,"improvise")}
DWARF, ORC, ART, KOBOLD, HAWK, EGO = (
    "Dwarven Warriors","Ironclaw Orcs","Bonesplitter","Kobolds of Kher Keep","Suntail Hawk","Ego Erasure")
HOLY, COUNTER = "Holy Strength","Counterspell"
WITNESSES |= {DWARF,ORC,ART,KOBOLD,HAWK,EGO,HOLY,COUNTER,"Memnite"}
TOKEN_GOBLIN = 18746
GAPS = {
    MARTYR:["Public reveal presentation is not asserted; real automatic reveal selection, unchanged hand and X-derived pump are observed."],
    HERALD:["The normal end-step discard is observed through the existing production end_turn_phase boundary called by cleanup; rendering and multiplayer are outside the duel."],
    SAND:["The Flying-only control uses the lawful mana alternate; raw EVENT_CAN_ACTIVATE includes mana, so no illegal trap selection is forced."],
}

class FullBoard(Board):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.expected_mana=[ZERO.copy(),ZERO.copy()]

    def pt_delta(self,ref,power=0,toughness=0):
        record=self.oracle[self.objects[ref]["name"]]
        self.pt(ref,int(record["power"])+power,int(record["toughness"])+toughness)

    def start(self):
        if "Creature" in self.oracle[self.name]["type_line"]:
            return super().start()
        if "Land" not in self.oracle[self.name]["type_line"]:
            self.emit("turn",player=self.seat);self.fund(self.foe,ZERO)
            self.paid_cast("source");self.resolve();self.move("source","battlefield")
            self.observe("source","in_play",1);self.state();return
        self.emit("turn",player=self.seat)
        self.fund(self.foe,ZERO);self.fund(self.seat,ZERO)
        self.emit("play_land",ref="source",value=1)
        self.emit("refresh")
        self.move("source","battlefield")
        self.observe("source","in_play",1)
        self.state()

    def age(self):
        self.emit("advance_turn");self.emit("advance_turn")
        self.emit("turn",player=self.seat)
        self.emit("refresh")

    def deny(self,pool=ZERO):
        self.fund(self.seat,pool)
        self.emit("require_can_activate",ref="source",value=0)
        self.emit("activate",ref="source",value=0)
        self.emit("assert_choices_consumed");self.emit("assert_stack")
        self.state(pool)

    def activation(self,victim=None,target=None,pool=ZERO,*,sacrifice_first=False,tap=False):
        self.fund(self.seat,pool)
        self.emit("require_can_activate",ref="source",value=1)
        def cost_choice():
            if victim and victim!="source_explicit" and self.seat==0:
                self.emit("choose_target",ref=victim,player=self.seat)
        if sacrifice_first:cost_choice()
        if target:self.emit("choose_target",ref=target,player=self.seat)
        if not sacrifice_first:cost_choice()
        self.emit("activate",ref="source",value=1)
        self.emit("assert_stack",value=1)
        self.emit("assert_unused_choices",value=0)
        self.mana("assert_mana",self.seat)
        if tap:self.observe("source","tapped",1)
        if victim:
            paid="source" if victim=="source_explicit" else victim
            self.move(paid,"gone" if self.objects[paid].get("token") else "graveyard")
        self.state()

    def combat(self,attacker="source",*,ground_guard=False,damage=None,before_damage=None):
        self.emit("begin_attackers");self.emit("attack",ref=attacker,value=1)
        self.emit("finish_attackers");self.resolve()
        self.emit("begin_blockers")
        if ground_guard:self.emit("block",ref="enemy",other=attacker,value=0)
        self.emit("advance_combat")
        if before_damage:before_damage()
        self.emit("combat_damage");self.resolve();self.emit("end_combat")
        self.life[self.foe]-=int(self.oracle[self.objects[attacker]["name"]]["power"]) if damage is None else damage

    def token(self,ref,name,csvid,ordinal=0):
        self.objects[ref]=dict(name=name,controller=self.seat,owner=self.seat,holder=self.seat,zone="battlefield",tapped=0,token=True)
        self.emit("bind_permanent_copy",ref=ref,player=self.seat,index=ordinal,value=csvid)

    def raider(self):
        super().raider()
        if self.mode!="kindred_cost":return
        cut=next(i for i,s in enumerate(self.steps) if s[0]=="require_can_activate")
        def s(op,ref="",other="",prop="",player=0,value=0,zone=0,index=0,color=0):
            return (op,ref,other,prop,player,value,zone,index,color)
        def match(csvid,subtype,value):
            return s("assert_matching_permanents",prop="subtype_"+subtype,player=0,index=csvid,value=value)
        inserted=[s("set_mana",player=0,color=c,value=v) for c,v in enumerate([2,0,1,0,0,0])]
        inserted += [s("refresh"),s("choose_player",player=0,value=0),s("cast",ref="erasure",value=1),s("assert_stack",value=1)]
        inserted += [s("assert_mana",player=0,color=c,value=0) for c in range(6)]
        inserted += [s("resolve"),s("refresh"),s("assert_choices_consumed"),s("assert_stack"),
            match(3209,"Goblin",0),match(110,"Goblin",0),match(9083,"Goblin",1),
            s("assert_card",ref="source",prop="power",value=-1),s("assert_card",ref="source",prop="toughness",value=1),
            s("assert_card",ref="untargeted",prop="power",value=1),s("assert_card",ref="untargeted",prop="toughness",value=3),
            s("assert_card",ref="recipient",prop="power",value=2),s("assert_card",ref="recipient",prop="toughness",value=2),
            s("can_target_creature",ref="probe",other="fodder",value=0)]
        inserted += [s("assert_zone_multiplicity",player=0,zone=z,index=9115,value=int(z==3)) for z in range(5)]
        cleared=False;tail=[]
        for row in self.steps[cut:]:
            if row[0]=="cleanup":cleared=True
            if not cleared and row[0]=="assert_card" and row[1]=="untargeted" and row[3]=="power":
                row=(*row[:5],1,*row[6:])
            tail.append(row)
        self.steps=self.steps[:cut]+inserted+tail+[match(3209,"Goblin",1),
            s("assert_card",ref="source",prop="power",value=1),s("assert_card",ref="source",prop="toughness",value=1)]
        self.setup.append(("erasure",0,0,9115,0))

    def tap_resource(self):
        dwarf=self.csvid==BLOODBOILER
        self.add("enemy",BEAR,self.foe)
        victim="fodder" if self.mode=="other_tap" else "source"
        if victim=="fodder":self.add(victim,DWARF if dwarf else RAT,self.seat)
        self.start()
        self.emit("require_can_activate",ref="source",value=1)
        self.emit("choose_target",ref=victim,player=self.seat)
        if dwarf:self.emit("choose_target",ref="enemy",player=self.seat)
        self.emit("activate",ref="source",value=1);self.emit("assert_stack",value=1)
        self.emit("assert_unused_choices",value=0)
        self.observe(victim,"tapped",1)
        self.resolve()
        if dwarf:self.pt("enemy",4,2)
        else:self.pt_delta("source",1,1)
        if self.mode=="tapped_only":
            self.emit("require_can_activate",ref="source",value=0)
            self.emit("activate",ref="source",value=0)
        self.state()
        self.cleanup(["enemy"] if dwarf else ["source"])

    def face(self):
        self.add("enemy",BEAR,self.foe)
        if self.mode=="other_cost":self.add("fodder",GOBLIN,self.seat,tapped=True)
        self.start()
        if self.mode=="unfunded":self.deny();return
        victim="fodder" if self.mode=="other_cost" else "source"
        self.activation(victim,pool=[0,1,0,0,0,0])
        self.resolve()
        if victim=="fodder":self.pt_delta("source",2,2)
        self.printed_pt("enemy");self.state()
        self.cleanup(["source","enemy"] if victim=="fodder" else ["enemy"])

    def tribal_team(self):
        lookout=self.csvid==LOOKOUT
        self.add("enemy",GOBLIN,self.foe)
        self.add("red",GIANT,self.seat)
        self.add("green",BEAR,self.seat)
        if self.mode=="other_global":self.add("fodder",GOBLIN,self.seat,tapped=True)
        self.start()
        if self.mode=="fresh_denied":self.deny();return
        self.age()
        if self.mode=="unfunded":self.deny();return
        victim="fodder" if self.mode=="other_global" else "source"
        self.activation(victim,pool=ZERO if lookout else [0,0,0,0,1,0],tap=True)
        self.resolve()
        self.pt_delta("enemy",2 if lookout else 1,0 if lookout else 1)
        self.pt_delta("red",0 if lookout else 1,0 if lookout else 1)
        self.printed_pt("green")
        kept=["enemy","red","green"]
        if victim=="fodder":
            self.pt_delta("source",2 if lookout else 1,0 if lookout else 1);kept.append("source")
        self.state();self.cleanup(kept)

    def cathar(self):
        self.add("enemy",BEAR,self.foe)
        if self.mode!="late_entry":
            self.add("team",BEAR,self.seat);self.add("team2",GIANT,self.seat)
        else:self.add("late",FLASH_BEAR,self.seat,"hand")
        self.start()
        if self.mode=="unfunded":self.deny();return
        self.activation("source_explicit",pool=[1,0,0,0,0,1])
        kept=["team","team2"]
        if self.mode=="late_entry":
            self.paid_cast("late",pending_activation=True)
            self.resolve();self.move("late","battlefield");kept=["late"]
        else:self.resolve()
        for ref in kept:self.pt_delta(ref,1,1)
        self.printed_pt("enemy");self.state();self.cleanup(kept+["enemy"])

    def general(self):
        self.add("enemy",ORC,self.foe)
        if self.mode in ("other_cost","tapped_denied"):
            self.add("fodder",GOBLIN,self.seat,tapped=True)
            self.add("team",ORC,self.seat)
        self.start()
        self.age()
        if self.mode=="source_only":self.deny();return
        self.emit("require_can_activate",ref="source",value=1)
        self.emit("choose_target",ref="fodder",player=self.seat)
        self.emit("activate",ref="source",value=1)
        self.emit("assert_unused_choices",value=0);self.emit("assert_stack",value=1)
        self.move("fodder","graveyard");self.observe("source","tapped",1)
        self.resolve()
        self.printed_pt("source")
        self.pt_delta("enemy",1,1);self.pt_delta("team",1,1)
        if self.mode=="tapped_denied":
            self.emit("require_can_activate",ref="source",value=0)
            self.emit("activate",ref="source",value=0)
        self.state();self.cleanup(["source","enemy","team"])

    def groodion(self):
        if self.mode!="single_target":
            self.add("buff",BEAR,self.foe);self.add("debuff",GIANT,self.foe)
        self.start()
        if self.mode in ("unfunded","single_target"):self.deny();return
        self.fund(self.seat,[2,1,0,1,0,0])
        self.emit("require_can_activate",ref="source",value=1)
        # First selector just marks and then unmarks; the printed cost is still
        # exactly ONE permanent. Both native selectors choose that same source.
        if self.seat==0:
            self.emit("choose_target",ref="source",player=0)
            self.emit("choose_target",ref="source",player=0)
        self.emit("choose_target",ref="buff",player=self.seat)
        self.emit("choose_target",ref="debuff",player=self.seat)
        self.emit("activate",ref="source",value=1)
        self.emit("assert_unused_choices",value=0);self.emit("assert_stack",value=1)
        self.move("source","graveyard");self.mana("assert_mana",self.seat);self.state()
        self.resolve();self.pt("buff",4);self.pt("debuff",1)
        self.state();self.cleanup(["buff","debuff"])

    def martyr(self):
        self.add("enemy",BEAR,self.foe)
        self.add("blue",BOUNCE,self.seat,"hand")
        if self.mode=="two_reveal":
            self.add("green0",GROWTH,self.seat,"hand");self.add("green1",GROWTH,self.seat,"hand")
        self.start()
        if self.mode=="unfunded":self.deny();return
        self.fund(self.seat,[1,0,0,0,0,0])
        self.emit("require_can_activate",ref="source",value=1)
        self.emit("choose_target",ref="enemy",player=self.seat)
        if self.seat==0:self.emit("choose_dialog",player=0,value=0) # real automatic reveal mode
        if self.mode=="two_reveal":self.emit("choose_zone",player=0,value=-1) # acknowledge public reveal; return ignored
        self.emit("activate",ref="source",value=1)
        self.emit("assert_unused_choices",value=0);self.emit("assert_stack",value=1)
        self.move("source","graveyard");self.mana("assert_mana",self.seat)
        self.state();self.resolve()
        amount=2 if self.mode=="two_reveal" else 0
        self.pt("enemy",2+amount);self.state();self.cleanup(["enemy"])

    def shepherd(self):
        self.add("fodder",RAT,self.seat,tapped=True)
        self.add("enemy",GIANT,self.foe)
        self.add("old_grave",BEAR,self.seat,"graveyard")
        self.start()
        if self.mode=="unfunded":self.deny();return
        if self.mode=="combat_return":self.age()
        self.emit("reset_death_history")
        self.activation("fodder","enemy",[0,1,0,0,0,0],sacrifice_first=True)
        self.resolve();self.pt("enemy",1);self.state()
        if self.mode=="combat_return":
            self.combat(before_damage=(lambda:self.emit("choose_trigger_source",ref="source",player=0)) if self.seat==0 else None)
            self.move("fodder","hand")
            self.emit("assert_unused_choices",value=0)
            self.state()
        self.cleanup(["source","enemy"])

    def mardu(self):
        self.add("team",BEAR,self.seat);self.add("enemy",GIANT,self.foe)
        if self.mode=="attack_mixed":
            self.add("token_copy","Memnite",self.seat)
            fixture=list(self.setup[-1]);fixture[4]|=32;self.setup[-1]=tuple(fixture)
        self.start()
        if self.mode=="attack_mixed":
            self.age();self.emit("begin_attackers")
            self.emit("attack",ref="team",value=1);self.emit("attack",ref="token_copy",value=1)
            self.emit("finish_attackers");self.resolve()
            self.token("goblin","Goblin",TOKEN_GOBLIN)
            for prop,value in (("token",1),("color",16),("subtype_Goblin",1),("power",1),("toughness",1),("tapped",1),("attacking",1)):
                self.emit("assert_matching_permanents",prop=prop,player=self.seat,index=TOKEN_GOBLIN,value=value)
            self.state()
            self.emit("begin_blockers");self.emit("advance_combat")
        self.activation("source_explicit")
        self.resolve();self.pt("team",2,5);self.printed_pt("enemy")
        if self.mode=="attack_mixed":
            self.pt("token_copy",1,4);self.pt("goblin",1,4)
            self.emit("combat_damage");self.resolve();self.emit("end_combat")
            self.life[self.foe]-=4
        self.state()
        self.cleanup(["team","enemy"]+(["token_copy"] if self.mode=="attack_mixed" else []))
        if self.mode=="attack_mixed":self.pt("goblin",1)

    def prossh(self):
        self.add("enemy",BEAR,self.foe)
        if self.mode=="countered":self.add("counter",COUNTER,self.foe,"hand")
        self.emit("turn",player=self.seat);self.fund(self.foe,ZERO)
        self.paid_cast("source");self.emit("announce_spell",ref="source")
        for i in range(6):self.token("kobold"+str(i),KOBOLD,704,i)
        for prop,value in (("token",1),("color",16),("power",0),("toughness",1)):
            self.emit("assert_matching_permanents",prop=prop,player=self.seat,index=704,value=value)
        if self.mode=="countered":
            self.fund(self.foe,[0,0,2,0,0,0])
            self.emit("cast_response",ref="counter",value=1);self.emit("assert_stack",value=2)
            self.emit("resolve_response");self.emit("refresh");self.emit("assert_choices_consumed")
            self.move("counter","graveyard");self.move("source","graveyard")
            self.state();return
        self.resolve();self.move("source","battlefield");self.printed_pt("source");self.state()
        if self.mode=="sacrifice_combat":
            self.age();self.activation("kobold0")
            self.objects["kobold0"]["zone"]="gone" # actual token ceases after sacrifice
            self.resolve();self.pt_delta("source",1,0)
            self.combat(ground_guard=True,damage=int(self.oracle[self.name]["power"])+1)
            self.state();self.cleanup(["source","enemy"])

    def herald(self):
        self.add("artifact",ART,self.seat,tapped=self.mode!="improvise")
        self.add("enemy",GIANT,self.foe)
        if self.mode=="end_discard":self.add("discard",FOREST,self.foe,"hand")
        if self.mode=="improvise":
            self.emit("turn",player=self.seat);self.fund(self.foe,ZERO)
            self.fund(self.seat,[4,2,0,0,0,0])
            self.emit("choose_dialog",player=self.seat,value=0)
            self.emit("choose_target",ref="artifact",player=self.seat)
            self.emit("cast",ref="source",value=1);self.emit("assert_stack",value=1)
            self.mana("assert_mana",self.seat)
            self.emit("announce_spell",ref="source");self.emit("assert_unused_choices",value=0)
            self.observe("artifact","tapped",1)
            self.resolve();self.move("source","battlefield");self.printed_pt("source");self.state()
        else:self.start()
        if self.mode!="end_discard":self.age()
        if self.mode=="artifact_cost":
            self.observe("artifact","tapped",1)
            self.activation("artifact","enemy",[1,1,0,0,0,0])
            self.resolve();self.pt("enemy",1);self.state()
        if self.mode=="end_discard":
            # Actual cleanup invokes the production end_turn_phase trigger.
            # The single opposing hand card makes its discard identity exact.
            if self.foe==0:self.emit("choose_zone_card",player=0,value=self.rows[FOREST]["csvid"])
            self.emit("cleanup");self.resolve()
            self.move("discard","graveyard");self.state()
        else:
            self.combat(ground_guard=True)
            self.state()
            self.cleanup(["source","enemy"])

    def land(self):
        desert=self.csvid!=SAND
        self.add("team",BEAR,self.seat)
        self.add("enemy",HAWK if self.mode=="flying_guard" else GIANT,self.foe)
        self.add("payment",ART,self.seat,"hand")
        if self.mode=="colored":self.add("colored_payment",GROWTH if self.csvid==OASIS else HOLY,self.seat,"hand")
        self.start()
        if self.mode in ("mana","colorless","colored"):
            colored=self.mode=="colored";color=3 if self.csvid==OASIS else 5
            if desert:self.emit("choose_color",player=self.seat,value=color if colored else 0)
            self.emit("activate",ref="source",value=1);self.emit("assert_choices_consumed");self.emit("assert_stack")
            pool=ZERO.copy();pool[color if colored else 0]=1
            if colored:self.life[self.seat]-=1
            self.observe("source","tapped",1);self.state(pool)
            ref="colored_payment" if colored else "payment"
            self.paid_cast(ref,target="team" if colored else None,existing_pool=True)
            self.resolve();self.move(ref,"graveyard" if ref=="colored_payment" and self.csvid==OASIS else "battlefield")
            if colored:self.pt("team",5 if self.csvid==OASIS else 3,5 if self.csvid==OASIS else 4)
            self.state();return
        label=("Trap a creature" if self.csvid==SAND else
               "Sac a desert and grow a creature" if self.csvid==OASIS else "Sac a desert to pump your creatures")
        pool=ZERO if self.csvid==SAND else [1,0,0,2,0,0] if self.csvid==OASIS else [2,0,0,0,0,2]
        if self.csvid==SAND:
            self.emit("advance_turn");self.emit("turn",player=self.foe)
            self.emit("begin_attackers");self.emit("attack",ref="enemy",value=1)
            self.emit("finish_attackers");self.resolve();self.emit("begin_blockers");self.emit("advance_combat")
            if self.mode=="flying_guard":
                self.emit("activate",ref="source",value=1)
                self.emit("assert_stack");self.emit("assert_choices_consumed")
                self.observe("source","tapped",1);self.printed_pt("enemy")
                self.state([1,0,0,0,0,0]);return
        self.fund(self.seat,pool)
        self.emit("choose_activation_mode",ref="source",prop=label,player=self.seat,value=1,color=0)
        if self.csvid!=DUNES:self.emit("choose_target",ref="enemy" if self.csvid==SAND else "team",player=self.seat)
        if desert and self.seat==0:self.emit("choose_target",ref="source",player=self.seat)
        self.emit("activate",ref="source",value=1)
        self.emit("require_activation_mode",ref="source",value=1)
        self.emit("assert_stack",value=1)
        self.emit("assert_unused_choices",value=0)
        self.move("source","graveyard");self.mana("assert_mana",self.seat);self.state()
        self.resolve()
        if self.csvid==SAND:self.pt("enemy",2,1)
        else:self.pt("team",5 if self.csvid==OASIS else 3)
        self.state()
        if self.csvid==SAND:
            self.emit("combat_damage");self.resolve();self.emit("end_combat");self.life[self.seat]-=2
        self.cleanup(["team","enemy"])

    def add_probe_land_target(self,expected):
        self.emit("probe_activation_target",ref="source",other="enemy",index=1,value=expected)

    def run(self):
        if self.csvid in (BAIRN,RAIDER,COMMANDER,MAW):return super().run()
        if self.csvid in (BLOODBOILER,ASCETIC):return self.tap_resource()
        if self.csvid==FACE:return self.face()
        if self.csvid in (LOOKOUT,SOOTHSAYER):return self.tribal_team()
        if self.csvid==CATHAR:return self.cathar()
        if self.csvid==GENERAL:return self.general()
        if self.csvid==GROODION:return self.groodion()
        if self.csvid==MARTYR:return self.martyr()
        if self.csvid==SHEPHERD:return self.shepherd()
        if self.csvid==ASCENDANCY:return self.mardu()
        if self.csvid==PROSSH:return self.prossh()
        if self.csvid==HERALD:return self.herald()
        if self.csvid in (SAND,OASIS,DUNES):return self.land()
        raise ValueError("Unreserved sacrifice-cost source")


@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())

def classify(record,csvid):
    if csvid not in MODES or record.get("layout")!="normal" or record.get("card_faces") or record.get("selected_face"):
        raise ValueError("Reserved whole normal sacrifice-cost source required")
    return dict(csvid=csvid,printed_mana=record.get("mana_cost",""),rules=record["oracle_text"])

def variants(shape):
    return [f"{mode}_{seat}" for mode in MODES[shape["csvid"]]
            for seat in ((0,) if (shape["csvid"],mode) in HUMAN_ONLY else (0,1))]

def validate_variants(shape,selected):
    if (type(selected) is not list or not selected or len(set(selected))!=len(selected)
            or any(type(v) is not str for v in selected) or set(selected)-set(variants(shape))):
        raise ValueError("Distinct supported resource-cost scenarios required")

def spec(declaration,record):
    pin=profiles()["sources"].get(record.get("name"))
    if not pin or not exact(pin["oracle"],record):
        raise ValueError("Exact whole pinned primary required")
    shape=classify(record,pin["registry"]["csvid"])
    if (declaration.get("family")!=FAMILY or type(declaration.get("version")) is not int
        or declaration["version"]!=2 or declaration.get("oracle_text")!=record["oracle_text"]
        or not exact(declaration.get("params"),shape)):
        raise ValueError("Versioned whole-Oracle resource-cost declaration required")
    validate_variants(shape,declaration.get("variants"))
    return dict(shape,family=FAMILY)

def validate_witnesses(oracle,rows):
    pins=profiles()
    if set(pins)!={"sources","witnesses","tokens"} or set(pins["witnesses"])!=WITNESSES:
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
    goblin=pins["tokens"].get("Goblin")
    if (not goblin or not exact(goblin["registry"],rows.get("Goblin")) or goblin["registry"]["csvid"]!=TOKEN_GOBLIN
        or not exact(goblin["characteristics"],dict(power=1,toughness=1,color=16,subtype="Goblin"))
        or "1/1 red Goblin creature token" not in pins["sources"]["Mardu Ascendancy"]["oracle"]["oracle_text"]):
        raise ValueError("Creator-derived Goblin identity required")

def as_step(raw):
    op,ref,other,prop,player,value,zone,index,color=raw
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
    if op in {"choose_target","choose_player","choose_dialog","choose_color","choose_zone_card","assert_matching_permanents",
              "bind_permanent_copy","bind_hand_copy"}:values["player"]=player
    if op in {"bind_permanent_copy","bind_hand_copy"}:values["index"]=index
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
