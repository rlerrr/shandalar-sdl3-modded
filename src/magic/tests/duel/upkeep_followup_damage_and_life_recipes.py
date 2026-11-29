"""Actual upkeep damage, life, conditions and independent printed costs."""

from functools import lru_cache
import json
from pathlib import Path

from upkeep_damage_and_life_recipes import Board as UpkeepBoard, ZONES, ZERO, operations
from library_search_recipes import wave6_exact as exact
from recipes import cost_from_oracle, step


FAMILY='upkeep_followup_damage_and_life'
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
SEED=3793
PREFIX='UpkeepFollowupDamageAndLifeRecipe'
BARGHEST,IDOL,KEZZERDRIX,KOOKUS=9562,3181,3182,2736
FORCE,NEAR,NECRA,OLORO,SURGE,KNOWLEDGE,ALLERGY=11741,10999,5407,13628,192,13632,352
SCYTHE,QUEST,RAKA,NUMAI,VALLEY,TAR,SANCTUARY=3861,10814,5426,7551,2345,5122,796

MODES={
    BARGHEST:('both_empty','owner_nonempty','foe_nonempty','both_nonempty','emptied_owner'),
    IDOL:('retained','transfer','no_sacrifice','removed'),
    KEZZERDRIX:('no_creatures','opposing_creature','first_strike','removed'),
    KOOKUS:('no_keeper','own_keeper','opposing_keeper','pump_trample','keeper_lost'),
    FORCE:('each_player','creature','removed'),
    NEAR:('one','two','lowered_to_one'),
    NECRA:('green','both','foreign_only'),
    OLORO:('gain_decline','paid_self_gain','foe_gain'),
    SURGE:('mixed','none','later_tapped'),
    KNOWLEDGE:('hand_count','empty','unlimited'),
    ALLERGY:('count_and_pay','decline','no_islands','tokens'),
    SCYTHE:('least','tied','empty'),
    QUEST:('two_empty','one_empty','two_nonempty','decline'),
    RAKA:('white','both','foreign_only'),
    NUMAI:('no_ogre','own_ogre','foe_ogre'),
    VALLEY:('three','four','replacement'),
    TAR:('player','self','sacrifice','offturn'),
    SANCTUARY:('both','foreign_only','dual_land'),
}
SINGLE={(QUEST,'decline')}
PILOTS={BARGHEST,IDOL,KEZZERDRIX,KOOKUS}

class Board(UpkeepBoard):
    def paid(self,ref,*,target=None):
        self.pending_cast(ref,player=self.objects[ref]['player'],target=target)
        self.resolve()
        spell_type=self.oracle[self.objects[ref]['name']]['type_line']
        self.move(ref,'graveyard' if spell_type in ('Instant','Sorcery') else 'battlefield')

    def observe_upkeep(self,seat):
        self.prepare_upkeep(seat)
        self.upkeep(seat)

    def upkeeps(self,apply):
        for seat in (self.foe,self.owner):
            self.observe_upkeep(seat)
            apply(seat)
            self.state()

    def lose(self,seat,amount):
        self.life[seat]-=amount

    def barghest(self):
        if self.mode in ('owner_nonempty','both_nonempty','emptied_owner'):
            self.add('owner_card',"Traveler's Amulet",self.owner,'hand')
        if self.mode in ('foe_nonempty','both_nonempty','emptied_owner'):
            self.add('foe_card','Forest',self.foe,'hand')
        self.cast_source()

        def hands(seat):
            nonempty=any(obj['player']==seat and obj['zone']=='hand' for obj in self.objects.values())
            if not nonempty:
                self.lose(self.foe,2)
        self.upkeeps(hands)
        if self.mode=='emptied_owner':
            self.emit('turn',player=self.owner)
            self.paid('owner_card')
            self.state()
            self.upkeeps(hands)

    def idol(self):
        if self.mode=='transfer':
            self.add('offering','Goblin Tinkerer',self.owner,'battlefield')
        elif self.mode=='no_sacrifice':
            self.add('opposing_creature','Goblin Tinkerer',self.foe,'battlefield')
        elif self.mode=='removed':
            self.add('exit','Disenchant',self.owner,'hand')
        self.cast_source()
        if self.mode=='removed':
            self.paid('exit',target='source')
            self.move('source','graveyard')
        if self.mode=='no_sacrifice':
            self.emit('can_activate',ref='source',value=0)
        self.upkeeps(lambda seat:self.lose(seat,2) if seat==self.owner and self.mode!='removed' else None)
        if self.mode!='transfer':
            return
        self.emit('turn',player=self.owner)
        self.emit('can_activate',ref='source',value=1)
        if self.owner==0:
            self.emit('choose_target',ref='offering',player=self.owner)
        self.emit('activate',ref='source',value=1)
        self.move('offering','graveyard')
        self.emit('assert_stack',value=1)
        self.assert_zone_ref('offering','graveyard',1)
        self.assert_zone_ref('source','battlefield',1)
        self.resolve()
        self.objects['source']['player']=self.foe
        self.state()
        self.upkeeps(lambda seat:self.lose(seat,2) if seat==self.foe else None)

    def kezzerdrix(self):
        first=self.mode=='first_strike'
        occupied=self.mode=='opposing_creature' or first
        if occupied:
            self.add('blocker','Serra Angel' if first else 'Goblin Tinkerer',self.foe,'battlefield')
        else:
            self.add('ally','Goblin Tinkerer',self.owner,'battlefield')
            self.add('artifact',"Traveler's Amulet",self.foe,'battlefield')
        if self.mode=='removed':
            self.add('exit','Murder',self.owner,'hand')
        self.cast_source()
        if self.mode=='removed':
            self.paid('exit',target='source')
            self.move('source','graveyard')
        self.upkeeps(lambda seat:self.lose(seat,4) if seat==self.owner and not occupied and self.mode!='removed' else None)
        if first:
            self.emit('turn',player=self.owner)
            self.emit('begin_attackers')
            self.emit('attack',ref='source',value=1)
            self.declaration_end()
            self.emit('begin_blockers')
            self.emit('block',ref='blocker',other='source',value=1)
            self.emit('advance_combat')
            self.emit('combat_damage')
            self.resolve()
            self.emit('end_combat')
            self.move('blocker','graveyard')
            self.observe('source','in_play',1)
            self.observe('source','damage',0)
            self.state()
            self.upkeeps(lambda seat:self.lose(seat,4) if seat==self.owner else None)

    def kookus_attack(self,required,*,trample=False):
        self.emit('begin_required_attackers')
        self.emit('can_finish_attackers',value=int(not required))
        if required:
            self.emit('attack',ref='source',value=1)
            self.emit('can_finish_attackers',value=1)
        self.declaration_end()
        if not required:
            self.observe('source','attacking',0)
            return
        self.emit('begin_blockers')
        if trample:
            self.emit('block',ref='blocker',other='source',value=1)
        self.emit('advance_combat')
        self.emit('combat_damage')
        self.resolve()
        self.emit('end_combat')
        if trample:
            self.move('blocker','graveyard')
            self.observe('source','damage',1)
            self.lose(self.foe,2)
        else:
            self.lose(self.foe,3)
        self.state()

    def kookus(self):
        own_keeper=self.mode in ('own_keeper','keeper_lost')
        if own_keeper or self.mode=='opposing_keeper':
            self.add('keeper','Keeper of Kookus',self.owner if own_keeper else self.foe,'battlefield')
        if self.mode=='keeper_lost':
            self.add('exit','Murder',self.owner,'hand')
        trample=self.mode=='pump_trample'
        if trample:
            self.add('blocker','Goblin Tinkerer',self.foe,'battlefield')
        self.cast_source()
        self.upkeeps(lambda seat:self.lose(seat,3) if seat==self.owner and not own_keeper else None)
        self.emit('turn',player=self.owner)
        if trample:
            self.fund(self.owner,(0,0,0,0,1,0))
            self.emit('activate',ref='source',value=1)
            self.emit('assert_stack',value=1)
            self.mana('assert_mana',self.owner)
            self.observe('source','power',3)
            self.resolve()
            self.observe('source','power',4)
        self.kookus_attack(not own_keeper,trample=trample)
        if trample:
            self.emit('advance_turn')
            self.observe('source','power',3)
        if self.mode=='keeper_lost':
            self.emit('turn',player=self.owner)
            self.paid('exit',target='keeper')
            self.move('keeper','graveyard')
            self.upkeeps(lambda seat:self.lose(seat,3) if seat==self.owner else None)
            self.emit('turn',player=self.owner)
            self.kookus_attack(True)
        self.state()

    def pilot_run(self):
        {BARGHEST:self.barghest,IDOL:self.idol,KEZZERDRIX:self.kezzerdrix,KOOKUS:self.kookus}[self.csvid]()



    def upkeep_choices(self, seat, choices=None):
        self.prepare_upkeep(seat)
        if choices:
            choices()
        self.upkeep(seat)

    def caster_start(self):
        self.emit('turn',player=self.owner)
        self.emit('present_ai_dialogs',value=1)
        for player in (0,1):
            self.fund(player,ZERO)

    def target_upkeep(self, seat, target, *, player_target=False):
        self.prepare_upkeep(seat)
        self.emit('choose_player' if player_target else 'choose_target',
                  ref='' if player_target else target,player=self.owner,
                  value=target if player_target else 0)
        self.upkeep(seat)

    def force(self):
        creature=self.mode=='creature'
        if creature:
            self.add('victim','Serra Angel',self.foe,'battlefield')
        if self.mode=='removed':
            self.add('exit','Murder',self.owner,'hand')
        self.cast_source()
        if self.mode=='removed':
            self.paid('exit',target='source')
            self.move('source','graveyard')
            self.upkeeps(lambda seat:None)
            return
        self.target_upkeep(self.foe,'victim' if creature else self.foe,player_target=not creature)
        if creature:
            self.observe('victim','damage',3)
        else:
            self.lose(self.foe,3)
        self.state()
        self.target_upkeep(self.owner,self.owner,player_target=True)
        self.lose(self.owner,3)
        self.state()

    def near(self):
        initial=3 if self.mode=='lowered_to_one' else 1 if self.mode=='one' else 2
        if self.mode=='lowered_to_one':
            self.add('shock','Shock',self.owner,'hand')
        self.life[self.owner]=initial
        self.emit('set_life',player=self.owner,value=initial)
        self.cast_source()
        if self.mode=='lowered_to_one':
            self.fund(self.owner,self.cost('shock'))
            self.emit('choose_player',player=self.owner,value=self.owner)
            self.emit('cast',ref='shock',value=1)
            self.emit('assert_stack',value=1)
            self.mana('assert_mana',self.owner)
            self.resolve()
            self.move('shock','graveyard')
            self.lose(self.owner,2)
        self.observe_upkeep(self.foe)
        self.state()
        self.observe_upkeep(self.owner)
        if self.life[self.owner]==1:
            self.emit('assert_life',player=self.foe,value=-99)
            self.emit('advance_scheduled_turn',value=-1)
        else:
            self.state()

    def color_setup(self, names):
        for index,name in enumerate(names):
            self.add(f'color_{index}',name,self.foe if self.mode=='foreign_only' else self.owner,'battlefield')

    def necra(self):
        both=self.mode=='both'
        self.color_setup(('Elvish Mystic','Serra Angel') if both else ('Elvish Mystic',))
        self.cast_source()
        self.observe_upkeep(self.foe)
        self.state()
        if self.mode=='foreign_only':
            self.observe_upkeep(self.owner)
        else:
            self.target_upkeep(self.owner,self.foe,player_target=True)
            self.lose(self.foe,3 if both else 1)
        self.state()

    def oloro(self):
        self.deck(self.owner,('Forest','Island'))
        paid=self.mode=='paid_self_gain'
        foreign=self.mode=='foe_gain'
        if paid:
            self.add('gain','Renewed Faith',self.owner,'hand')
        if foreign:
            self.add('gain','Renewed Faith',self.foe,'hand')
        self.cast_source()
        self.observe_upkeep(self.foe)
        self.state()
        self.observe_upkeep(self.owner)
        self.life[self.owner]+=2
        self.state()
        if not (paid or foreign):
            return
        player=self.foe if foreign else self.owner
        self.emit('turn',player=player)
        fee=self.cost('gain')
        if paid:
            fee[0]+=1
        self.fund(player,fee)
        self.emit('cast',ref='gain',value=1)
        self.emit('assert_stack',value=1)
        remaining=[int(paid),0,0,0,0,0]
        self.mana('assert_mana',player,remaining)
        if paid:
            self.emit('choose_dialog',player=self.owner,value=0)
        self.emit('resolve')
        self.emit('refresh')
        self.emit('assert_unused_choices',value=0)
        self.move('gain','graveyard')
        self.life[player]+=6
        if paid:
            self.draw(self.owner,1)
            self.lose(self.foe,1)
        self.state()

    def surge(self):
        no_lands=self.mode=='none'
        for player in (self.owner,self.foe):
            for index in range(3):
                self.add(f'land_{player}_{index}','Forest',player,'battlefield',
                         tapped=no_lands or index>=1+int(player==self.owner))
        self.cast_source()
        for turn,player in enumerate((self.foe,self.owner)):
            before=0 if no_lands else 1+int(player==self.owner)
            self.observe_upkeep(player)
            self.lose(player,before)
            for index in range(3):
                self.observe(f'land_{player}_{index}','tapped',0)
            self.state()
        if self.mode=='later_tapped':
            self.emit('turn',player=self.owner)
            self.emit('activate',ref=f'land_{self.owner}_0',value=1)
            self.observe(f'land_{self.owner}_0','tapped',1)
            self.fund(self.owner,ZERO)
            self.observe_upkeep(self.foe)
            self.lose(self.foe,3)
            self.state()
            self.observe_upkeep(self.owner)
            self.lose(self.owner,2)
            self.state()

    def knowledge(self):
        count=8 if self.mode=='unlimited' else 0 if self.mode=='empty' else 3
        for player in (self.owner,self.foe):
            for i in range(count if player==self.foe else 8 if self.mode=='unlimited' else 1):
                self.add(f'hand_{player}_{i}','Forest',player,'hand')
        self.cast_source()
        self.observe_upkeep(self.foe)
        self.lose(self.foe,count)
        self.state()
        self.observe_upkeep(self.owner)
        self.state()

    def allergy(self):
        token=self.mode=='tokens'
        paying=self.mode in ('count_and_pay','tokens')
        has_payment=paying or self.mode=='decline'
        for i in range(2 if has_payment else 0):
            self.add(f'fee_{i}','Island',self.owner,'battlefield')
        self.add('first','Goblin Tinkerer',self.foe,'battlefield')
        self.add('second','Fiery Hellhound',self.foe,'battlefield')
        self.add('not_red','Prodigal Sorcerer',self.foe,'battlefield')
        self.add('own_red','Goblin Tinkerer',self.owner,'battlefield')
        if token:
            self.add('fodder','Dragon Fodder',self.foe,'hand')
        self.caster_start()
        self.pending_cast('source',player=self.owner)
        if self.owner==0:
            self.emit('choose_color',player=0,value=4)
        self.resolve()
        self.move('source','battlefield')
        if token:
            self.emit('advance_turn')
            self.paid('fodder')
            for i in range(2):
                self.objects[f'token_{i}']=dict(name='Goblin',player=self.foe,zone='battlefield')
            self.emit('assert_matching_permanents',player=self.foe,index=18746,prop='token',value=1)
            self.emit('advance_turn')
        self.observe_upkeep(self.foe)
        self.lose(self.foe,2)
        self.state()
        self.prepare_upkeep(self.owner)
        if has_payment:
            self.emit('choose_dialog',player=self.owner,value=int(not paying))
        if paying:
            if self.owner==0:
                for i in range(2):
                    self.emit('choose_target',ref=f'fee_{i}',player=self.owner)
        self.upkeep(self.owner)
        if paying:
            for i in range(2):
                self.move(f'fee_{i}','graveyard')
        else:
            self.move('source','graveyard')
        self.state()

    def scythe(self):
        if self.mode!='empty':
            self.add('victim','Prodigal Sorcerer',self.foe,'battlefield')
            self.add('larger','Serra Angel',self.owner,'battlefield')
        if self.mode=='tied':
            self.add('tied','Elvish Mystic',self.owner,'battlefield')
        self.cast_source()
        self.observe_upkeep(self.foe)
        self.state()
        self.prepare_upkeep(self.owner)
        if self.mode=='tied':
            self.emit('choose_target',ref='victim',player=self.owner)
        self.upkeep(self.owner)
        if self.mode!='empty':
            self.move('victim','graveyard')
            self.observe('larger','damage',0)
        self.state()

    def quest(self):
        amount=1 if self.mode=='one_empty' else 2
        for i in range(amount):
            self.add(f'discard_{i}','Forest',self.foe,'hand')
        if self.mode=='two_nonempty':
            self.add('retained','Forest' if self.owner==0 else 'Island',self.foe,'hand')
        self.add('discard_spell','Mind Rot',self.owner,'hand')
        self.cast_source()
        self.fund(self.owner,self.cost('discard_spell'))
        self.emit('choose_player',player=self.owner,value=self.foe)
        self.emit('cast',ref='discard_spell',value=1)
        self.emit('assert_stack',value=1)
        self.mana('assert_mana',self.owner)
        self.emit('discard_policy',value=1)
        if self.owner==0:
            for i in range(amount):
                self.emit('choose_trigger_source',ref='source',player=0)
        self.resolve()
        self.move('discard_spell','graveyard')
        for i in range(amount):
            self.move(f'discard_{i}','graveyard')
        self.emit('assert_counter',ref='source',prop='quest',value=amount)
        self.state()
        self.prepare_upkeep(self.foe)
        accepted=self.mode=='two_empty'
        if accepted and self.owner==0:
            self.emit('choose_trigger_source',ref='source',player=0)
        self.upkeep(self.foe)
        if accepted:
            self.lose(self.foe,5)
        self.state()
        self.observe_upkeep(self.owner)
        self.state()

    def raka(self):
        self.add('victim','Drift of Phantasms',self.foe,'battlefield')
        both=self.mode=='both'
        self.color_setup(('Serra Angel','Prodigal Sorcerer') if both else ('Serra Angel',))
        self.cast_source()
        self.observe_upkeep(self.foe)
        self.state()
        if self.mode=='foreign_only':
            self.observe_upkeep(self.owner)
        else:
            self.target_upkeep(self.owner,'victim')
            self.observe('victim','damage',3 if both else 1)
        self.state()

    def numai(self):
        if self.mode!='no_ogre':
            self.add('ogre','Ogre Jailbreaker',self.owner if self.mode=='own_ogre' else self.foe,'battlefield')
        self.cast_source()
        self.upkeeps(lambda player:self.lose(player,2) if player==self.owner and self.mode!='own_ogre' else None)

    def valley(self):
        count=3 if self.mode=='three' else 4
        replace=self.mode=='replacement'
        if replace:
            count=1
            self.add('old',self.name,self.owner,'battlefield')
            self.add('enemy_copy',self.name,self.foe,'battlefield')
        for i in range(count-1):
            self.add(f'land_{i}','Forest',self.owner,'battlefield')
        self.caster_start()
        self.emit('play_land',ref='source',value=1)
        self.resolve()
        self.move('source','battlefield')
        if replace:
            self.move('old','graveyard')
        self.state()
        self.emit('activate',ref='source',value=1)
        self.observe('source','tapped',1)
        self.mana('assert_mana',self.owner,(1,0,0,0,0,0))
        self.fund(self.owner,ZERO)
        self.observe_upkeep(self.foe)
        if replace:
            self.life[self.foe]+=1
        self.state()
        self.observe_upkeep(self.owner)
        if count<=3:
            self.life[self.owner]+=1
        self.state()

    def tar(self):
        if self.mode in ('sacrifice','offturn'):
            self.add('victim','Serra Angel',self.foe,'battlefield')
        self.cast_source()
        self.observe_upkeep(self.foe)
        self.state()
        target=self.owner if self.mode=='self' else self.foe
        self.target_upkeep(self.owner,target,player_target=True)
        self.lose(target,1)
        self.state()
        if self.mode=='offturn':
            self.emit('advance_turn')
            self.emit('can_activate',ref='source',value=0)
        elif self.mode=='sacrifice':
            self.emit('turn',player=self.owner)
            self.emit('choose_target',ref='victim',player=self.owner)
            self.emit('activate',ref='source',value=1)
            self.move('source','graveyard')
            self.emit('assert_stack',value=1)
            self.assert_zone_ref('source','graveyard',1)
            self.resolve()
            self.move('victim','graveyard')
        self.state()

    def spiritual(self):
        for player in (self.owner,self.foe):
            if self.mode=='foreign_only' and player==self.owner:
                land='Forest'
            else:
                land='Tundra' if self.mode=='dual_land' else 'Plains'
            self.add(f'land_{player}',land,player,'battlefield')
        self.cast_source()
        for player in (self.foe,self.owner):
            self.observe_upkeep(player)
            if self.mode!='foreign_only' or player==self.foe:
                self.life[player]+=1
            self.state()

    def run(self):
        if self.csvid in PILOTS:
            self.pilot_run()
            return
        actions={
            FORCE:self.force,NEAR:self.near,NECRA:self.necra,OLORO:self.oloro,SURGE:self.surge,
            KNOWLEDGE:self.knowledge,ALLERGY:self.allergy,SCYTHE:self.scythe,QUEST:self.quest,
            RAKA:self.raka,NUMAI:self.numai,VALLEY:self.valley,TAR:self.tar,SANCTUARY:self.spiritual,
        }
        actions[self.csvid]()


@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())


def classify(record,csvid):
    pinned=profiles()['sources'].get(record.get('name'))
    if csvid not in MODES or not pinned or not exact(record,pinned['oracle']) or pinned['registry']['csvid']!=csvid:
        raise ValueError('Whole pinned upkeep follow-up required')
    return {'csvid':csvid}


def variants(model):
    csvid=model['csvid']
    return [f'{mode}_{seat}' for mode in MODES[csvid] for seat in ((0,) if (csvid,mode) in SINGLE else (0,1))]


def spec(declaration,record):
    pin=profiles()['sources'].get((record or {}).get('name'))
    if not pin:
        raise ValueError('Pinned upkeep primary required')
    model=classify(record,pin['registry']['csvid'])
    chosen=declaration.get('variants')
    if (declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int or declaration['version']!=2
            or declaration.get('oracle_text')!=record['oracle_text'] or not exact(declaration.get('params'),model)
            or not isinstance(chosen,list) or not chosen or any(type(v) is not str for v in chosen)
            or len(chosen)!=len(set(chosen)) or set(chosen)-set(variants(model))):
        raise ValueError('Exact upkeep declaration and distinct supported variants required')
    return dict(model,family=FAMILY)


def validate_witnesses(oracle,rows):
    pins=profiles()
    if set(pins)!={'sources','witnesses'} or {v['registry']['csvid'] for v in pins['sources'].values()}!=set(MODES):
        raise ValueError('Exact upkeep profile scope required')
    for kind,pinned in pins.items():
        for name,pin in pinned.items():
            row=rows.get(name,{})
            layout=oracle.get(name,{}).get('layout')
            allowed=layout=='normal' or kind=='witnesses' and layout=='token'
            if (not exact(pin,dict(oracle=oracle.get(name),registry=row)) or not allowed
                    or row.get('kind')!='card' or row.get('handler') in (None,'0','NULL','card_dummy')):
                raise ValueError(f'Changed upkeep source or witness: {name}')


def label(csvid,mode,seat):
    return f'{PREFIX}_{csvid}_{mode}_{seat}'


def expand(name,csvid,declaration,model,selected,rows,oracle):
    validate_witnesses(oracle,rows)
    if rows[name]['csvid']!=csvid or model['csvid']!=csvid or set(selected)-set(variants(model)):
        raise ValueError('Exact upkeep identity and variants required')
    by_id={row['csvid']:n for n,row in rows.items()}
    names={n:z for z,n in ZONES.items()}
    gaps={
        OLORO:['The driver has no command-zone fixture. The command-zone upkeep clause is untested.'],
        ALLERGY:['The Dragon Fodder token is derived from its actual creator, independently of the registry token-name Oracle entry.'],
    }
    output=[]
    for variant in selected:
        mode,seat=variant.rsplit('_',1)
        board=Board(csvid,name,mode,int(seat),rows,oracle)
        board.run()
        setup=[]
        for ref,player,zone,entry,flags in board.setup:
            card=dict(name=by_id[entry],ref=ref,player=player,zone=names[zone])
            if flags:
                assert flags==1
                card['state']=['tapped']
            setup.append(card)
        actions=[]
        for op,ref,other,prop,player,value,zone,index,color in board.steps:
            if op=='play_land':
                actions.append(step(op,ref=ref,value=value))
            elif op in ('begin_required_attackers',):
                actions.append(step(op))
            elif op=='can_finish_attackers':
                actions.append(step(op,value=value))
            else:
                actions.extend(operations([(op,ref,other,prop,player,value,zone,index,color)]))
        recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],
                    oracle_text=declaration['oracle_text'],covered_clauses=declaration['oracle_text'].splitlines(),
                    untested_components=gaps.get(csvid,[]))
        output.append(dict(name=label(csvid,mode,int(seat)),card=name,fixture='empty_main',seed=SEED,
                           setup=setup,steps=actions,_recipe=recipe))
    return output
