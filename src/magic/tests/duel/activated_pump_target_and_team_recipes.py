"""Paid target/team activations with their complete pinned permanent riders."""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
from upkeep_mandatory_payments_recipes import PaidBoard,ZONES,ZERO
from death_counter_trigger_recipes import exact
from recipes import cost_from_oracle

GERRARD, IGNITER, SEEDCRADLE, NYLEA = 3157, 9184, 9672, 13495
FAMILY = 'activated_pump_target_and_team'
PREFIX = 'ActivatedPumpTargetAndTeamRecipe'
SEED = 9003
MODES = {
    GERRARD: ('team', 'repeat', 'cleanup', 'late_entrant', 'empty_team', 'short', 'wrong_color'),
    IGNITER: ('one', 'two_combat', 'third_combat', 'reset', 'late_entrant', 'fourth_late', 'short', 'wrong_color'),
    SEEDCRADLE: ('own', 'foe', 'tapped_own', 'tapped_foe', 'cleanup', 'shroud', 'short', 'wrong_color'),
    NYLEA: ('own_target', 'foe_target', 'cleanup', 'devotion', 'trample', 'source_no_trample', 'indestructible', 'short'),
}
CONTROLS = ((GERRARD,'team',0),(GERRARD,'late_entrant',1),
            (IGNITER,'third_combat',0),(IGNITER,'fourth_late',1),
            (SEEDCRADLE,'tapped_foe',0),(SEEDCRADLE,'short',1),
            (NYLEA,'devotion',0),(NYLEA,'source_no_trample',1))
SOURCES = {GERRARD:'tempest.c', IGNITER:'lorwyn.c', SEEDCRADLE:'shadowmoor.c', NYLEA:'theros.c'}
BEAR, WALL, GIANT = 'Grizzly Bears', 'Dazzling Ramparts', 'Hill Giant'
PINGER, RELIC, SHROUD = 'Prodigal Sorcerer', 'Darksteel Relic', 'Wall of Denial'
BALOTH, ONE_GREEN, FERVOR = 'Leatherback Baloth', 'Sakura-Tribe Scout', 'Fervor'
FEES = {GERRARD:[2,0,0,0,0,1], IGNITER:[2,0,0,0,1,0],
        SEEDCRADLE:[2,0,0,1,0,1], NYLEA:[3,0,0,1,0,0]}
GAPS = {
    str(IGNITER): ['Sequential successful resolutions, exactly-third First Strike, a creature entering after the third before the fourth, and next-turn reset are covered. Countering an activation and observing only one item of a retained multi-activation stack are untested; no synthetic resolution counter is used.'],
    str(NYLEA): ['Devotion4/5/4 is observed by actual creature-target eligibility and six/six stats. Incarnate internal-row battlefield identity is excluded while active, with the real source reference and exact total battlefield count retained.'],
    str(SEEDCRADLE): ['Actual creature cast pays one green for the printed G/W symbol. Every separate activated cost is generic2 plus both green and white. Target revalidation after a pending response is untested.'],
}


class Board(PaidBoard):
    def __init__(self,*args):
        super().__init__(*args)
        self.boosts={}
        self.incarnate=False

    def cost(self,ref):
        if ref=='source' and self.csvid==SEEDCRADLE:
            assert self.oracle[self.name]['mana_cost']=='{G/W}'
            return [0,0,0,1,0,0]
        return super().cost(ref)

    def inspect_source(self):
        if self.csvid==NYLEA:
            self.observe('source','in_play',1)
        else:
            super().inspect_source()

    def receipts(self,pools=(ZERO,ZERO)):
        start=len(self.steps)
        super().receipts(pools)
        if self.csvid==NYLEA and self.incarnate:
            self.steps[start:]=[s for s in self.steps[start:] if not
                (s[0]=='assert_zone_multiplicity' and s[4]==self.owner and s[6]==ZONES['battlefield'] and s[7]==NYLEA)]
            self.observe('source','in_play',1)
            count=sum(x['player']==self.owner and x['zone']=='battlefield' for x in self.objects.values())
            self.emit('assert_zone',player=self.owner,zone=ZONES['battlefield'],value=count)

    def resolve(self):
        self.emit('resolve')
        self.emit('refresh')
        self.emit('assert_unused_choices',value=0)
        self.emit('assert_choices_consumed')
        self.emit('assert_stack',value=0)

    def is_creature(self,ref):
        obj=self.objects[ref]
        if ref=='source' and self.csvid==NYLEA:
            return self.incarnate
        return 'Creature' in self.oracle[obj['name']]['type_line']

    def stats(self):
        for ref,obj in self.objects.items():
            if obj['zone']!='battlefield' or not self.is_creature(ref):continue
            delta=self.boosts.get(ref,(0,0))
            for prop,offset in zip(('power','toughness'),delta):
                self.observe(ref,prop,int(self.oracle[obj['name']][prop])+offset)

    def state(self,owner_pool=ZERO):
        self.emit('assert_unused_choices',value=0)
        self.stats()
        super().state(owner_pool)

    def buff(self,ref,power,toughness):
        a,b=self.boosts.get(ref,(0,0))
        self.boosts[ref]=(a+power,b+toughness)

    def team_buff(self):
        for ref,obj in self.objects.items():
            if obj['player']==self.owner and obj['zone']=='battlefield' and self.is_creature(ref):
                self.buff(ref,1,int(self.csvid==GERRARD))

    def pump(self,*,target=None):
        self.fund(self.owner,FEES[self.csvid])
        self.emit('can_activate',ref='source',value=1)
        if target:
            self.emit('probe_activation_target',ref='source',other=target,index=-1,value=1)
            self.emit('choose_target',ref=target,player=self.owner)
        self.emit('activate',ref='source',value=1)
        self.emit('assert_stack',value=1)
        self.mana('assert_mana',self.owner)
        # Costs and target selection precede every real stat/untap effect.
        self.stats()
        self.resolve()
        if target:
            amount=3 if self.csvid==SEEDCRADLE else 2
            self.buff(target,amount,amount)
            if self.csvid==SEEDCRADLE:
                self.observe(target,'tapped',0)
        else:
            self.team_buff()
        self.state()

    def denied_fee(self):
        pool=list(FEES[self.csvid])
        if self.mode=='short':
            pool[0]-=1
        else:
            color=next(i for i in range(1,6) if pool[i] and i!=3) if self.csvid==SEEDCRADLE else next(i for i in range(1,6) if pool[i])
            pool[color]-=1
            pool[1]+=1
        self.fund(self.owner,pool)
        self.emit('can_activate',ref='source',value=0)
        self.emit('assert_stack',value=0)
        self.state(pool)

    def paid(self,ref,*,actor=None,target=None,permanent=False):
        actor=self.owner if actor is None else actor
        self.fund(actor,self.cost(ref))
        if target:self.emit('choose_target',ref=target,player=actor)
        self.emit('cast',ref=ref,value=1)
        self.emit('assert_stack',value=1)
        self.mana('assert_mana',actor)
        self.resolve()
        self.move(ref,'battlefield' if permanent else 'graveyard')

    def next_own_turn(self):
        for actor in (self.foe,self.owner):
            self.emit('advance_turn')
            self.boosts.clear()
            self.emit('untap_step',player=actor)
        self.emit('turn',player=self.owner)
        self.state()

    def combat(self,attacker,*,first=False,trample=False):
        self.emit('turn',player=self.owner)
        self.emit('begin_attackers')
        self.emit('attack',ref=attacker,value=1)
        self.emit('finish_attackers')
        self.resolve()
        self.emit('begin_blockers')
        self.emit('block',ref='blocker',other=attacker,value=1)
        self.emit('advance_combat')
        self.observe(attacker,'blocked',1)
        self.emit('combat_damage')
        self.resolve()
        self.emit('end_combat')
        own=self.oracle[self.objects[attacker]['name']]
        enemy=self.oracle[self.objects['blocker']['name']]
        power=int(own['power'])+self.boosts.get(attacker,(0,0))[0]
        toughness=int(own['toughness'])+self.boosts.get(attacker,(0,0))[1]
        strength=int(enemy['power']); hp=int(enemy['toughness'])
        if power>=hp:self.move('blocker','graveyard')
        else:self.observe('blocker','damage',power)
        damage=0 if first and power>=hp else strength
        if damage>=toughness:self.move(attacker,'graveyard')
        else:self.observe(attacker,'damage',damage)
        if trample:self.life[self.foe]-=max(0,power-hp)
        self.state()

    def team(self):
        empty=self.mode=='empty_team'
        if not empty:
            self.add('own',BEAR,self.owner,'battlefield')
            self.add('wall',WALL,self.owner,'battlefield')
        self.add('enemy',BEAR,self.foe,'battlefield')
        self.add('artifact',RELIC,self.owner,'battlefield')
        if self.mode=='late_entrant':self.add('late',BEAR,self.owner,'hand')
        self.begin_source()
        self.complete_source()
        self.state()
        if self.mode in ('short','wrong_color'):
            self.denied_fee();return
        self.pump()
        if self.mode=='repeat':self.pump()
        if self.mode=='late_entrant':
            self.paid('late',permanent=True)
            self.observe('late','power',2)
            self.observe('late','toughness',2)
            self.state()
            self.pump()
        if self.mode=='cleanup':
            self.emit('advance_turn')
            self.boosts.clear()
            self.state()

    def igniter(self):
        self.add('own',BEAR,self.owner,'battlefield')
        self.add('wall',WALL,self.owner,'battlefield')
        self.add('blocker',GIANT,self.foe,'battlefield')
        if self.mode in ('late_entrant','fourth_late'):
            self.add('late',BEAR,self.owner,'hand')
        if self.mode=='fourth_late':self.add('haste',FERVOR,self.owner,'battlefield')
        self.begin_source();self.complete_source();self.state()
        if self.mode in ('short','wrong_color'):
            self.denied_fee();return
        if self.mode in ('two_combat','third_combat'):
            self.next_own_turn()
        count=3 if self.mode in ('third_combat','fourth_late') else 2 if self.mode in ('two_combat','reset') else 1
        for _ in range(count):self.pump()
        if self.mode in ('late_entrant','fourth_late'):
            self.paid('late',permanent=True)
            self.observe('late','power',2)
            self.observe('late','toughness',2)
            self.state()
            self.pump()
        if self.mode=='reset':
            self.next_own_turn()
            self.pump()
            self.combat('own')
        elif self.mode in ('two_combat','third_combat','fourth_late'):
            self.combat('late' if self.mode=='fourth_late' else 'own',first=self.mode=='third_combat')

    def seedcradle(self):
        foe=self.mode in ('foe','tapped_foe')
        target='recipient'
        tapped=self.mode.startswith('tapped_')
        actor=self.foe if foe else self.owner
        self.add(target,PINGER if tapped else BEAR,actor,'battlefield')
        self.add('contrary',BEAR,1-actor,'battlefield')
        if self.mode=='shroud':self.add('illegal',SHROUD,self.foe,'battlefield')
        self.begin_source();self.complete_source();self.state()
        if self.mode in ('short','wrong_color'):
            self.denied_fee();return
        if tapped:
            self.emit('choose_player',player=actor,value=1-actor)
            self.emit('activate',ref=target,value=1)
            self.observe(target,'tapped',1)
            self.resolve()
            self.life[1-actor]-=1
            self.state()
        if self.mode=='shroud':
            self.fund(self.owner,FEES[self.csvid])
            self.emit('probe_activation_target',ref='source',other='illegal',index=-1,value=0)
        self.pump(target=target)
        if self.mode=='cleanup':
            self.emit('advance_turn')
            self.boosts.clear()
            self.state()

    def nylea(self):
        high=self.mode=='source_no_trample'
        if self.mode in ('devotion','source_no_trample'):
            self.add('three_green',BALOTH,self.owner,'battlefield')
        if high:self.add('fourth_green',ONE_GREEN,self.owner,'battlefield')
        elif self.mode not in ('devotion',):
            self.add('own',BEAR,self.owner,'battlefield')
        self.add('enemy',BEAR,self.foe,'battlefield')
        self.add('probe','Murder',self.foe,'hand')
        if self.mode=='devotion':
            self.add('fifth_green',ONE_GREEN,self.owner,'hand')
            self.add('remove','Murder',self.owner,'hand')
        if self.mode in ('trample','source_no_trample'):
            self.add('blocker','Spore Frog' if self.mode=='trample' else BEAR,self.foe,'battlefield')
        if self.mode=='indestructible':self.add('destroy','Disenchant',self.foe,'hand')
        self.incarnate=high
        self.begin_source();self.complete_source();self.state()
        self.emit('can_target_creature',ref='probe',other='source',value=int(high))
        if self.mode=='devotion':
            self.paid('fifth_green',permanent=True)
            self.incarnate=True
            self.emit('can_target_creature',ref='probe',other='source',value=1)
            self.observe('source','power',6);self.observe('source','toughness',6)
            self.state()
            self.paid('remove',target='fifth_green')
            self.move('fifth_green','graveyard')
            self.incarnate=False
            self.emit('can_target_creature',ref='probe',other='source',value=0)
            self.state()
        elif self.mode=='indestructible':
            self.paid('destroy',actor=self.foe,target='source')
            self.observe('source','in_play',1)
            self.state()
        elif self.mode in ('trample','source_no_trample'):
            self.next_own_turn()
            self.combat('source' if high else 'own',trample=not high)
        elif self.mode=='short':
            self.denied_fee()
        else:
            self.pump(target='enemy' if self.mode=='foe_target' else 'own')
            if self.mode=='cleanup':
                self.emit('advance_turn');self.boosts.clear();self.state()

    def run(self):
        for actor in (0,1):self.mana('set_mana',actor)
        self.emit('present_ai_dialogs',value=1)
        {GERRARD:self.team,IGNITER:self.igniter,SEEDCRADLE:self.seedcradle,NYLEA:self.nylea}[self.csvid]()
        if self.mode==MODES[self.csvid][0] and self.owner==0:
            run=list(self.steps)
            blank=('', '', '', 0, 0, 0, 0, 0)
            self.steps=[('capture',*blank),*run,('record_state',*blank),('restore',*blank),*run,('assert_recorded_state',*blank)]

PROFILE=Path(__file__).with_name('data')/'activated_pump_target_and_team_wave9_profiles.json'
PILOTS=dict(MODES)
BLADE,FORTRESS,ARTISAN,STANDARD,PURPHOROS,RIX,SUNBLADE,HELLKITE,FORMATION,LOOKOUT,SCENES,GIDEON,LATHLISS=(6481,1771,11269,6701,13524,12805,14187,14498,14847,15294,15749,16919,18950)
FOLLOWERS={
 BLADE:('return','decline','wrong_type','foe_grave','dragons','flying','short'),
 FORTRESS:('own_block','foe_block','not_blocking','cleanup','short'),
 ARTISAN:('own','foe','flying','trample','haste','wrong_type'),
 STANDARD:('team','repeat','cleanup','short','wrong_color'),
 PURPHOROS:('team','own_entry','foe_entry','noncreature_entry','devotion','indestructible'),
 RIX:('own_block','foe_block','life_own','life_foe','life_reset'),
 SUNBLADE:('team','no_plains','nonbasic','foe_plains','remove_plains','cleanup'),
 HELLKITE:('own_attackers','foe_attackers','none','flying'),
 FORMATION:('team','defender_attack','foe_defender','expiry'),
 LOOKOUT:('team','repeat','cleanup','short','wrong_color'),
 SCENES:('team','greater_blocker','equal_blocker','boost_changes_block','cleanup','short'),
 GIDEON:('untap','animate','animate_combat','ultimate'),
 LATHLISS:('own_dragon','foe_dragon','wrong_type','team','flying','short'),
}
MODES.update(FOLLOWERS)
SOURCES.update({BLADE:'scourge.c',FORTRESS:'fallen_empires.c',ARTISAN:'scars_of_mirrodin.c',STANDARD:'mirrodin.c',
 PURPHOROS:'theros.c',RIX:'return_to_ravnica.c',SUNBLADE:'m15.c',HELLKITE:'commander_2014.c',
 FORMATION:'dragons_of_tarkir.c',LOOKOUT:'battle_for_zendikar.c',SCENES:'shadows_over_innistrad.c',
 GIDEON:'amonkhet.c',LATHLISS:'m19.c'})
FEES.update({BLADE:[0,1,0,0,1,0],FORTRESS:[1,0,0,1,0,0],ARTISAN:[2,0,0,0,0,0],STANDARD:[1,0,0,0,0,1],
 PURPHOROS:[2,0,0,0,1,0],RIX:[0,1,0,0,1,0],SUNBLADE:[4,0,0,0,0,1],HELLKITE:[1,0,0,0,1,0],
 FORMATION:[2,0,0,1,0,0],LOOKOUT:[4,0,0,0,0,1],SCENES:[4,0,0,0,0,1],GIDEON:ZERO,LATHLISS:[1,0,0,0,1,0]})
HATCHLING,DRAGON,ARTIFACT_CREATURE='Dragon Hatchling','Dragon','Runed Servitor'
GAPS.update({
 str(ARTISAN):['All three grant selections have real human0 controls. The source skips its resolution selector for IS_AI: actual precombat AI chooses Flying and actual after-blocking AI chooses Trample; its unoffered AI Haste choice is not forced or baselined.'],
 str(BLADE):['A human may decline the optional entry trigger. Its automated counterpart has no independently observed decline UI and is excluded from that one variant. Creature Dragon return and both-player Dragon pumps are covered; noncreature Dragon permanent identities are not available in this fixture.'],
 str(GIDEON):['All three paid loyalty modes, genuine turn-by-turn buildup, once-per-turn denial, Human/Soldier animation, damage prevention, indestructibility and expiry are covered. Redirection from a player-targeted spell is not simulated.'],
})
PENDING_VARIANTS={ARTISAN:['haste_1'],BLADE:['decline_1']}


class FollowerBoard(Board):
    def __init__(self,*args):
        super().__init__(*args)
        self.animated=False
        self.plains=False
        self.token_refs=set()

    def inspect_source(self):
        if self.csvid in (PURPHOROS,SUNBLADE):self.observe('source','in_play',1)
        else:super().inspect_source()

    def is_creature(self,ref):
        if ref=='source' and self.csvid==PURPHOROS:return self.incarnate
        if ref=='source' and self.csvid==GIDEON:return self.animated
        return super().is_creature(ref)

    def base_stats(self,ref):
        obj=self.objects[ref]
        if ref=='source' and self.csvid==GIDEON and self.animated:return (5,5)
        if ref in self.token_refs:return (5,5)
        values=tuple(int(self.oracle[obj['name']][prop]) for prop in ('power','toughness'))
        if ref=='source' and self.csvid==SUNBLADE and self.plains:return tuple(x+1 for x in values)
        return values

    def stats(self):
        for ref,obj in self.objects.items():
            if obj['zone']!='battlefield' or not self.is_creature(ref):continue
            for prop,base,delta in zip(('power','toughness'),self.base_stats(ref),self.boosts.get(ref,(0,0))):
                self.observe(ref,prop,base+delta)

    def receipts(self,pools=(ZERO,ZERO)):
        start=len(self.steps)
        # Board special-cases only Nylea; Purphoros has its own actual alias.
        super().receipts(pools)
        if self.csvid==PURPHOROS and self.incarnate:
            self.steps[start:]=[s for s in self.steps[start:] if not(s[0]=='assert_zone_multiplicity' and s[4]==self.owner and s[6]==1 and s[7]==PURPHOROS)]
            self.observe('source','in_play',1)
            self.emit('assert_zone',player=self.owner,zone=1,value=sum(x['player']==self.owner and x['zone']=='battlefield' for x in self.objects.values()))

    def mode_intent(self,label):
        self.emit('choose_activation_mode',ref='source',prop=label,player=self.owner,value=1,color=0)

    def activation(self,*,target=None,label=None,pool=None,before_resolve=None):
        self.fund(self.owner,FEES[self.csvid] if pool is None else pool)
        self.emit('can_activate',ref='source',value=1)
        if label:self.mode_intent(label)
        if target:self.emit('choose_target',ref=target,player=self.owner)
        self.emit('activate',ref='source',value=1)
        if label:self.emit('require_activation_mode',value=1)
        self.emit('assert_stack',value=1)
        self.mana('assert_mana',self.owner)
        self.stats()
        if before_resolve:before_resolve()
        self.resolve()

    def gain_team(self,dp,dt,*,dragons=False,bilateral=False):
        for ref,obj in self.objects.items():
            if obj['zone']!='battlefield' or not self.is_creature(ref):continue
            if not bilateral and obj['player']!=self.owner:continue
            if dragons and 'Dragon' not in self.oracle[obj['name']]['type_line']:continue
            self.buff(ref,dp,dt)

    def start(self):
        self.begin_source();self.complete_source();self.state()

    def expire(self):
        self.emit('advance_turn');self.boosts.clear();self.animated=False;self.state()

    def attack_simple(self,ref,*,actor=None,blocker=None,legal=False,damage=None,self_damage=0):
        actor=self.owner if actor is None else actor
        self.emit('turn',player=actor)
        self.emit('begin_attackers');self.emit('attack',ref=ref,value=1)
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        if blocker:self.emit('block',ref=blocker,other=ref,value=int(legal))
        self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
        power=self.base_stats(ref)[0]+self.boosts.get(ref,(0,0))[0]
        if not legal:self.life[1-actor]-=power if damage is None else damage
        elif blocker:
            hp=self.base_stats(blocker)[1]+self.boosts.get(blocker,(0,0))[1]
            if power>=hp:self.move(blocker,'graveyard')
            else:self.observe(blocker,'damage',power)
            own_hp=self.base_stats(ref)[1]+self.boosts.get(ref,(0,0))[1]
            if self_damage>=own_hp:self.move(ref,'graveyard')
            else:self.observe(ref,'damage',self_damage)
            if damage:self.life[1-actor]-=damage
        self.state()

    def plain_team(self):
        self.add('own',BEAR,self.owner,'battlefield');self.add('enemy',BEAR,self.foe,'battlefield')
        self.add('wall',WALL,self.owner,'battlefield')
        if self.csvid==SUNBLADE:
            self.plains=self.mode not in ('no_plains','foe_plains')
            if self.mode!='no_plains':self.add('land','Tundra' if self.mode=='nonbasic' else 'Plains',self.foe if self.mode=='foe_plains' else self.owner,'battlefield')
            if self.mode=='remove_plains':self.add('bounce','Boomerang',self.owner,'hand')
        self.start()
        if self.mode in ('short','wrong_color'):self.denied_fee();return
        self.activation();self.gain_team(1,1);self.state()
        if self.mode=='repeat':self.activation();self.gain_team(1,1);self.state()
        if self.mode=='remove_plains':
            self.paid('bounce',target='land');self.move('land','hand');self.plains=False;self.state()
        if self.mode=='cleanup':self.expire()

    def bladewing(self):
        returned=self.mode=='return'
        grave=self.mode in ('return','decline','wrong_type','foe_grave')
        if grave:self.add('corpse',BEAR if self.mode=='wrong_type' else HATCHLING,self.foe if self.mode=='foe_grave' else self.owner,'graveyard')
        self.add('own_dragon',HATCHLING,self.owner,'battlefield');self.add('foe_dragon',HATCHLING,self.foe,'battlefield')
        self.add('other',BEAR,self.owner,'battlefield');self.add('ground',BEAR,self.foe,'battlefield')
        self.begin_source()
        if self.owner==0 and self.mode!='decline':self.emit('choose_trigger',ref='source',player=0)
        if returned:self.emit('choose_zone_card',player=self.owner,value=self.rows[HATCHLING]['csvid'])
        self.complete_source()
        if returned:self.move('corpse','battlefield');self.emit('bind_permanent_copy',ref='corpse',player=self.owner,value=self.rows[HATCHLING]['csvid'],index=1)
        self.state()
        if self.mode=='short':
            pool=[0,1,0,0,0,0];self.fund(self.owner,pool);self.emit('can_activate',ref='source',value=0);self.state(pool);return
        self.activation();self.gain_team(1,1,dragons=True,bilateral=True);self.state()
        if self.mode=='flying':
            self.next_own_turn();self.attack_simple('source',blocker='ground')

    def declare_block(self):
        own=self.mode!='foe_block'
        actor=self.foe if own else self.owner
        self.add('attacker',BEAR,actor,'battlefield');self.add('blocker',WALL,1-actor,'battlefield')
        self.add('idle',BEAR,1-actor,'battlefield')
        self.start()
        if actor==self.foe:
            self.emit('advance_turn');self.boosts.clear();self.emit('untap_step',player=actor)
        self.emit('turn',player=actor);self.emit('begin_attackers');self.emit('attack',ref='attacker',value=1)
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        self.emit('block',ref='blocker',other='attacker',value=1);self.emit('advance_combat')
        return actor

    def blocker_pump(self):
        if self.mode=='not_blocking':
            self.add('idle',BEAR,self.owner,'battlefield');self.start();self.fund(self.owner,FEES[self.csvid])
            self.emit('probe_activation_target',ref='source',other='idle',index=-1,value=0)
            self.emit('can_activate',ref='source',value=0);self.state(FEES[self.csvid]);return
        self.declare_block()
        if self.mode=='short':self.denied_fee()
        else:
            self.activation(target='blocker',label='Give -1/-1 to blocking creature' if self.csvid==RIX else None)
            self.buff('blocker',-1,-1) if self.csvid==RIX else self.buff('blocker',0,1)
            self.state()
        # short's unspent fee cannot cross an upkeep, so clear it explicitly;
        # no expected payment is claimed in that denial cell.
        if self.mode=='short':self.fund(self.owner,ZERO)
        self.emit('combat_damage');self.resolve();self.emit('end_combat')
        self.observe('blocker','damage',2);self.observe('attacker','damage',0)
        self.state()
        if self.mode=='cleanup':self.expire()

    def rix(self):
        if self.mode.endswith('_block'):return self.blocker_pump()
        self.add('bolt','Lightning Bolt',self.owner,'hand');self.start()
        victim=self.owner if self.mode=='life_own' else self.foe
        self.fund(self.owner,self.cost('bolt'));self.emit('choose_player',player=self.owner,value=victim)
        self.emit('cast',ref='bolt',value=1);self.resolve();self.move('bolt','graveyard');self.life[victim]-=3;self.state()
        if self.mode=='life_reset':
            self.expire();self.fund(self.owner,FEES[self.csvid]);self.emit('can_activate',ref='source',value=0);self.state(FEES[self.csvid]);return
        self.activation(label='Make player lose 1 life')
        self.life[victim]-=1;self.state()

    def artisan(self):
        actor=self.foe if self.mode=='foe' else self.owner
        self.add('recipient',ARTIFACT_CREATURE,actor,'hand' if self.mode=='haste' else 'battlefield')
        self.add('wrong',BEAR,self.owner,'battlefield');self.add('ground','Spore Frog',self.foe,'battlefield')
        self.start()
        if self.mode=='wrong_type':
            self.fund(self.owner,FEES[self.csvid]);self.emit('probe_activation_target',ref='source',other='wrong',index=-1,value=0)
        if self.mode=='haste':self.paid('recipient',permanent=True)
        if self.mode in ('flying','trample'):self.next_own_turn()
        if self.mode=='trample':
            self.emit('turn',player=self.owner);self.emit('begin_attackers');self.emit('attack',ref='recipient',value=1)
            self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block',ref='ground',other='recipient',value=1);self.emit('advance_combat')
        grant=self.mode in ('flying','trample','haste')
        def choose():
            if grant and self.owner==0:self.emit('choose_dialog',player=0,value={'trample':0,'haste':1,'flying':2}[self.mode])
        self.activation(target='recipient',label='Give flying, trample, or haste' if grant else 'Give +1/+1',before_resolve=choose)
        if not grant:self.buff('recipient',1,1)
        self.state()
        if self.mode=='trample':
            self.emit('combat_damage');self.resolve();self.emit('end_combat');self.move('ground','graveyard');self.life[self.foe]-=1;self.observe('recipient','damage',1);self.state()
        elif self.mode in ('flying','haste'):self.attack_simple('recipient',blocker='ground' if self.mode=='flying' else None)
        if self.mode=='flying':
            self.next_own_turn();self.attack_simple('recipient',blocker='ground',legal=True,self_damage=1)

    def god(self):
        self.add('own',BEAR,self.owner,'battlefield');self.add('enemy',BEAR,self.foe,'battlefield')
        if self.mode=='devotion':
            self.add('three_red','Seismic Assault',self.owner,'battlefield');self.add('fifth_red',FERVOR,self.owner,'hand');self.add('remove','Disenchant',self.owner,'hand')
        elif self.mode in ('own_entry','foe_entry','noncreature_entry'):
            self.add('entrant',FERVOR if self.mode=='noncreature_entry' else BEAR,self.foe if self.mode=='foe_entry' else self.owner,'hand')
        elif self.mode=='indestructible':self.add('destroy','Disenchant',self.foe,'hand')
        if self.mode=='devotion':self.add_probe()
        self.start()
        if self.mode=='devotion':
            self.emit('can_target_creature',ref='probe',other='source',value=0)
            self.paid('fifth_red',permanent=True);self.incarnate=True;self.emit('can_target_creature',ref='probe',other='source',value=1);self.state()
            self.paid('remove',target='fifth_red');self.move('fifth_red','graveyard');self.incarnate=False;self.emit('can_target_creature',ref='probe',other='source',value=0);self.state()
        elif self.mode=='indestructible':self.paid('destroy',actor=self.foe,target='source');self.observe('source','in_play',1);self.state()
        elif 'entrant' in self.objects:
            if self.mode=='foe_entry':
                self.emit('advance_turn');self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe)
            self.paid('entrant',actor=self.foe if self.mode=='foe_entry' else self.owner,permanent=True)
            if self.mode=='own_entry':self.life[self.foe]-=2
            self.state()
        self.activation();self.gain_team(1,0);self.state()

    def add_probe(self):
        # Setup is collected before execution; adding this hand witness here
        # still describes the initial fixture, not a mid-game card injection.
        self.add('probe','Murder',self.foe,'hand')

    def lathliss(self):
        self.add('other',BEAR,self.owner,'battlefield');self.add('foe_dragon',HATCHLING,self.foe,'battlefield')
        positive=self.mode in ('own_dragon','team','flying','short')
        self.add('entrant',BEAR if self.mode=='wrong_type' else HATCHLING,self.foe if self.mode=='foe_dragon' else self.owner,'hand')
        self.add('ground',BEAR,self.foe,'battlefield');self.start()
        # Lathliss is another/nontoken restricted: its own entry creates none.
        self.emit('assert_zone_multiplicity',player=self.owner,zone=1,index=self.rows[DRAGON]['csvid'],value=0)
        if self.mode=='foe_dragon':
            self.emit('advance_turn');self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe)
        self.paid('entrant',actor=self.foe if self.mode=='foe_dragon' else self.owner,permanent=True)
        if positive:
            self.objects['token']=dict(name=DRAGON,player=self.owner,zone='battlefield');self.token_refs.add('token')
            self.emit('bind_permanent_copy',ref='token',player=self.owner,value=self.rows[DRAGON]['csvid'])
            for prop,value in (('token',1),('color',16),('subtype_Dragon',1)):
                self.emit('assert_matching_permanents',player=self.owner,index=self.rows[DRAGON]['csvid'],prop=prop,value=value)
        self.state()
        if self.mode=='short':self.denied_fee();return
        self.activation();self.gain_team(1,0,dragons=True);self.state()
        if self.mode=='flying':self.next_own_turn();self.attack_simple('token',blocker='ground')

    def scenes(self):
        self.add('own',BEAR,self.owner,'battlefield');self.add('blocker',GIANT if self.mode in ('greater_blocker','boost_changes_block') else BEAR,self.foe,'battlefield')
        self.start()
        if self.mode=='short':self.denied_fee();return
        if self.mode in ('team','cleanup','boost_changes_block'):
            self.activation();self.gain_team(1,1);self.state()
        if self.mode=='cleanup':self.expire();return
        if self.mode in ('greater_blocker','equal_blocker','boost_changes_block'):
            # Initial setup creatures are already legal attackers; no history
            # needs to be invented or reset to observe this printed inequality.
            legal=self.mode!='greater_blocker'
            self.attack_simple('own',blocker='blocker',legal=legal,self_damage=3 if self.mode=='boost_changes_block' else 2)

    def formation(self):
        self.add('wall',WALL,self.owner,'battlefield');self.add('other',BEAR,self.owner,'battlefield');self.add('enemy',BEAR,self.foe,'battlefield')
        if self.mode=='foe_defender':self.add('foe_wall','Rage Nimbus',self.foe,'battlefield')
        self.start()
        target='foe_wall' if self.mode=='foe_defender' else 'wall'
        if self.mode=='foe_defender':
            self.emit('advance_turn');self.boosts.clear();self.emit('untap_step',player=self.foe);self.emit('turn',player=self.foe)
        self.activation(target=target,label='Defender can attack',pool=[0,0,0,1,0,0])
        if self.mode=='foe_defender':
            self.attack_simple(target,actor=self.foe);return
        if self.mode=='team':
            self.activation(label='+0/+1');self.gain_team(0,1);self.state()
        # Wall permission is for this real turn; source's passive substitutes
        # toughness7/8 for its zero power in unblocked combat damage.
        self.attack_simple('wall',damage=8 if self.mode=='team' else 7)
        if self.mode=='expiry':
            self.next_own_turn();self.emit('begin_attackers');self.emit('attack',ref='wall',value=0);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.state()

    def hellkite(self):
        self.add('attacker',BEAR,self.foe if self.mode=='foe_attackers' else self.owner,'battlefield')
        self.add('ground',BEAR,self.foe,'battlefield');self.start()
        if self.mode=='none':self.activation();self.state();return
        actor=self.foe if self.mode=='foe_attackers' else self.owner
        if actor==self.foe:self.emit('advance_turn');self.emit('untap_step',player=actor)
        self.emit('turn',player=actor);self.emit('begin_required_attackers')
        self.emit('can_finish_attackers',value=0)
        self.emit('attack',ref='attacker',value=1)
        if actor==self.foe:self.emit('attack',ref='ground',value=1)
        # On its casting turn Hellkite is summoning sick, so these are all
        # currently eligible attackers; Flying is exercised after maturation.
        self.emit('can_finish_attackers',value=1);self.emit('finish_attackers');self.resolve()
        self.activation();self.buff('attacker',1,0)
        if actor==self.foe:self.buff('ground',1,0)
        self.state();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat')
        self.life[1-actor]-=6 if actor==self.foe else 3;self.state()
        if self.mode=='flying':
            self.next_own_turn();self.emit('begin_required_attackers');self.emit('attack',ref='source',value=1);self.emit('attack',ref='attacker',value=1);self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block',ref='ground',other='source',value=0);self.emit('advance_combat');self.emit('combat_damage');self.resolve();self.emit('end_combat');self.life[self.foe]-=7;self.state()

    def loyalty(self,amount):self.emit('assert_counter',ref='source',prop='loyalty',value=amount)

    def gideon_mode(self,label,*,cost=0):
        self.mode_intent(label);self.emit('activate',ref='source',value=1);self.emit('require_activation_mode',value=1);self.resolve()
        self.emit('can_activate',ref='source',value=0)

    def gideon(self):
        self.add('own',PINGER,self.owner,'battlefield');self.add('second',PINGER,self.owner,'battlefield')
        self.add('enemy',BEAR,self.foe,'battlefield');self.add('foe_wall',WALL,self.foe,'battlefield')
        if self.mode.startswith('animate'):
            self.add('destroy','Murder',self.foe,'hand');self.add('bolt','Lightning Bolt',self.foe,'hand');self.add('probe','Murder',self.owner,'hand')
        self.start();self.loyalty(5)
        if self.mode=='untap':
            for ref in ('own','second'):
                self.emit('choose_player',player=self.owner,value=self.foe);self.emit('activate',ref=ref,value=1);self.resolve();self.life[self.foe]-=1;self.observe(ref,'tapped',1)
            self.gideon_mode('Untap your creatures');self.loyalty(7);self.gain_team(1,1)
            for ref in ('own','second'):self.observe(ref,'tapped',0)
            self.state();self.expire();return
        if self.mode=='ultimate':
            loyalty=5
            for _ in range(3):
                self.gideon_mode('Untap your creatures');loyalty+=2;self.loyalty(loyalty);self.gain_team(1,1);self.state();self.next_own_turn()
            self.gideon_mode('+2/+2 & tap opponent crits');self.loyalty(1);self.gain_team(2,2)
            self.observe('enemy','tapped',1);self.observe('foe_wall','tapped',1);self.state();return
        if self.mode=='animate_combat':self.next_own_turn()
        self.gideon_mode('Animate Gideon');self.animated=True;self.loyalty(5)
        self.emit('can_target_creature',ref='probe',other='source',value=1)
        for prop in ('subtype_Human','subtype_Soldier'):
            self.emit('assert_matching_permanents',player=self.owner,index=GIDEON,prop=prop,value=1)
        self.state();self.paid('destroy',actor=self.foe,target='source');self.observe('source','in_play',1);self.state()
        self.paid('bolt',actor=self.foe,target='source');self.observe('source','damage',0);self.loyalty(5);self.state()
        if self.mode=='animate_combat':self.attack_simple('source',blocker='enemy',legal=True,self_damage=0)
        self.expire();self.emit('can_target_creature',ref='probe',other='source',value=0);self.loyalty(5)

    def run(self):
        for actor in (0,1):self.mana('set_mana',actor)
        self.emit('present_ai_dialogs',value=1)
        actions={STANDARD:self.plain_team,LOOKOUT:self.plain_team,SUNBLADE:self.plain_team,BLADE:self.bladewing,
         FORTRESS:self.blocker_pump,RIX:self.rix,ARTISAN:self.artisan,PURPHOROS:self.god,LATHLISS:self.lathliss,
         SCENES:self.scenes,FORMATION:self.formation,HELLKITE:self.hellkite,GIDEON:self.gideon}
        actions[self.csvid]()


@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())


def classify(record, csvid):
    pin = profiles()['sources'].get(record.get('name', ''))
    if (not pin or pin['registry']['csvid'] != csvid or csvid not in SOURCES
            or not exact(pin['oracle'], record) or record.get('layout') != 'normal' or record.get('card_faces')):
        raise ValueError('complete pinned upkeep rules required')
    return dict(csvid=csvid, printed_cost=record['mana_cost'], keywords=list(record['keywords']),
                activated_lines=[line for line in record['oracle_text'].splitlines() if ':' in line and (line.startswith('{') or line.startswith(('+2:', '0:', '−10:')))])


def variants(shape):
    csvid = shape['csvid']
    modes = PILOTS[csvid] if csvid in PILOTS else FOLLOWERS[csvid]
    return [f'{mode}_{seat}' for mode in modes for seat in (0, 1) if f'{mode}_{seat}' not in PENDING_VARIANTS.get(csvid,[])]


def require_variants(shape, selected):
    if (type(selected) is not list or not selected or any(type(item) is not str for item in selected)
            or len(selected) != len(set(selected)) or set(selected) - set(variants(shape))):
        raise ValueError('distinct upkeep rules variants required')


def spec(declaration, record):
    pin = profiles()['sources'].get(record.get('name', '')) if record else None
    if not pin:
        raise ValueError('complete pinned upkeep rules required')
    shape = classify(record, pin['registry']['csvid'])
    if (declaration.get('family') != FAMILY or type(declaration.get('version')) is not int
            or declaration['version'] != 2 or declaration.get('oracle_text') != record['oracle_text']
            or not exact(declaration.get('params'), shape)):
        raise ValueError('complete version 2 upkeep rules recipe required')
    require_variants(shape, declaration.get('variants'))
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    pins = profiles()
    if (set(pins) != {'sources', 'witnesses'} or set(SOURCES) != {entry['registry']['csvid'] for entry in pins['sources'].values()}
            or not pins['witnesses']):
        raise ValueError('complete upkeep rules source and witness pins required')
    for name, pin in (pins['sources'] | pins['witnesses']).items():
        row = rows.get(name, {})
        if (not exact(oracle.get(name), pin['oracle']) or not exact(row, pin['registry'])
                or row.get('kind') != 'card' or oracle[name].get('layout') not in ('normal','token') or oracle[name].get('card_faces')
                or oracle[name].get('layout')=='token' and name!=DRAGON):
            raise ValueError('pinned upkeep rules card changed: ' + name)
        if name in pins['sources']:
            classify(oracle[name], row['csvid'])


def trial(csvid, name, variant, rows, oracle):
    mode, seat = variant.rsplit('_', 1)
    builder = Board if csvid in PILOTS else FollowerBoard
    board = builder(csvid, name, mode, int(seat), rows, oracle)
    board.run()
    if csvid in FOLLOWERS and variant == FOLLOWERS[csvid][0] + '_0':
        run = list(board.steps)
        board.steps = [('capture', '', '', '', 0, 0, 0, 0, 0), *run,
                       ('record_state', '', '', '', 0, 0, 0, 0, 0),
                       ('restore', '', '', '', 0, 0, 0, 0, 0), *run,
                       ('assert_recorded_state', '', '', '', 0, 0, 0, 0, 0)]
    return board


def setup_record(row, zone_names, names):
    ref, player, zone, csvid, state = row
    entry = dict(ref=ref, player=player, zone=zone_names[zone], name=names[csvid])
    if state:
        assert state == 16
        entry['state'] = ['opponent_owned']
    return entry


def action(row, zone_names):
    op, ref, other, prop, player, value, zone, index, color = row
    entry = dict(op=op)
    if ref:
        entry['ref'] = ref
    if other:
        entry['other'] = other
    if prop:
        entry['property'] = prop
    if op in {'untap_step', 'upkeep_step', 'draw_step'}:
        return dict(op=op, player=player)
    if op == 'choose_mana_source':
        return dict(op=op, ref=ref)
    if op == 'choose_trigger_source':
        return dict(op=op, ref=ref, player=player)
    if op == 'assert_shuffle_count':
        return dict(op=op, player=player, value=value)
    if op in ('begin_required_attackers',):
        return dict(op=op)
    if op in ('can_finish_attackers','require_activation_mode'):
        return dict(op=op,value=value)
    if op=='assert_counter':
        return dict(op=op,ref=ref,counter_kind=prop,value=value)
    if op=='choose_activation_mode':
        return dict(op=op,ref=ref,player=player,mode_label=prop,fallback_color=color,allow_auto_nonmana=bool(value))
    if op == 'advance_scheduled_turn':
        return dict(op=op, value=value)
    entry.update(player=player, value=value, zone=zone_names[zone], index=index, color=color)
    return entry


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    require_variants(shape, selected)
    validate_witnesses(oracle, rows)
    if classify(oracle[name], csvid) != {key: shape[key] for key in ('csvid', 'printed_cost', 'keywords', 'activated_lines')}:
        raise ValueError('exact registered upkeep rules card required')
    zones = {code: name for name, code in ZONES.items()}
    name_by_id = {row['csvid']: name for name, row in rows.items()}
    cases = []
    for variant in selected:
        board = trial(csvid, name, variant, rows, oracle)
        recipe = dict(family=FAMILY, version=2, variant=variant, params=declaration['params'],
                      oracle_text=declaration['oracle_text'])
        if str(csvid) in GAPS:
            recipe['untested_components'] = GAPS[str(csvid)]
        cases.append(dict(name=f'{PREFIX}_{csvid}_{variant}', card=name, fixture='empty_main', seed=SEED,
                          setup=[setup_record(row, zones, name_by_id) for row in board.setup],
                          steps=[action(row, zones) for row in board.steps], _recipe=recipe))
    return cases
