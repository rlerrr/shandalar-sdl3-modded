"""Whole-record actual activated damage and paid tap-cost compositions."""
from collections import Counter
from functools import lru_cache
import copy
import json
from pathlib import Path
from generate_cases import OPS
from recipes import cost_from_oracle
from activated_pump_tap_costs_recipes import Board as BaseBoard
PROFILE=Path(__file__).with_name('data')/'activated_damage_tap_costs_wave9_profiles.json'
FAMILY,PREFIX,SEED='activated_damage_tap_costs','ActivatedDamageTapCostsRecipe',904
CAT,ARB,WITCH,NIN,SHARP,END=11767,11778,404,11759,6158,15595
MODES={CAT:('creature','player','walker','target_removed','tapped','short_mana','source_removed','cleanup_replay'),
       ARB:('attacker','blocker','not_combat','fresh','short_mana','target_removed','next_untap','source_removed'),
       WITCH:('split_players','split_creatures','same_target','first_removed','second_removed','fresh','tapped','walker'),
       NIN:('x_zero','own_three','enemy_three','lethal_two','fresh','target_removed','source_removed','replay'),
       SHARP:('ping','own_death','foreign_death','noncreature_death','bounce','no_untap','fresh','walker'),
       END:('damage','draw','lock_attack','lock_block','other_untap','own_untap','fresh','source_removed')}
CONTROLS=((CAT,'walker',0),(CAT,'target_removed',1),(ARB,'next_untap',1),(ARB,'blocker',0),
          (WITCH,'split_players',0),(WITCH,'second_removed',1),(NIN,'lethal_two',0),(NIN,'enemy_three',1),
          (SHARP,'foreign_death',1),(SHARP,'no_untap',0),(END,'draw',1),(END,'lock_block',0))
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5)
ZERO=(0,)*6
BEAR,GIANT,WURM='Grizzly Bears','Hill Giant','Scaled Wurm'
LAND,TAP,BOUNCE,WALKER,TOKEN='Forest','Twiddle','Unsummon','Jace Beleren','Squirrel'
DECK=('Forest','Island','Mountain','Swamp')
WITNESSES={BEAR,GIANT,WURM,LAND,TAP,BOUNCE,WALKER,TOKEN,*DECK}
FILES={CAT:'commander',ARB:'m12',WITCH:'arabian_nights',NIN:'commander',SHARP:'onslaught',END:'oath_of_the_gatewatch'}
BOUNDARIES={
 CAT:['Token identity is an independently pinned generated token row, never a playable primary. Multiplayer recipient selection is outside this two-seat driver.'],
 ARB:['Actual attacking and blocking targets, illegal idle targets, next/second own untap, and departed-source/target controls are represented. No invented priority window inside a triggered effect.'],
 WITCH:['Both actual choosers select before activation; each legal target resolves independently. Multiplayer opponent selection is outside this two-seat driver.'],
 NIN:['Finite X values 0/2/3; four-card libraries prevent decking from obscuring draw receipts. No synthetic damage or hand-size mutation.'],
 SHARP:['Real death versus bounce/noncreature destruction and actual own untap are represented. Simultaneous multiple-death untap trigger multiplicity is outside this pilot.'],
 END:['All three abilities use their offered native modes and actual colorless payments. The native resolution submenu is answered lawfully, while both printed attack/block restrictions remain the Oracle expectation. No actor/payer override.'],
}

def read(p):return json.loads(p.read_bytes())
def digest(p):return sha256(p.read_bytes()).hexdigest()
def write(leaf,x):
    p=HERE/leaf;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
def label(cid,mode,p):return f'{PREFIX}_{cid}_{mode}_{p}'

class Board(BaseBoard):
    def build(self):
        p,q,c,m=self.owner,self.foe,self.id,self.mode
        self.add('ally',BEAR if c==NIN and m=='lethal_two' else WURM,p)
        self.add('enemy',GIANT if c==ARB else WURM,q)
        self.add('noncreature',LAND,q)
        if m in ('tapped',):self.add('tap_spell',TAP,q,HAND)
        if m in ('target_removed','first_removed','second_removed','bounce'):
            self.add('bounce_spell',BOUNCE,q,HAND)
        if m=='walker':self.add('walker',WALKER,q,HAND)
        if c==NIN:
            for seat in (p,q):
                for i,n in enumerate(DECK):self.add(f'deck_{seat}_{i}',n,seat,LIBRARY)
        if c==END and m=='draw':
            for i,n in enumerate(DECK):self.add(f'deck_{p}_{i}',n,p,LIBRARY)
        self.loyalty={}

    def source_cost(self):
        # Parse {C} distinctly from a colored pip; pure colorless pays both
        # the printed five generic and the real single colorless requirement.
        return (6,0,0,0,0,0) if self.id==END else cost_from_oracle(self.oracle[self.name])

    def cast(self,ref,target=None,*,resolve=True,fund=True,pool=None):
        name,p,z=self.cards[ref]
        due=self.source_cost() if ref=='source' else cost_from_oracle(self.oracle[name])
        if fund:self.fund(p,due if pool is None else pool)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast',ref,value=1)
        self.pools[p]=[a-b for a,b in zip(self.pools[p],due)]
        assert min(self.pools[p])>=0
        self.observe_mana()
        if not resolve:return
        self.resolve()
        types=self.oracle[name]['type_line']
        self.move(ref,FIELD if any(t in types for t in ('Artifact','Creature','Enchantment','Planeswalker')) else GRAVE)
        if 'Creature' in types:self.entities[ref]['sick']=1
        if 'Planeswalker' in types:self.loyalty[ref]=int(self.oracle[name]['loyalty'])

    def start(self):
        self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1)
        self.fund(0,ZERO);self.fund(1,ZERO)
        self.cast('source')
        if self.mode=='walker':self.cast('walker')
        self.state()

    def state(self):
        super().state()
        for ref,n in self.loyalty.items():
            if self.cards[ref][2]==FIELD:self.emit('assert_counter',ref,prop='loyalty',value=n)

    def clear_damage(self):
        for e in self.entities.values():e.pop('damage',None)

    def advance(self):
        super().advance();self.clear_damage()

    def untap(self,*,source_stays=False):
        self.advance();self.emit('untap_step',player=self.active,value=1)
        for ref,(name,p,z) in self.cards.items():
            if z==FIELD and p==self.active:self.entities[ref]['tapped']=0
        if self.id==END:self.entities['source']['tapped']=0
        if source_stays:self.entities['source']['tapped']=1
        self.emit('turn',player=self.active,value=0)
        self.state()

    def action(self,target=None,*,pool=ZERO,x=None,mode=None,second=None):
        p=self.owner
        self.fund(p,pool);self.emit('require_can_activate','source',value=1)
        if mode:self.emit('choose_activation_mode','source',prop=mode,player=p)
        if x is not None:self.emit('choose_x',player=p,value=x)
        self.choose(target,p)
        if second is not None:self.choose(second,self.foe)
        self.emit('activate','source',value=1)
        if mode:self.emit('require_activation_mode',value=1)
        self.pools[p]=list(ZERO);self.entities['source']['tapped']=1
        self.emit('assert_stack',value=1);self.observe_mana();self.at('source','tapped',1)

    def choose(self,target,player):
        if target is None:return
        if isinstance(target,int):self.emit('choose_player',player=player,value=target)
        else:self.emit('choose_target',target,player=player)

    def hit(self,target,n):
        if isinstance(target,int):self.life[target]-=n;return
        if target in self.loyalty:
            self.loyalty[target]-=n
            if self.loyalty[target]<=0:self.move(target,GRAVE)
            return
        e=self.entities[target]
        e['damage']=e.get('damage',0)+n
        if e['damage']>=e['toughness'] and n:self.move(target,GRAVE)

    def draw(self,seat,n):
        refs=[ref for ref,(_,p,z) in self.cards.items() if p==seat and z==LIBRARY]
        assert len(refs)>=n
        for ref in refs[:n]:self.move(ref,HAND)
        for i,ref in enumerate(refs[n:]):
            self.emit('assert_zone_card',player=seat,zone=LIBRARY,index=i,value=self.rows[self.cards[ref][0]]['csvid'])

    def token(self,seat):
        ref='squirrel';self.cards[ref]=[TOKEN,seat,FIELD];self.owners[ref]=seat
        self.entities[ref]=dict(power=1,toughness=1,tapped=0,sick=1)
        cid=self.rows[TOKEN]['csvid'];self.emit('bind_permanent_copy',ref,player=seat,value=cid,index=0)
        for prop,value in [('token',1),('subtype_Squirrel',1),('subtype_Bear',0),('color',8)]:
            self.emit('assert_matching_permanents',player=seat,index=cid,prop=prop,value=value)

    def cleanup(self):
        self.emit('cleanup');self.emit('refresh');self.clear_damage();self.state()

    def catapult(self):
        m,p,q=self.mode,self.owner,self.foe
        if m=='tapped':
            self.tap_source();self.fund(p,(1,0,0,0,0,0));self.emit('require_can_activate','source',value=0);self.state();return
        if m=='short_mana':
            self.emit('require_can_activate','source',value=0);self.state();return
        target=q if m=='player' else 'walker' if m=='walker' else 'ally' if m=='cleanup_replay' else 'enemy'
        replay=m=='cleanup_replay'
        if replay:self.emit('capture');cut=len(self.steps)
        self.action(target,pool=(1,0,0,0,0,0))
        if m=='target_removed':
            self.bounced_response(target);self.state();return
        if m=='source_removed':
            self.emit('destroy','source');self.emit('refresh');self.move('source',GRAVE)
        self.resolve();self.hit(target,1)
        self.token(target if isinstance(target,int) else self.cards[target][1]);self.state();self.cleanup()
        if replay:
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore')
            self.steps.extend(tail);self.emit('assert_recorded_state')

    def begin(self,ref):
        self.emit('begin_attackers');self.emit('attack',ref,value=1);self.entities[ref]['tapped']=1
        self.emit('finish_attackers')

    def complete(self,*,damage=0):
        self.emit('advance_combat');self.emit('combat_damage');self.emit('end_combat')
        self.life[1-self.active]-=damage

    def arbalest(self):
        m,p,q=self.mode,self.owner,self.foe
        cost=(2,0,0,0,0,1)
        if m=='fresh':
            self.fund(p,cost);self.emit('require_can_activate','source',value=0);self.state();return
        self.age()
        if m=='not_combat':
            self.fund(p,cost);self.probe('enemy',0);self.emit('require_can_activate','source',value=0);self.state();return
        if m=='attacker':
            self.begin('ally');self.action('ally',pool=cost);self.resolve();self.hit('ally',3)
            self.emit('begin_blockers');self.complete(damage=7);self.state();self.cleanup();return
        if m=='blocker':
            self.begin('ally');self.emit('begin_blockers');self.emit('block','enemy',other='ally',value=1)
            # Complete declarations before the genuine post-blocking response;
            # the attacker stays blocked after the sole blocker is destroyed.
            self.emit('advance_combat')
            self.action('enemy',pool=cost);self.resolve();self.hit('enemy',3)
            self.emit('combat_damage');self.emit('end_combat');self.state();self.cleanup();return
        self.advance();self.begin('enemy')
        if m=='short_mana':
            self.fund(p,(1,0,0,0,0,1));self.emit('require_can_activate','source',value=0)
            self.emit('begin_blockers');self.complete(damage=3);self.state();return
        self.action('enemy',pool=cost)
        if m=='target_removed':self.bounced_response('enemy')
        else:
            if m=='source_removed':self.emit('destroy','source');self.emit('refresh');self.move('source',GRAVE)
            self.resolve();self.hit('enemy',3)
        self.emit('begin_blockers');self.complete();self.state()
        if m=='next_untap':
            self.untap(source_stays=True);self.at('source','tapped',1)
            self.untap(source_stays=True);self.untap();self.at('source','tapped',0)
        elif m=='target_removed':self.untap();self.at('source','tapped',0)
        else:self.cleanup()

    def witches(self):
        m,p,q=self.mode,self.owner,self.foe
        if m=='fresh':self.emit('require_can_activate','source',value=0);self.state();return
        self.age()
        if m=='tapped':self.tap_source();self.emit('require_can_activate','source',value=0);self.state();return
        a,b=(q,p) if m=='split_players' else ('enemy','ally')
        if m=='same_target':a=b='enemy'
        if m=='walker':a,b='walker',p
        self.action(a,second=b)
        if m in ('first_removed','second_removed'):
            gone=a if m=='first_removed' else b
            self.bounced_response(gone)
            self.hit(b if m=='first_removed' else a,1)
        else:self.resolve();self.hit(a,1);self.hit(b,1)
        self.state();self.cleanup()

    def nin(self):
        m=self.mode
        if m=='fresh':
            self.fund(self.owner,(3,0,1,0,1,0));self.emit('require_can_activate','source',value=0);self.state();return
        self.age()
        x=0 if m=='x_zero' else 2 if m=='lethal_two' else 3
        target='enemy' if m=='enemy_three' else 'ally'
        replay=m=='replay'
        if replay:self.emit('capture');cut=len(self.steps)
        self.action(target,pool=(x,0,1,0,1,0),x=x)
        if m=='target_removed':self.bounced_response(target)
        else:
            if m=='source_removed':self.emit('destroy','source');self.emit('refresh');self.move('source',GRAVE)
            self.resolve();self.draw(self.cards[target][1],x);self.hit(target,x)
        self.state();self.cleanup()
        if replay:
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore')
            self.steps.extend(tail);self.emit('assert_recorded_state')

    def sharpshooter(self):
        m,q=self.mode,self.foe
        if m=='fresh':self.emit('require_can_activate','source',value=0);self.state();return
        self.age();target='walker' if m=='walker' else 'ally' if m=='own_death' else 'enemy' if m in ('foreign_death','bounce') else q
        self.action(target);self.resolve();self.hit(target,1);self.state()
        if m in ('own_death','foreign_death','noncreature_death'):
            dead='ally' if m=='own_death' else 'enemy' if m=='foreign_death' else 'noncreature'
            self.emit('destroy',dead);self.emit('refresh');self.move(dead,GRAVE);self.resolve()
            if m!='noncreature_death':self.entities['source']['tapped']=0
            self.at('source','tapped',int(m=='noncreature_death'))
        if m=='bounce':self.cast('bounce_spell','enemy');self.move('enemy',HAND);self.at('source','tapped',1)
        if m=='no_untap':
            self.untap(source_stays=True);self.untap(source_stays=True);self.at('source','tapped',1)
        self.state();self.cleanup()

    def endbringer(self):
        m,p,q=self.mode,self.owner,self.foe
        if m=='fresh':self.emit('require_can_activate','source',value=0);self.state();return
        self.age()
        if m=='draw':
            self.action(pool=(2,0,0,0,0,0),mode='Draw a card');self.resolve();self.draw(p,1);self.state();return
        if m.startswith('lock_'):
            if m=='lock_attack':self.advance()
            self.action('enemy',pool=(1,0,0,0,0,0),mode='Target cannot attack / cannot block')
            # Either lawful submenu answer must yield BOTH printed restrictions.
            # Deliberately test the other half, then complete actual combat.
            self.emit('choose_dialog',player=p,value=1 if m=='lock_attack' else 0)
            self.resolve()
            if m=='lock_attack':
                self.emit('begin_attackers');self.emit('attack','enemy',value=0);self.emit('finish_attackers')
                self.emit('begin_blockers');self.complete();self.state()
            else:
                self.begin('ally');self.emit('begin_blockers');self.emit('block','enemy',other='ally',value=0)
                self.complete(damage=7);self.state()
            self.cleanup();return
        self.action(q,mode='Damage creature or player')
        if m=='source_removed':self.emit('destroy','source');self.emit('refresh');self.move('source',GRAVE)
        self.resolve();self.hit(q,1);self.state()
        if m in ('other_untap','own_untap'):
            self.emit('require_can_activate','source',value=0)
            self.untap();self.at('source','tapped',0);self.emit('require_can_activate','source',value=1)
            if m=='own_untap':
                self.action(q,mode='Damage creature or player');self.resolve();self.hit(q,1)
                self.untap();self.at('source','tapped',0)
        self.state();self.cleanup()

    def run(self):
        self.start()
        {CAT:self.catapult,ARB:self.arbalest,WITCH:self.witches,NIN:self.nin,SHARP:self.sharpshooter,END:self.endbringer}[self.id]()

"""Whole-print adjacent tap damage mechanisms; engine-free fixture authoring."""
ARASHI,BLOOD,BULL,SEER,CRACK,SCROLL,DRILL,ANTS,RAIDER,GRANITE=7602,8895,3343,4111,9756,3113,5932,3769,7645,6680
HAMMER,JIWARI,KEEPER,KONG,CRAFTER,MAGUS,SNIPER,NIGHT,ARCHER,SCEPTER=7875,7668,3503,4221,9378,8601,7515,5048,10198,11841
SHADOW,SPARK,DOLL,THORN,ARCANIX,HUNTER,SEA,REVEKA,ZADA,TURRET=2603,6275,8685,5148,1183,387,2198,2232,15723,16679
FLY,GOBLIN,SHAMAN,RED_BLUE,ALLY='Mahamoti Djinn',"Mons's Goblin Raiders",'Soulbright Flamekin','Wee Dragonauts','Expedition Envoy'
HUNGER,BOLT,KINDRED,CHANGELING='Hunger of the Howlpack','Lightning Bolt','Boggart Shenanigans','Amoeboid Changeling'
HEAL='Renewed Faith'
CROWN,THRONE='Crown of Empires','Throne of Empires'
FOLLOW_MODES={
 ARASHI:('x_zero','x_three','own_flyer','not_flying','channel_three','channel_zero'),
 JIWARI:('x_zero','x_three','own_ground','flying_illegal','channel_three','channel_zero'),
 RAIDER:('own','foreign','fresh','short_mana','channel_own','channel_foreign'),
 BLOOD:('power_two','power_three','power_four','foreign','fresh','target_removed'),
 BULL:('own_required','enemy_required','tapped_target','fresh_target','expires','target_removed'),
 SEER:('auto_two','auto_none','manual_decline','target_removed','short_mana','fresh'),
 CRACK:('red_damage','blue_damage','mixed_damage','bounce','insufficient_support','fresh_q'),
 SCROLL:('single_name','same_names','empty_hand','target_removed','short_mana','tapped'),
 MAGUS:('single_name','same_names','empty_hand','target_removed','short_mana','fresh'),
 DRILL:('damage_own','damage_foreign','destroy_own','destroy_foreign','target_removed','fresh'),
 ANTS:('both_seats','source_removed','fresh','tapped'),HAMMER:('both_seats','source_removed','fresh','tapped'),
 ARCHER:('both_seats','source_removed','fresh','tapped'),
 GRANITE:('generic','red','own','player','tapped','short_mana'),
 KEEPER:('lower','equal','higher','life_changes','fresh','short_mana'),
 KONG:('attacked','own_turn','before_attackers','after_blockers','fresh','target_removed'),
 CRAFTER:('damage','source_leaves','shaman_return','no_support','fresh','target_removed'),
 SNIPER:('own_flyer','foreign_flyer','nonflying','next_untap','source_removed','fresh'),
 NIGHT:('damage','own_damage','bounce_own','bounce_foreign','fresh','short_mana'),
 THORN:('damage','own_damage','protect','foreign_protect','fresh','short_mana'),
 SCEPTER:('alone','own_set','foreign_set','one_missing','walker','tapped'),
 SHADOW:('damage','own_damage','topdeck','foreign_illegal','fresh','target_removed'),
 SPARK:('alone','both_goblins','kindred','count_changes','target_removed','fresh'),
 DOLL:('self_ping','chosen_self','external_damage','destroy','fresh','tapped'),
 ARCANIX:('match','miss','empty','tapped','short_mana','source_removed'),
 HUNTER:('player','walker','bounce_foreign','own_illegal','fresh','pending_damage'),
 SEA:('attacker','blocker','no_island','foreign_island','source_removed','idle'),
 REVEKA:('player','own','next_untap','target_removed','fresh','tapped'),
 ZADA:('cohort','fresh_ally','no_ally','foreign_ally','tapped_ally','first_strike'),
 TURRET:('earn','damage','walker','opponent_energy','tapped','source_removed'),
}
ALL_MODES={**MODES,**FOLLOW_MODES}
HUMAN_ONLY={(SEER,'manual_decline')}
WITNESSES|={FLY,GOBLIN,SHAMAN,RED_BLUE,ALLY,HUNGER,BOLT,KINDRED,CHANGELING,CROWN,THRONE,HEAL}
EXTRA_GAPS={
 SCROLL:['A legal name present in a singleton/all-identical hand makes the random reveal outcome independent of RNG. Arbitrary names absent from hand are not exposed by this handler’s hand-card selector.'],
 MAGUS:['Same-name hands remove random outcome assumptions; arbitrary names outside the offered hand are an explicit unexercised selector boundary.'],
 SEER:['Human manual decline and automatic all-red/none choices are separate. No AI preference is asserted as a rules defect.'],
 ARCANIX:['The controlled name branches target the human seat for either source controller; AI arbitrary-name strategy is not a rules expectation.'],
 CRACK:['Three legal hybrid payment mixtures use exactly the available blue/red pips; no overfunded payment. Other same-name copies and layered control changes are unexercised.'],
 CRAFTER:['Goblin and Shaman positives, no-support self-sacrifice, and real returned new object are covered. No illegal-subtype fallback is sent to its imperfect selector.'],
 SEA:['Damage is expected at the actual end-combat event, not activation resolution. Multiplayer attack-recipient selection is unavailable.'],
 TURRET:['Planeswalker eligibility is probed with the Oracle-correct legal result before a separate legal player activation; the current native PLAYERS-only selector rejects a planeswalker, so no illegal target is sent. Opponent energy is generated by the opponent’s actual Turret and remains in that player’s pool.'],
}
GAPS={**BOUNDARIES,**{c:EXTRA_GAPS.get(c,['Finite pilot matrix covers actual printed actions, costs and typed scope; multiplayer and arbitrary replacement layers are outside this two-seat fixture.']) for c in FOLLOW_MODES}}

class FollowBoard(Board):
    def build(self):
        p,q,c,m=self.owner,self.foe,self.id,self.mode
        super().build()
        if m=='tapped' and 'tap_spell' not in self.cards:self.add('tap_spell',TAP,q,HAND)
        if m=='target_removed' and 'bounce_spell' not in self.cards:self.add('bounce_spell',BOUNCE,q,HAND)
        if c in (ARASHI,JIWARI,ANTS,HAMMER,ARCHER,SNIPER):
            self.add('own_flyer',FLY,p);self.add('foe_flyer',FLY,q)
        if c in (SNIPER,SEA):self.add('island','Island',q if m!='foreign_island' else p)
        if c==BULL:
            self.add('other_attacker',BEAR,p);self.add('tap_spell',TAP,q,HAND)
            if m=='fresh_target':
                # Actual paid Grizzly Bears, not an initial sick-state setter.
                self.cards['ally'][2]=HAND
                self.setup=[(r,s,HAND if r=='ally' else z,i,f) for r,s,z,i,f in self.setup]
        if c==BLOOD:
            for i in range(2):self.add(f'counter_{i}',HUNGER,p,HAND)
        if c==SEER:
            if m!='auto_none':
                for i in range(2):self.add(f'red_{i}',BOLT,p,HAND)
            self.add('nonred',LAND,p,HAND)
        if c in (SCROLL,MAGUS):
            if m!='empty_hand':self.add('named',LAND,p,HAND)
            if m=='same_names':self.add('named2',LAND,p,HAND)
        if c==CRACK:
            for i in range(2):
                if m!='insufficient_support' or i==0:self.add(f'support_{i}',RED_BLUE,p)
                self.add(f'tap_{i}',TAP,q,HAND)
            self.add('tap_source_card',TAP,q,HAND)
        if c==CRAFTER:
            # The no-support fixture has no other own permanent at all.
            self.cards.pop('ally');self.entities.pop('ally');self.owners.pop('ally')
            self.setup=[s for s in self.setup if s[0]!='ally']
            if m!='no_support':self.add('champion',SHAMAN if m=='shaman_return' else GOBLIN,p)
        if c==SCEPTER:
            if m in ('own_set','foreign_set','one_missing'):
                s=q if m=='foreign_set' else p;self.add('crown',CROWN,s)
                if m!='one_missing':self.add('throne',THRONE,s)
        if c==SPARK:
            if m in ('both_goblins','count_changes','kindred'):
                self.add('own_goblin',GOBLIN,p);self.add('enemy_goblin',GOBLIN,q)
            if m=='kindred':self.add('kindred',KINDRED,p);self.add('changeling',CHANGELING,q)
        if c==DOLL and m=='external_damage':self.add('bolt',BOLT,q,HAND)
        if c==THORN and m in ('protect','foreign_protect'):self.add('bolt',BOLT,q,HAND)
        if c==ARCANIX:
            if m!='empty':self.add('top',LAND,0,LIBRARY)
        if c==HUNTER and m=='walker' and 'walker' not in self.cards:self.add('walker',WALKER,q,HAND)
        if c==SEA and m=='no_island':
            self.cards.pop('island');self.entities.pop('island');self.owners.pop('island');self.setup=[s for s in self.setup if s[0]!='island']
        if c==ZADA:
            if m!='no_ally':self.add('cohort_ally',ALLY,q if m=='foreign_ally' else p,HAND if m=='fresh_ally' else FIELD)
            if m=='tapped_ally':self.add('tap_ally',TAP,q,HAND)
        if c==DRILL:self.add('own_land',LAND,p)
        if c==KEEPER and m=='life_changes':self.add('life_spell',HEAL,p,HAND)
        if c==TURRET and m=='opponent_energy':self.add('enemy_turret',self.name,q,HAND)
        replacement=('ally',GIANT) if c==SEA and m=='blocker' else ('enemy',BEAR) if c==ZADA and m=='first_strike' else None
        if replacement:
            ref,name=replacement;self.cards[ref][0]=name
            self.setup=[(r,s,z,self.rows[name]['csvid'] if r==ref else i,f) for r,s,z,i,f in self.setup]
            self.entities[ref].update(power=int(self.oracle[name]['power']),toughness=int(self.oracle[name]['toughness']))
        self.energy=[0,0]

    def source_cost(self):
        if self.id==CRACK:return (1,0,2,0,0,0)
        return super().source_cost()

    def start(self):
        self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1)
        self.fund(0,ZERO);self.fund(1,ZERO)
        if self.id==HUNTER and self.mode=='bounce_foreign' and self.owner==1:
            self.life[self.owner]=12;self.emit('set_life',player=self.owner,value=12)
        if self.mode.startswith('channel_'):self.state();return
        if self.id in (DOLL,CRAFTER):
            self.cast('source',resolve=False)
            if self.id==DOLL:self.emit('choose_player',player=self.owner,value=self.owner if self.mode=='chosen_self' else self.foe)
            elif self.mode!='no_support':self.emit('choose_target','champion',player=self.owner)
            self.resolve();self.move('source',FIELD)
            self.entities['source']['sick']=1
            if self.id==CRAFTER:
                if self.mode=='no_support':self.move('source',GRAVE)
                else:self.move('champion',EXILE)
        else:self.cast('source')
        if self.mode=='walker':self.cast('walker')
        self.state()

    def state(self,stack=0):
        start=len(self.steps);super().state()
        s=self.steps[start];assert s[0]=='assert_stack'
        self.steps[start]=tuple(s[:5])+(stack,)+tuple(s[6:])
        if hasattr(self,'energy'):
            for p in (0,1):self.emit('assert_energy',player=p,value=self.energy[p])

    def fees(self):
        c=self.id
        return {GRANITE:(3,0,0,0,0,0),BULL:(2,0,0,0,0,0),SEER:(2,0,0,0,1,0),SCROLL:(3,0,0,0,0,0),
                MAGUS:(3,0,0,0,0,0),KEEPER:(0,0,0,0,1,0),RAIDER:(2,0,0,0,1,0),ARCANIX:(3,0,0,0,0,0),
                NIGHT:(0,0,0,0,2,0),THORN:(0,0,0,0,2,0),SHADOW:(0,0,0,0,1,0)}.get(c,ZERO)

    def action(self,*args,**kwargs):
        start=len(self.steps);super().action(*args,**kwargs)
        if self.id in (TURRET,HUNTER):
            # These exact handlers legitimately auto-select a sole available
            # nonmana mode. The host still verifies the actual parent ability.
            for i in range(start,len(self.steps)):
                s=self.steps[i]
                if s[0]=='choose_activation_mode':self.steps[i]=tuple(s[:5])+(1,)+tuple(s[6:])

    def untap(self,*,source_stays=False,stays=()):
        self.advance();self.emit('untap_step',player=self.active,value=1)
        for ref,(_,seat,z) in self.cards.items():
            if seat==self.active and z==FIELD:self.entities[ref]['tapped']=0
        for ref in stays:self.entities[ref]['tapped']=1
        if source_stays:self.entities['source']['tapped']=1
        self.emit('turn',player=self.active,value=0);self.state()

    def fresh_or_tapped(self):
        if self.mode=='fresh':
            self.fund(self.owner,self.fees());self.emit('require_can_activate','source',value=0);self.state();return True
        if 'Creature' in self.oracle[self.name]['type_line']:self.age()
        if self.mode=='tapped':
            self.tap_source();self.fund(self.owner,self.fees());self.emit('require_can_activate','source',value=0);self.state();return True
        if self.mode=='short_mana':
            self.fund(self.owner,ZERO);self.emit('require_can_activate','source',value=0);self.state();return True
        return False

    def amount(self,target,n,*,removed=False):
        if removed:self.bounced_response(target)
        else:self.resolve();self.hit(target,n)
        self.state();self.cleanup()

    def generic_damage(self):
        c,m,p,q=self.id,self.mode,self.owner,self.foe
        if self.fresh_or_tapped():return
        if c==BLOOD:
            n=0 if m=='power_two' else 1 if m=='power_three' else 2
            for i in range(n):
                self.cast(f'counter_{i}','source');self.entities['source']['power']+=1;self.entities['source']['toughness']+=1
                self.at('source','plus1_counters',i+1)
            if n<2:self.emit('require_can_activate','source',value=0);self.state();return
        if c==KEEPER:
            if m in ('lower','life_changes'):self.life[p]=18
            elif m=='higher':self.life[p]=22
            self.emit('set_life',player=p,value=self.life[p]);self.emit('refresh')
            if m in ('equal','higher'):
                self.fund(p,self.fees());self.emit('require_can_activate','source',value=0);self.state();return
        target='enemy' if m=='target_removed' else p if m=='own' and c==REVEKA else 'ally' if m in ('own','power_four') else 'walker' if m=='walker' else q if c in (KEEPER,REVEKA,SCEPTER) or m=='player' else 'enemy'
        n=4 if c==BLOOD else 2 if c in (KEEPER,REVEKA,RAIDER) else 1
        if c==SCEPTER and m=='own_set':n=3
        pool=self.fees()
        if c==GRANITE and m=='red':pool=(0,0,0,0,1,0)
        self.action(None if c==KEEPER else target,pool=pool)
        if c==KEEPER and m=='life_changes':
            # The target qualification is checked at activation only.
            self.cast('life_spell',resolve=False);self.life[p]+=6;self.move('life_spell',GRAVE)
        if m=='target_removed':self.bounced_response(target)
        else:self.resolve();self.hit(target,n)
        self.state()
        if c==REVEKA and m=='next_untap':
            self.untap(source_stays=True);self.untap(source_stays=True);self.at('source','tapped',1)
            self.untap(source_stays=True);self.untap();self.at('source','tapped',0)
        self.cleanup()

    def area(self,*,channel=False):
        c,m,p=self.id,self.mode,self.owner
        if channel:
            x=0 if m=='channel_zero' else 3
            color=3 if c==ARASHI else 4
            pool=[0]*6;pool[0]=x;pool[color]=2 if c==ARASHI else 3
            self.fund(p,pool);self.emit('require_can_activate_hand','source',value=1)
            self.emit('choose_dialog',player=p,value=1) # actual RulesEngine hand-ability menu
            self.emit('choose_x',player=p,value=x);self.emit('activate_hand','source',value=1)
            self.pools[p]=list(ZERO);self.move('source',GRAVE);self.observe_mana();self.emit('assert_stack',value=1)
        else:
            if self.fresh_or_tapped():return
            self.action()
        if m=='source_removed':self.emit('destroy','source');self.emit('refresh');self.move('source',GRAVE)
        self.resolve()
        n=x if channel else 4 if c==HAMMER else 1
        hit_flying=c in (ARASHI,ARCHER)
        for ref,(name,seat,z) in list(self.cards.items()):
            if z!=FIELD or 'Creature' not in self.oracle[name]['type_line']:continue
            flying='Flying' in self.oracle[name].get('keywords',[])
            if flying!=hit_flying or c==ANTS and ref=='source':continue
            self.hit(ref,n)
        if c==HAMMER:self.hit(0,4);self.hit(1,4)
        self.state();self.cleanup()

    def channel(self):
        c,m,p=self.id,self.mode,self.owner
        if m.startswith('channel_'):
            if c!=RAIDER:self.area(channel=True);return
            target='ally' if m=='channel_own' else 'enemy'
            self.fund(p,(3,0,0,0,1,0));self.emit('require_can_activate_hand','source',value=1)
            self.emit('choose_dialog',player=p,value=1) # actual RulesEngine hand-ability menu
            self.emit('choose_target',target,player=p);self.emit('activate_hand','source',value=1)
            self.pools[p]=list(ZERO);self.move('source',GRAVE);self.observe_mana();self.emit('assert_stack',value=1)
            self.amount(target,4);return
        if c==RAIDER:self.generic_damage();return
        self.age();color=3 if c==ARASHI else 4
        if m in ('not_flying','flying_illegal'):
            self.fund(p,tuple(3 if i==0 else 1 if i==color else 0 for i in range(6)))
            self.probe('enemy' if c==ARASHI else 'foe_flyer',0);self.state();return
        x=0 if m=='x_zero' else 3
        target='own_flyer' if m=='own_flyer' else 'ally' if m=='own_ground' else 'foe_flyer' if c==ARASHI else 'enemy'
        pool=[0]*6;pool[0]=x;pool[color]=1
        self.action(target,pool=pool,x=x);self.amount(target,x)

    def blood_fresh(self):
        # Sickness independently excludes a legally high-power source.
        for i in range(2):
            self.cast(f'counter_{i}','source');self.entities['source']['power']+=1;self.entities['source']['toughness']+=1
        self.at('source','plus1_counters',2);self.emit('require_can_activate','source',value=0);self.state()

    def modal(self):
        c,m,p,q=self.id,self.mode,self.owner,self.foe
        if self.fresh_or_tapped():return
        if c==NIGHT:
            bounce=m.startswith('bounce');target='ally' if m.endswith('own') or m=='own_damage' else 'enemy'
            pool=(0,0,2,0,0,0) if bounce else (0,0,0,0,2,0)
            self.action(target,pool=pool,mode='Bounce a creature' if bounce else 'Deal 2 damages')
            self.resolve()
            if bounce:self.move(target,HAND)
            else:self.hit(target,2)
        elif c==THORN:
            protect=m in ('protect','foreign_protect');target='enemy' if m in ('damage','foreign_protect') else 'ally'
            self.action(target,pool=(0,0,0,0,0,2) if protect else (0,0,0,0,2,0),mode='Give protection' if protect else 'Deal 2 damages')
            if protect:self.emit('choose_color',player=p,value=4)
            self.resolve()
            if protect:
                self.emit('can_target_creature','bolt',other=target,value=0)
            else:self.hit(target,2)
        elif c==SHADOW:
            if m=='foreign_illegal':
                self.fund(p,(0,0,1,0,0,0));self.probe('enemy',0,0);self.state();return
            top=m=='topdeck';target='ally' if top or m=='own_damage' else 'enemy'
            self.action(target,pool=(0,0,1,0,0,0) if top else (0,0,0,0,1,0),mode='Put on top of deck' if top else 'Damage target & yourself')
            if m=='target_removed':self.bounced_response(target)
            else:
                self.resolve()
                if top:self.move(target,LIBRARY);self.emit('assert_zone_card',player=self.owners[target],zone=LIBRARY,index=0,value=self.rows[self.cards[target][0]]['csvid'])
                else:self.hit(target,1);self.hit(p,1)
        else:
            bounce=m=='bounce_foreign'
            if bounce or m=='own_illegal':self.advance();self.begin('enemy')
            if m=='own_illegal':
                self.fund(p,(1,0,0,0,0,2));self.probe('ally',0,1)
                self.emit('begin_blockers');self.complete(damage=7);self.state();return
            target='enemy' if bounce else 'walker' if m=='walker' else q
            self.action(target,pool=(1,0,0,0,0,2) if bounce else ZERO,mode='Bounce creature' if bounce else 'Damage player')
            if m=='pending_damage':self.state(stack=1) # real ability remains pending; damage has not resolved
            self.resolve()
            if bounce:self.move(target,HAND)
            else:self.hit(target,1)
            if bounce:self.emit('begin_blockers');self.complete()
        self.state()
        if c==THORN and m in ('protect','foreign_protect'):
            self.cleanup();self.emit('can_target_creature','bolt',other=target,value=1);return
        self.cleanup()

    def sniper(self):
        m=self.mode
        if self.fresh_or_tapped():return
        if m=='nonflying':self.probe('enemy',0);self.state();return
        target='own_flyer' if m=='own_flyer' else 'foe_flyer'
        self.action(target)
        self.resolve();self.hit(target,1);self.entities[target]['tapped']=1;self.state()
        if m=='source_removed':self.emit('destroy','source');self.emit('refresh');self.move('source',GRAVE)
        if m in ('next_untap','source_removed'):
            # Target is the opposing flyer. Real next/second own untaps.
            self.untap(stays=(target,));self.at(target,'tapped',1)
            self.untap();self.untap();self.entities[target]['tapped']=0;self.at(target,'tapped',0)
        self.cleanup()

    def driller(self):
        m,p,q=self.mode,self.owner,self.foe
        if self.fresh_or_tapped():return
        target='own_land' if m.endswith('own') else 'noncreature'
        self.action(target)
        if m=='target_removed':
            self.emit('destroy',target);self.emit('refresh');self.move(target,GRAVE);self.resolve()
        else:
            seat=self.cards[target][1];destroy=m.startswith('destroy')
            self.emit('choose_dialog',player=seat,value=int(destroy));self.resolve()
            if destroy:self.move(target,GRAVE)
            else:self.hit(seat,2)
        self.state();self.cleanup()

    def spark(self):
        m=self.mode
        if self.fresh_or_tapped():return
        self.action('enemy')
        if m=='count_changes':self.emit('destroy','enemy_goblin');self.emit('refresh');self.move('enemy_goblin',GRAVE)
        if m=='target_removed':self.bounced_response('enemy')
        else:
            self.resolve()
            amount=1+sum(self.cards.get(r,['',0,GRAVE])[2]==FIELD for r in ('own_goblin','enemy_goblin','kindred','changeling'))
            self.hit('enemy',amount);self.hit(self.owner,amount)
        self.state();self.cleanup()

    def doll(self):
        m,p,q=self.mode,self.owner,self.foe
        if self.fresh_or_tapped():return
        chosen=p if m=='chosen_self' else q
        if m=='destroy':self.emit('destroy','source');self.emit('refresh');self.at('source','in_play',1)
        elif m=='external_damage':self.cast('bolt','source');self.hit('source',3);self.cards['source'][2]=FIELD;self.hit(chosen,3)
        else:
            self.action();self.resolve();self.hit('source',1);self.cards['source'][2]=FIELD;self.hit(chosen,1)
        self.state();self.cleanup()

    def reveal(self):
        c,m,p,q=self.id,self.mode,self.owner,self.foe
        if self.fresh_or_tapped():return
        target=0 if c==ARCANIX else 'enemy' if m=='target_removed' else q
        self.action(target,pool=self.fees())
        if m=='target_removed':self.bounced_response(target);self.state();return
        if c==SEER:
            if p==0:self.emit('choose_dialog',player=0,value=int(m=='manual_decline'))
            amount=0 if m in ('auto_none','manual_decline') else 2
            if m=='manual_decline':self.emit('choose_zone',player=0,value=-1)
            elif amount:self.emit('choose_zone',player=0,value=-1) # informational shown red-card list
            self.resolve()
            if amount:self.emit('assert_offered_count',value=amount)
            self.hit(q,amount)
        elif c in (SCROLL,MAGUS):
            if m!='empty_hand':
                self.emit('choose_zone_card',player=p,value=self.rows[LAND]['csvid'])
                if p==1:self.emit('choose_dialog',player=0,value=0) # explicit AI Names notice
                self.emit('choose_dialog',player=p,value=0) # reveal_card actual acknowledgement
            self.resolve()
            if m!='empty_hand':self.hit(q,2)
        else:
            if m=='source_removed':self.emit('destroy','source');self.emit('refresh');self.move('source',GRAVE)
            self.emit('choose_card_name',player=0,value=self.rows['Island' if m=='miss' else LAND]['csvid'])
            if m!='empty':self.emit('choose_dialog',player=p,value=0)
            self.resolve()
            if m in ('match','source_removed'):self.move('top',HAND)
            else:
                if m!='empty':self.move('top',GRAVE)
                self.hit(0,2)
        self.state();self.cleanup()

    def crafter(self):
        m=self.mode
        if m=='no_support':self.emit('require_can_activate','source',value=0);self.state();return
        if m=='fresh':self.emit('require_can_activate','source',value=0);self.state();return
        self.age();self.action(self.foe if m not in ('target_removed',) else 'enemy')
        if m=='target_removed':self.bounced_response('enemy')
        else:self.resolve();self.hit(self.foe,3)
        self.state()
        if m in ('source_leaves','shaman_return'):
            self.emit('destroy','source');self.emit('refresh');self.resolve();self.move('source',GRAVE);self.move('champion',FIELD)
            self.emit('bind_permanent_copy','champion',player=self.owner,index=0,value=self.rows[self.cards['champion'][0]]['csvid'])
            self.entities['champion']['sick']=1;self.state()
        self.cleanup()

    def crackleburr(self):
        m,p,q=self.mode,self.owner,self.foe
        if m!='fresh_q':self.age()
        if m=='insufficient_support':
            self.fund(p,(0,0,2,0,0,0));self.emit('require_can_activate','source',value=0);self.state();return
        bounce=m in ('bounce','fresh_q')
        if bounce:
            for ref,spell in [('source','tap_source_card'),('support_0','tap_0'),('support_1','tap_1')]:
                self.cast(spell,ref,resolve=False);self.emit('choose_dialog',player=q,value=0);self.resolve();self.move(spell,GRAVE);self.entities[ref]['tapped']=1
            if m=='fresh_q':
                self.fund(p,(0,0,2,0,0,0));self.emit('require_can_activate','source',value=0);self.state();return
        pool=(0,0,0,0,2,0) if m=='red_damage' else (0,0,1,0,1,0) if m=='mixed_damage' else (0,0,2,0,0,0)
        self.fund(p,pool);self.emit('require_can_activate','source',value=1)
        for r in ('support_0','support_1','enemy'):self.emit('choose_target',r,player=p)
        self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.observe_mana()
        for r in ('source','support_0','support_1'):self.entities[r]['tapped']=int(not bounce);self.at(r,'tapped',int(not bounce))
        self.resolve()
        if bounce:self.move('enemy',HAND)
        else:self.hit('enemy',3)
        self.state();self.cleanup()

    def required(self):
        c,m,p,q=self.id,self.mode,self.owner,self.foe
        if c==KONG and m=='fresh':self.emit('require_can_activate','source',value=0);self.state();return
        self.age()
        if c==BULL:
            target='enemy' if m=='enemy_required' else 'ally'
            if m=='enemy_required':self.advance()
            if m=='fresh_target':self.cast('ally')
            if m=='tapped_target':
                self.cast('tap_spell',target,resolve=False);self.emit('choose_dialog',player=q,value=0);self.resolve();self.move('tap_spell',GRAVE);self.entities[target]['tapped']=1
            self.action(target,pool=(2,0,0,0,0,0))
            if m=='target_removed':self.bounced_response(target);self.state();return
            self.resolve();self.hit(target,1);self.state()
            if m=='expires':self.cleanup();self.advance();self.advance()
            self.emit('begin_required_attackers')
            required=m not in ('tapped_target','fresh_target','expires')
            self.emit('can_finish_attackers',value=int(not required))
            if required:self.emit('attack',target,value=1);self.entities[target]['tapped']=1
            self.emit('finish_attackers');self.emit('begin_blockers');self.complete(damage=self.entities[target]['power'] if required else 0)
            self.state();self.cleanup();return
        if c==KONG:
            if m=='fresh':self.emit('require_can_activate','source',value=0);self.state();return
            if m=='own_turn':self.begin('ally');self.emit('require_can_activate','source',value=0);self.emit('begin_blockers');self.complete(damage=7);self.state();return
            self.advance()
            if m=='before_attackers':self.emit('require_can_activate','source',value=0);self.state();return
            self.begin('enemy')
            if m=='after_blockers':
                self.emit('begin_blockers');self.emit('advance_combat');self.emit('require_can_activate','source',value=0)
                self.emit('combat_damage');self.emit('end_combat');self.hit(p,7);self.state();return
            self.action('enemy')
            if m=='target_removed':self.bounced_response('enemy')
            else:self.resolve();self.hit('enemy',2)
            self.emit('begin_blockers');self.complete(damage=0 if m=='target_removed' else 7);self.state();self.cleanup();return
        # Dwarven Sea Clan's damage happens at end combat, after damage.
        if m=='idle':self.probe('enemy',0);self.state();return
        if m=='blocker':
            self.begin('ally');self.emit('begin_blockers');self.emit('block','enemy',other='ally',value=1);self.emit('advance_combat')
        else:self.advance();self.begin('enemy')
        if m in ('no_island','foreign_island'):
            self.probe('enemy',0)
            self.emit('begin_blockers');self.complete(damage=7);self.state();return
        self.action('enemy');self.resolve();self.at('enemy','damage',0)
        if m=='source_removed':self.emit('destroy','source');self.emit('refresh');self.move('source',GRAVE)
        if m=='blocker':
            self.emit('combat_damage');self.hit('ally',7);self.hit('enemy',3);self.emit('end_combat');self.hit('enemy',2)
        else:
            self.emit('begin_blockers');self.complete(damage=7);self.hit('enemy',2)
        self.state();self.cleanup()

    def zada(self):
        m,p=self.mode,self.owner
        self.age()
        if m=='first_strike':
            self.begin('source');self.emit('begin_blockers');self.emit('block','enemy',other='source',value=1)
            self.complete();self.hit('enemy',2);self.state();self.cleanup();return
        if m=='fresh_ally':self.cast('cohort_ally')
        if m=='tapped_ally':
            self.cast('tap_ally','cohort_ally',resolve=False);self.emit('choose_dialog',player=self.foe,value=0)
            self.resolve();self.move('tap_ally',GRAVE);self.entities['cohort_ally']['tapped']=1
        if m in ('no_ally','foreign_ally','tapped_ally'):
            self.emit('require_can_activate','source',value=0);self.state();return
        self.emit('require_can_activate','source',value=1);self.emit('choose_target','cohort_ally',player=p)
        self.emit('choose_player',player=p,value=self.foe);self.emit('activate','source',value=1)
        self.entities['source']['tapped']=1;self.entities['cohort_ally']['tapped']=1
        self.resolve();self.hit(self.foe,1);self.state();self.cleanup()

    def turret(self):
        m,p,q=self.mode,self.owner,self.foe
        if m=='tapped':self.tap_source();self.emit('require_can_activate','source',value=0);self.state();return
        if m=='opponent_energy':
            self.cast('enemy_turret')
            for i in range(3):
                if i:self.untap();self.untap()
                self.emit('require_can_activate','enemy_turret',value=1)
                self.emit('choose_activation_mode','enemy_turret',prop='Add energy',player=q,value=1)
                self.emit('activate','enemy_turret',value=1);self.emit('require_activation_mode',value=1)
                self.entities['enemy_turret']['tapped']=1;self.resolve();self.energy[q]+=1;self.state()
            self.action(mode='Add energy');self.resolve();self.energy[p]+=1;self.state();return
        times=1 if m=='earn' else 3
        for i in range(times):
            if i:self.untap();self.untap()
            self.action(mode='Add energy');self.resolve();self.energy[p]+=1;self.state()
        if m=='earn':return
        self.untap();self.untap()
        if m=='walker':self.emit('probe_activation_target','source',other='walker',index=1,value=1)
        target=q
        self.action(target,mode='Deal 2 damage to a player or planeswalker');self.energy[p]-=3
        if m=='source_removed':self.emit('destroy','source');self.emit('refresh');self.move('source',GRAVE)
        self.resolve();self.hit(target,2);self.state();self.cleanup()

    def run(self):
        self.start()
        c,m=self.id,self.mode
        if c in (ARASHI,JIWARI,RAIDER):self.channel()
        elif c in (ANTS,HAMMER,ARCHER):self.area()
        elif c==BLOOD and m=='fresh':self.blood_fresh()
        elif c in (BLOOD,GRANITE,KEEPER,SCEPTER,REVEKA):self.generic_damage()
        elif c in (NIGHT,THORN,SHADOW,HUNTER):self.modal()
        elif c==SNIPER:self.sniper()
        elif c==DRILL:self.driller()
        elif c==SPARK:self.spark()
        elif c==DOLL:self.doll()
        elif c in (SEER,SCROLL,MAGUS,ARCANIX):self.reveal()
        elif c==CRAFTER:self.crafter()
        elif c==CRACK:self.crackleburr()
        elif c in (BULL,KONG,SEA):self.required()
        elif c==ZADA:self.zada()
        elif c==TURRET:self.turret()
        else:raise AssertionError(c)

"""Strict whole-Oracle extension contract for the private tap-damage model."""
ZONES=('hand','battlefield','library','graveyard','exile')
INDEXED={'probe_activation_target','assert_zone_multiplicity','assert_matching_permanents','bind_permanent_copy','assert_zone_card'}
ZONE_OPS={'assert_zone','assert_zone_multiplicity','assert_zone_card'}
SEATED=ZONE_OPS|INDEXED|{'set_mana','assert_mana','assert_life','assert_energy','set_life','turn','untap_step','upkeep_step',
    'choose_x','choose_color','choose_regeneration','choose_priority','choose_trigger','choose_target','choose_player','choose_dialog',
    'choose_zone','choose_zone_card','choose_number','choose_card_name','choose_done_target','choose_cancel_target'}
VALUED=SEATED|{'assert_stack','assert_card','assert_unused_choices','cast','present_ai_dialogs','can_target_creature',
    'require_can_activate','require_activation_mode','activate','attack','block','play_land','assert_counter','can_finish_attackers',
    'activate_hand','require_can_activate_hand','assert_offered_count'}
VALUED-={'untap_step','upkeep_step','choose_target','choose_done_target','choose_cancel_target','choose_priority'}

def operation(row):
    op,ref,other,prop,player,value,zone,index,color=row
    step={'op':op}
    if ref:step['ref']=ref
    if other:step['other']=other
    if prop:step['mode_label' if op=='choose_activation_mode' else 'counter_kind' if op=='assert_counter' else 'property']=prop
    if op=='choose_activation_mode':step.update(player=player,fallback_color=color,allow_auto_nonmana=bool(value))
    if op in SEATED:step['player']=player
    if op in VALUED:step['value']=value
    if op in ZONE_OPS:step['zone']=ZONES[zone]
    if op in INDEXED:step['index']=index
    if op in ('set_mana','assert_mana'):step['color']=color
    return step

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)

def classify(record,csvid):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(record,pin['oracle']) or csvid not in ALL_MODES or pin['registry']['csvid']!=csvid or record.get('layout')!='normal' or record.get('selected_face') or record.get('card_faces'):
        raise ValueError('complete pinned normal tap-damage primary required')
    return dict(csvid=csvid,mana_cost=record['mana_cost'])

def variants(shape):
    c=shape['csvid']
    return [f'{m}_{p}' for m in ALL_MODES[c] for p in ((0,) if (c,m) in HUMAN_ONLY else (0,1))]

def validate_variants(shape,selected):
    if type(selected) is not list or not selected or any(type(x) is not str for x in selected) or len(set(selected))!=len(selected) or set(selected)-set(variants(shape)):
        raise ValueError('distinct exact tap-damage variants required')

def spec(declaration,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin:raise ValueError('whole pinned primary required')
    shape=classify(record,pin['registry']['csvid'])
    if declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int or declaration['version']!=2 or declaration.get('oracle_text')!=record['oracle_text'] or not exact(declaration.get('params'),shape):
        raise ValueError('exact whole Oracle tap-damage declaration required')
    validate_variants(shape,declaration.get('variants'));return dict(shape,family=FAMILY)

def validate_witnesses(oracle,rows):
    pinned=profiles()
    if set(pinned)!={'sources','witnesses'} or set(pinned['witnesses'])!=WITNESSES or {p['registry']['csvid'] for p in pinned['sources'].values()}!=ALL_MODES.keys():
        raise ValueError('complete source/witness identity ledger required')
    for group,entries in pinned.items():
        for name,pin in entries.items():
            if not exact(oracle.get(name),pin['oracle']) or not exact(rows.get(name),pin['registry']):raise ValueError('pinned card changed: '+name)
            if group=='sources':
                if rows[name]['kind']!='card' or rows[name]['handler'] in (None,'NULL','0','card_dummy'):raise ValueError('implemented primary required')
                classify(oracle[name],rows[name]['csvid'])
            elif name!=TOKEN and (oracle[name]['layout']!='normal' or rows[name]['kind']!='card'):raise ValueError('normal independent witness required')
            elif name==TOKEN and (rows[name]['csvid']!=18833 or not oracle[name]['type_line'].startswith('Token Creature')):raise ValueError('independent generated Squirrel identity required')

def expand(name,csvid,declaration,shape,selected,rows,oracle):
    validate_variants(shape,selected);validate_witnesses(oracle,rows)
    if rows[name]['csvid']!=csvid or shape['csvid']!=csvid:raise ValueError('exact source identity required')
    names={rows[n]['csvid']:n for n in WITNESSES|{name}};result=[]
    for variant in selected:
        mode,seat=variant.rsplit('_',1)
        board=(FollowBoard if csvid in FOLLOW_MODES else Board)(rows[name],mode,int(seat),rows,oracle);board.run()
        setup=[dict(name=names[c],ref=r,player=p,zone=ZONES[z],**({'state':['opponent_owned']} if flags==16 else {})) for r,p,z,c,flags in board.setup]
        result.append(dict(name=label(csvid,mode,seat),card=name,fixture='empty_main',seed=SEED,setup=setup,
            steps=[operation(s) for s in board.steps],_recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],
            oracle_text=declaration['oracle_text'],untested_components=GAPS[csvid])))
    return result
