"""Pinned upkeep effects with actual zone, timing, and lifecycle receipts."""

from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

from death_counter_trigger_recipes import exact
from generate_cases import OPS
from recipes import cost_from_oracle


FAMILY = 'upkeep_followup_movement_and_control'
LANE = 'movement-and-control'
LABEL = 'UpkeepFollowupMovementAndControlRecipe'
SEED = 3793
ASCENDANCY, TANIWHA, SUIT, AWAKENING = 14388, 2626, 14442, 3339
MODES = {
    ASCENDANCY: ('mill_both', 'mill_second', 'short', 'empty', 'reverse', 'foe_upkeep'),
    TANIWHA: ('two_cycles', 'land_creature', 'no_owned_lands', 'trample', 'foe_upkeep'),
    SUIT: ('haste', 'loan', 'expiry', 'loaned_walker', 'sacrifice', 'decline', 'unequipped'),
    AWAKENING: ('foe_upkeep', 'both_upkeeps', 'land_creature', 'removed'),
}
ZONE = dict(hand=0, battlefield=1, library=2, graveyard=3, exile=4)
ZERO = (0,) * 6

PROFILE = Path(__file__).with_name('data') / f'{FAMILY}_wave8_profiles.json'
ORIGINAL = frozenset(MODES)
REALM, TANK, ASSEMBLY, ADVISOR, WALL, SPRING, SHIZUKO = 2794,5732,11540,7761,848,7549,7556
RAVOS, SANCTUARY, HEX, GLORY, WITS, BRAIDS, RED = 16623,5330,13259,8890,5486,8750,7023
MODES.update({
    REALM: ('artifact','creature','land','non_aura'),
    TANK: ('mill','keep','empty','foe_upkeep'),
    ASSEMBLY: ('five_tokens','foe_thopter','own_thopter','source_flying','tokens_flying','foe_upkeep'),
    ADVISOR: ('self','other_blue','foe_upkeep'),
    WALL: ('zero','one','three','foe_only','recount','defender'),
    SPRING: ('own','foe_upkeep','retain_and_spend'),
    SHIZUKO: ('own','foe_upkeep','retain_and_spend'),
    RAVOS: ('creature','decline','wrong_grave','flying'),
    SANCTUARY: ('blue','black','both','multicolor','foe_colors','foreign_target'),
    HEX: ('own_equipment','foreign_equipment','unequipped','foe_upkeep'),
    GLORY: ('wins','held_card','other_permanent','foe_upkeep'),
    WITS: ('two_hundred','below','foe_only','foe_upkeep'),
    BRAIDS: ('artifact','creature','land','decline','no_eligible','empty'),
    RED: ('normal','rainbow','expiry','trample','decline'),
})
@lru_cache(maxsize=1)
def pins():
    return json.loads(PROFILE.read_bytes())


def mode_seats(cid):
    for mode in MODES[cid]:
        seats = (0,) if mode in ('reverse', 'decline') and cid in (ASCENDANCY, SUIT, RAVOS, RED) else (0, 1)
        for seat in seats:
            yield mode, seat


def classify(record, csvid):
    pin = pins()['sources'].get(record.get('name'))
    if (csvid not in MODES or not pin or pin['registry']['csvid'] != csvid
            or not exact(record, pin['oracle']) or record.get('layout') != 'normal'):
        raise ValueError('complete pinned upkeep zone rules required')
    return dict(csvid=csvid,cost=cost_from_oracle(record))


def variants(shape):
    return [f'{mode}_{seat}' for mode, seat in mode_seats(shape['csvid'])]


def spec(declaration, record):
    pin = pins()['sources'].get(record.get('name'))
    if not pin:
        raise ValueError('pinned upkeep zone source required')
    shape = classify(record, pin['registry']['csvid'])
    chosen = declaration.get('variants')
    if (declaration.get('family') != FAMILY or type(declaration.get('version')) is not int
            or declaration['version'] != 2 or declaration.get('oracle_text') != record['oracle_text']
            or not exact(declaration.get('params'), shape)):
        raise ValueError('whole versioned upkeep zone declaration required')
    if (type(chosen) is not list or not chosen or any(type(v) is not str for v in chosen)
            or len(chosen) != len(set(chosen)) or set(chosen) - set(variants(shape))):
        raise ValueError('explicit distinct upkeep zone variants required')
    return dict(shape, family=FAMILY)


def validate_witnesses(oracle, rows):
    for group in ('sources', 'witnesses'):
        for name, pin in pins()[group].items():
            row = rows.get(name, {})
            if (not exact(oracle.get(name), pin['oracle']) or not exact(row, pin['registry'])
                    or row.get('kind') not in ('card', 'token') or row.get('handler') in (None, 'NULL', '0')
                    or group == 'sources' and (row['kind'] != 'card' or row['handler'] == 'card_dummy')):
                raise ValueError(f'changed upkeep zone identity: {name}')


class Scene:
    def __init__(self, row, actor, mode, rows, oracle):
        self.cid, self.name = row['csvid'], row['name']
        self.actor, self.foe, self.mode = actor, 1 - actor, mode
        self.rows, self.oracle = rows, oracle
        self.setup, self.steps, self.cards = [], [], {}
        self.zones = {player: {zone: [] for zone in ZONE} for player in (0, 1)}
        self.life = [20, 20]
        self.shuffles = [0, 0]
        self.add('source', self.name, actor, 'hand')
        self.add('own_top', 'Plains', actor, 'library')
        self.add('foe_top', 'Mountain', self.foe, 'library')

    def emit(self, op, ref='', *, other='', prop='', player=0, value=0, zone='hand', index=0, color=0):
        assert op in OPS and player in (0, 1)
        self.steps.append((op, ref, other, prop, player, value, ZONE[zone], index, color))

    def add(self, ref, name, seat, zone, *, state=0):
        assert ref not in self.cards
        self.setup.append((ref, seat, ZONE[zone], self.rows[name]['csvid'], state))
        self.cards[ref] = name, seat, zone
        self.zones[seat][zone].append(ref)

    def move(self, ref, zone):
        name, seat, old_zone = self.cards[ref]
        self.zones[seat][old_zone].remove(ref)
        self.zones[seat][zone].append(ref)
        self.cards[ref] = name, seat, zone

    def id(self, ref):
        return self.rows[self.cards[ref][0]]['csvid']

    def prop(self, ref, key, value):
        self.emit('assert_card', ref, prop=key, value=value)

    def mana(self, player, amounts=ZERO, *, write=False):
        for color, amount in enumerate(amounts):
            self.emit('set_mana' if write else 'assert_mana', player=player, value=amount, color=color)

    def resolve(self, *, unused=0):
        self.emit('resolve')
        self.emit('assert_unused_choices', value=unused)
        self.emit('assert_stack', value=0)
        self.emit('refresh')

    def stats(self, ref, *, damage=None):
        name, _, zone = self.cards[ref]
        assert zone == 'battlefield'
        self.prop(ref, 'in_play', 1)
        self.prop(ref, 'csvid', self.id(ref))
        self.prop(ref, 'power', int(self.oracle[name]['power']))
        self.prop(ref, 'toughness', int(self.oracle[name]['toughness']))
        if damage is not None:
            self.prop(ref, 'damage', damage)

    def next_main(self, player):
        self.emit('advance_turn')
        self.emit('untap_step', player=player)
        self.emit('turn', player=player)

    def next_own_main(self):
        self.next_main(self.foe)
        self.next_main(self.actor)

    def receipts(self):
        self.emit('assert_stack', value=0)
        names = sorted({name for name, _, _ in self.cards.values()})
        for player, zones in self.zones.items():
            self.mana(player)
            self.emit('assert_life', player=player, value=self.life[player])
            self.emit('assert_shuffle_count', player=player, value=self.shuffles[player])
            for zone, refs in zones.items():
                current = [self.cards[ref][0] for ref in refs]
                counts = Counter(current)
                self.emit('assert_zone', player=player, zone=zone, value=len(current))
                for name in names:
                    self.emit('assert_zone_multiplicity', player=player, zone=zone,
                              index=self.rows[name]['csvid'], value=counts[name])
                if zone == 'library' and (not self.shuffles[player] or len(refs) == 1):
                    for index, ref in enumerate(refs):
                        self.emit('assert_zone_card', player=player, zone=zone, index=index, value=self.id(ref))

    def select_library(self, payload):
        self.setup = [row for row in self.setup if row[0] != 'own_top']
        self.zones[self.actor]['library'].remove('own_top')
        del self.cards['own_top']
        for ref, name in payload:
            self.add(ref, name, self.actor, 'library')

    def cast(self, ref, target=None, *, replace_cost=None, mode=None, setup_choice=None):
        name, player, zone = self.cards[ref]
        assert zone == 'hand'
        nominal = cost_from_oracle(self.oracle[name])
        paid = nominal if replace_cost is None else replace_cost
        available = paid if mode is None else (5, 0, 0, 0, 0, 1)
        self.mana(player, available, write=True)
        self.emit('refresh')
        if mode is not None:
            self.emit('choose_dialog', player=player, value=mode)
        if target:
            self.emit('choose_target', target, player=player)
        if setup_choice:
            setup_choice()
        self.emit('cast', ref, value=1)
        self.emit('assert_unused_choices', value=0)
        self.emit('assert_stack', value=1)
        self.prop(ref, 'in_hand', 0)
        remaining = tuple(a - b for a, b in zip(available, paid))
        self.mana(player, remaining)
        if any(remaining):
            self.mana(player, write=True)

    def owner_turn_upkeep(self, choices=None, *, unused=0):
        self.upkeep(self.foe)
        self.receipts()
        self.upkeep(self.actor, choices, unused=unused)

    def upkeep(self, player, choices=None, *, unused=0):
        self.emit('advance_turn')
        self.emit('untap_step', player=player)
        if choices:
            choices()
        self.emit('upkeep_step', player=player)
        self.resolve(unused=unused)

    def cast_permanent(self, ref='source', *, target=None):
        self.cast(ref, target=target)
        self.resolve()
        self.move(ref, 'battlefield')
        self.prop(ref, 'in_play', 1)

    def cast_spell(self, ref, *, target=None, target_player=None):
        name, caster, _ = self.cards[ref]

        def choose():
            self.emit('choose_player', player=caster, value=target_player)

        self.cast(ref, target=target, setup_choice=choose if target_player is not None else None)
        self.resolve()
        self.move(ref, 'graveyard')

    def ascendancy(self):
        mode = self.mode
        if mode == 'empty':
            payload = []
        elif mode == 'short':
            payload = [('first', 'Mountain')]
        else:
            payload = [('first', 'Mountain'), ('second', 'Lightning Bolt'), ('behind', 'Giant Growth')]
        self.select_library(payload)
        self.cast_permanent()
        self.upkeep(self.foe)
        self.receipts()
        if mode == 'foe_upkeep':
            return
        selected = {
            'mill_both': ('first', 'second'), 'mill_second': ('second',),
            'short': ('first',), 'empty': (), 'reverse': (),
        }[mode]

        def choose():
            for ref in selected:
                self.emit('choose_zone_card', player=self.actor, value=self.id(ref))
            if mode in ('mill_second', 'reverse'):
                self.emit('choose_optional_zone', player=self.actor, value=self.id('first'))
            if mode == 'reverse':
                assert self.actor == 0
                self.emit('choose_zone_card', player=0, value=self.id('second'))
                self.emit('choose_zone', player=0, value=-1)

        self.upkeep(self.actor, choose)
        for ref in selected:
            self.move(ref, 'graveyard')
        if mode == 'reverse':
            self.zones[self.actor]['library'][:2] = ['second', 'first']

    def start_phase(self, player):
        self.emit('advance_turn')
        self.emit('untap_step', player=player)

    def live_upkeep(self, player):
        self.emit('upkeep_step', player=player)
        self.resolve()

    def combat(self, who, ref, *, damage=0, blocker=None, allowed=True):
        self.emit('turn', player=who)
        self.emit('begin_attackers')
        self.emit('attack', ref, value=int(allowed))
        self.prop(ref, 'attacking', int(allowed))
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        if blocker:
            self.emit('block', blocker, other=ref, value=1)
        self.emit('advance_combat')
        self.prop(ref, 'blocked', int(bool(blocker)))
        self.emit('combat_damage')
        self.resolve()
        self.emit('end_combat')
        self.life[1-who] -= damage

    def taniwha(self):
        mode = self.mode
        lands = ()
        if mode != 'no_owned_lands':
            self.add('own_land_a', 'Forest', self.actor, 'battlefield')
            self.add('own_land_b', 'Dryad Arbor' if mode == 'land_creature' else 'Island',
                     self.actor, 'battlefield')
            lands = ('own_land_a', 'own_land_b')
        self.add('enemy_land', 'Mountain', self.foe, 'battlefield')
        self.add('own_creature', 'Hill Giant', self.actor, 'battlefield')
        if mode == 'trample':
            self.add('blocker', 'Grizzly Bears', self.foe, 'battlefield')
        self.cast_permanent()
        self.stats('source')
        self.upkeep(self.foe)
        self.prop('source', 'in_play', 1)
        for ref in lands:
            self.prop(ref, 'in_play', 1)
        if mode == 'foe_upkeep':
            return
        self.start_phase(self.actor)
        self.prop('source', 'in_play', 0)
        self.live_upkeep(self.actor)
        for ref in lands:
            self.prop(ref, 'in_play', 1)
        self.receipts()
        self.upkeep(self.foe)
        self.prop('source', 'in_play', 0)
        self.start_phase(self.actor)
        self.prop('source', 'in_play', 1)
        self.live_upkeep(self.actor)
        for ref in lands:
            self.prop(ref, 'in_play', 0)
        for ref in ('enemy_land', 'own_creature'):
            self.prop(ref, 'in_play', 1)
        if mode == 'trample':
            self.combat(self.actor, 'source', blocker='blocker', damage=5)
            self.move('blocker', 'graveyard')
            self.stats('source', damage=2)
        elif mode in ('two_cycles', 'land_creature'):
            self.receipts()
            self.upkeep(self.foe)
            for ref in lands:
                self.prop(ref, 'in_play', 0)
            self.start_phase(self.actor)
            for ref in lands:
                self.prop(ref, 'in_play', 1)
                self.prop(ref, 'tapped', 0)
            self.prop('source', 'in_play', 0)
            self.live_upkeep(self.actor)

    def equipped_stats(self, ref, *, tapped=0):
        self.prop(ref, 'in_play', 1)
        self.prop(ref, 'csvid', self.rows['Hill Giant']['csvid'])
        self.prop(ref, 'power', 5)
        self.prop(ref, 'toughness', 5)
        self.prop(ref, 'tapped', tapped)

    def suit(self):
        mode = self.mode
        fresh = mode == 'haste'
        borrows = mode in ('loan', 'expiry', 'loaned_walker')
        seated = self.actor
        self.add('host', 'Hill Giant', seated, 'hand' if fresh else 'battlefield',
                 state=int(borrows or mode == 'decline'))
        if mode == 'sacrifice':
            self.add('altar', "Ashnod's Altar", seated, 'battlefield')
            self.add('removal', 'Disenchant', seated, 'hand')
        if mode == 'loaned_walker':
            self.add('walker', 'Jace Beleren', seated, 'hand')
        self.cast_permanent()
        if fresh:
            self.cast_permanent('host')
        if mode == 'loaned_walker':
            self.cast_permanent('walker')
        if mode == 'unequipped':
            self.upkeep(self.foe)
            self.stats('host')
            return
        self.mana(seated, (3, 0, 0, 0, 0, 0), write=True)
        self.emit('refresh')
        self.emit('can_activate', 'source', value=1)
        self.emit('choose_target', 'host', player=seated)
        self.emit('activate', 'source', value=1)
        self.emit('assert_stack', value=1)
        self.mana(seated)
        self.resolve()
        self.equipped_stats('host', tapped=int(borrows or mode == 'decline'))
        if fresh:
            self.combat(seated, 'host', damage=5)
            return
        if mode == 'sacrifice':
            self.emit('can_activate', 'altar', value=0)
            self.cast_spell('removal', target='source')
            self.move('source', 'graveyard')
            self.stats('host')
            self.emit('can_activate', 'altar', value=1)
            return
        choose = (lambda: self.emit('choose_trigger', 'source', player=seated)) if borrows and seated == 0 else None
        self.upkeep(self.foe, choose)
        if not borrows:
            self.equipped_stats('host', tapped=1)
            return
        self.zones[seated]['battlefield'].remove('host')
        self.zones[self.foe]['battlefield'].append('host')
        self.cards['host'] = 'Hill Giant', self.foe, 'battlefield'
        self.receipts()
        self.emit('bind_permanent', 'loaned', player=self.foe, value=self.rows['Hill Giant']['csvid'], index=-1)
        self.equipped_stats('loaned')
        if mode in ('loan', 'loaned_walker'):
            self.combat(self.foe, 'loaned', allowed=False)
            if mode == 'loaned_walker':
                self.emit('assert_counter', 'walker', prop='loyalty', value=3)
            return
        self.emit('advance_turn')
        self.zones[self.foe]['battlefield'].remove('host')
        self.zones[seated]['battlefield'].append('host')
        self.cards['host'] = 'Hill Giant', seated, 'battlefield'
        self.receipts()
        self.emit('bind_permanent', 'host', player=seated, value=self.rows['Hill Giant']['csvid'], index=-1)
        self.equipped_stats('host')

    def awakening(self):
        mode = self.mode
        for seat, land, creature in (
            (self.actor, 'Dryad Arbor' if mode == 'land_creature' else 'Forest', 'Grizzly Bears'),
            (self.foe, 'Island', 'Hill Giant'),
        ):
            self.add(f'land_{seat}', land, seat, 'battlefield', state=1)
            self.add(f'creature_{seat}', creature, seat, 'battlefield', state=1)
            self.add(f'artifact_{seat}', 'Sol Ring', seat, 'battlefield', state=1)
            self.add(f'enchant_{seat}', 'Fervor', seat, 'battlefield', state=1)
        if mode == 'removed':
            self.add('remover', 'Disenchant', self.actor, 'hand')
        self.cast_permanent()
        if mode == 'removed':
            self.cast_spell('remover', target='source')
            self.move('source', 'graveyard')
        self.start_phase(self.foe)
        for prefix in ('land', 'creature', 'artifact', 'enchant'):
            self.prop(f'{prefix}_{self.actor}', 'tapped', 1)
            self.prop(f'{prefix}_{self.foe}', 'tapped', 0)
        self.live_upkeep(self.foe)
        for prefix in ('land', 'creature', 'artifact', 'enchant'):
            affected = prefix in ('land', 'creature')
            self.prop(f'{prefix}_{self.actor}', 'tapped', int(not affected or mode == 'removed'))
        if mode != 'both_upkeeps':
            return
        self.emit('turn', player=self.foe)
        self.emit('activate', f'land_{self.foe}', value=1)
        self.mana(self.foe, (0, 0, 1, 0, 0, 0))
        self.mana(self.foe, write=True)
        self.combat(self.foe, f'creature_{self.foe}', damage=3)
        self.start_phase(self.actor)
        for prefix in ('land', 'creature'):
            self.prop(f'{prefix}_{self.foe}', 'tapped', 1)
        self.live_upkeep(self.actor)
        for prefix in ('land', 'creature'):
            self.prop(f'{prefix}_{self.foe}', 'tapped', 0)


    def flying_combat(self, attacker, ground, *, damage):
        self.emit('turn', player=self.actor)
        self.emit('begin_attackers')
        self.emit('attack', attacker, value=1)
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        self.emit('block', ground, other=attacker, value=0)
        self.emit('advance_combat')
        self.prop(attacker, 'blocked', 0)
        self.emit('combat_damage')
        self.resolve()
        self.emit('end_combat')
        self.life[self.foe] -= damage

    def realm(self):
        names = {'artifact': ('Sol Ring', 'Darksteel Relic'),
                 'creature': ('Hill Giant', 'Grizzly Bears'),
                 'land': ('Forest', 'Island'),
                 'non_aura': ('Fervor', 'Primal Rage')}
        refs = {}
        for kind, pair in names.items():
            refs[kind] = []
            for i, seat in enumerate((self.actor, self.foe)):
                ref = f'{kind}_{seat}'
                self.add(ref, pair[i], seat, 'battlefield')
                refs[kind].append(ref)
        self.add('token', 'Savannah Lions', self.foe, 'battlefield', state=32)
        self.add('aura', 'Holy Strength', self.actor, 'hand')
        self.cast_permanent('aura', target=f'creature_{self.actor}')
        self.cast_permanent()
        choice = tuple(names).index(self.mode)
        self.upkeep(self.foe, lambda: self.emit('choose_dialog', player=self.foe, value=choice))
        for kind, targets in refs.items():
            for ref in targets:
                self.prop(ref, 'in_play', int(kind != self.mode))
        self.prop('token', 'in_play', 1)
        # The attached Aura phases indirectly only with the chosen creature.
        self.prop('aura', 'in_play', int(self.mode != 'creature'))
        self.prop('source', 'in_play', int(self.mode != 'non_aura'))
        self.receipts()
        self.start_phase(self.actor)
        for ref in refs[self.mode]:
            self.prop(ref, 'in_play', int(self.cards[ref][1] == self.actor))
        self.prop('aura', 'in_play', 1)

    def think_tank(self):
        payload = [] if self.mode == 'empty' else [('first', 'Lightning Bolt'), ('behind', 'Forest')]
        self.select_library(payload)
        self.cast_permanent()
        self.upkeep(self.foe)
        self.receipts()
        if self.mode == 'foe_upkeep':
            return
        def choices():
            if payload:
                if self.mode == 'mill':
                    self.emit('choose_zone_card',player=self.actor,value=self.id('first'))
                else:
                    self.emit('choose_zone',player=self.actor,value=-1)
        self.upkeep(self.actor, choices)
        if self.mode == 'mill':
            self.move('first', 'graveyard')

    def thopter_assembly(self):
        own_thopter = self.mode in ('own_thopter', 'source_flying')
        if own_thopter:
            self.add('other_thopter', 'Ornithopter', self.actor, 'battlefield')
        if self.mode == 'foe_thopter':
            self.add('other_thopter', 'Ornithopter', self.foe, 'battlefield')
        if self.mode in ('source_flying', 'tokens_flying'):
            self.add('ground', 'Grizzly Bears', self.foe, 'battlefield')
        self.cast_permanent()
        self.stats('source')
        self.upkeep(self.foe)
        if self.mode == 'foe_upkeep':
            return
        self.upkeep(self.actor)
        if own_thopter:
            self.stats('source')
        else:
            self.move('source', 'hand')
            for i in range(5):
                ref = f'thopter_{i}'
                self.cards[ref] = 'Thopter', self.actor, 'battlefield'
                self.zones[self.actor]['battlefield'].append(ref)
                self.emit('bind_permanent_copy', ref, player=self.actor, value=self.rows['Thopter']['csvid'], index=i)
                for prop, value in (('power',1),('toughness',1),('color',0)):
                    self.prop(ref, prop, value)
        if not own_thopter:
            for prop, value in (('token',1),('artifact',1),('subtype_Thopter',1)):
                self.emit('assert_matching_permanents',prop=prop,player=self.actor,index=self.rows['Thopter']['csvid'],value=value)
        self.receipts()
        if self.mode == 'source_flying':
            self.flying_combat('source', 'ground', damage=5)
        elif self.mode == 'tokens_flying':
            self.next_own_main()
            self.flying_combat('thopter_0', 'ground', damage=1)

    def advisor(self):
        self.add('own_green', 'Grizzly Bears', self.actor, 'battlefield')
        self.add('foe_blue', 'Merfolk of the Pearl Trident', self.foe, 'battlefield')
        if self.mode == 'other_blue':
            self.add('own_blue', 'Wind Drake', self.actor, 'battlefield')
        self.cast_permanent()
        self.upkeep(self.foe)
        if self.mode == 'foe_upkeep':
            return
        chosen = 'own_blue' if self.mode == 'other_blue' else 'source'
        self.upkeep(self.actor, lambda: self.emit('choose_target', chosen, player=self.actor))
        self.move(chosen, 'hand')
        self.prop('own_green', 'in_play', 1)
        self.prop('foe_blue', 'in_play', 1)

    def wall(self):
        count = {'zero':0,'one':1,'three':3,'foe_only':0,'recount':2,'defender':1}[self.mode]
        for i in range(count):
            self.add(f'grave_{i}', 'Grizzly Bears' if i == 0 else 'Savannah Lions', self.actor, 'graveyard')
        for i in range(3):
            self.add(f'foe_grave_{i}', 'Hill Giant', self.foe, 'graveyard')
        self.add('noncreature', 'Lightning Bolt', self.actor, 'graveyard')
        if self.mode == 'recount':
            self.add('recover', 'Reanimate', self.actor, 'hand')
        self.cast_permanent()
        self.stats('source')
        self.upkeep(self.foe)
        self.prop('source', 'toughness', 1)
        self.upkeep(self.actor)
        self.prop('source', 'power', 0)
        self.prop('source', 'toughness', count+1)
        if self.mode == 'defender':
            self.combat(self.actor, 'source', allowed=False)
        elif self.mode == 'recount':
            self.emit('turn', player=self.actor)
            def select_own_grave():
                self.emit('choose_player',player=self.actor,value=self.actor)
                self.emit('choose_zone_card',player=self.actor,value=self.id('grave_0'))
            self.cast('recover',setup_choice=select_own_grave)
            self.resolve()
            self.move('recover','graveyard')
            self.move('grave_0','battlefield')
            self.life[self.actor] -= 2
            self.prop('source','toughness',3)
            self.emit('cleanup')
            self.emit('refresh')
            self.prop('source','toughness',3)
            self.upkeep(self.foe)
            self.prop('source','toughness',3)
            self.upkeep(self.actor)
            self.prop('source','toughness',2)
        else:
            self.emit('cleanup')
            self.emit('refresh')
            self.prop('source','toughness',count+1)

    def upkeep_mana(self):
        both = self.cid == SHIZUKO
        amount = 3 if both else 1
        for i in range(amount):
            self.add(f'own_spend_{i}','Giant Growth',self.actor,'hand')
        if both:
            for i in range(3):
                self.add(f'foe_spend_{i}','Giant Growth',self.foe,'hand')
        self.cast_permanent()
        def spend(player, prefix, count):
            for i in range(count):
                ref = f'{prefix}_{i}'
                self.emit('choose_target','source',player=player)
                self.emit('cast',ref,value=1)
                self.emit('assert_unused_choices',value=0)
                self.mana(player,(0,0,0,count-i-1,0,0))
                self.resolve()
                self.move(ref,'graveyard')
        self.upkeep(self.foe)
        self.mana(self.foe,(0,0,0,3,0,0) if both else ZERO)
        if both:
            spend(self.foe,'foe_spend',3)
        if self.mode == 'foe_upkeep':
            return
        self.upkeep(self.actor)
        granted = (0,0,0,amount,0,0)
        self.mana(self.actor,granted)
        if self.mode == 'retain_and_spend':
            self.emit('turn',player=self.actor)
            self.emit('begin_attackers')
            self.emit('finish_attackers')
            self.emit('begin_blockers')
            self.emit('advance_combat')
            self.emit('combat_damage')
            self.resolve()
            self.emit('end_combat_step',value=0)
            self.mana(self.actor,granted)
        spend(self.actor,'own_spend',amount)

    def ravos(self):
        self.add('own_ally','Grizzly Bears',self.actor,'battlefield')
        self.add('enemy_ally','Grizzly Bears',self.foe,'battlefield')
        self.add('grave_foil','Lightning Bolt',self.actor,'graveyard')
        self.add('foe_grave','Hill Giant',self.foe,'graveyard')
        if self.mode != 'wrong_grave':
            self.add('returnee','Savannah Lions',self.actor,'graveyard')
        self.cast_permanent()
        self.stats('source')
        for prop in ('power','toughness'):
            self.prop('own_ally',prop,3)
            self.prop('enemy_ally',prop,2)
        self.upkeep(self.foe)
        def choose():
            if self.mode not in ('wrong_grave','decline'):
                if self.actor == 0:
                    self.emit('choose_trigger','source',player=0)
                self.emit('choose_zone_card',player=self.actor,value=self.id('returnee'))
        self.upkeep(self.actor,choose)
        if self.mode not in ('wrong_grave','decline'):
            self.move('returnee','hand')
        if self.mode == 'flying':
            self.flying_combat('source','enemy_ally',damage=2)

    def sanctuary(self):
        mode = self.mode
        if mode in ('blue','both','foreign_target'):
            self.add('blue','Wind Drake',self.actor,'battlefield')
        if mode in ('black','both','foreign_target'):
            self.add('black','Scathe Zombies',self.actor,'battlefield')
        if mode == 'multicolor':
            self.add('dual','Diregraf Captain',self.actor,'battlefield')
        if mode == 'foe_colors':
            self.add('blue','Wind Drake',self.foe,'battlefield')
            self.add('black','Scathe Zombies',self.foe,'battlefield')
        self.add('target','Hill Giant',self.foe if mode == 'foreign_target' else self.actor,'battlefield')
        self.cast_permanent()
        self.upkeep(self.foe)
        self.stats('target')
        eligible = mode != 'foe_colors'
        self.upkeep(self.actor,(lambda: self.emit('choose_target','target',player=self.actor)) if eligible else None)
        bonus = 5 if mode in ('both','multicolor','foreign_target') else int(eligible)
        for prop in ('power','toughness'):
            self.prop('target',prop,3+bonus)
        self.emit('cleanup')
        self.emit('refresh')
        self.stats('target')

    def hex(self):
        seat = self.foe if self.mode == 'foreign_equipment' else self.actor
        self.add('equipment','Bonesplitter',seat,'battlefield')
        self.add('host','Hill Giant',seat,'battlefield')
        if self.mode != 'unequipped':
            self.emit('turn',player=seat)
            self.mana(seat,(1,0,0,0,0,0),write=True)
            self.emit('refresh')
            self.emit('choose_target','host',player=seat)
            self.emit('activate','equipment',value=1)
            self.mana(seat)
            self.resolve()
            self.prop('host','power',5)
            self.prop('host','toughness',3)
        self.emit('turn',player=self.actor)
        self.cast_permanent(target='equipment')
        self.upkeep(self.foe)
        self.prop('host','in_play',1)
        if self.mode != 'foe_upkeep':
            self.upkeep(self.actor)
            if self.mode != 'unequipped':
                self.move('host','graveyard')
        self.prop('equipment','in_play',1)
        self.prop('source','in_play',1)

    def alternate_win(self):
        glory = self.cid == GLORY
        if glory:
            if self.mode == 'held_card':
                self.add('held','Hill Giant',self.actor,'hand')
            if self.mode == 'other_permanent':
                self.add('other','Forest',self.actor,'battlefield')
            wins = self.mode == 'wins'
        else:
            count = 199 if self.mode in ('below','foe_only') else 200
            self.select_library([(f'lib_{i}','Plains') for i in range(count)])
            if self.mode == 'foe_only':
                self.setup = [r for r in self.setup if r[0] != 'foe_top']
                self.zones[self.foe]['library'].remove('foe_top')
                del self.cards['foe_top']
                for i in range(200):
                    self.add(f'foe_lib_{i}','Mountain',self.foe,'library')
            wins = self.mode == 'two_hundred'
        self.cast_permanent()
        self.emit('assert_life',player=self.foe,value=20)
        self.upkeep(self.foe)
        self.emit('assert_life',player=self.foe,value=20)
        if self.mode == 'foe_upkeep':
            return
        self.upkeep(self.actor)
        if wins:
            self.life[self.foe] = -99

    def braids(self):
        kind = self.mode
        name = {'artifact':'Darksteel Relic','creature':'Hill Giant','land':'Forest'}.get(kind)
        self.add('own_foil','Lightning Bolt',self.actor,'hand')
        self.add('foe_foil','Fervor',self.foe,'hand')
        if name:
            self.add('foe_chosen',name,self.foe,'hand')
            self.add('own_chosen',name,self.actor,'hand')
        elif kind == 'decline':
            self.add('foe_chosen','Hill Giant',self.foe,'hand')
            self.add('own_chosen','Hill Giant',self.actor,'hand')
        elif kind == 'empty':
            for ref in ('own_foil','foe_foil'):
                name_,seat,zone=self.cards.pop(ref)
                self.zones[seat][zone].remove(ref)
                self.setup=[r for r in self.setup if r[0] != ref]
        self.cast_permanent()
        def choose(player,ref):
            if name:
                self.emit('choose_zone_card',player=player,value=self.id(ref))
            elif kind != 'empty':
                self.emit('choose_optional_zone',player=player,value=-1)
        self.upkeep(self.foe,lambda: choose(self.foe,'foe_chosen'))
        if name:
            self.move('foe_chosen','battlefield')
        self.receipts()
        self.upkeep(self.actor,lambda: choose(self.actor,'own_chosen'))
        if name:
            self.move('own_chosen','battlefield')

    def red_bringer(self):
        self.add('victim','Hill Giant',self.foe,'battlefield')
        if self.mode == 'trample':
            self.add('blocker','Grizzly Bears',self.foe,'battlefield')
        if self.mode == 'rainbow':
            self.cast('source',replace_cost=(0,1,1,1,1,1))
            self.resolve()
            self.move('source','battlefield')
        else:
            self.cast_permanent()
        self.stats('source')
        self.upkeep(self.foe)
        self.combat(self.foe,'victim',damage=3)
        self.receipts()
        def choose():
            if self.mode != 'decline':
                if self.actor == 0:
                    self.emit('choose_trigger','source',player=0)
                self.emit('choose_target','victim',player=self.actor)
        self.upkeep(self.actor,choose)
        if self.mode == 'decline':
            self.prop('victim','tapped',1)
            return
        self.zones[self.foe]['battlefield'].remove('victim')
        self.zones[self.actor]['battlefield'].append('victim')
        self.cards['victim']='Hill Giant',self.actor,'battlefield'
        self.emit('bind_permanent','borrowed',player=self.actor,value=self.rows['Hill Giant']['csvid'],index=-1)
        self.prop('borrowed','tapped',0)
        self.prop('borrowed','power',3)
        self.prop('borrowed','toughness',3)
        self.receipts()
        if self.mode == 'expiry':
            self.combat(self.actor,'borrowed',damage=3)
            self.emit('advance_turn')
            self.zones[self.actor]['battlefield'].remove('victim')
            self.zones[self.foe]['battlefield'].append('victim')
            self.cards['victim']='Hill Giant',self.foe,'battlefield'
            self.receipts()
            self.emit('bind_permanent','victim',player=self.foe,value=self.rows['Hill Giant']['csvid'],index=-1)
        elif self.mode == 'trample':
            self.combat(self.actor,'source',blocker='blocker',damage=3)
            self.move('blocker','graveyard')
            self.prop('source','damage',2)
        else:
            self.combat(self.actor,'borrowed',damage=3)


    def play(self):
        self.emit('turn', player=self.actor)
        self.emit('present_ai_dialogs', value=1)
        for seat in (0, 1):
            self.mana(seat, write=True)
        handlers = {ASCENDANCY: self.ascendancy, TANIWHA: self.taniwha, SUIT: self.suit, AWAKENING: self.awakening}
        handlers.update({REALM:self.realm,TANK:self.think_tank,ASSEMBLY:self.thopter_assembly,
                         ADVISOR:self.advisor,WALL:self.wall,SPRING:self.upkeep_mana,SHIZUKO:self.upkeep_mana,
                         RAVOS:self.ravos,SANCTUARY:self.sanctuary,HEX:self.hex,GLORY:self.alternate_win,
                         WITS:self.alternate_win,BRAIDS:self.braids,RED:self.red_bringer})
        handlers[self.cid]()
        self.receipts()
        self.emit('present_ai_dialogs', value=0)


SEATED = {
    'assert_life', 'assert_mana', 'assert_matching_permanents', 'assert_poison', 'choose_x', 'bind_hand', 'bind_permanent', 'bind_permanent_copy', 'choose_color', 'choose_dialog',
    'choose_number', 'choose_optional_target', 'choose_optional_zone', 'choose_player', 'choose_target',
    'choose_trigger', 'choose_zone', 'choose_zone_card', 'set_mana', 'turn', 'untap_step', 'upkeep_step',
    'assert_shuffle_count',
}
VALUES = {
    'end_combat_step', 'activate', 'assert_card', 'assert_poison', 'choose_x', 'require_activation_mode', 'assert_forced_zone_choices', 'assert_forced_target_choices', 'assert_life',
    'assert_mana', 'assert_matching_permanents', 'assert_offered_legal_card', 'assert_offered_selection_required', 'assert_shuffle_count',
    'assert_stack', 'assert_unused_choices', 'assert_zone', 'assert_zone_card', 'assert_zone_multiplicity',
    'attack', 'bind_hand', 'bind_permanent', 'bind_permanent_copy', 'block', 'can_activate', 'can_target_creature', 'cast',
    'choose_color', 'choose_dialog', 'choose_number', 'choose_optional_zone', 'choose_player', 'choose_zone',
    'choose_zone_card', 'observe_search_filters', 'play_land', 'present_ai_dialogs', 'set_mana',
}
BY_INDEX = {'assert_matching_permanents', 'assert_offered_legal_card', 'assert_zone_card', 'assert_zone_multiplicity', 'bind_hand', 'bind_permanent', 'bind_permanent_copy'}
ZONE_OPS = {'assert_zone', 'assert_zone_card', 'assert_zone_multiplicity'}
GAPS = {
    SPRING: ['Grant retention through a real combat phase edge and lawful spending are observed. Automatic unspent-mana expiry at the end of turn is not claimed by the cleanup driver.'],
    SHIZUKO: ['Both active players receive and spend actual green grants. Automatic unspent-mana expiry at the end of turn is not claimed by the cleanup driver.'],
    ADVISOR: ['The cleanup driver does not dispatch the production maximum hand size query/discard phase. The printed +2 hand limit is pinned but unobserved.'],
    RAVOS: ['The duel fixture has no two-commander deck construction or Partner designation.'],
    SUIT: ['A real planeswalker is present in loaned_walker; the attack attempts target its controller. A planeswalker attack destination is not claimed.'],
    GLORY: ['The host reports actual game loss as loser life -99.'],
    WITS: ['The host reports actual game loss as loser life -99.'],
}



def shaped_steps(rows):
    zones = tuple(ZONE)
    for op, ref, other, prop, player, value, zone, index, color in rows:
        if op == 'assert_counter':
            yield dict(op=op, ref=ref, counter_kind=prop, value=value)
            continue
        step = dict(op=op)
        if ref:
            step['ref'] = ref
        if other:
            step['other'] = other
        if prop:
            step['property'] = prop
        if op in SEATED or op in ZONE_OPS:
            step['player'] = player
        if op in VALUES:
            step['value'] = value
        if op in ZONE_OPS:
            step['zone'] = zones[zone]
        if op in BY_INDEX:
            step['index'] = index
        if op in ('assert_mana', 'set_mana'):
            step['color'] = color
        yield step


def expand(name, csvid, declaration, shape, selected, rows, oracle):
    validate_witnesses(oracle, rows)
    if shape['csvid'] != csvid:
        raise ValueError('upkeep zone source CSVID changed')
    names = {row['csvid']: name for name, row in rows.items() if row['kind'] in ('card', 'token')}
    zones = tuple(ZONE)
    cases = []
    for variant in selected:
        mode, seat = variant.rsplit('_', 1)
        scene = Scene(rows[name], int(seat), mode, rows, oracle)
        scene.play()
        setup = []
        for ref, player, zone, cid, state in scene.setup:
            card = dict(ref=ref, player=player, zone=zones[zone], name=names[cid])
            if state:
                card['state'] = [{1: 'tapped', 32: 'token'}[state]]
            setup.append(card)
        cases.append(dict(name=f'{LABEL}_{csvid}_{variant}', card=name, fixture='empty_main', seed=SEED,
                          setup=setup, steps=list(shaped_steps(scene.steps)),
                          _recipe=dict(family=FAMILY, version=2, variant=variant, params=declaration['params'],
                                       oracle_text=declaration['oracle_text'], untested_components=GAPS.get(csvid, []))))
    return cases
