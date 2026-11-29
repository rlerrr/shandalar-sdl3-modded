"""Oracle-pinned upkeep tokens, hand replacement, and printed source riders."""

from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

from generate_cases import OPS
from recipes import cost_from_oracle

PROFILE = Path(__file__).resolve().parent / "data/upkeep_followup_tokens_and_draw_wave9_profiles.json"

IMPLANT, MIRROR, DREAD, CREATION = 11651, 3296, 15774, 15818
FAMILY, PREFIX, SEED = 'upkeep_followup_tokens_and_draw', 'UpkeepFollowupTokensAndDrawRecipe', 3793
MODES = {
    IMPLANT: ('own','foreign','indestructible','target_bounced'),
    MIRROR: ('destroy_regrow','foreign_token','non_token'),
    DREAD: ('shared','different','multi_type','own_empty','both_empty'),
    CREATION: ('redraw','decline','empty','skulk_large','skulk_equal'),
}
HUMAN_ONLY = {(CREATION,'decline')}
CONTROLS = (
    (IMPLANT,'foreign',0),(IMPLANT,'indestructible',1),
    (MIRROR,'destroy_regrow',0),(MIRROR,'foreign_token',1),
    (DREAD,'shared',0),(DREAD,'multi_type',1),
    (CREATION,'redraw',0),(CREATION,'skulk_large',1),
)
HAND, FIELD, LIBRARY, GRAVE, EXILE = range(5)
ZERO = (0,) * 6
MYR, REFLECTION, SHAPESHIFTER = 'Myr','Reflection','Shapeshifter Token'
TOKEN_ORACLE_NAMES = {SHAPESHIFTER:'Shapeshifter'}
TOKEN_CHARACTERISTICS = {
    MYR:(18792,0,1,1,1,('Myr','Phyrexian')),
    REFLECTION:(18807,32,2,2,0,()),
    SHAPESHIFTER:(18817,0,1,1,0,()),
}
BEARS, GIANT, WURM, STEEL = 'Grizzly Bears','Hill Giant','Craw Wurm','Darksteel Myr'
CHANGELING, CRIB, BOUNCE = 'Amoeboid Changeling','Crib Swap','Unsummon'
FOREST, ISLAND, PLAINS, BONES, THOPTER, SOL = 'Forest','Island','Plains','Bonesplitter','Ornithopter','Sol Ring'
WITNESSES = {*TOKEN_CHARACTERISTICS,BEARS,GIANT,WURM,STEEL,CHANGELING,CRIB,BOUNCE,
             FOREST,ISLAND,PLAINS,BONES,THOPTER,SOL}


def label(csvid,mode,owner):
    return f'{PREFIX}_{csvid}_{mode}_{owner}'


class Board:
    def __init__(self,row,mode,owner,rows,oracle):
        self.id,self.name = row['csvid'],row['name']
        self.mode,self.owner,self.foe,self.active = mode,owner,1-owner,owner
        self.rows,self.oracle = rows,oracle
        self.setup,self.steps,self.cards = [],[],{}
        self.life,self.deck = [20,20],[[],[]]
        self.add('source',self.name,owner,HAND)
        self.witnesses()

    def add(self,ref,name,seat,zone):
        assert ref not in self.cards
        self.setup.append((ref,seat,zone,self.rows[name]['csvid'],0))
        self.cards[ref] = [name,seat,zone]
        if zone==LIBRARY:
            self.deck[seat].append(ref)

    def witnesses(self):
        p,q,m = self.owner,self.foe,self.mode
        if self.id==IMPLANT:
            target = STEEL if m=='indestructible' else BEARS
            self.add('enchanted',target,p if m=='own' else q,FIELD)
            self.add('untouched',GIANT,q if m=='own' else p,FIELD)
            if m=='target_bounced':
                self.add('bounce',BOUNCE,q,HAND)
        elif self.id==MIRROR:
            self.add('foe_creature',CHANGELING if m=='non_token' else BEARS,q,FIELD)
            if m=='foreign_token':
                self.add('crib',CRIB,q,HAND)
        elif self.id==DREAD:
            cards = {
                'shared':(BEARS,GIANT), 'different':(BEARS,FOREST),
                'multi_type':(THOPTER,SOL), 'own_empty':(None,GIANT), 'both_empty':(None,None),
            }[m]
            for ref,seat,name in zip(('own_card','foe_card'),(p,q),cards):
                if name:
                    self.add(ref,name,seat,HAND)
            self.add('own_top',ISLAND,p,LIBRARY)
            self.add('foe_top',PLAINS,q,LIBRARY)
        else:
            if m in ('redraw','decline'):
                self.add('old_0',FOREST,p,HAND)
                self.add('old_1',BONES,p,HAND)
            self.add('kept_by_foe',GIANT,q,HAND)
            for i,name in enumerate((ISLAND,BEARS,PLAINS)):
                self.add(f'next_{i}',name,p,LIBRARY)
            self.add('foe_top',FOREST,q,LIBRARY)
            if m.startswith('skulk'):
                self.add('blocker',WURM if m=='skulk_large' else GIANT,q,FIELD)

    def emit(self,op,ref='',other='',prop='',*,player=0,value=0,zone=0,index=0,color=0):
        assert op in OPS
        self.steps.append((op,ref,other,prop,player,value,zone,index,color))

    def at(self,ref,prop,value):
        self.emit('assert_card',ref,prop=prop,value=value)

    def pool(self,op,player,amounts=ZERO):
        for color,value in enumerate(amounts):
            self.emit(op,player=player,value=value,color=color)

    def settle(self):
        self.emit('resolve')
        self.emit('refresh')
        self.emit('assert_unused_choices')
        self.emit('assert_stack')

    def move(self,ref,destination):
        _,seat,zone = self.cards[ref]
        if zone==LIBRARY:
            self.deck[seat].remove(ref)
        self.cards[ref][2]=destination

    def state(self):
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p])
            self.pool('assert_mana',p)
            for z in range(5):
                counts = Counter(name for name,seat,zone in self.cards.values() if seat==p and zone==z)
                self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for name,count in sorted(counts.items()):
                    self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[name]['csvid'],value=count)
            for index,ref in enumerate(self.deck[p]):
                self.emit('assert_zone_card',player=p,zone=LIBRARY,index=index,value=self.rows[self.cards[ref][0]]['csvid'])

    def cast(self,ref,target=None):
        name,p,z = self.cards[ref]
        assert z==HAND
        self.pool('set_mana',p,cost_from_oracle(self.oracle[name]))
        self.emit('refresh')
        if target:
            self.emit('choose_target',target,player=p)
        self.emit('cast',ref,value=1)
        self.emit('assert_stack',value=1)
        self.emit('assert_unused_choices')
        self.pool('assert_mana',p)
        self.settle()
        types = self.oracle[name]['type_line'].partition(' — ')[0].split()
        self.move(ref,GRAVE if {'Instant','Sorcery'} & set(types) else FIELD)

    def upkeep(self,seat,choices=None):
        assert seat==1-self.active
        self.emit('advance_turn')
        self.emit('untap_step',player=seat)
        if choices:
            choices()
        self.emit('upkeep_step',player=seat)
        self.settle()
        self.emit('turn',player=seat)
        self.active=seat

    def own_upkeep(self,choices=None):
        self.upkeep(self.foe)
        self.state()
        self.upkeep(self.owner,choices)

    def add_token(self,ref,name,seat,*,bind=False):
        cid,color,power,toughness,artifact,subtypes = TOKEN_CHARACTERISTICS[name]
        assert self.rows[name]['csvid']==cid and ref not in self.cards
        self.cards[ref]=[name,seat,FIELD]
        traits = [('token',1),('color',color),('artifact',artifact),('power',power),('toughness',toughness)]
        traits += [('subtype_'+kind,1) for kind in subtypes]
        for prop,value in traits:
            self.emit('assert_matching_permanents',prop=prop,player=seat,index=cid,value=value)
        if bind:
            self.emit('bind_permanent_copy',ref,player=seat,value=cid)

    def activate_mirror(self,target):
        self.emit('can_activate','source',value=1)
        self.emit('choose_target',target,player=self.owner)
        self.emit('activate','source',value=1)
        self.emit('assert_stack',value=1)
        self.settle()

    def implant(self):
        p,m = self.owner,self.mode
        self.at('enchanted','in_play',1)
        if m=='target_bounced':
            self.cast('bounce','enchanted')
            self.move('enchanted',HAND)
            self.move('source',GRAVE)
            self.state()
        self.own_upkeep()
        if m!='target_bounced':
            self.move('enchanted',GRAVE)
            self.move('source',GRAVE)
            self.add_token('myr',MYR,p)
        self.at('untouched','in_play',1)
        self.state()
        self.own_upkeep()
        self.state()

    def mirror(self):
        p,q,m = self.owner,self.foe,self.mode
        if m!='non_token':
            self.emit('can_activate','source',value=0)
        if m=='foreign_token':
            self.cast('crib','foe_creature')
            self.move('foe_creature',EXILE)
            self.add_token('reflected_changeling',SHAPESHIFTER,q,bind=True)
        self.own_upkeep()
        if m=='foreign_token':
            self.state()
            self.activate_mirror('reflected_changeling')
            self.cards.pop('reflected_changeling')
            self.own_upkeep()
        self.add_token('reflection',REFLECTION,p,bind=True)
        self.state()
        if m=='non_token':
            self.activate_mirror('foe_creature')
            self.move('foe_creature',GRAVE)
        self.own_upkeep()
        self.state()
        if m=='destroy_regrow':
            self.activate_mirror('reflection')
            self.cards.pop('reflection')
            self.state()
            self.own_upkeep()
            self.add_token('reflection',REFLECTION,p,bind=True)
            self.state()

    def dread(self):
        p,q,m = self.owner,self.foe,self.mode
        def discards():
            for ref in ('own_card','foe_card'):
                if ref in self.cards:
                    name,seat,_ = self.cards[ref]
                    self.emit('choose_zone_card',player=seat,value=self.rows[name]['csvid'])
        self.own_upkeep(discards)
        for ref in ('own_card','foe_card'):
            if ref in self.cards:
                self.move(ref,GRAVE)
        self.life[q]-=3*int(m in ('shared','multi_type'))
        self.state()

    def creation(self):
        p,q,m = self.owner,self.foe,self.mode
        def decide():
            if m=='decline':
                return
            if p==0:
                self.emit('choose_trigger_source','source',player=p)
                if m=='redraw':
                    self.emit('discard_policy',value=1)
            elif m=='redraw':
                for _ in range(2):
                    self.emit('choose_dialog',player=p)
        self.own_upkeep(decide)
        if m=='redraw':
            if p==0:
                self.emit('assert_discard_choices',value=2)
                self.emit('discard_policy')
            self.move('old_0',GRAVE)
            self.move('old_1',GRAVE)
            for ref in self.deck[p][:2]:
                self.move(ref,HAND)
        self.state()
        if m.startswith('skulk'):
            equal = m=='skulk_equal'
            self.emit('begin_attackers')
            self.emit('attack','source',value=1)
            self.emit('finish_attackers')
            self.settle()
            self.emit('begin_blockers')
            self.emit('block','blocker','source',value=int(equal))
            self.emit('advance_combat')
            self.at('source','blocked',int(equal))
            self.emit('combat_damage')
            self.settle()
            self.emit('end_combat')
            if equal:
                self.move('source',GRAVE)
                self.move('blocker',GRAVE)
            else:
                self.life[q]-=3
                self.at('blocker','damage',0)
            self.state()

    def run(self):
        self.emit('turn',player=self.owner)
        self.pool('set_mana',self.foe)
        self.cast('source','enchanted' if self.id==IMPLANT else None)
        self.at('source','in_play',1)
        self.state()
        if self.id==CREATION:
            self.at('source','power',3)
            self.at('source','toughness',3)
        {IMPLANT:self.implant,MIRROR:self.mirror,DREAD:self.dread,CREATION:self.creation}[self.id]()


TETRAVUS, FORCE, RITE, NETWORK, JOURNAL = 534,3323,15536,15234,15981
PRODUCTION, EGG, DRYAD, PADEEM, MAJESTY = 16749,17718,18312,16471,18896
FOLLOW_MODES = {
    TETRAVUS: ('release_dock','manual_partial','source_flying','token_flying','token_restrict'),
    FORCE: ('both_upkeeps','removed'),
    RITE: ('opponent_denied','own_trample'),
    NETWORK: ('no_artifact','foreign_artifact','draw_once','blocked'),
    JOURNAL: ('clue_draw','three_clues','two_clues'),
    PRODUCTION: ('copy','foreign_illegal','seventh','victory'),
    EGG: ('hatch','miss'),
    DRYAD: ('nine','ten','retain_blessing'),
    PADEEM: ('higher','tie','lower','no_artifact','own_hexproof'),
    MAJESTY: ('three','four','opponent_four'),
}
ALL_MODES = MODES | FOLLOW_MODES
TETRAVITE, SAPROLING, RAGER, FLYING_TOKEN, CLUE, GIANT_BIRD = (
    'Tetravite','Saproling','Lightning Rager','Thopter','Clue','Giant Bird')
FOLLOW_TOKENS = {
    TETRAVITE:(891,0,1,1,1,()), SAPROLING:(18813,8,1,1,0,('Saproling',)),
    RAGER:(18782,16,5,1,0,('Elemental',)), FLYING_TOKEN:(18837,0,1,1,1,('Thopter',)),
    CLUE:(18711,0,0,0,1,('Clue',)), GIANT_BIRD:(17901,16,4,4,0,()),
}
FLIGHT, CUTTHROAT, DISENCHANT, INGOT = 'Flight','Zulaport Cutthroat','Disenchant','Darksteel Ingot'
ANGEL, ELEMENTAL = 'Serra Angel','Air Elemental'
LIFELESS = {TETRAVITE,GIANT_BIRD}
WITNESSES |= {*FOLLOW_TOKENS,FLIGHT,CUTTHROAT,DISENCHANT,INGOT,ANGEL,ELEMENTAL}


def xorshift(value):
    value ^= (value << 13) & 0xffffffff
    value ^= value >> 17
    return value ^ ((value << 5) & 0xffffffff)


def die_seed(outcome):
    # The fresh Egg setup has no versioned card images or random choices before the actual d6 call.
    for seed in range(1,1000):
        if ((xorshift(seed)&0x7fffffff)%6+1)==outcome:
            return seed
    raise ValueError('bounded seed search failed')


class FollowBoard(Board):
    def __init__(self,row,mode,owner,rows,oracle):
        super().__init__(row,mode,owner,rows,oracle)
        self.case_seed = die_seed(6 if mode=='hatch' else 2) if self.id==EGG else SEED
        self.shuffled = False

    def witnesses(self):
        p,q,m = self.owner,self.foe,self.mode
        if self.id==TETRAVUS:
            if m in ('source_flying','token_flying'):
                self.add('wall',WURM,q,FIELD)
            elif m=='release_dock':
                self.add('death_witness',CUTTHROAT,p,FIELD)
            elif m=='token_restrict':
                self.add('remove',BOUNCE,q,HAND)
                self.add('aura',FLIGHT,p,HAND)
        elif self.id==FORCE:
            if m=='removed':
                self.add('remove',BOUNCE,q,HAND)
        elif self.id==RITE:
            self.add('wall',BEARS,q,FIELD)
        elif self.id==NETWORK:
            if m!='no_artifact':
                self.add('artifact',BONES,q if m=='foreign_artifact' else p,FIELD)
            for i,name in enumerate((FOREST,ISLAND,PLAINS)):
                self.add(f'top_{i}',name,p,LIBRARY)
            if m=='blocked':
                self.add('blocker',ANGEL,q,FIELD)
        elif self.id==JOURNAL:
            self.add('chosen',BEARS,p,LIBRARY)
            self.add('second',FOREST,p,LIBRARY)
            self.add('third',ISLAND,p,LIBRARY)
        elif self.id==PRODUCTION:
            self.add('artifact',BONES,q if m=='foreign_illegal' else p,FIELD)
            copies = 6 if m=='victory' else 5 if m=='seventh' else 0
            for i in range(copies):
                self.add(f'existing_{i}',BONES,p,FIELD)
        elif self.id==EGG:
            pass
        elif self.id==DRYAD:
            lands = 7 if m=='nine' else 9
            for i in range(lands):
                self.add(f'land_{i}',FOREST,p,FIELD)
            if m=='retain_blessing':
                self.add('remove',BOUNCE,q,HAND)
        elif self.id==PADEEM:
            if m!='no_artifact':
                self.add('own_artifact',INGOT if m=='higher' else BONES,p,FIELD)
                if m!='own_hexproof':
                    self.add('foe_artifact',INGOT if m=='lower' else BONES,q,FIELD)
            self.add('top',FOREST,p,LIBRARY)
            self.add('second',ISLAND,p,LIBRARY)
            if m=='own_hexproof':
                self.add('targeting',DISENCHANT,q,HAND)
        elif self.id==MAJESTY:
            self.add('witness',ELEMENTAL if m!='three' else GIANT,q if m=='opponent_four' else p,FIELD)
            self.add('top',FOREST,p,LIBRARY)
            self.add('second',ISLAND,p,LIBRARY)

    def cast(self,ref,target=None,*,fee=None,choices=None):
        if fee is None and choices is None:
            super().cast(ref,target)
            return
        name,p,z = self.cards[ref]
        assert z==HAND
        self.pool('set_mana',p,cost_from_oracle(self.oracle[name]) if fee is None else fee)
        self.emit('refresh')
        if target:
            self.emit('choose_target',target,player=p)
        self.emit('cast',ref,value=1)
        self.emit('assert_stack',value=1)
        self.pool('assert_mana',p)
        if choices:
            choices()
        self.settle()
        types = set(self.oracle[name]['type_line'].partition(' — ')[0].split())
        self.move(ref,GRAVE if {'Instant','Sorcery'} & types else FIELD)

    def bind_token(self,name,ref,*,player=None,index=0):
        p = self.owner if player is None else player
        cid = self.rows[name]['csvid']
        self.emit('bind_permanent_copy',ref,player=p,index=index,value=cid)
        assert ref not in self.cards
        self.cards[ref]=[name,p,FIELD]

    def facts(self,name,qty,*,power=None,toughness=None,player=None):
        p = self.owner if player is None else player
        cid,color,printed_p,printed_t,artifact,subtypes = FOLLOW_TOKENS[name]
        self.emit('assert_zone_multiplicity',player=p,zone=FIELD,index=cid,value=qty)
        if not qty:
            return
        power = printed_p if power is None else power
        toughness = printed_t if toughness is None else toughness
        observations = [('token',1),('color',color),('artifact',artifact)]
        if name!=CLUE:
            observations += [('power',power),('toughness',toughness)]
        observations += [('subtype_'+kind,1) for kind in subtypes]
        for prop,value in observations:
            self.emit('assert_matching_permanents',prop=prop,player=p,index=cid,value=value)

    def stat(self,ref,power,toughness=None):
        self.at(ref,'power',power)
        self.at(ref,'toughness',power if toughness is None else toughness)

    def state(self):
        start = len(self.steps)
        super().state()
        if self.shuffled:
            self.steps[start:] = [s for s in self.steps[start:]
                                  if s[0]!='assert_zone_card' or s[4]!=self.owner]

    def cycle(self,choices=None):
        self.upkeep(self.foe)
        self.state()
        self.upkeep(self.owner,choices)

    def finish_combat(self,attackers,*,block=None,legal=True,hit=0):
        self.emit('begin_attackers')
        for ref in attackers:
            self.emit('attack',ref,value=1)
        self.emit('finish_attackers')
        self.settle()
        self.emit('begin_blockers')
        if block:
            self.emit('block',block,attackers[0],value=int(legal))
        self.emit('advance_combat')
        self.settle()
        if block:
            self.at(attackers[0],'blocked',int(legal))
        self.emit('combat_damage')
        self.settle()
        self.emit('end_combat')
        self.life[1-self.active]-=hit

    def tetravus(self):
        p,q,m = self.owner,self.foe,self.mode
        self.at('source','plus1_counters',3)
        self.stat('source',4)
        def release():
            if p==0:
                self.emit('choose_trigger_source','source',player=p)
            if m=='source_flying':
                self.emit('choose_dialog',player=p,value=2)
            elif m=='manual_partial':
                self.emit('choose_dialog',player=p,value=1)
                self.emit('choose_number',player=p,value=1)
                self.emit('choose_dialog',player=p,value=2)
            else:
                self.emit('choose_dialog',player=p,value=0)
                self.emit('choose_dialog',player=p,value=2)
        self.cycle(release)
        number = 0 if m=='source_flying' else 1 if m=='manual_partial' else 3
        self.at('source','plus1_counters',3-number)
        self.stat('source',4-number)
        for i in range(number):
            self.bind_token(TETRAVITE,f'token_{i}',index=i)
        self.facts(TETRAVITE,number)
        self.state()
        if m=='release_dock':
            def dock():
                if p==0:
                    self.emit('choose_trigger_source','source',player=p)
                self.emit('choose_dialog',player=p,value=0)
            self.cycle(dock)
            for i in range(number):
                self.cards.pop(f'token_{i}')
            self.at('source','plus1_counters',3)
            self.stat('source',4)
            self.state()
        elif m=='token_restrict':
            self.cast('remove','source')
            self.move('source',HAND)
            self.pool('set_mana',p,cost_from_oracle(self.oracle[FLIGHT]))
            self.emit('refresh')
            self.emit('can_cast','aura',value=0)
            self.pool('assert_mana',p,cost_from_oracle(self.oracle[FLIGHT]))
        elif m in ('source_flying','token_flying'):
            if m=='token_flying':
                # Tokens created at upkeep need a later own turn to attack.
                def leave_tokens():
                    if p==0:
                        self.emit('choose_trigger_source','source',player=p)
                    self.emit('choose_dialog',player=p,value=2)
                self.cycle(leave_tokens)
            attacker = 'source' if m=='source_flying' else 'token_0'
            power = 4 if m=='source_flying' else 1
            self.finish_combat((attacker,),block='wall',legal=False,hit=power)
            self.state()

    def force(self):
        self.upkeep(self.foe)
        self.bind_token(SAPROLING,'token_0')
        self.facts(SAPROLING,1)
        self.state()
        if self.mode=='removed':
            self.cast('remove','source')
            self.move('source',HAND)
        self.upkeep(self.owner)
        if self.mode!='removed':
            self.bind_token(SAPROLING,'token_1',index=1)
        self.facts(SAPROLING,1+int(self.mode!='removed'))
        self.state()

    def rite(self):
        p,q,m = self.owner,self.foe,self.mode
        self.upkeep(q)
        self.bind_token(RAGER,'enemy_rager',player=q)
        self.facts(RAGER,1,player=q)
        self.emit('begin_attackers')
        self.emit('attack','enemy_rager',value=0)
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        self.emit('advance_combat')
        self.emit('combat_damage')
        self.settle()
        self.emit('end_combat')
        self.emit('cleanup')
        self.settle()
        self.cards.pop('enemy_rager')
        self.state()
        self.upkeep(p)
        self.bind_token(RAGER,'own_rager')
        self.facts(RAGER,1)
        if m=='own_trample':
            self.finish_combat(('own_rager',),block='wall',hit=3)
            self.move('wall',GRAVE)
            self.cards.pop('own_rager')
        self.state()

    def network(self):
        p,m = self.owner,self.mode
        self.cycle()
        eligible = m not in ('no_artifact','foreign_artifact')
        self.facts(FLYING_TOKEN,int(eligible))
        if not eligible:
            self.state()
            return
        self.bind_token(FLYING_TOKEN,'token_0')
        self.state()
        self.cycle()
        self.bind_token(FLYING_TOKEN,'token_1',index=1)
        self.facts(FLYING_TOKEN,2)
        self.state()
        if m=='draw_once':
            self.cycle()
            self.bind_token(FLYING_TOKEN,'token_2',index=2)
            self.facts(FLYING_TOKEN,3)
            self.finish_combat(('token_0','token_1'),hit=2)
            self.move('top_0',HAND)
        else:
            self.finish_combat(('token_0',),block='blocker')
            self.cards.pop('token_0')
            self.at('blocker','damage',1)
        self.state()

    def journal(self):
        p,m = self.owner,self.mode
        count = 3 if m=='three_clues' else 2 if m=='two_clues' else 1
        for i in range(count):
            self.cycle()
            self.bind_token(CLUE,f'clue_{i}',index=i)
            self.facts(CLUE,i+1)
            self.state()
        if m=='two_clues':
            self.emit('can_activate','source',value=0)
        elif m=='clue_draw':
            self.emit('capture')
            replay_start = len(self.steps)
            self.pool('set_mana',p,(2,0,0,0,0,0))
            self.emit('refresh')
            self.emit('can_activate','clue_0',value=1)
            self.emit('activate','clue_0',value=1)
            self.emit('assert_stack',value=1)
            self.pool('assert_mana',p)
            self.settle()
            self.cards.pop('clue_0')
            self.move('chosen',HAND)
            self.state()
            replay = self.steps[replay_start:]
            self.emit('record_state')
            self.emit('ai_roundtrip')
            self.emit('restore')
            self.steps.extend(replay)
            self.emit('assert_recorded_state')
        else:
            self.emit('can_activate','source',value=1)
            if p==0:
                for i in range(3):
                    self.emit('choose_target',f'clue_{i}',player=p)
            self.emit('activate','source',value=1)
            self.emit('assert_stack',value=1)
            for i in range(3):
                self.cards.pop(f'clue_{i}')
            self.at('source','tapped',1)
            self.emit('choose_zone_card',player=p,value=self.rows[BEARS]['csvid'])
            self.settle()
            self.move('chosen',HAND)
            self.emit('assert_shuffle_count',player=p,value=1)
            self.shuffled=True
        self.state()

    def production(self):
        p,q,m = self.owner,self.foe,self.mode
        if m=='foreign_illegal':
            self.pool('set_mana',p,cost_from_oracle(self.oracle[self.name]))
            self.emit('refresh')
            self.emit('can_cast','source',value=0)
            self.pool('assert_mana',p,cost_from_oracle(self.oracle[self.name]))
            return
        self.cycle()
        quantity = 1+int(m=='seventh')*5+int(m=='victory')*6
        self.bind_token(BONES,'copy',index=quantity)
        self.emit('assert_zone_multiplicity',player=p,zone=FIELD,index=self.rows[BONES]['csvid'],value=quantity+1)
        # Only the last copy has a new token flag. The original has ordinary printed artifact identity.
        if m=='victory':
            self.life[q]=-99
        self.state()

    def egg(self):
        p,m = self.owner,self.mode
        self.upkeep(self.foe)
        self.state()
        self.upkeep(p)
        if m=='hatch':
            self.move('source',GRAVE)
            self.bind_token(GIANT_BIRD,'hatchling')
            self.facts(GIANT_BIRD,1)
        else:
            self.at('source','in_play',1)
            self.facts(GIANT_BIRD,0)
        self.state()

    def dryad(self):
        p,m = self.owner,self.mode
        high = m!='nine'
        self.upkeep(self.foe)
        self.bind_token(SAPROLING,'token_0')
        self.facts(SAPROLING,1,power=3 if high else 1,toughness=3 if high else 1)
        self.state()
        self.upkeep(p)
        self.bind_token(SAPROLING,'token_1',index=1)
        self.facts(SAPROLING,2,power=3,toughness=3)
        self.state()
        if m=='retain_blessing':
            self.cast('remove','source')
            self.move('source',HAND)
            self.facts(SAPROLING,2)
            self.state()
            self.emit('bind_hand_copy','source',player=p,value=self.id,index=0)
            self.cast('source')
            self.facts(SAPROLING,2,power=3,toughness=3)
            self.state()

    def padeem(self):
        p,m = self.owner,self.mode
        if m=='own_hexproof':
            self.pool('set_mana',self.foe,cost_from_oracle(self.oracle[DISENCHANT]))
            self.emit('refresh')
            self.emit('can_cast','targeting',value=0)
            self.pool('assert_mana',self.foe,cost_from_oracle(self.oracle[DISENCHANT]))
            self.pool('set_mana',self.foe)
            self.emit('refresh')
        self.cycle()
        if m in ('higher','tie','own_hexproof'):
            self.move('top',HAND)
        self.state()

    def majesty(self):
        self.cycle()
        if self.mode=='four':
            self.move('top',HAND)
        self.state()

    def run(self):
        self.emit('turn',player=self.owner)
        self.pool('set_mana',self.foe)
        if self.id==PRODUCTION and self.mode=='foreign_illegal':
            self.production()
            return
        self.cast('source','artifact' if self.id==PRODUCTION else None)
        self.at('source','in_play',1)
        self.state()
        {
            TETRAVUS:self.tetravus,FORCE:self.force,RITE:self.rite,NETWORK:self.network,
            JOURNAL:self.journal,PRODUCTION:self.production,EGG:self.egg,DRYAD:self.dryad,
            PADEEM:self.padeem,MAJESTY:self.majesty,
        }[self.id]()


GAPS = {
    MIRROR: ['The Reflection subtype has no direct typed getter. Real changeling tokens and nontoken counterparts exercise the restriction.'],
    TETRAVUS: ['Release and docking follow the production ordered menu. Simultaneous reordering of the two independent Oracle triggers is unexposed. Tetravite has no standalone Oracle record in the pinned file.'],
    RITE: ['This two-player fixture has one opposing controller and tests both current players.'],
    PRODUCTION: ['The established native win signal sets the losing player’s life to -99. Ordinary copying and the seven-artifact negative are checked independently.'],
    EGG: ['Giant Bird has no standalone Oracle record in the pinned file. Token expectations come from the full Chicken Egg record. Seat-1 network dice provenance requires native calibration.'],
}



ZONES = ('hand','battlefield','library','graveyard','exile')
ZONE_OPS = {'assert_zone','assert_zone_multiplicity','assert_zone_card'}
INDEXED = {'assert_zone_multiplicity','assert_matching_permanents','bind_permanent_copy','assert_zone_card','bind_hand_copy'}
SEATED = ZONE_OPS | INDEXED | {
    'set_mana','assert_mana','assert_life','turn','untap_step','upkeep_step','choose_trigger_source',
    'choose_cancel_target','choose_target','choose_player','choose_dialog','choose_zone_card','choose_number','discard_policy','assert_shuffle_count',
}
VALUED = ZONE_OPS | INDEXED | {
    'set_mana','assert_mana','assert_life','turn','assert_stack','assert_card','assert_unused_choices','cast',
    'can_activate','activate','attack','block','can_finish_attackers','play_land','choose_player','choose_dialog',
    'choose_zone_card','choose_number','discard_policy','assert_discard_choices','assert_shuffle_count','can_cast',
}


def operation(row):
    op,ref,other,prop,player,value,zone,index,color = row
    step = dict(op=op)
    if ref:
        step['ref'] = ref
    if other:
        step['other'] = other
    if prop:
        step['property'] = prop
    if op in SEATED:
        step['player'] = player
    if op in VALUED:
        step['value'] = value
    if op in ZONE_OPS:
        step['zone'] = ZONES[zone]
    if op in INDEXED:
        step['index'] = index
    if op in ('set_mana','assert_mana'):
        step['color'] = color
    return step


@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())


def exact(actual,pinned):
    return json.dumps(actual,sort_keys=True,ensure_ascii=False)==json.dumps(pinned,sort_keys=True,ensure_ascii=False)


def classify(record,csvid):
    pin = profiles()['sources'].get(record.get('name'))
    if (not pin or not exact(record,pin['oracle']) or csvid not in ALL_MODES
            or pin['registry']['csvid']!=csvid or record.get('layout')!='normal'
            or record.get('selected_face') or record.get('card_faces')):
        raise ValueError('whole pinned normal upkeep follow-up primary required')
    return dict(csvid=csvid,mana_cost=record['mana_cost'])


def variants(shape):
    csvid = shape['csvid']
    return [f'{mode}_{seat}' for mode in ALL_MODES[csvid]
            for seat in ((0,) if (csvid,mode) in HUMAN_ONLY else (0,1))]


def validate_variants(shape,selected):
    if (type(selected) is not list or not selected or any(type(mode) is not str for mode in selected)
            or len(set(selected))!=len(selected) or set(selected)-set(variants(shape))):
        raise ValueError('distinct supported upkeep follow-up variants required')


def spec(declaration,record):
    pin = profiles()['sources'].get(record.get('name'))
    if not pin:
        raise ValueError('pinned upkeep follow-up primary required')
    shape = classify(record,pin['registry']['csvid'])
    if (declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int
            or declaration['version']!=2 or declaration.get('oracle_text')!=record['oracle_text']
            or not exact(declaration.get('params'),shape)):
        raise ValueError('exact declared upkeep follow-up parameters required')
    validate_variants(shape,declaration.get('variants'))
    return dict(shape,family=FAMILY)


def validate_witnesses(oracle,rows):
    pinned = profiles()
    if (set(pinned)!={'sources','witnesses'} or set(pinned['witnesses'])!=WITNESSES
            or {pin['registry']['csvid'] for pin in pinned['sources'].values()}!=ALL_MODES.keys()):
        raise ValueError('complete upkeep follow-up source and witness pins required')
    generated = TOKEN_CHARACTERISTICS | FOLLOW_TOKENS
    for group,entries in pinned.items():
        for name,pin in entries.items():
            record,row = oracle.get(TOKEN_ORACLE_NAMES.get(name,name)),rows.get(name,{})
            if not exact(record,pin['oracle']) or not exact(row,pin['registry']):
                raise ValueError('upkeep follow-up source or witness changed: '+name)
            if group=='sources':
                if row.get('kind')!='card' or row.get('handler') in (None,'0','NULL','card_dummy'):
                    raise ValueError('implemented upkeep follow-up primary required')
                classify(record,row['csvid'])
            elif name in generated:
                if (record is not None and record['layout']!='token') or row['csvid']!=generated[name][0]:
                    raise ValueError('exact token identity required: '+name)
            elif record is None or record['layout']!='normal' or row['kind']!='card':
                raise ValueError('normal typed upkeep follow-up witness required: '+name)


def expand(name,csvid,declaration,shape,selected,rows,oracle):
    if rows[name]['csvid']!=csvid or shape['csvid']!=csvid:
        raise ValueError('exact registered upkeep follow-up source required')
    validate_variants(shape,selected)
    validate_witnesses(oracle,rows)
    result = []
    names = {rows[n]['csvid']:n for n in WITNESSES|{name}}
    for variant in selected:
        mode,seat = variant.rsplit('_',1)
        primary = rows[name]
        board = (FollowBoard if csvid in FOLLOW_MODES else Board)(primary,mode,int(seat),rows,oracle)
        board.run()
        setup = [dict(name=names[cid],ref=ref,player=player,zone=ZONES[zone])
                 for ref,player,zone,cid,flags in board.setup]
        result.append(dict(name=label(csvid,mode,seat),card=name,fixture='empty_main',seed=getattr(board,'case_seed',SEED),
                           setup=setup,steps=[operation(step) for step in board.steps],
                           _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],
                                        oracle_text=declaration['oracle_text'],untested_components=GAPS.get(csvid,[]))))
    return result
