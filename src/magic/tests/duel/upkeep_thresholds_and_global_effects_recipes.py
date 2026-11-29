"""Whole Oracle-pinned real upkeep thresholds and global effects."""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
from generate_cases import OPS
from recipes import cost_from_oracle
PROFILE=Path(__file__).with_name("data")/"upkeep_thresholds_and_global_effects_wave9_profiles.json"

SCALES,HONEY,RANKS,CHAMBER = 6644,411,11939,7045
FAMILY,PREFIX,SEED = 'upkeep_thresholds_and_global_effects','UpkeepThresholdsAndGlobalEffectsRecipe',902
MODES = {
    SCALES:('own_lowest','foreign_lowest','tied','self','indestructible'),
    HONEY:('least','tied','shroud','regeneration','empty'),
    RANKS:('zero','one','odd_growth','typed'),
    CHAMBER:('own_creature','foreign_creature','own_artifact','foreign_artifact','self'),
}
CONTROLS = ((SCALES,'foreign_lowest',0),(SCALES,'tied',1),
            (HONEY,'shroud',0),(HONEY,'regeneration',1),
            (RANKS,'odd_growth',0),(RANKS,'typed',1),
            (CHAMBER,'own_creature',0),(CHAMBER,'foreign_artifact',1))
HAND,FIELD,LIBRARY,GRAVE,EXILE = range(5)
ZERO = (0,)*6
MEMNITE,THOPTER,RELIC,RING,FOREST = 'Memnite','Ornithopter','Darksteel Relic','Sol Ring','Forest'
BEARS,GIANT,INSECT,WURM,BOA = 'Grizzly Bears','Hill Giant','Deadly Insect','Scaled Wurm','River Boa'
CORPSE,TREE,CHANGELING,ZOMBIE = 'Walking Corpse','Ghoultree','Amoeboid Changeling','Zombie'
SHIELD = 'Wrap in Vigor'
WITNESSES = {SHIELD,MEMNITE,THOPTER,RELIC,RING,FOREST,BEARS,GIANT,INSECT,WURM,BOA,CORPSE,TREE,CHANGELING,ZOMBIE}


def label(cid,mode,seat):
    return f'{PREFIX}_{cid}_{mode}_{seat}'


class Board:
    def __init__(self,row,mode,owner,rows,oracle):
        self.id,self.name,self.mode = row['csvid'],row['name'],mode
        self.owner,self.foe,self.active = owner,1-owner,owner
        self.rows,self.oracle = rows,oracle
        self.setup,self.steps,self.cards = [],[],{}
        self.life = [20,20]
        self.add('source',self.name,owner,HAND)
        self.witnesses()

    def add(self,ref,name,p,z=FIELD):
        assert ref not in self.cards
        self.cards[ref]=[name,p,z]
        self.setup.append((ref,p,z,self.rows[name]['csvid'],0))

    def witnesses(self):
        p,q,m = self.owner,self.foe,self.mode
        if self.id==SCALES:
            self.add('land',FOREST,q)
            if m=='self':
                return
            self.add('higher',RING,p)
            if m=='tied':
                self.add('lowest',MEMNITE,p)
                self.add('other_lowest',THOPTER,q)
            else:
                self.add('lowest',RELIC if m=='indestructible' else MEMNITE,
                         p if m in ('own_lowest','indestructible') else q)
        elif self.id==HONEY:
            if m=='empty':
                self.add('artifact',RING,q)
                return
            self.add('foil',WURM if m=='shroud' else GIANT,p)
            self.add('lowest',INSECT if m=='shroud' else BOA if m=='regeneration' else BEARS,0 if m=='regeneration' else q)
            if m=='regeneration':
                self.add('shield',SHIELD,0,HAND)
                for i in range(2):
                    self.add(f'regeneration_land_{i}',FOREST,0)
            if m=='tied':
                self.add('other_lowest',BEARS,p)
        elif self.id==RANKS:
            count = {'zero':0,'one':1,'odd_growth':3,'typed':3}[m]
            names = (CORPSE,TREE,CHANGELING) if m=='typed' else (CORPSE,)*count
            for i,name in enumerate(names):
                self.add(f'own_zombie_{i}',name,p)
            for i in range(3):
                self.add(f'foreign_zombie_{i}',CORPSE,q)
            self.add('non_zombie',BEARS,p)
        else:
            self.add('body',MEMNITE,p if m!='foreign_creature' else q)
            self.add('object',RING,p if m!='foreign_artifact' else q)
            self.add('non_artifact',BEARS,q)

    def emit(self,op,ref='',other='',prop='',*,player=0,value=0,zone=0,index=0,color=0):
        assert op in OPS
        self.steps.append((op,ref,other,prop,player,value,zone,index,color))

    def mana(self,op,p,pool=ZERO):
        for color,value in enumerate(pool):
            self.emit(op,player=p,color=color,value=value)

    def at(self,ref,prop,value):
        self.emit('assert_card',ref,prop=prop,value=value)

    def resolve(self):
        self.emit('resolve')
        self.emit('refresh')
        self.emit('assert_unused_choices')
        self.emit('assert_stack')

    def state(self):
        self.emit('assert_stack')
        for p in (0,1):
            self.mana('assert_mana',p)
            self.emit('assert_life',player=p,value=self.life[p])
            for z in range(5):
                counts = Counter(name for name,seat,zone in self.cards.values() if seat==p and zone==z)
                self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for name,count in sorted(counts.items()):
                    self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[name]['csvid'],value=count)

    def cast_source(self):
        p = self.owner
        self.emit('turn',player=p)
        self.mana('set_mana',self.foe)
        self.mana('set_mana',p,cost_from_oracle(self.oracle[self.name]))
        self.emit('refresh')
        self.emit('cast','source',value=1)
        self.emit('assert_stack',value=1)
        self.mana('assert_mana',p)
        self.resolve()
        self.cards['source'][2]=GRAVE if self.id==HONEY and self.mode=='empty' else FIELD
        self.state()

    def upkeep(self,p,choices=None):
        assert p==1-self.active
        self.emit('advance_turn')
        self.emit('untap_step',player=p)
        if choices:
            choices()
        self.emit('upkeep_step',player=p)
        self.resolve()
        self.emit('turn',player=p)
        self.active=p

    def own_upkeep(self,choices=None):
        self.upkeep(self.foe)
        self.state()
        self.upkeep(self.owner,choices)

    def scales(self):
        p,m = self.owner,self.mode
        def choose():
            if m=='tied':
                self.emit('choose_target','other_lowest',player=p)
        self.own_upkeep(choose)
        victim = 'source' if m=='self' else 'other_lowest' if m=='tied' else 'lowest'
        if m!='indestructible':
            self.cards[victim][2]=GRAVE
        else:
            self.at('lowest','in_play',1)
        self.state()

    def honey(self):
        p,m = self.owner,self.mode
        def choose():
            if m=='tied':
                self.emit('choose_target','other_lowest',player=p)
            elif m=='regeneration':
                self.emit('choose_priority','shield',player=0)
                for i in range(2):
                    self.emit('choose_mana_source',f'regeneration_land_{i}')
        self.own_upkeep(choose)
        if m!='empty':
            self.cards['other_lowest' if m=='tied' else 'lowest'][2]=GRAVE
        if m=='regeneration':
            self.cards['shield'][2]=GRAVE
        self.state()
        if m=='shroud':
            self.at('foil','in_play',1)
        if m=='regeneration':
            for i in range(2):
                self.at(f'regeneration_land_{i}','tapped',1)

    def zombie_receipts(self,count):
        p = self.owner
        self.emit('assert_zone_multiplicity',player=p,zone=FIELD,index=self.rows[ZOMBIE]['csvid'],value=count)
        self.emit('assert_zone_multiplicity',player=self.foe,zone=FIELD,index=self.rows[ZOMBIE]['csvid'])
        if not count:
            return
        for prop,value in (('token',1),('color',2),('artifact',0),('power',2),('toughness',2),('subtype_Zombie',1)):
            self.emit('assert_matching_permanents',prop=prop,player=p,index=self.rows[ZOMBIE]['csvid'],value=value)

    def ranks(self):
        p,m = self.owner,self.mode
        living = {'zero':0,'one':1,'odd_growth':3,'typed':3}[m]
        self.own_upkeep()
        created = living//2
        for i in range(created):
            self.cards[f'token_{i}']=[ZOMBIE,p,FIELD]
        self.zombie_receipts(created)
        self.state()
        if m=='odd_growth':
            self.own_upkeep()
            extra = (living+created)//2
            for i in range(created,created+extra):
                self.cards[f'token_{i}']=[ZOMBIE,p,FIELD]
            self.zombie_receipts(created+extra)
            self.state()

    def chamber(self):
        p,m = self.owner,self.mode
        ref = 'body' if m.endswith('creature') else 'object' if m.endswith('artifact') else 'source'
        creature = m.endswith('creature')
        self.own_upkeep(lambda:self.emit('choose_target',ref,player=p))
        for artifact in ('source','body','object'):
            self.at(artifact,'plus1_counters',int(creature and artifact==ref))
            self.emit('assert_counter',artifact,prop='charge',value=int(not creature and artifact==ref))
        self.at('body','power',1+int(creature))
        self.at('body','toughness',1+int(creature))
        self.at('non_artifact','plus1_counters',0)
        self.state()

    def run(self):
        self.cast_source()
        {SCALES:self.scales,HONEY:self.honey,RANKS:self.ranks,CHAMBER:self.chamber}[self.id]()


CHANCE,EPIC,HYDRA,SCUTE = 5515,5938,11838,10655
PINNACLE,TYRANT,ABYSS,MAGUS = 9804,12972,812,1313
NODES,SERENITY,HOWL,ANCIENT = 1262,3036,14501,6530
PACT,THIRTEEN,AETHERSQUALL,ESCALATION = 15111,15999,16275,16604
BANDAR,REVEL,AGENT,IMP,ABC,PAINIAC,AUDIENCE,CURSE = 16792,17500,17772,17789,17823,18058,19566,12159
FOLLOW_MODES = {
    CHANCE:('none','nine','ten'), EPIC:('nineteen','twenty','foreign_twenty'),
    CURSE:('search','decline','no_match'), PINNACLE:('zero','ninety_nine','hundred'),
    TYRANT:('nineteen','twenty','combat_theft','flying_trample'),
    ABYSS:('both_players','artifact_exclusion','shroud_exclusion'),
    MAGUS:('both_players','artifact_exclusion','shroud_exclusion'),
    NODES:MODES[HONEY], HYDRA:('two','five','zero'), SCUTE:('four','five','foreign_five'),
    SERENITY:('both_types','indestructible','creature_land_exclusion'),
    HOWL:('three','four','own_four','repeat'),
    ANCIENT:('own_spell','opponent_spell','move_own','move_foreign','decline'),
    PACT:('drain_player','drain_creature','discard','draw','four_modes'),
    THIRTEEN:('gain','lose','opponent_thirteen','own_thirteen'),
    AETHERSQUALL:('three_energy','pay_eight','opponent_timing','flying'),
    ESCALATION:('both','missing_own','missing_opponent'),
    BANDAR:('move_own','move_foreign','partial','decline'),
    REVEL:('nine','ten','own_death','treasure_mana'), AGENT:('one_card','empty','first_strike'),
    IMP:('upkeep_and_end','flying'), ABC:('complete','missing','foreign_letters'),
    PAINIAC:('own_upkeep','repeat','opponent_only'),
    AUDIENCE:('life','discard','zombies','three_modes'),
}
ALL_MODES = MODES | FOLLOW_MODES
HUMAN_ONLY={(ANCIENT,'decline'),(BANDAR,'partial'),(BANDAR,'decline'),(CURSE,'decline')}
WOLF,TREASURE = 'Wolf','Treasure'
WRATH,BOUNCE,CRYPT = 'Wrath of God','Boomerang','Mana Crypt'
CURSE_WITNESS = 'Curse of Shallow Graves'
LETTER_NAMES=('Jungle Lion','Quilled Sliver','Xantid Swarm','Zephyr Falcon')
WITNESSES |= {WOLF,TREASURE,WRATH,BOUNCE,CRYPT,CURSE_WITNESS,'Fervor','Suntail Hawk','Giant Spider','Plains','Island',*LETTER_NAMES}
GAPS={
    CHANCE:['Luck counter kind is not exposed. Nine real winning flips versus ten followed by the next real upkeep observes the threshold; simultaneous multi-flip replacement effects remain unmodeled.'],
    CURSE:['Duels have one opponent. Hidden-zone optional refusal is tested for the human selector; the AI uses its ordinary search policy. Duplicate-name lockout and the selected Curse attachment are not independently observed by the current direct property API. No search-response interposition is fabricated.'],
    PINNACLE:['Tower counter kind is not exposed. Actual paid X activations and 99/100 upkeep outcomes observe accumulation. Shroud is checked by a real targeting query.'],
    TYRANT:['Multiplayer artifact recipients cannot be represented by a duel. Control-change legacy bookkeeping remains an engine observation.'],
    ANCIENT:['Distribution over two or more distinct recipients and a declined individual cast trigger are not covered.'],
    HYDRA:['No synthetic counter edits; X=0,2,5 and real own upkeep doubling cover entry, death and the ten-counter boundary.'],
    AETHERSQUALL:['The generic activation query is observed at opposing-turn priority, without inventing a legal sorcery window.'],
    BANDAR:['Partial count and decline use actual human choices; AI transfers its normal full amount.'],
    REVEL:['Treasures are created from actual opponent deaths. Multiplayer and death-replacement effects are unmodeled.'],
    AGENT:['Reveal visibility itself is not exported; a one-card hand fixes the random identity. Hand preservation and First strike are independently observed.'],
    IMP:['Seeded d6 produces the natural rules result. Remote-seat network-random behavior is retained as an implementation observation.'],
    ABC:['English A-Z union is calculated independently from full printed names. Non-English names and replacement-name effects are not covered.'],
    AUDIENCE:['A duel has one opponent. All three printed modes and no repeated fourth mode are tested; transfer after entry is not fabricated.'],
    THIRTEEN:['Simultaneous loss by both players cannot be represented by a single winning-seat receipt and remains an explicit boundary.'],
}


def xorshift(value):
    value ^= (value<<13)&0xffffffff
    value ^= value>>17
    return value^((value<<5)&0xffffffff)


class FollowBoard(Board):
    def __init__(self,*args):
        self.rng=SEED
        super().__init__(*args)

    def many(self,p,name,n,prefix='body',zone=FIELD):
        for i in range(n):
            self.add(f'{prefix}_{i}',name,p,zone)

    def witnesses(self):
        p,q,m,c = self.owner,self.foe,self.mode,self.id
        if c==NODES:
            self.id=HONEY
            super().witnesses()
            self.id=NODES
        elif c in (EPIC,TYRANT):
            n=19 if m=='nineteen' else 20 if m in ('twenty','foreign_twenty') else 0
            self.many(q if m=='foreign_twenty' else p,BEARS if c==EPIC else RELIC,n)
            if c==TYRANT and m=='combat_theft':
                self.add('foreign_artifact',RING,q)
                self.add('own_artifact',RELIC,p)
                self.add('foreign_creature',BEARS,q)
            if m=='flying_trample':
                self.add('blocker','Giant Spider',q)
                self.add('ground',BEARS,q)
        elif c==CHANCE:
            if m!='none': self.add('coin',CRYPT,p)
        elif c==CURSE:
            self.add('valid',CURSE_WITNESS,p,LIBRARY)
            self.add('wrong',BEARS,p,LIBRARY)
            if m=='no_match':
                self.cards['valid'][2]=HAND
                self.setup=[(ref,s,HAND if ref=='valid' else z,cid,f) for ref,s,z,cid,f in self.setup]
        elif c==PINNACLE:
            self.add('bounce',BOUNCE,q,HAND)
        elif c in (ABYSS,MAGUS):
            self.add('own_victim',BEARS,p)
            self.add('foreign_victim',BEARS,q)
            if m=='artifact_exclusion': self.add('immune',THOPTER,q)
            if m=='shroud_exclusion': self.add('immune',INSECT,q)
        elif c==HYDRA:
            self.add('blocker',BEARS,q)
        elif c==SCUTE:
            self.many(q if m=='foreign_five' else p,FOREST,4 if m=='four' else 5,'land')
        elif c==SERENITY:
            self.add('own_artifact',RING,p)
            self.add('foreign_artifact',THOPTER,q)
            self.add('own_enchantment','Fervor',p)
            self.add('foreign_enchantment','Fervor',q)
            self.add('creature',BEARS,q)
            self.add('land',FOREST,p)
            if m=='indestructible':self.add('immune',RELIC,q)
        elif c==HOWL:
            self.many(p if m=='own_four' else q,FOREST,3 if m=='three' else 4,'old',HAND)
        elif c==ANCIENT:
            self.add('spell',MEMNITE,q if m=='opponent_spell' else p,HAND)
            self.add('recipient',BEARS,q if m=='move_foreign' else p)
        elif c==PACT:
            self.add('victim',BEARS,q)
            self.many(q,FOREST,2,'old',HAND)
            self.many(p,FOREST,3,'draw',LIBRARY)
        elif c==THIRTEEN:
            pass
        elif c==AETHERSQUALL:
            self.add('own',BEARS,p)
            self.add('foreign',GIANT,q)
            if m=='flying':self.add('blocker',BEARS,q)
        elif c==ESCALATION:
            if m!='missing_own':self.add('own',BEARS,p)
            if m!='missing_opponent':self.add('foreign',GIANT,q)
        elif c==BANDAR:
            self.add('recipient',BEARS,q if m=='move_foreign' else p)
            if m=='move_foreign' and p==1:self.add('ai_offer_foil',GIANT,p)
        elif c==REVEL:
            self.add('sweep',WRATH,p,HAND)
            self.many(p if m=='own_death' else q,BEARS,10 if m=='ten' else 9 if m=='nine' else 1,'victim')
        elif c==AGENT:
            if m=='one_card':self.add('old',FOREST,p,HAND)
            if m=='first_strike':self.add('blocker',BEARS,q)
        elif c==ABC:
            for i,name in enumerate(LETTER_NAMES):
                if m=='missing' and i==2:continue
                self.add(f'letter_{i}',name,q if m=='foreign_letters' else p)
        elif c in (IMP,PAINIAC):
            if m=='flying':self.add('blocker',BEARS,q)
        elif c==AUDIENCE:
            self.many(q,FOREST,2,'old',HAND)

    def resolve(self):
        self.emit('resolve');self.emit('refresh')
        self.emit('assert_unused_choices',value=getattr(self,'expected_unused',0))
        self.expected_unused=0
        self.emit('assert_stack')

    def move(self,ref,z):self.cards[ref][2]=z

    def cast(self,ref,target=None,choices=None,pool=None):
        name,p,z=self.cards[ref]
        self.mana('set_mana',p,(ZERO if self.oracle[name]['mana_cost']=='{0}' else cost_from_oracle(self.oracle[name])) if pool is None else pool)
        self.emit('refresh')
        if choices:choices()
        if target is not None:
            self.emit('choose_player' if isinstance(target,int) else 'choose_target',
                      '' if isinstance(target,int) else target,player=p,value=target if isinstance(target,int) else 0)
        self.emit('cast',ref,value=1)
        self.mana('assert_mana',p)
        self.resolve()
        permanent=any(t in self.oracle[name]['type_line'] for t in ('Creature','Artifact','Enchantment'))
        self.move(ref,FIELD if permanent else GRAVE)

    def start(self):
        self.emit('turn',player=self.owner)
        self.mana('set_mana',0)
        self.mana('set_mana',1)
        if self.id in (PACT,THIRTEEN,AUDIENCE):self.emit('present_ai_dialogs',value=1)
        if self.id==CURSE:self.cast('source',self.foe)
        elif self.id==HYDRA:
            x=0 if self.mode=='zero' else 2 if self.mode=='two' else 5
            self.cast('source',pool=(x,0,0,2,0,0),choices=lambda:self.emit('choose_x',player=self.owner,value=x))
            if not x:self.move('source',GRAVE)
            self.at('source','plus1_counters',x) if x else None
        else:self.cast('source')
        if self.id==AUDIENCE:
            self.cards['source'][1]=self.foe
            self.emit('bind_permanent_copy','controlled_source',player=self.foe,value=self.id)
        if self.id==BANDAR:self.at('source','plus1_counters',2)
        if self.id==IMP:
            self.rng=xorshift(self.rng)
            self.imp_count=(self.rng&0x7fffffff)%6+1
            self.at('source','plus1_counters',self.imp_count)
        self.state()

    def optional(self,accept=True):
        if self.owner==0 and accept:self.emit('choose_trigger_source','source',player=self.owner)

    def token_facts(self,name,n,color,power,toughness,subtype=None,player=None):
        p=self.owner if player is None else player
        self.emit('assert_zone_multiplicity',player=p,zone=FIELD,index=self.rows[name]['csvid'],value=n)
        if n:
            for prop,value in [('token',1),('artifact',int(name==TREASURE)),('color',color),('power',power),('toughness',toughness)]+([] if subtype is None else [('subtype_'+subtype,1)]):
                if name==TREASURE and prop in ('power','toughness'):continue
                self.emit('assert_matching_permanents',player=p,index=self.rows[name]['csvid'],prop=prop,value=value)

    def tokens(self,name,n,player=None):
        p=self.owner if player is None else player
        for i in range(n):self.cards[f'new_{name}_{p}_{len(self.cards)}']=[name,p,FIELD]

    def combat(self,*,block=None,legal=True,power=None,first=False,kill=False):
        p,q=self.owner,self.foe
        self.emit('begin_attackers')
        self.emit('attack','source',value=1)
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        if block:self.emit('block',block,other='source',value=int(legal))
        self.emit('advance_combat')
        self.emit('combat_damage',value=1 if first else 0)
        if kill:self.move(block,GRAVE)
        if power is not None:self.life[q]-=power
        self.emit('end_combat')

    def threshold(self):
        p,q,m=self.owner,self.foe,self.mode
        self.upkeep(q)
        self.state()
        self.upkeep(p)
        if m=='twenty':self.life[q]=-99
        self.state()

    def chance(self):
        if self.mode=='none':self.own_upkeep();self.state();return
        n=9 if self.mode=='nine' else 11
        def call():
            self.rng=xorshift(xorshift(self.rng))
            self.emit('choose_dialog',player=self.owner,value=self.rng%2)
        for i in range(n):
            self.upkeep(self.foe)
            self.upkeep(self.owner,call)
            if i==10:self.life[self.foe]=-99
            self.state()

    def pinnacle(self):
        p,q,m=self.owner,self.foe,self.mode
        self.mana('set_mana',q,(0,0,2,0,0,0));self.emit('refresh')
        self.emit('can_cast','bounce',value=0)
        self.mana('set_mana',q)
        values=[] if m=='zero' else [20,20,20,20,19 if m=='ninety_nine' else 20]
        for amount in values:
            self.mana('set_mana',p,(amount,0,0,0,0,0));self.emit('refresh')
            self.emit('can_activate','source',value=1)
            self.emit('choose_x',player=p,value=amount)
            self.emit('activate','source',value=1)
            self.mana('assert_mana',p);self.resolve()
        self.own_upkeep()
        if m=='hundred':self.life[q]=-99
        self.state()

    def tyrant(self):
        p,q,m=self.owner,self.foe,self.mode
        if m in ('nineteen','twenty'):return self.threshold()
        self.own_upkeep()
        if m=='combat_theft':
            self.combat(power=6)
            self.cards['foreign_artifact'][1]=p
            self.emit('bind_permanent_copy','stolen',player=p,value=self.rows[RING]['csvid'])
            self.at('stolen','in_play',1)
        else:
            self.emit('begin_attackers');self.emit('attack','source',value=1);self.emit('finish_attackers')
            self.emit('begin_blockers');self.emit('block','ground',other='source',value=0)
            self.emit('block','blocker',other='source',value=1)
            self.emit('advance_combat');self.emit('combat_damage');self.emit('end_combat')
            self.move('blocker',GRAVE);self.life[q]-=2
            self.at('source','damage',2)
        self.state()

    def abyss(self):
        for p,ref in ((self.foe,'foreign_victim'),(self.owner,'own_victim')):
            self.upkeep(p,lambda p=p,ref=ref:self.emit('choose_target',ref,player=p))
            self.move(ref,GRAVE)
            self.state()
        if self.mode!='both_players':self.at('immune','in_play',1)

    def hydra(self):
        if self.mode=='zero':self.own_upkeep();self.state();return
        n=2 if self.mode=='two' else 5
        self.at('source','power',n);self.at('source','toughness',n)
        self.own_upkeep()
        self.at('source','plus1_counters',2*n)
        self.at('source','power',2*n);self.at('source','toughness',2*n)
        self.state()
        # Real combat contrasts the ten-counter trample threshold without setting counters.
        self.emit('begin_attackers');self.emit('attack','source',value=1);self.emit('finish_attackers')
        self.emit('begin_blockers');self.emit('block','blocker',other='source',value=1)
        self.emit('advance_combat');self.emit('combat_damage')
        self.move('blocker',GRAVE)
        if 2*n>=10:self.life[self.foe]-=2*n-2
        self.at('source','damage',2)
        self.emit('end_combat');self.state()

    def scute(self):
        n=0 if self.mode!='five' else 4
        self.own_upkeep()
        self.at('source','plus1_counters',n);self.at('source','power',1+n);self.at('source','toughness',1+n)
        self.own_upkeep()
        self.at('source','plus1_counters',2*n);self.at('source','power',1+2*n)
        self.state()

    def serenity(self):
        self.upkeep(self.foe);self.state();self.upkeep(self.owner)
        for ref in ('source','own_artifact','foreign_artifact','own_enchantment','foreign_enchantment'):self.move(ref,GRAVE)
        if self.mode=='indestructible':self.at('immune','in_play',1)
        self.at('creature','in_play',1);self.at('land','in_play',1);self.state()

    def howl(self):
        n=int(self.mode in ('four','repeat'))
        self.own_upkeep();self.tokens(WOLF,n);self.token_facts(WOLF,n,8,2,2,'Wolf');self.state()
        if self.mode=='repeat':
            self.own_upkeep();self.tokens(WOLF,1);self.token_facts(WOLF,2,8,2,2,'Wolf');self.state()

    def ancient(self):
        p=self.owner
        if self.mode=='opponent_spell':
            self.upkeep(self.foe);self.state()
        self.cast('spell',choices=lambda:self.optional())
        # The spell-cast trigger resolves during the normal paid cast/resolve lifecycle.
        self.at('source','plus1_counters',1);self.at('source','power',1)
        def choose():
            self.optional(self.mode!='decline')
            if self.mode.startswith('move_'):self.emit('choose_target','recipient',player=p)
            elif self.mode!='decline':self.emit('choose_done_target',player=p)
        if self.active==p:self.own_upkeep(choose)
        else:self.upkeep(p,choose)
        moved=self.mode.startswith('move_')
        self.at('source','plus1_counters',int(not moved))
        self.at('recipient','plus1_counters',int(moved));self.at('recipient','power',2+int(moved))
        self.state()

    def pact(self):
        p,q,m=self.owner,self.foe,self.mode
        sequence=('drain_player','discard','draw','loss') if m=='four_modes' else (m,)
        for mode in sequence:
            def choose():
                n={'drain_player':0,'drain_creature':0,'discard':1,'draw':2,'loss':3}[mode]
                self.emit('choose_dialog',player=p,value=n)
                if mode in ('drain_player','discard'):self.emit('choose_player',player=p,value=q)
                if mode=='drain_creature':self.emit('choose_target','victim',player=p)
                if mode=='discard':self.emit('discard_policy',value=1)
            self.own_upkeep(choose)
            if mode.startswith('drain'):
                self.life[p]+=4
                if mode=='drain_player':self.life[q]-=4
                else:self.move('victim',GRAVE)
            elif mode=='discard':
                for i in range(2):self.move(f'old_{i}',GRAVE)
                self.emit('discard_policy')
            elif mode=='draw':
                for i in range(2):self.move(f'draw_{i}',HAND)
            else:self.life[p]=-99
            self.state()

    def thirteen(self):
        p,q,m=self.owner,self.foe,self.mode
        if m in ('opponent_thirteen','own_thirteen'):
            s=q if m=='opponent_thirteen' else p
            self.emit('set_life',player=s,value=13);self.life[s]=13
        self.own_upkeep(lambda:self.emit('choose_dialog',player=p,value=int(m=='lose')))
        self.life=[v-1 if m=='lose' else v+1 for v in self.life]
        if m=='opponent_thirteen':self.life[q]=-98
        if m=='own_thirteen':self.life[p]=-98
        self.state()

    def aethersquall(self):
        p,q,m=self.owner,self.foe,self.mode
        total=0
        cycles=3 if m in ('pay_eight','opponent_timing') else 1
        for _ in range(cycles):
            self.own_upkeep();total+=3
            self.emit('assert_energy',player=p,value=total);self.emit('assert_energy',player=q)
            self.state()
        if m=='opponent_timing':
            self.upkeep(q);self.emit('can_activate','source',value=0);self.emit('assert_energy',player=p,value=9)
        elif m=='pay_eight':
            self.emit('can_activate','source',value=1);self.emit('activate','source',value=1);self.resolve()
            self.emit('assert_energy',player=p,value=1)
            self.move('own',HAND);self.move('foreign',HAND);self.state()
        elif m=='flying':
            self.combat(block='blocker',legal=False,power=6);self.state()

    def escalation(self):
        p,q,m=self.owner,self.foe,self.mode
        def choose():
            # APNAP in this handler follows the actual active player's own creature first.
            for seat,ref in ((p,'own'),(q,'foreign')):
                if ref in self.cards:self.emit('choose_target',ref,player=p)
            if m!='both':self.expected_unused=1
        self.own_upkeep(choose)
        for ref in ('own','foreign'):
            if ref in self.cards:
                n=3 if m=='both' else 0
                self.at(ref,'plus1_counters',n)
                self.at(ref,'power',(2 if ref=='own' else 3)+n)
        self.state()

    def bandar(self):
        p,m=self.owner,self.mode
        def choose():
            self.optional(m!='decline')
            if m!='decline':
                self.emit('choose_target','recipient',player=p)
                if p==0:self.emit('choose_number',player=p,value=1 if m=='partial' else 2)
        self.own_upkeep(choose)
        n=0 if m=='decline' else 1 if m=='partial' else 2
        self.at('recipient','plus1_counters',n);self.at('recipient','power',2+n)
        if n==2:self.move('source',GRAVE)
        else:self.at('source','plus1_counters',2-n)
        self.state()

    def revel(self):
        p,q,m=self.owner,self.foe,self.mode
        self.cast('sweep')
        for ref in tuple(self.cards):
            if ref.startswith('victim_'):self.move(ref,GRAVE)
        n=0 if m=='own_death' else 10 if m=='ten' else 9 if m=='nine' else 1
        self.tokens(TREASURE,n);self.token_facts(TREASURE,n,0,0,0)
        self.state()
        if m=='treasure_mana':
            self.emit('bind_permanent_copy','treasure',player=p,value=self.rows[TREASURE]['csvid'])
            self.emit('choose_color',player=p,value=3);self.emit('activate','treasure',value=1)
            self.emit('assert_stack')
            self.mana('assert_mana',p,(0,0,0,1,0,0));self.mana('set_mana',p)
            for ref in list(self.cards):
                if self.cards[ref][0]==TREASURE:self.cards.pop(ref)
            self.state()
        self.own_upkeep()
        if m=='ten':self.life[q]=-99
        self.state()

    def agent(self):
        def choice():
            if self.mode=='one_card' and self.owner==0:self.emit('choose_dialog',player=0)
        self.own_upkeep(choice);self.state()
        if self.mode=='first_strike':
            self.combat(block='blocker',first=True,kill=True)
            self.at('source','in_play',1);self.at('source','damage',0);self.state()

    def imp(self):
        # Three actual rolls: entry, the first own end step, and the next own upkeep.
        self.rng=xorshift(self.rng);end=(self.rng&0x7fffffff)%6+1
        self.emit('advance_turn');self.active=self.foe
        remaining=max(0,self.imp_count-end)
        if not remaining:
            self.move('source',GRAVE);self.state();return
        self.at('source','plus1_counters',remaining)
        self.emit('untap_step',player=self.foe);self.emit('upkeep_step',player=self.foe)
        self.resolve();self.emit('turn',player=self.foe)
        self.upkeep(self.owner)
        self.rng=xorshift(self.rng);n=remaining+(self.rng&0x7fffffff)%6+1
        self.at('source','plus1_counters',n);self.at('source','power',n);self.state()
        if self.mode=='flying':self.combat(block='blocker',legal=False,power=n);self.state()

    def abc(self):
        letters={c for name,seat,z in self.cards.values() if seat==self.owner and z==FIELD for c in name.lower() if 'a'<=c<='z'}
        assert (len(letters)==26)==(self.mode=='complete'),letters
        self.own_upkeep()
        if len(letters)==26:self.life[self.foe]=-99
        self.state()

    def painiac(self):
        self.upkeep(self.foe);self.at('source','power',0);self.state()
        if self.mode=='opponent_only':return
        self.upkeep(self.owner);self.rng=xorshift(self.rng);n=(self.rng&0x7fffffff)%6+1
        self.at('source','power',n);self.at('source','toughness',3);self.state()
        if self.mode=='repeat':
            self.upkeep(self.foe);self.at('source','power',0)
            self.upkeep(self.owner);self.rng=xorshift(self.rng);n=(self.rng&0x7fffffff)%6+1
            self.at('source','power',n);self.state()

    def audience(self):
        p,q,m=self.owner,self.foe,self.mode
        sequence=('life','discard','zombies') if m=='three_modes' else (m,)
        for mode in sequence:
            def choose():
                self.emit('choose_dialog',player=q,value={'life':0,'discard':1,'zombies':2}[mode])
                if mode=='discard' and q==0:self.emit('discard_policy',value=1)
            self.upkeep(q,choose)
            if mode=='life':self.life[q]=4
            elif mode=='discard':
                for i in range(2):self.move(f'old_{i}',GRAVE)
                if q==0:self.emit('discard_policy')
            else:self.tokens(ZOMBIE,5,p);self.token_facts(ZOMBIE,5,2,2,2,'Zombie',p)
            self.state()
            self.upkeep(p);self.state()
        if m=='three_modes':self.upkeep(q);self.state()

    def curse(self):
        p,m=self.owner,self.mode
        def choices():
            self.optional(m!='decline')
            if m=='search' and p==0:self.emit('choose_zone_card',player=p,value=self.rows[CURSE_WITNESS]['csvid'])
            elif m=='no_match' and p==0:self.emit('choose_optional_zone',player=p,value=self.rows[BEARS]['csvid'])
        self.own_upkeep(choices)
        if m=='search':self.move('valid',FIELD)
        self.emit('assert_shuffle_count',player=p,value=int(m!='decline'))
        self.state()

    def run(self):
        if self.id==NODES:
            self.id=HONEY;self.cast_source();self.honey();self.id=NODES;return
        self.start()
        actions={EPIC:self.threshold,TYRANT:self.tyrant,CHANCE:self.chance,CURSE:self.curse,
            PINNACLE:self.pinnacle,ABYSS:self.abyss,MAGUS:self.abyss,HYDRA:self.hydra,SCUTE:self.scute,
            SERENITY:self.serenity,HOWL:self.howl,ANCIENT:self.ancient,PACT:self.pact,THIRTEEN:self.thirteen,
            AETHERSQUALL:self.aethersquall,ESCALATION:self.escalation,BANDAR:self.bandar,REVEL:self.revel,
            AGENT:self.agent,IMP:self.imp,ABC:self.abc,PAINIAC:self.painiac,AUDIENCE:self.audience}
        actions[self.id]()

ZONES = ('hand','battlefield','library','graveyard','exile')
ZONE_OPS = {'assert_zone','assert_zone_multiplicity','assert_zone_card'}
INDEXED = {'assert_zone_multiplicity','assert_matching_permanents','bind_permanent_copy','assert_zone_card'}
SEATED = ZONE_OPS | INDEXED | {
    'set_mana','assert_mana','assert_life','set_life','assert_energy','turn','untap_step','upkeep_step','choose_trigger_source',
    'choose_x','choose_color','choose_priority','choose_optional_zone','choose_trigger','choose_done_target','choose_cancel_target','choose_target','choose_player','choose_dialog','choose_zone_card','choose_number','discard_policy','assert_shuffle_count',
}
VALUED = ZONE_OPS | INDEXED | {
    'set_mana','assert_mana','assert_life','set_life','assert_energy','turn','assert_stack','assert_card','assert_unused_choices','cast',
    'set_life','assert_energy','choose_x','choose_color','choose_trigger','choose_optional_zone','present_ai_dialogs','can_target_creature','can_activate','activate','attack','block','can_finish_attackers','play_land','choose_player','choose_dialog',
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
        step['counter_kind' if op=='assert_counter' else 'property'] = prop
    if op=='assert_counter':step['value']=value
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
    generated = {ZOMBIE,WOLF,TREASURE}
    for group,entries in pinned.items():
        for name,pin in entries.items():
            record,row = oracle.get(name),rows.get(name,{})
            if not exact(record,pin['oracle']) or not exact(row,pin['registry']):
                raise ValueError('upkeep follow-up source or witness changed: '+name)
            if group=='sources':
                if row.get('kind')!='card' or row.get('handler') in (None,'0','NULL','card_dummy'):
                    raise ValueError('implemented upkeep follow-up primary required')
                classify(record,row['csvid'])
            elif name in generated:
                if (record is not None and record['layout']!='token') or row['csvid']!={ZOMBIE:18860,WOLF:18856,TREASURE:18840}[name]:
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
        result.append(dict(name=label(csvid,mode,seat),card=name,fixture='empty_main',seed=SEED,
                           setup=setup,steps=[operation(step) for step in board.steps],
                           _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],
                                        oracle_text=declaration['oracle_text'],untested_components=GAPS.get(csvid,[]))))
    return result
