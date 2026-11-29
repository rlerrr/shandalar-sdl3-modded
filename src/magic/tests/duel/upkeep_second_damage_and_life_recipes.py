"""Paid upkeep damage, life conditions and connected printed abilities."""

from functools import lru_cache
import json
from pathlib import Path

from library_search_recipes import wave6_exact as exact
from upkeep_damage_and_life_recipes import Board as UpkeepBoard, ZERO, ZONES, operations
from recipes import cost_from_oracle, step


FAMILY='upkeep_second_damage_and_life'
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
PREFIX='UpkeepSecondDamageAndLifeRecipe'
SEED=9002
SUBVERSION,VORTEX,ENDURANCE,FALLEN=4064,6586,1537,372
STALKER,LACERATOR,JOURNAL,HUNT,MASKS,HORDE=3062,10702,11401,13654,8020,14978
ZEALOTS,PRODDER,FAIR,AXIS,PROPHET=3587,15954,16418,17348,18322
PILOTS={SUBVERSION,VORTEX,ENDURANCE,FALLEN}
MODES={
    SUBVERSION:('repeat','removed','replay'),
    VORTEX:('each_upkeep','deny_gain','removed'),
    ENDURANCE:('forty_nine','fifty','fifty_one','raised_to_fifty'),
    FALLEN:('unhit','combat_hit','blocked','bounce_return','noncombat_player','walker'),
    STALKER:('nonblack','black_and_land','foreign_only'),
    LACERATOR:('ten','eleven','cross_to_ten'),
    JOURNAL:('empty','three','unlimited'),
    HUNT:('transfer','no_gain','removed'),
    MASKS:('repeat','removed'),
    HORDE:('upkeep','dash','dash_removed'),
    ZEALOTS:('all_white','colorless','multicolor_white'),
    PRODDER:('grave','hand','land','menace','menace_pair'),
    FAIR:('two','three','search_four','search_five'),
    AXIS:('exchange','decline','equal'),
    PROPHET:('nine','ten','retained','flying'),
}
class Board(UpkeepBoard):
    def cast_source(self, *, returned=False):
        self.emit('turn',player=self.owner)
        self.fund(self.foe,ZERO)
        self.fund(self.owner,self.cost('source'))
        if returned:
            self.emit('bind_hand',ref='source',player=self.owner,value=FALLEN,index=-1)
        self.emit('cast',ref='source',value=1)
        self.emit('assert_stack',value=1)
        self.mana('assert_mana',self.owner)
        self.resolve()
        self.move('source','battlefield')
        self.inspect_source()

    def begin(self,seat):
        self.emit('turn',player=seat)
        self.emit('present_ai_dialogs',value=1)
        for player in (0,1):
            self.fund(player,ZERO)

    def cast_card(self,ref,*,target=None,destination='graveyard'):
        self.pending_cast(ref,player=self.objects[ref]['player'],target=target)
        self.resolve()
        self.move(ref,destination)

    def real_upkeep(self,seat):
        self.prepare_upkeep(seat)
        self.upkeep(seat)

    def subversion(self):
        removed=self.mode=='removed'
        if removed:
            self.add('exit','Murder' if self.csvid==MASKS else 'Disenchant',self.owner,'hand')
        self.cast_source()
        if removed:
            self.cast_card('exit',target='source')
            self.move('source','graveyard')
        replay=self.mode=='replay'
        self.real_upkeep(self.foe)
        self.state()
        if replay:
            self.emit('capture')
            self.emit('ai_roundtrip')
        self.real_upkeep(self.owner)
        if not removed:
            self.life[self.owner]+=1
            self.life[self.foe]-=1
        self.state()
        if replay:
            self.emit('restore')
            self.life[self.owner]-=1
            self.life[self.foe]+=1
            self.real_upkeep(self.owner)
            self.life[self.owner]+=1
            self.life[self.foe]-=1
            self.state()
        elif self.mode=='repeat':
            self.real_upkeep(self.foe)
            self.state()
            self.real_upkeep(self.owner)
            self.life[self.owner]+=1
            self.life[self.foe]-=1
            self.state()

    def vortex(self):
        gain=self.mode in ('deny_gain','removed')
        if gain:
            for player in (self.owner,self.foe):
                self.add(f'gain_{player}','Renewed Faith',player,'hand')
        removed=self.mode=='removed'
        if removed:
            self.add('exit','Disenchant',self.owner,'hand')
            self.add('after','Renewed Faith',self.owner,'hand')
        self.cast_source()
        for player in (self.foe,self.owner):
            self.real_upkeep(player)
            self.life[player]-=2
            self.state()
            if gain:
                self.cast_card(f'gain_{player}')
                self.state()
        if removed:
            self.emit('turn',player=self.owner)
            self.cast_card('exit',target='source')
            self.move('source','graveyard')
            self.cast_card('after')
            self.life[self.owner]+=6
            self.state()
            self.real_upkeep(self.foe)
            self.state()
            self.real_upkeep(self.owner)
            self.state()

    def endurance(self):
        start={'forty_nine':49,'fifty':50,'fifty_one':51,'raised_to_fifty':44}[self.mode]
        if self.mode=='raised_to_fifty':
            self.add('gain','Renewed Faith',self.owner,'hand')
        self.life[self.owner]=start
        self.emit('set_life',player=self.owner,value=start)
        self.cast_source()
        if self.mode=='raised_to_fifty':
            self.cast_card('gain')
            self.life[self.owner]+=6
            self.state()
        self.real_upkeep(self.foe)
        self.state()
        self.real_upkeep(self.owner)
        if self.life[self.owner]>=50:
            self.emit('assert_life',player=self.foe,value=-99)
            self.emit('advance_scheduled_turn',value=-1)
        else:
            self.state()

    def attack_source(self,*,blocked=False):
        self.emit('turn',player=self.owner)
        self.emit('begin_attackers')
        self.emit('attack',ref='source',value=1)
        self.declaration_end()
        self.complete_combat(attacker='source',blocker='blocker' if blocked else None,legal=blocked)

    def ping(self,target,*,player_target=False):
        self.emit('can_activate',ref='aura',value=1)
        self.emit('choose_player' if player_target else 'choose_target',
                  ref='' if player_target else target,player=self.owner,
                  value=target if player_target else 0)
        self.emit('activate',ref='aura',value=1)
        self.observe('source','tapped',1)
        self.emit('assert_stack',value=1)
        self.resolve()

    def fallen(self):
        ping=self.mode in ('noncombat_player','walker')
        if self.mode=='blocked':
            self.add('blocker','Goblin Tinkerer',self.foe,'battlefield')
        if self.mode=='bounce_return':
            self.add('exit','Unsummon',self.owner,'hand')
        if ping:
            self.add('aura','Hermetic Study',self.owner,'hand')
        if self.mode=='walker':
            self.add('walker','Jace Beleren',self.foe,'hand')
            self.begin(self.foe)
            self.cast_card('walker',destination='battlefield')
            self.emit('assert_counter',ref='walker',prop='loyalty',value=3)
            self.emit('advance_turn')
        self.cast_source()
        if ping:
            self.cast_card('aura',target='source',destination='battlefield')
        self.real_upkeep(self.foe)
        self.state()
        self.real_upkeep(self.owner)
        self.state()
        if self.mode=='unhit':
            return
        if ping:
            self.ping('walker' if self.mode=='walker' else self.foe,player_target=self.mode!='walker')
            if self.mode=='walker':
                self.emit('assert_counter',ref='walker',prop='loyalty',value=2)
            else:
                self.life[self.foe]-=1
        else:
            self.attack_source(blocked=self.mode=='blocked')
        self.state()
        if self.mode=='bounce_return':
            self.cast_card('exit',target='source')
            self.move('source','hand')
            self.emit('advance_turn')
            self.emit('advance_turn')
            self.cast_source(returned=True)
            self.state()
        self.real_upkeep(self.foe)
        self.state()
        self.real_upkeep(self.owner)
        if self.mode=='walker':
            self.emit('assert_counter',ref='walker',prop='loyalty',value=1)
        elif self.mode not in ('blocked','bounce_return'):
            self.life[self.foe]-=1
        self.state()

    def pilot_run(self):
        {SUBVERSION:self.subversion,VORTEX:self.vortex,ENDURANCE:self.endurance,FALLEN:self.fallen}[self.csvid]()



    def cast_extra(self,ref,target=None):
        self.cast_card(ref,target=target,destination='battlefield'
                       if 'Creature' in self.oracle[self.objects[ref]['name']]['type_line'] else 'graveyard')

    def stalker(self):
        if self.mode=='nonblack':
            self.add('own','Goblin Tinkerer',self.owner,'battlefield')
            self.add('foe','Serra Angel',self.foe,'battlefield')
        else:
            self.add('land_own','Forest',self.owner,'battlefield')
            self.add('land_foe','Island',self.foe,'battlefield')
            self.add('black','Vampire Nighthawk',self.owner,'battlefield')
            if self.mode=='foreign_only':
                self.add('foe','Goblin Tinkerer',self.foe,'battlefield')
        self.cast_source()
        for player in (self.foe,self.owner):
            self.real_upkeep(player)
            if self.mode=='nonblack' or self.mode=='foreign_only' and player==self.foe:
                self.life[player]-=1
            self.state()

    def lacerator(self):
        cross=self.mode=='cross_to_ten'
        initial=12 if cross else 10 if self.mode=='ten' else 11
        self.life[self.foe]=initial
        self.emit('set_life',player=self.foe,value=initial)
        if cross:
            self.add('shock','Shock',self.owner,'hand')
        self.cast_source()
        self.real_upkeep(self.foe)
        self.state()
        self.real_upkeep(self.owner)
        self.life[self.owner]-=int(initial>10)
        self.state()
        if cross:
            self.emit('turn',player=self.owner)
            self.fund(self.owner,self.cost('shock'))
            self.emit('choose_player',player=self.owner,value=self.foe)
            self.emit('cast',ref='shock',value=1)
            self.mana('assert_mana',self.owner)
            self.resolve()
            self.move('shock','graveyard')
            self.life[self.foe]-=2
            for player in (self.foe,self.owner):
                self.real_upkeep(player)
                self.state()

    def journal(self):
        count={'empty':0,'three':3,'unlimited':8}[self.mode]
        for i in range(count):
            self.add(f'card_{i}','Forest',self.owner,'hand')
        self.add('opponent_card','Island',self.foe,'hand')
        self.cast_source()
        self.real_upkeep(self.foe)
        self.state()
        self.real_upkeep(self.owner)
        self.life[self.owner]+=count
        self.state()
        if count==8:
            self.real_upkeep(self.foe)
            self.state()

    def hunt(self):
        removed=self.mode=='removed'
        if removed:
            self.add('exit','Disenchant',self.owner,'hand')
        if self.mode=='no_gain':
            for player in (0,1):
                self.add(f'gain_{player}','Renewed Faith',player,'hand')
        self.cast_source()
        if removed:
            self.cast_card('exit',target='source')
            self.move('source','graveyard')
        for player in (self.foe,self.owner):
            self.prepare_upkeep(player)
            if not removed:
                self.objects['source']['player']=player
            self.upkeep(player)
            if not removed:
                self.life[player]-=4
            self.state()
            if self.mode=='no_gain':
                self.cast_card(f'gain_{player}')
                self.state()

    def horde(self):
        dash=self.mode.startswith('dash')
        if self.mode=='dash_removed':
            self.add('exit','Unsummon',self.owner,'hand')
        if not dash:
            self.cast_source()
            self.real_upkeep(self.foe)
            self.state()
            self.real_upkeep(self.owner)
            self.life[self.owner]-=2
            self.state()
            return
        self.begin(self.owner)
        self.fund(self.owner,(2,2,0,0,0,0))
        self.emit('choose_dialog',player=self.owner,value=0)
        self.emit('cast',ref='source',value=1)
        self.emit('assert_stack',value=1)
        self.mana('assert_mana',self.owner)
        self.resolve()
        self.move('source','battlefield')
        self.inspect_source()
        self.observe('source','sick',0)
        self.attack_source()
        self.state()
        if self.mode=='dash_removed':
            self.cast_card('exit',target='source')
            self.move('source','hand')
        self.real_upkeep(self.foe)
        self.move('source','hand')
        self.state()
        self.real_upkeep(self.owner)
        self.state()

    def zealots(self):
        name={'all_white':'Serra Angel','colorless':"Traveler's Amulet",
              'multicolor_white':'Azorius Guildmage'}[self.mode]
        self.add('own',name,self.owner,'battlefield')
        self.add('land','Forest',self.owner,'battlefield')
        self.add('opposing','Goblin Tinkerer',self.foe,'battlefield')
        self.cast_source()
        self.real_upkeep(self.foe)
        self.state()
        self.real_upkeep(self.owner)
        self.life[self.owner]+=int(self.mode!='colorless')
        self.state()

    def prodder(self):
        menace=self.mode.startswith('menace')
        names=() if menace else ('Forest','Island') if self.mode=='land' else ('Serra Angel','Forest')
        self.deck(self.owner,names)
        if menace:
            self.add('guard','Goblin Tinkerer',self.foe,'battlefield')
            if self.mode=='menace_pair':
                self.add('other','Fiery Hellhound',self.foe,'battlefield')
        self.cast_source()
        self.real_upkeep(self.foe)
        self.state()
        self.prepare_upkeep(self.owner)
        if names:
            self.emit('choose_dialog',player=self.foe,value=int(self.mode=='hand'))
        self.upkeep(self.owner)
        if names:
            ref=self.library[self.owner][0]
            if self.mode=='hand':
                self.move(ref,'hand')
            else:
                self.move(ref,'graveyard')
                self.life[self.foe]-=5 if self.mode!='land' else 0
            self.state()
            return
        self.emit('turn',player=self.owner)
        self.emit('begin_attackers')
        self.emit('attack',ref='source',value=1)
        self.declaration_end()
        self.emit('begin_blockers')
        pair=self.mode=='menace_pair'
        self.emit('block',ref='guard',other='source',value=int(pair))
        if pair:
            self.emit('block',ref='other',other='source',value=1)
        self.emit('advance_combat')
        self.observe('source','blocked',int(pair))
        self.observe('guard','blocking_count',int(pair))
        if pair:
            self.observe('other','blocking_count',1)
        else:
            self.emit('combat_damage')
            self.resolve()
            self.emit('end_combat')
            self.life[self.foe]-=3
        self.state()

    def fair(self):
        enough=self.mode!='two'
        for i in range(3 if enough else 2):
            self.add(f'artifact_{i}',"Traveler's Amulet",self.owner,'battlefield')
        self.add('foe_artifact','Spellbook',self.foe,'battlefield')
        search=self.mode.startswith('search_')
        if search:
            self.deck(self.owner,("Welding Jar",'Forest'))
        self.begin(self.owner)
        self.emit('play_land',ref='source',value=1)
        self.resolve()
        self.move('source','battlefield')
        if self.owner==1:
            self.emit('choose_dialog',player=1,value=0)
        self.emit('activate',ref='source',value=1)
        self.emit('assert_stack',value=0)
        self.observe('source','tapped',1)
        self.mana('assert_mana',self.owner,(1,0,0,0,0,0))
        self.fund(self.owner,ZERO)
        self.real_upkeep(self.foe)
        self.state()
        self.real_upkeep(self.owner)
        self.life[self.owner]+=int(enough)
        self.state()
        if not search:
            return
        self.emit('turn',player=self.owner)
        mana=4 if self.mode=='search_four' else 5
        self.fund(self.owner,(mana,0,0,0,0,0))
        self.emit('choose_activation_mode',ref='source',player=self.owner,prop='Tutor artifact',value=1)
        self.emit('activate',ref='source',value=1)
        self.emit('require_activation_mode',value=1)
        self.move('source','graveyard')
        self.emit('assert_stack',value=1)
        self.mana('assert_mana',self.owner,(mana-4,0,0,0,0,0))
        self.emit('choose_zone_card',player=self.owner,value=self.rows['Welding Jar']['csvid'])
        self.resolve()
        self.move(f'library_{self.owner}_0','hand')
        self.state((mana-4,0,0,0,0,0))

    def axis(self):
        same=self.mode=='equal'
        initial=[20,20] if same else [12,30] if self.owner==0 else [30,12]
        self.life=list(initial)
        for player in (0,1):
            self.emit('set_life',player=player,value=self.life[player])
        self.cast_source()
        self.real_upkeep(self.foe)
        self.state()
        self.prepare_upkeep(self.owner)
        if self.owner==0:
            self.emit('choose_trigger_source',ref='source',player=0)
        self.emit('choose_dialog',player=self.owner,value=int(self.mode=='decline'))
        self.upkeep(self.owner)
        if self.mode!='decline':
            self.life=list(reversed(initial))
        self.state()

    def prophet(self):
        count=8 if self.mode=='nine' else 9
        for i in range(count):
            self.add(f'permanent_{i}',"Traveler's Amulet",self.owner,'battlefield')
        self.deck(self.owner,('Serra Angel','Forest'))
        if self.mode=='retained':
            self.add('exit','Disenchant',self.owner,'hand')
        if self.mode=='flying':
            self.add('guard','Goblin Tinkerer',self.foe,'battlefield')
        self.cast_source()
        if self.mode=='retained':
            self.cast_card('exit',target='permanent_0')
            self.move('permanent_0','graveyard')
        self.real_upkeep(self.foe)
        self.state()
        self.prepare_upkeep(self.owner)
        if self.mode!='nine' and self.owner==0:
            self.emit('choose_dialog',player=0,value=0)
        self.upkeep(self.owner)
        if self.mode!='nine':
            self.draw(self.owner,1)
            self.life[self.foe]-=5
            self.life[self.owner]+=5
        self.state()
        if self.mode=='flying':
            self.emit('turn',player=self.owner)
            self.emit('begin_attackers')
            self.emit('attack',ref='source',value=1)
            self.declaration_end()
            self.complete_combat(attacker='source',blocker='guard',legal=False)
            self.state()

    def run(self):
        if self.csvid in PILOTS:
            self.pilot_run()
            return
        actions={STALKER:self.stalker,LACERATOR:self.lacerator,JOURNAL:self.journal,HUNT:self.hunt,
                 MASKS:self.subversion,HORDE:self.horde,ZEALOTS:self.zealots,PRODDER:self.prodder,
                 FAIR:self.fair,AXIS:self.axis,PROPHET:self.prophet}
        actions[self.csvid]()


@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())


def classify(record,csvid):
    pin=profiles()['sources'].get(record.get('name'))
    if csvid not in MODES or not pin or pin['registry']['csvid']!=csvid or not exact(record,pin['oracle']):
        raise ValueError('Whole pinned upkeep primary required')
    return {'csvid':csvid}


def variants(shape):
    return [f'{mode}_{seat}' for mode in MODES[shape['csvid']] for seat in (0,1)]


def spec(declaration,record):
    pinned=profiles()['sources'].get((record or {}).get('name'))
    if not pinned:
        raise ValueError('Pinned primary required')
    shape=classify(record,pinned['registry']['csvid'])
    chosen=declaration.get('variants')
    if (declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int or declaration['version']!=2
            or declaration.get('oracle_text')!=record['oracle_text'] or not exact(declaration.get('params'),shape)
            or not isinstance(chosen,list) or not chosen or any(type(v) is not str for v in chosen)
            or len(chosen)!=len(set(chosen)) or set(chosen)-set(variants(shape))):
        raise ValueError('Exact declaration and unique reviewed variants required')
    return dict(shape,family=FAMILY)


def validate_witnesses(oracle,rows):
    pins=profiles()
    if set(pins)!={'sources','witnesses'} or {r['registry']['csvid'] for r in pins['sources'].values()}!=set(MODES):
        raise ValueError('Exact upkeep profile scope required')
    for group in pins.values():
        for name,pin in group.items():
            row=rows.get(name,{})
            if (not exact(pin,dict(oracle=oracle.get(name),registry=row)) or pin['oracle']['layout']!='normal'
                    or row.get('kind')!='card' or row.get('handler') in (None,'0','NULL','card_dummy')):
                raise ValueError(f'Changed upkeep primary or witness: {name}')


def label(csvid,mode,seat):
    return f'{PREFIX}_{csvid}_{mode}_{seat}'


def expand(name,csvid,declaration,shape,selected,rows,oracle):
    validate_witnesses(oracle,rows)
    if rows[name]['csvid']!=csvid or shape['csvid']!=csvid or set(selected)-set(variants(shape)):
        raise ValueError('Exact identity and supported variants required')
    by_id={row['csvid']:n for n,row in rows.items()}
    names={code:zone for zone,code in ZONES.items()}
    cases=[]
    for variant in selected:
        mode,seat=variant.rsplit('_',1)
        board=Board(csvid,name,mode,int(seat),rows,oracle)
        board.run()
        setup=[dict(name=by_id[ident],ref=ref,player=player,zone=names[zone]) for ref,player,zone,ident,state in board.setup]
        assert all(state==0 for *_,state in board.setup)
        actions=[]
        for s in board.steps:
            if s[0]=='play_land':
                actions.append(step(s[0],ref=s[1],value=s[5]))
            elif s[0]=='choose_activation_mode':
                actions.append(step(s[0],ref=s[1],player=s[4],mode_label=s[3],fallback_color=s[8],allow_auto_nonmana=bool(s[5])))
            elif s[0]=='require_activation_mode':
                actions.append(step(s[0],value=s[5]))
            else:
                actions.extend(operations([s]))
        gaps={
            AXIS:['Both players are the only legal pair in the two-seat fixture. The legacy dialog selects exchange or decline without presenting separate target picks.'],
            PRODDER:['The two legal blocker declarations and rejection of a single blocker are observed. Multi-blocker combat-damage ordering is untested.'],
            FALLEN:['Granted damage uses the production Aura callback and actual attached host. Separate controller authorization is untested.'],
        }
        metadata=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],
                      oracle_text=declaration['oracle_text'],covered_clauses=declaration['oracle_text'].splitlines(),
                      untested_components=gaps.get(csvid,[]))
        cases.append(dict(name=label(csvid,mode,int(seat)),card=name,fixture='empty_main',seed=SEED,
                          setup=setup,steps=actions,_recipe=metadata))
    return cases
