"""Whole-card spellcast value riders, driven by actual paid announcements."""
import copy
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

from cast_trigger_case_support import CastTriggerBoard
from counted_battlefield_damage_recipes import types

FAMILY = 'spellcast_value_riders'
PREFIX = 'SpellcastValueRidersRecipe'
PROFILE = Path(__file__).with_name('data') / 'spellcast_value_riders_wave9_profiles.json'
ROLES = {1227: 'enchantress', 13264: 'blightcaster', 11245: 'embersmith', 8624: 'plume',
         12984: 'specialist', 9447: 'mauler', 2583: 'reparations', 1458: 'reejerey'}
COMMON = ('own', 'opponent', 'negative', 'countered', 'replay')
EXTRAS = {'enchantress': ('shroud', 'repeated'), 'blightcaster': ('lethal', 'cleanup'),
          'embersmith': ('unfunded', 'target_creature'), 'plume': ('mana', 'different_color', 'repeated'),
          'specialist': ('third', 'first_new_turn', 'unblockable', 'cleanup'),
          'mauler': ('changeling', 'repeated'),
          'reparations': ('player', 'own_noncreature', 'enemy_creature'),
          'reejerey': ('untap', 'lord')}
WITNESSES = {'Seal of Cleansing', 'Darksteel Relic', "Traveler's Amulet", 'Grizzly Bears', 'Suntail Hawk', 'Centaur Courser',
             'Shock', 'Counterspell', 'Boomerang', 'Giant Growth', 'Merfolk of the Pearl Trident',
             'Goblin King', 'Lord of Atlantis', 'Forest', 'Island', 'Mountain', 'Plains'}
VANILLA = {'Darksteel Relic', 'Grizzly Bears', 'Suntail Hawk', 'Centaur Courser', 'Merfolk of the Pearl Trident',
           'Forest', 'Island', 'Mountain', 'Plains'}
DECK = ('Forest', 'Island', 'Mountain', 'Plains', 'Forest', 'Island')
GAPS = ['Independent response to an already stacked triggered ability is outside this pilot; the real parent spell can be countered.',
        'No forced AI strategy or invented optional-trigger priority choice. Independent outer decline where no real menu is exposed remains untested.',
        'Multiplayer and change of control during a pending trigger are outside this two-player pilot.']


@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_text(encoding='utf8'))


def classify(record, csvid=None):
    pin = profiles()['sources'].get(record.get('name'), {})
    card_id = pin.get('registry', {}).get('csvid')
    if (pin.get('oracle') != record or card_id not in ROLES or csvid not in (None, card_id)
            or record.get('layout') != 'normal' or record.get('card_faces')):
        raise ValueError('exact whole pinned spellcast source required')
    from recipes import cost_from_oracle
    return dict(role=ROLES[card_id], csvid=card_id, printed=cost_from_oracle(record))


def variants(params):
    out = [f'{mode}_{seat}' for mode in COMMON + EXTRAS[params['role']] for seat in (0, 1)]
    if params['role'] == 'blightcaster':
        out.append('decline_target_0')
    if params['role'] == 'embersmith':
        out.append('payment_cancel_0')
    return out


def spec(declaration, record):
    shape = classify(record)
    if (declaration.get('family') != FAMILY or declaration.get('version') != 2
            or declaration.get('params') != shape or declaration.get('oracle_text') != record['oracle_text']):
        raise ValueError('whole Oracle and exact spellcast declaration required')
    check_variants(shape, declaration.get('variants'))
    return dict(shape, family=FAMILY)


def check_variants(params, selected):
    if (type(selected) is not list or not selected or len(set(selected)) != len(selected)
            or any(type(v) is not str for v in selected) or set(selected) - set(variants(params))):
        raise ValueError('distinct reviewed spellcast variants required')


def validate_witnesses(oracle, rows):
    pins = profiles()
    unavailable = {r['csvid'] for r in json.loads((PROFILE.parent / 'unimplemented.json').read_text(encoding='utf8'))['cases'].values()}
    if set(pins['witnesses']) != WITNESSES or len(pins['sources']) != len(ROLES):
        raise ValueError('complete source and witness pins required')
    for group in ('sources', 'witnesses'):
        for name, pin in pins[group].items():
            row, record = rows.get(name, {}), oracle.get(name, {})
            if (pin != dict(oracle=record, registry=row) or row.get('kind') != 'card'
                    or row.get('csvid') in unavailable or record.get('layout') != 'normal'
                    or row.get('handler') in (None, 'NULL', '0')
                    or row.get('handler') == 'card_dummy' and name not in VANILLA):
                raise ValueError('changed implemented whole source/witness: ' + name)
            if group == 'sources':
                classify(record, row['csvid'])


class Board(CastTriggerBoard):
    def __init__(self, name, params, mode, owner, rows, oracle):
        self.name, self.role = name, params['role']
        self.life, self.counters, self.temp = [20, 20], {}, {}
        self.active, self.own_casts, self.forced_targets = owner, 0, 0
        super().__init__(name, params, mode, owner, rows, oracle)

    def build(self):
        for seat in (0, 1):
            for i, name in enumerate(DECK):
                self.add(name, f'deck_{seat}_{i}', seat, 'library')
        self.add('Centaur Courser', 'ally', self.owner)
        self.add('Grizzly Bears' if self.role == 'blightcaster' and self.mode == 'lethal' else 'Centaur Courser', 'foe_creature', self.foe,
                 tapped=self.role == 'reejerey' and self.mode == 'untap')
        self.add('Darksteel Relic', 'own_artifact', self.owner)
        if self.role == 'reejerey':
            self.add('Merfolk of the Pearl Trident', 'own_merfolk', self.owner)
        if self.role == 'mauler' and self.mode == 'changeling':
            self.add('Goblin King', 'goblin_lord', self.owner)
            self.add('Lord of Atlantis', 'merfolk_lord', self.owner)
        positive = {'enchantress': 'Seal of Cleansing', 'blightcaster': 'Seal of Cleansing',
                    'embersmith': "Traveler's Amulet", 'plume': 'Grizzly Bears', 'specialist': "Traveler's Amulet",
                    'mauler': "Traveler's Amulet", 'reparations': 'Shock', 'reejerey': 'Merfolk of the Pearl Trident'}[self.role]
        negative = {'enchantress': "Traveler's Amulet", 'blightcaster': "Traveler's Amulet", 'embersmith': 'Grizzly Bears',
                    'plume': 'Suntail Hawk', 'specialist': positive, 'mauler': 'Forest',
                    'reparations': 'Shock', 'reejerey': 'Grizzly Bears'}[self.role]
        caster = self.foe if self.mode == 'opponent' or self.role in ('mauler', 'reparations') and self.mode not in ('own', 'changeling') else self.owner
        if self.role == 'mauler' and self.mode == 'negative':
            caster = self.foe
        if self.role == 'reparations' and self.mode == 'own_noncreature':
            positive = 'Boomerang'
        self.add(negative if self.mode == 'negative' else positive, 'witness', caster, 'hand')
        if self.mode == 'countered':
            self.add('Counterspell', 'counter', 1-caster, 'hand')
        if self.mode in ('repeated', 'third', 'unblockable', 'first_new_turn') or self.role == 'specialist' and self.mode == 'cleanup':
            self.add(positive, 'second', caster, 'hand')
        if self.mode == 'third':
            self.add(positive, 'third', caster, 'hand')
        if self.role == 'enchantress' and self.mode == 'shroud':
            self.add('Giant Growth', 'probe', self.owner, 'hand')
        if self.role == 'plume' and self.mode == 'different_color':
            self.cards['witness']['name'] = 'Suntail Hawk'
            next(c for c in self.setup if c['ref'] == 'witness')['name'] = 'Suntail Hawk'

    def draw(self, seat):
        ref = next(ref for ref, card in self.cards.items() if card['zone'] == 'library' and card['player'] == seat)
        self.cards[ref]['zone'] = 'hand'

    def stats(self, ref):
        card = self.cards[ref]
        record = self.oracle[card['name']]
        p, t = int(record['power']), int(record['toughness'])
        n = self.counters.get(ref, 0)
        dp, dt = self.temp.get(ref, (0, 0))
        if self.role == 'reejerey' and ref != 'source' and card['player'] == self.owner and 'Merfolk' in record['type_line'] and self.cards['source']['zone'] == 'battlefield':
            n += 1
        if self.role == 'mauler' and ref == 'source' and self.mode == 'changeling':
            n += 2
        return p+n+dp, t+n+dt

    def receipts(self):
        self.emit('assert_unused_choices', value=0)
        self.emit('assert_stack', value=0)
        self.emit('refresh')
        self.observe_mana()
        qty = Counter((c['player'], c['zone'], self.rows[c['name']]['csvid']) for c in self.cards.values())
        for who in (0, 1):
            self.emit('assert_life', player=who, value=self.life[who])
            for zone in ('battlefield', 'hand', 'graveyard', 'exile', 'library'):
                self.emit('assert_zone', player=who, zone=zone, value=sum(n for (p, z, _), n in qty.items() if (p, z) == (who, zone)))
            deck = [c['name'] for c in self.cards.values() if c['player'] == who and c['zone'] == 'library']
            for i, name in enumerate(deck):
                self.emit('assert_zone_card', player=who, zone='library', index=i, value=self.rows[name]['csvid'])
        for (who, zone, card_id), count in sorted(qty.items()):
            self.emit('assert_zone_multiplicity', player=who, zone=zone, index=card_id, value=count)
        for ref, card in self.cards.items():
            if card['zone'] != 'battlefield':
                continue
            self.emit('assert_card', ref=ref, property='in_play', value=1)
            self.emit('assert_card', ref=ref, property='tapped', value=int(card['tapped']))
            if 'Creature' in types(self.oracle[card['name']]):
                p, t = self.stats(ref)
                for prop, val in (('power', p), ('toughness', t), ('damage', card['damage']), ('plus1_counters', self.counters.get(ref, 0))):
                    self.emit('assert_card', ref=ref, property=prop, value=val)

    def advance(self):
        for who in (0, 1):
            self.fund(who, [0]*6)
        self.emit('advance_turn')
        self.active = 1-self.active
        self.emit('untap_step', player=self.active)
        self.emit('turn', player=self.active, value=0)
        self.own_casts = 0
        self.temp.clear()
        for card in self.cards.values():
            card['damage'] = 0
            if card['zone'] == 'battlefield' and card['player'] == self.active:
                card['tapped'] = False

    def cleanup(self):
        self.emit('cleanup')
        self.emit('turn', player=self.active, value=0)
        self.temp.clear()
        self.own_casts = 0
        for card in self.cards.values():
            card['damage'] = 0
        self.receipts()

    def source(self):
        self.emit('turn', player=self.owner, value=0)
        for who in (0, 1):
            self.fund(who, [0]*6)
        self.receipts()
        self.cast('source')
        self.emit('assert_card', ref='source', property='color', value=sum(1 << {'B':1,'U':2,'G':3,'R':4,'W':5}[c] for c in self.oracle[self.name]['colors']))
        if self.role == 'plume':
            self.emit('choose_color', player=self.owner, value=3)
        self.emit('resolve')
        self.cards['source']['zone'] = 'battlefield'
        self.own_casts = 1
        self.receipts()

    def target(self, ref):
        if self.role == 'reparations':
            if self.mode == 'player':
                return ('player', self.owner)
            if self.mode == 'own_noncreature':
                return ('card', 'own_artifact')
            return ('card', 'foe_creature' if self.mode in ('own', 'negative', 'enemy_creature') else 'ally')
        return None

    def earns(self, ref):
        card = self.cards[ref]
        record = self.oracle[card['name']]
        own = card['player'] == self.owner
        if self.role in ('enchantress', 'blightcaster'):
            return own and 'Enchantment' in types(record)
        if self.role == 'embersmith':
            return own and 'Artifact' in types(record)
        if self.role == 'plume':
            return 'G' in record['colors']
        if self.role == 'specialist':
            return own and self.own_casts == 2
        if self.role == 'mauler':
            return not own
        if self.role == 'reparations':
            target = self.target(ref)
            return not own and (target == ('player', self.owner) or target == ('card', 'ally'))
        return own and 'Merfolk' in record['type_line']

    def trigger_plan(self, earns):
        wrong_target_probe = self.role == 'reparations' and self.mode == 'own_noncreature'
        if not earns and not wrong_target_probe:
            return
        # These live sources have an actual optional priority response on the
        # human path. Accept that offered source before its inner dialog.
        accepts_live_source = (self.role in ('enchantress', 'plume', 'reparations', 'blightcaster', 'mauler')
                               or self.role == 'embersmith' and self.mode != 'unfunded')
        if self.owner == 0 and accepts_live_source:
            self.emit('choose_trigger_source', ref='source', player=self.owner)
        if self.role == 'reparations':
            # draw_some_cards_if_you_want really asks this independently of
            # the outer trigger. No dialog is fabricated at a pending phase.
            self.emit('choose_dialog', player=self.owner, value=0)
        if self.role == 'blightcaster':
            self.emit('choose_optional_target' if self.mode == 'decline_target' else 'choose_target', ref='foe_creature', player=self.owner)
        elif self.role == 'embersmith' and self.mode not in ('unfunded', 'payment_cancel'):
            if self.mode == 'target_creature':
                self.emit('choose_target', ref='foe_creature', player=self.owner)
            else:
                self.emit('choose_player', player=self.owner, value=self.foe)
        elif self.role == 'embersmith' and self.mode == 'payment_cancel':
            self.emit('choose_cancel_mana', player=self.owner)
        elif self.role == 'reejerey':
            self.emit('choose_target', ref='foe_creature', player=self.owner)
            self.emit('choose_dialog', player=self.owner, value=int(self.mode == 'untap'))

    def reward(self, earns):
        if not earns:
            return
        if self.role in ('enchantress', 'reparations'):
            self.draw(self.owner)
        elif self.role == 'blightcaster' and self.mode != 'decline_target':
            self.temp['foe_creature'] = (-2, -2)
            if self.stats('foe_creature')[1] <= 0:
                self.cards['foe_creature']['zone'] = 'graveyard'
        elif self.role == 'embersmith' and self.mode not in ('unfunded', 'payment_cancel'):
            self.pools[self.owner][0] -= 1
            if self.mode == 'target_creature':
                self.cards['foe_creature']['damage'] += 1
            else:
                self.life[self.foe] -= 1
        elif self.role == 'plume':
            self.life[self.owner] += 1
        elif self.role == 'specialist':
            self.temp['source'] = (2, 0)
        elif self.role == 'mauler':
            self.counters['source'] = self.counters.get('source', 0)+1
        elif self.role == 'reejerey':
            self.cards['foe_creature']['tapped'] = self.mode != 'untap'

    def witness(self, ref='witness', countered=False):
        card = self.cards[ref]
        who, name = card['player'], card['name']
        if name == 'Forest' and self.role == 'mauler' and self.mode == 'negative':
            self.emit('play_land', ref=ref, value=1)
            card['zone'] = 'battlefield'
            self.emit('resolve')
            self.receipts()
            return
        from recipes import cost_from_oracle
        pool = cost_from_oracle(self.oracle[name])
        if self.role == 'embersmith' and self.mode not in ('negative', 'opponent', 'unfunded'):
            # Colorless fee mana is paid automatically and exposes no cancel
            # prompt. Keep the artifact's C1 payment, float G1 for the actual
            # optional generic-payment menu when exercising cancellation.
            pool = list(pool); pool[3 if self.mode == 'payment_cancel' else 0] += 1
        target = self.target(ref)
        if target and target[0] == 'player':
            self.emit('choose_player', player=who, value=target[1])
        self.cast(ref, target=target[1] if target and target[0] == 'card' else None, funding=pool)
        if who == self.owner:
            self.own_casts += 1
        earns = self.earns(ref)
        self.trigger_plan(earns)
        self.emit('announce_spell', ref=ref)
        self.reward(earns)
        # The noncreature target must not trigger Reparations. The deferred
        # legal-source/dialog intents remain unused under correct Oracle;
        # if the native broad target.player predicate offers the source,
        # take that real offer and expose both consumption and absent draw.
        unused = (1 + int(self.owner == 0)) if self.role == 'reparations' and self.mode == 'own_noncreature' else 0
        self.emit('assert_unused_choices', value=unused)
        self.emit('assert_stack', value=1)
        if self.role == 'blightcaster' and self.mode == 'decline_target':
            # This selector's real Cancel declines the optional effect. It
            # does not expose the earlier trigger-announcement target step.
            self.emit('assert_forced_target_choices', value=0)
        if countered:
            self.cast('counter', response=True)
            self.emit('resolve_response')
            self.cards['counter']['zone'] = 'graveyard'
            card['zone'] = 'graveyard'
        else:
            self.emit('resolve')
            if name == 'Shock':
                if target[0] == 'player':
                    self.life[target[1]] -= 2
                else:
                    self.cards[target[1]]['damage'] += 2
                card['zone'] = 'graveyard'
            elif name == 'Boomerang':
                self.cards[target[1]]['zone'] = 'hand'
                card['zone'] = 'graveyard'
            else:
                card['zone'] = 'battlefield'
        self.receipts()

    def combat(self):
        self.emit('begin_attackers')
        self.emit('attack', ref='source', value=1)
        self.cards['source']['tapped'] = True
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        self.emit('block', ref='foe_creature', other='source', value=0)
        self.emit('advance_combat')
        self.emit('assert_card', ref='source', property='blocked', value=0)
        self.emit('combat_damage')
        self.emit('resolve')
        self.emit('end_combat')
        self.life[self.foe] -= self.stats('source')[0]
        self.receipts()


def play(w):
    w.source()
    if w.role == 'enchantress' and w.mode == 'shroud':
        w.emit('can_target_creature', ref='probe', other='source', value=0)
        w.emit('can_target_creature', ref='probe', other='ally', value=1)
    if w.role == 'mauler' and w.mode == 'changeling':
        for subtype in ('Goblin', 'Merfolk', 'Elf'):
            w.emit('assert_matching_permanents', player=w.owner, index=w.rows[w.name]['csvid'], property='subtype_'+subtype, value=1)
    if w.role == 'specialist' and w.mode in ('negative', 'first_new_turn', 'unblockable', 'cleanup'):
        w.advance(); w.advance()
    if w.cards['witness']['player'] != w.active:
        w.advance()
    if w.mode == 'unblockable':
        w.witness()
        w.witness('second')
        w.combat()
        return None
    cut = len(w.steps) if w.mode == 'replay' else None
    w.witness(countered=w.mode == 'countered')
    if w.mode in ('repeated', 'third', 'first_new_turn') or w.role == 'specialist' and w.mode == 'cleanup':
        w.witness('second')
    if w.mode == 'third':
        w.witness('third')
    if w.mode == 'cleanup':
        w.cleanup()
    if w.role == 'plume' and w.mode == 'mana':
        w.emit('can_activate', ref='source', value=1)
        w.emit('activate', ref='source', value=1)
        w.cards['source']['tapped'] = True
        w.pools[w.owner][3] += 1
        w.emit('resolve')
        w.receipts()
    return cut


def expand(name, csvid, declaration, params, selected, rows, oracle):
    from recipes import step
    check_variants(params, selected)
    validate_witnesses(oracle, rows)
    if csvid != params['csvid']:
        raise ValueError('exact spellcast source CSVID required')
    cases = []
    for variant in selected:
        mode, seat = variant.rsplit('_', 1)
        w = Board(name, params, mode, int(seat), rows, oracle)
        cut = play(w)
        steps = w.steps
        if cut is not None:
            suffix = steps[cut:]
            steps = steps[:cut]+[step('capture')]+copy.deepcopy(suffix)+[step('record_state'), step('ai_roundtrip'), step('restore')]+copy.deepcopy(suffix)+[step('assert_recorded_state')]
        cases.append(dict(name=f'{PREFIX}_{csvid}_{variant}', card=name, fixture='empty_main', seed=9007,
                          setup=w.setup, steps=steps, _recipe=dict(family=FAMILY, version=2, variant=variant,
                          params=declaration['params'], oracle_text=declaration['oracle_text'],
                          covered_clauses=oracle[name]['oracle_text'].split('\n'), untested_components=GAPS)))
    return cases


# The calibrated eight-card implementation above remains unchanged. Typed
# additions compose the same real cast/announcement and receipt primitives.
PILOT_IDS = frozenset(ROLES)
_pilot_expand = expand
ROLES.update({9071:'oak',8185:'ancient',9113:'witches',9129:'tauntings',7218:'glimpse',
              8942:'story',678:'druid',9574:'intimidator',10790:'firewalker',10972:'spiritdancer',
              9817:'emblem',2740:'cloud',9616:'nurturer',11330:'painsmith',6931:'angel',2570:'purraj',
              5285:'dryad',11348:'riddle',9678:'smolder',791:'solkanar',13554:'soldier',12846:'tablet',
              6805:'tangleroot',8304:'tyrant',5745:'theory',9047:'veilstone',13361:'witchstalker',
              15199:'ring',15044:'regent',16422:'kambal',18906:'mare',19126:'tuvasa'})
EXTRAS.update({'oak':('forest','kindred'),'ancient':('flying',),'witches':('own_turn','flying','cleanup'),
 'tauntings':('own_turn','repeated'),'glimpse':('expiry','repeated'),'story':('repeated',),
 'druid':('second','third','new_turn'),'intimidator':('combat','cleanup','unfunded'),
 'firewalker':('protection','combat'),'spiritdancer':('attached_elsewhere','repeated','remove_aura'),
 'emblem':('combat','cleanup','unequipped'),'cloud':('unfunded','creature_target'),
 'nurturer':('combat','cleanup','unfunded'),'painsmith':('combat','cleanup'),
 'angel':('combat_untap','protection'),'purraj':('combat','defend'),
 'dryad':('multicolor','colorless'),'riddle':('repeated',),'smolder':('unfunded','self'),
 'solkanar':('swampwalk','no_swamp'),'soldier':('protection','combat'),'tablet':('both','neither'),
 'tangleroot':('spend','repeated'),'tyrant':('flying','own_artifact'),
 'theory':('unfunded',),'veilstone':('protection','cleanup','new_creature'),
 'witchstalker':('black','hexproof','opponent_turn'),'ring':('different_color',),
 'regent':('flying','repeated'),'kambal':('loss_prevention','repeated'),
 'mare':('different_color',),'tuvasa':('repeated','new_turn','remove_enchantment')})
_pilot_variants = variants
def variants(params):
    out = _pilot_variants(params)
    if params['role']=='theory': out.append('payment_cancel_0')
    return out

WITNESSES |= {'Walking Corpse','Raging Goblin','Oakgnarl Warrior','Rootgrapple','Holy Strength',
              'Wall of Stone','Hill Giant','Watchwolf','Ghor-Clan Rampager','Naturalize','Think Twice',
              'Disfigure','Swamp','Terminate','Safe Passage'}
VANILLA |= {'Walking Corpse','Wall of Stone','Hill Giant','Watchwolf','Swamp'}
OPTIONAL_LIVE = {'witches','tauntings','intimidator','firewalker','spiritdancer','cloud','nurturer',
                 'painsmith','angel','riddle','smolder'}
POSITIVE = {'oak':'Oakgnarl Warrior','ancient':'Seal of Cleansing','witches':'Think Twice',
 'tauntings':'Think Twice','glimpse':'Grizzly Bears','story':"Traveler's Amulet",'druid':'Think Twice',
 'intimidator':'Raging Goblin','firewalker':'Raging Goblin','spiritdancer':'Holy Strength',
 'emblem':"Traveler's Amulet",'cloud':'Raging Goblin','nurturer':'Grizzly Bears',
 'painsmith':"Traveler's Amulet",'angel':"Traveler's Amulet",'purraj':'Walking Corpse',
 'dryad':'Raging Goblin','riddle':"Traveler's Amulet",'smolder':'Walking Corpse',
 'solkanar':'Walking Corpse','soldier':'Watchwolf','tablet':'Grizzly Bears','tangleroot':'Grizzly Bears',
 'tyrant':"Traveler's Amulet",'theory':"Traveler's Amulet",'veilstone':"Traveler's Amulet",
 'witchstalker':'Think Twice','ring':'Grizzly Bears','regent':"Traveler's Amulet",'kambal':"Traveler's Amulet",
 'mare':'Grizzly Bears','tuvasa':'Seal of Cleansing'}


class FullBoard(Board):
    def __init__(self,*args):
        self.auras, self.equipped, self.enabled = {}, False, True
        self.instants, self.enchantments = [0,0], [0,0]
        super().__init__(*args)

    def build(self):
        r,m,o,f = self.role,self.mode,self.owner,self.foe
        for p in (0,1):
            # Looting observes a homogeneous hand. The legal discard identity
            # is therefore independent of autonomous AI card preference.
            deck=("Traveler's Amulet",)*len(DECK) if r=='riddle' else DECK
            for i,n in enumerate(deck): self.add(n,f'deck_{p}_{i}',p,'library')
        self.add('Centaur Courser','ally',o)
        blocker = 'Wall of Stone' if r=='painsmith' and m=='combat' else 'Hill Giant' if r=='firewalker' else 'Watchwolf' if r=='soldier' else 'Centaur Courser'
        self.add(blocker,'foe_creature',f)
        self.add("Traveler's Amulet" if r=='oak' and m=='kindred' else 'Darksteel Relic','own_artifact',o)
        self.add('Darksteel Relic','foe_artifact',f)
        caster = f if m=='opponent' or r in ('regent','kambal','soldier','druid') and m in ('countered','replay','second','third','new_turn','repeated','flying','loss_prevention') else o
        if r=='witchstalker' and m not in ('own','hexproof'): caster=f
        positive=POSITIVE[r]
        negative = ('Grizzly Bears' if r in ('ancient','story','spiritdancer','riddle','painsmith','kambal','druid') else
                    'Suntail Hawk' if r in ('ring','mare','tablet') else "Traveler's Amulet")
        if r in ('emblem','angel','tyrant','theory','veilstone','regent'): negative=positive
        if r=='theory' and m=='negative': negative='Forest'
        if r in ('emblem','angel','tyrant','veilstone') and m=='negative': caster=f
        if r=='dryad': negative='Grizzly Bears'
        if r in ('witches','tauntings'): negative=positive
        if r=='oak' and m=='kindred': positive='Rootgrapple'
        if r=='witchstalker' and m=='black': positive='Disfigure'
        if r=='dryad' and m=='multicolor': positive='Watchwolf'
        if r=='dryad' and m in ('negative','colorless'): positive='Grizzly Bears' if m=='negative' else "Traveler's Amulet"
        if r=='tablet' and m=='both': positive='Ghor-Clan Rampager'
        if r in ('tablet','ring','mare') and m in ('neither','different_color'): positive='Suntail Hawk'
        if r=='emblem' and m=='unequipped': pass
        self.add(negative if m=='negative' else positive,'witness',caster,'hand')
        if m=='countered': self.add('Counterspell','counter',1-caster,'hand')
        if m in ('repeated','expiry','new_turn','new_creature'):
            self.add('Grizzly Bears' if m=='new_creature' else positive,'second',caster,'hand')
        if r=='druid' and m in ('second','third','countered','replay','new_turn'):
            self.add('Think Twice','primer',f,'hand')
        if r=='druid' and m=='third': self.add('Think Twice','third',f,'hand')
        if r=='oak' and m=='forest': self.add('Forest','land',o,'hand')
        if r=='solkanar': self.add('Forest' if m=='no_swamp' else 'Swamp','walk_land',f)
        if r in ('firewalker','angel','witchstalker','veilstone'):
            self.add('Shock','probe',f,'hand');self.add('Giant Growth','own_probe',o,'hand')
        if r=='soldier':
            self.add('Terminate','probe',f,'hand');self.add('Giant Growth','own_probe',o,'hand')
        if m in ('remove_aura','remove_enchantment'): self.add('Naturalize','removal',f,'hand')
        if r=='tangleroot' and m=='spend': self.add('Giant Growth','spend',o,'hand')
        if r=='kambal' and m=='loss_prevention':
            self.add('Safe Passage','prevention',f,'hand');self.add('Shock','damage_control',o,'hand')

    def stats(self,ref):
        p,t=super().stats(ref)
        n=sum(target==ref for target in self.auras.values())
        p+=n;t+=2*n
        if self.role=='spiritdancer' and ref=='source': p+=2*n;t+=2*n
        if self.role=='tuvasa' and ref=='source':
            n=sum(c['player']==self.owner and c['zone']=='battlefield' and 'Enchantment' in types(self.oracle[c['name']]) for c in self.cards.values())
            p+=n;t+=n
        return p,t

    def source(self):
        self.emit('turn',player=self.owner,value=0)
        for p in (0,1): self.fund(p,[0]*6)
        self.receipts(); self.cast('source')
        if self.role in ('ring','mare','tablet'):
            self.emit('choose_color',player=self.owner,value=3)
            if self.role=='tablet' and self.owner==0: self.emit('choose_color',player=self.owner,value=4)
        self.emit('resolve');self.cards['source']['zone']='graveyard' if self.role=='glimpse' else 'battlefield'
        self.own_casts=1;self.receipts()

    def advance(self):
        super().advance();self.instants=[0,0];self.enchantments=[0,0]
        if self.role=='glimpse': self.enabled=False

    def cleanup(self):
        super().cleanup();self.instants=[0,0];self.enchantments=[0,0]
        if self.role=='glimpse': self.enabled=False

    def fee(self):
        pool=[0]*6
        if self.mode=='unfunded': return pool
        if self.role in ('intimidator','nurturer','smolder'): pool[0]=1
        elif self.role=='cloud': pool[4]=1
        elif self.role=='purraj': pool[1]=1
        elif self.role=='theory': pool[3 if self.mode=='payment_cancel' else 0]=2
        return pool

    def earns(self,ref):
        c=self.cards[ref]; rec=self.oracle[c['name']]; ts=types(rec);colors=set(rec['colors']);own=c['player']==self.owner;r=self.role
        if r=='oak': return own and 'Treefolk' in rec['type_line']
        if r=='ancient': return own and 'Enchantment' in ts
        if r in ('witches','tauntings'): return own and self.active!=self.owner
        if r=='glimpse': return own and self.enabled and 'Creature' in ts
        if r=='story': return 'Creature' not in ts
        if r=='druid': return not own and 'Instant' in ts and self.instants[c['player']]>1
        if r in ('intimidator','firewalker','cloud'): return 'R' in colors
        if r=='spiritdancer': return own and 'Aura' in rec['type_line']
        if r=='emblem': return own and self.equipped
        if r=='nurturer': return 'G' in colors
        if r in ('painsmith','riddle'): return own and 'Artifact' in ts
        if r in ('angel','tyrant','veilstone','theory'): return own if r!='theory' else True
        if r in ('purraj','smolder','solkanar'): return 'B' in colors
        if r=='dryad': return own and bool(colors&set('WUBR'))
        if r=='soldier': return not own and len(colors)>1
        if r=='tablet': return own and bool(colors&set('GR'))
        if r in ('ring','mare'): return own and 'G' in colors
        if r=='tangleroot': return 'Creature' in ts
        if r=='witchstalker': return not own and self.active==self.owner and bool(colors&set('UB'))
        if r=='regent': return not own
        if r=='kambal': return not own and 'Creature' not in ts
        if r=='tuvasa': return own and 'Enchantment' in ts and self.enchantments[self.owner]==1
        raise ValueError(r)

    def spell_target(self,ref):
        n=self.cards[ref]['name']
        if n=='Holy Strength': return 'ally' if self.mode=='attached_elsewhere' else 'source'
        if n in ('Rootgrapple','Boomerang'): return 'own_artifact'
        if n in ('Disfigure','Shock'): return 'foe_creature'
        if n=='Naturalize': return 'witness'
        if n=='Giant Growth': return 'ally'
        return None

    def trigger_plan(self,earns,ref='witness'):
        if not earns: return
        if self.role in ('intimidator','cloud','nurturer','smolder','theory') and self.mode=='unfunded': return
        if self.owner==0 and self.role in OPTIONAL_LIVE:
            self.emit('choose_trigger_source',ref='source',player=self.owner)
        if self.role=='theory' and self.mode=='payment_cancel':
            self.emit('choose_cancel_mana',player=self.cards[ref]['player'])
        elif self.role in ('witches','intimidator','nurturer'):
            self.emit('choose_target',ref='foe_creature' if self.role!='nurturer' else 'ally',player=self.owner)
        elif self.role=='painsmith': self.emit('choose_target',ref='ally',player=self.owner)
        elif self.role in ('cloud','smolder'):
            if self.mode=='creature_target' and self.role=='cloud': self.emit('choose_target',ref='foe_creature',player=self.owner)
            else: self.emit('choose_player',player=self.owner,value=self.owner if self.mode=='self' else self.foe)
        elif self.role=='tyrant':
            self.emit('choose_target',ref='own_artifact' if self.mode in ('own_artifact','flying') else 'foe_creature',player=self.owner)
        elif self.role=='riddle': self.emit('discard_policy',value=1)

    def reward(self,earns,ref='witness'):
        if not earns: return
        r=self.role;c=self.cards[ref];who=c['player'];rec=self.oracle[c['name']]
        if r in ('glimpse','spiritdancer','tuvasa'): self.draw(self.owner)
        elif r=='story': self.draw(1-who)
        elif r=='riddle':
            self.draw(self.owner)
            candidates=[(self.rows[c['name']]['csvid'],k) for k,c in self.cards.items() if c['player']==self.owner and c['zone']=='hand']
            self.cards[min(candidates)[1]]['zone']='graveyard'
        elif r=='ancient':
            for k,item in self.cards.items():
                if item['player']==self.owner and item['zone']=='battlefield' and 'Creature' in types(self.oracle[item['name']]): self.counters[k]=self.counters.get(k,0)+1
        elif r in ('dryad','witchstalker','regent','purraj'):
            if r!='purraj' or self.mode!='unfunded': self.counters['source']=self.counters.get('source',0)+1
            if r=='regent': self.life[self.owner]+=1
        elif r in ('oak','emblem','nurturer','painsmith','witches'):
            target,delta={'oak':('source',(2,2)),'emblem':('ally',(2,2)),'nurturer':('ally',(1,1)),
                          'painsmith':('ally',(2,0)),'witches':('foe_creature',(-1,-1))}[r]
            if r!='nurturer' or self.mode!='unfunded':
                before=self.temp.get(target,(0,0));self.temp[target]=tuple(x+y for x,y in zip(before,delta))
        elif r in ('tauntings','druid','cloud','smolder','kambal'):
            if r not in ('cloud','smolder') or self.mode!='unfunded':
                if r=='cloud' and self.mode=='creature_target': self.cards['foe_creature']['damage']+=1
                else: self.life[self.owner if self.mode=='self' else self.foe]-={'tauntings':1,'druid':4,'cloud':1,'smolder':1,'kambal':2}[r]
                if r=='kambal': self.life[self.owner]+=2
        elif r in ('firewalker','solkanar','ring','mare','soldier','tablet'):
            self.life[self.owner]+=len(set(rec['colors'])&set('GR')) if r=='tablet' else 1
        elif r=='angel': self.cards['source']['tapped']=False
        elif r=='tangleroot': self.pools[who][3]+=1
        elif r=='tyrant': self.cards['own_artifact' if self.mode in ('own_artifact','flying') else 'foe_creature']['zone']='hand'
        elif r=='theory' and self.mode not in ('unfunded','payment_cancel'): self.draw(who)
        if r in ('intimidator','cloud','nurturer','smolder','purraj','theory') and self.mode not in ('unfunded','payment_cancel'):
            payer=who if r=='theory' else self.owner
            self.pools[payer]=[a-b for a,b in zip(self.pools[payer],self.fee())]

    def resolve_card(self,ref):
        c=self.cards[ref];n=c['name'];who=c['player'];target=self.spell_target(ref)
        if n=='Think Twice': self.draw(who)
        if n=='Rootgrapple': self.cards[target]['zone']='graveyard';self.draw(who)
        if n=='Holy Strength': self.auras[ref]=target
        if n=='Naturalize':
            self.cards[target]['zone']='graveyard';self.auras.pop(target,None)
        if n=='Disfigure':
            dp,dt=self.temp.get(target,(0,0));self.temp[target]=(dp-2,dt-2)
        if n=='Giant Growth':
            dp,dt=self.temp.get(target,(0,0));self.temp[target]=(dp+3,dt+3)
        if n=='Shock' and not (self.role=='kambal' and self.mode=='loss_prevention'):
            self.cards[target]['damage']+=2
        c['zone']='graveyard' if set(types(self.oracle[n]))&{'Instant','Sorcery'} else 'battlefield'

    def witness(self,ref='witness',countered=False):
        from recipes import cost_from_oracle
        c=self.cards[ref];who=c['player'];rec=self.oracle[c['name']];r=self.role
        if 'Land' in types(rec):
            self.emit('play_land',ref=ref,value=1);self.emit('resolve');c['zone']='battlefield';self.receipts();return
        if 'Instant' in types(rec): self.instants[who]+=1
        if 'Enchantment' in types(rec): self.enchantments[who]+=1
        earns=self.earns(ref);fee=self.fee() if earns else [0]*6;payer=who if r=='theory' else self.owner
        pool=cost_from_oracle(rec)
        if payer==who: pool=[a+b for a,b in zip(pool,fee)]
        elif any(fee): self.fund(payer,fee)
        if r=='riddle' and ref=='second':
            # Either identical Amulet may have paid the first discard. Bind
            # the sole actual surviving hand copy before paying for cast2.
            self.emit('bind_hand_copy',ref=ref,player=who,index=0,value=self.rows[c['name']]['csvid'])
        self.cast(ref,target=self.spell_target(ref),funding=pool)
        self.trigger_plan(earns,ref)
        self.emit('announce_spell',ref=ref);self.reward(earns,ref)
        self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=1)
        if countered:
            self.cast('counter',response=True)
            if r=='story': self.draw(1-self.cards['counter']['player'])
            self.emit('resolve_response');self.cards['counter']['zone']='graveyard';c['zone']='graveyard'
        else:
            self.emit('resolve');self.resolve_card(ref)
        self.receipts()

    def equip(self):
        self.fund(self.owner,[2,0,0,0,0,0]);self.emit('choose_target',ref='ally',player=self.owner)
        self.emit('activate',ref='source',value=1);self.emit('assert_choices_consumed');self.pools[self.owner]=[0]*6
        self.emit('resolve');self.equipped=True;self.receipts()

    def fight(self,attacker='source',legal=False,*,first=False,deathtouch=False):
        defender='foe_creature';self.emit('begin_attackers');self.emit('attack',ref=attacker,value=1)
        self.cards[attacker]['tapped']=True;self.emit('finish_attackers');self.emit('begin_blockers')
        self.emit('block',ref=defender,other=attacker,value=int(legal));self.emit('advance_combat')
        self.emit('combat_damage');self.emit('resolve');self.emit('end_combat_step',value=0)
        ap,at=self.stats(attacker);bp,bt=self.stats(defender)
        if legal:
            if first and ap>=bt:
                self.cards[defender]['zone']='graveyard'
            else:
                self.cards[attacker]['damage']+=bp;self.cards[defender]['damage']+=ap
                if bp>=at: self.cards[attacker]['zone']='graveyard'
                if ap>=bt or deathtouch and ap>0: self.cards[defender]['zone']='graveyard'
        else: self.life[self.foe]-=ap
        self.receipts()

    def defend(self):
        if self.active!=self.foe: self.advance()
        self.emit('begin_attackers');self.emit('attack',ref='foe_creature',value=1)
        self.cards['foe_creature']['tapped']=True
        self.emit('finish_attackers');self.emit('begin_blockers')
        self.emit('block',ref='source',other='foe_creature',value=1);self.emit('advance_combat')
        self.emit('combat_damage');self.emit('resolve');self.emit('end_combat_step',value=0)
        ap,at=self.stats('foe_creature');bp,bt=self.stats('source')
        self.cards['source']['damage']+=ap;self.cards['foe_creature']['damage']+=bp
        if ap>=bt: self.cards['source']['zone']='graveyard'
        if bp>=at: self.cards['foe_creature']['zone']='graveyard'
        self.receipts()


def play_full(w):
    r,m=w.role,w.mode;w.source()
    combat = m in ('combat','flying','combat_untap','swampwalk','no_swamp','defend')
    if combat or r=='oak': w.advance();w.advance()
    if r=='emblem' and m!='unequipped': w.equip()
    if r=='angel':
        w.emit('can_target_creature',ref='probe',other='source',value=0)
        w.emit('can_target_creature',ref='own_artifact',other='source',value=0)
        if m=='combat_untap':
            w.fight();w.emit('can_target_creature',ref='probe',other='source',value=1)
            w.emit('can_target_creature',ref='own_artifact',other='source',value=1)
    if r in ('firewalker','soldier','witchstalker'):
        w.emit('can_target_creature',ref='probe',other='source',value=0)
        w.emit('can_target_creature',ref='own_probe',other='source',value=1)
    if r=='veilstone':
        w.emit('can_target_creature',ref='probe',other='ally',value=1)
    if r=='oak' and m=='forest':
        w.emit('play_land',ref='land',value=1);w.emit('resolve');w.cards['land']['zone']='battlefield';w.temp['source']=(2,2);w.receipts();return None
    # Off-turn instants are real casts, with no synthetic pending parent.
    desired=w.cards['witness']['player']
    if r in ('witches','tauntings'): desired=w.owner if m in ('negative','own_turn','flying') else w.foe
    if r=='witchstalker': desired=w.foe if m=='opponent_turn' else w.owner
    if desired!=w.active: w.advance()
    if r=='druid' and 'primer' in w.cards: w.witness('primer')
    if r=='kambal' and m=='loss_prevention':
        w.witness('prevention');w.witness('damage_control')
    cut=len(w.steps) if m=='replay' else None
    w.witness(countered=m=='countered')
    if m=='repeated': w.witness('second')
    if r=='druid' and m=='third': w.witness('third')
    if m in ('expiry','new_turn'):
        w.advance();w.advance();w.witness('second' if 'second' in w.cards else 'witness')
    if r=='veilstone':
        affected=w.cards['witness']['player']==w.owner
        w.emit('can_target_creature',ref='probe',other='ally',value=int(not affected))
        w.emit('can_target_creature',ref='own_probe',other='ally',value=1)
        if m=='new_creature':
            w.witness('second');w.emit('can_target_creature',ref='probe',other='second',value=0)
    if r=='tangleroot' and m=='spend':
        w.emit('choose_target',ref='ally',player=w.owner);w.emit('cast',ref='spend',value=1)
        w.pools[w.owner][3]-=1;w.emit('resolve');w.resolve_card('spend');w.receipts()
    if m in ('remove_aura','remove_enchantment'):
        if w.active!=w.foe: w.advance()
        w.witness('removal')
    if m=='cleanup':
        w.cleanup()
        if r=='veilstone': w.emit('can_target_creature',ref='probe',other='ally',value=1)
    if r=='angel':
        w.emit('can_target_creature',ref='probe',other='source',value=0)
        w.emit('can_target_creature',ref='own_artifact',other='source',value=0)
    if m=='defend': w.defend()
    elif combat and m!='combat_untap':
        if w.active!=w.owner: w.advance()
        attacker='ally' if r in ('intimidator','nurturer','painsmith','emblem') else 'source'
        legal=r in ('nurturer','painsmith','emblem','purraj') or r=='solkanar' and m=='no_swamp'
        w.fight(attacker,legal,first=r=='purraj',deathtouch=r=='painsmith')
    return cut


def expand(name,csvid,declaration,params,selected,rows,oracle):
    if csvid in PILOT_IDS: return _pilot_expand(name,csvid,declaration,params,selected,rows,oracle)
    from recipes import step
    check_variants(params,selected);validate_witnesses(oracle,rows)
    cases=[]
    for variant in selected:
        mode,seat=variant.rsplit('_',1);w=FullBoard(name,params,mode,int(seat),rows,oracle);cut=play_full(w)
        seq=w.steps
        if cut is not None:
            suffix=seq[cut:];seq=seq[:cut]+[step('capture')]+copy.deepcopy(suffix)+[step('record_state'),step('ai_roundtrip'),step('restore')]+copy.deepcopy(suffix)+[step('assert_recorded_state')]
        cases.append(dict(name=f'{PREFIX}_{csvid}_{variant}',card=name,fixture='empty_main',seed=9007,setup=w.setup,steps=seq,
           _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],oracle_text=declaration['oracle_text'],
             covered_clauses=oracle[name]['oracle_text'].split('\n'),untested_components=GAPS+[
               'Optional resolution targeting uses only actual native menus; separate target announcement before the effect is not exposed.',
               'AI automatic entry color selection uses its actual legal choice; Tablet uses green/red, with its automatic second color observed by life receipts.'])))
    return cases
