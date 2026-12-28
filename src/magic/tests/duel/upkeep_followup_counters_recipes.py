"""Real upkeep counter lifecycle, paid actions and complete printed riders."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import json
from counter_condition_recurrence_recipes import exact
from recipes import card,cost_from_oracle,step
FAMILY='upkeep_followup_counters'
PROFILE=Path(__file__).with_name('data')/'upkeep_followup_counters_wave9_profiles.json'

PRAETOR, FEASTER, FEAST, AURA = 1769,6133,14097,12945
MODES = {
    PRAETOR:('thrull','nonthrull','once_reset','opposing_upkeep','combat','countered'),
    FEASTER:('own','foreign','decline','empty','noncreature','repeat','countered'),
    FEAST:('foe_upkeep','owner_upkeep','life_payment','no_loss','own_loss','no_creature','countered'),
    AURA:('own','foreign','host_dies','aura_gone','combat','countered'),
}

ZONES = {'hand':0,'battlefield':1,'library':2,'graveyard':3,'exile':4}
ZERO = [0]*6
COUNTER, MURDER, BOLT = 'Counterspell','Murder','Lightning Bolt'
ARTIFACT, BEAR, SPIDER = 'Millstone','Grizzly Bears','Giant Spider'
MEMNITE, ELF, GIANT, LAND = 'Memnite','Elvish Mystic','Hill Giant','Forest'

URN,HARBINGER,HOMARID,ALLURE,REFRAIN,LIVING,LOTUS = 11268,2502,1792,3188,3818,146,3820
ARIA,BANSHEE,REVEL,UNBOUND,KITSUNE,BOILER,KEG = 10315,9603,3827,11829,7347,7925,4172
TWIDDLE,SHATTER,MEMNITE,ELF,GIANT = 'Twiddle','Shatter','Memnite','Elvish Mystic','Hill Giant'
WALL,ZOMBIE,RELIC,TAILS = 'Dazzling Ramparts','Walking Corpse','Darksteel Relic','Eight-and-a-Half-Tails'
BEAST,BEAST_ID = 'Beast',18695
BALOTH,BRONTODON,COLOSSUS = 'Rumbling Baloth','Ancient Brontodon','Darksteel Colossus'
GROWTH,HUNGER,FERVOR = 'Giant Growth','Hunger of the Howlpack','Fervor'

THRULL,NATURALIZE,LEECH='Armor Thrull','Naturalize','Putrid Leech'

FOLLOWERS={11268: ('zero', 'one', 'two', 'decline', 'tapped'), 2502: ('two', 'expiry'), 1792: ('cycle',), 3188: ('one', 'two', 'own_probe', 'loss'), 3818: ('zero', 'unpaid', 'paid'), 146: ('own_damage', 'foreign_host', 'opposing_damage', 'decline'), 3820: ('black', 'blue', 'green', 'red', 'white'), 10315: ('below', 'gain', 'win'), 9603: ('scope', 'combat'), 3827: ('zero', 'two'), 11829: ('growth', 'removed'), 7347: ('alone', 'own_name', 'foreign_name'), 7925: ('upkeep', 'add', 'remove'), 4172: ('zero', 'two')}
MODES.update(FOLLOWERS)
HUMAN_ONLY=[(146, 'decline'), (11268, 'decline')]
WITNESSES=frozenset(('Ancient Brontodon', 'Armor Thrull', 'Beast', 'Counterspell', 'Darksteel Colossus', 'Darksteel Relic', 'Dazzling Ramparts', 'Eight-and-a-Half-Tails', 'Elvish Mystic', 'Fervor', 'Forest', 'Giant Growth', 'Giant Spider', 'Grizzly Bears', 'Hill Giant', 'Hunger of the Howlpack', 'Island', 'Lightning Bolt', 'Memnite', 'Millstone', 'Mountain', 'Murder', 'Naturalize', 'Plains', 'Putrid Leech', 'Rumbling Baloth', 'Shatter', 'Swamp', 'Twiddle', 'Walking Corpse'))
GAPS={1769: ['Specialty counter counts use actual upkeep and sacrifice P/T deltas. The recaptured corrected seat-1 once-reset body retains its later legal activation expectation.'], 6133: ['The own case selects a graveyard before selecting the creature when both graveyards qualify.'], 12945: ['An opposing host still triggers on the Aura controller’s upkeep.'], 1792: ['Tide count thresholds use the complete printed P/T cycle, including the four-counter reset.'], 3188: ['Treasure totals use actual legal power thresholds and permanent control changes.'], 3818: ['Verse totals use actual spell response and paid/unpaid tax.'], 146: ['Vitality totals use exact damage and consecutive owner-upkeep life gains.'], 3820: ['Petal totals use actual colored mana produced after sacrifice.'], 3827: ['Verse totals use exact native token counts and all printed token characteristics.'], 7347: ['Devotion totals use exact counter-spending and named-creature life gain.'], 7925: ['Plague totals use the exact real-upkeep and paid-add/remove destruction thresholds.'], 4172: ['Fuse totals use exact destruction by mana value, with nonmatching types and indestructibility.']}
ZONE_NAMES={n:z for z,n in ZONES.items()}


@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())


def classify(record,csvid):
    if (csvid not in MODES or record.get('layout')!='normal' or record.get('card_faces')
            or record.get('selected_face')):
        raise ValueError('normal whole upkeep primary required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'])


def variants(shape):
    csvid=shape['csvid']
    return [f'{mode}_{seat}' for seat in (0,1) for mode in MODES[csvid]
            if seat==0 or (csvid,mode) not in HUMAN_ONLY]


def validate_variants(shape,chosen):
    if (type(chosen) is not list or not chosen or any(type(v) is not str for v in chosen)
            or len(set(chosen))!=len(chosen) or set(chosen)-set(variants(shape))):
        raise ValueError('unique supported upkeep variants required')


def spec(declaration,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):
        raise ValueError('complete pinned upkeep source required')
    shape=classify(record,pin['registry']['csvid'])
    if (declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int
            or declaration['version']!=2 or not exact(declaration.get('params'),shape)
            or declaration.get('oracle_text')!=record['oracle_text']):
        raise ValueError('exact typed upkeep declaration required')
    validate_variants(shape,declaration.get('variants'))
    return dict(shape,family=FAMILY)


def validate_witnesses(oracle,rows):
    pins=profiles()
    if (set(pins)!={'sources','witnesses'} or set(pins['witnesses'])!=WITNESSES
            or {p['registry']['csvid'] for p in pins['sources'].values()}!=MODES.keys()):
        raise ValueError('complete primary and witness set required')
    for group,entries in pins.items():
        for name,pin in entries.items():
            row=rows.get(name,{})
            if (not exact(oracle.get(name),pin['oracle']) or not exact(row,pin['registry'])
                    or row.get('kind')!='card' or row.get('handler') in (None,'0','NULL')
                    or oracle[name].get('layout')!=('token' if name==BEAST else 'normal')):
                raise ValueError('upkeep Oracle or registry changed: '+name)
            if group=='sources':
                if row['handler']=='card_dummy':
                    raise ValueError('implemented upkeep primary required')
                classify(oracle[name],row['csvid'])


def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_variants(shape,chosen)
    validate_witnesses(oracle,rows)
    if shape['csvid']!=csvid or profiles()['sources'][name]['registry']['csvid']!=csvid:
        raise ValueError('exact source identity required')
    cases=[]
    for variant in chosen:
        mode,seat=variant.rsplit('_',1)
        board=Board(rows[name],int(seat),mode,rows,oracle)
        board.run()
        cases.append(dict(name=f'UpkeepFollowUpCountersRecipe_{csvid}_{variant}',card=name,fixture='empty_main',
                          seed=3793,setup=board.setup,steps=board.steps,
                          _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],
                                       oracle_text=declaration['oracle_text'],untested_components=list(GAPS.get(csvid,())))))
    return cases

class PaidBoard:
    def __init__(self,record,owner,mode,rows,oracle):
        self.id,self.name = record['csvid'],record['name']
        self.owner,self.foe,self.mode = owner,1-owner,mode
        self.rows,self.oracle = rows,oracle
        self.setup,self.steps,self.objects = [],[],{}
        self.active = owner
        self.life = [20,20]
        self.add('source',self.name,owner,'hand')
        if self.mode == 'countered':
            self.add('counter',COUNTER,self.foe,'hand')
        self.witnesses()

    def add(self,ref,name,seat,zone='battlefield'):
        assert ref not in self.objects
        self.setup.append(card(name,ref,seat,zone))
        self.objects[ref] = dict(name=name,player=seat,zone=zone)

    def emit(self,op,ref='',other='',prop='',*,player=0,value=0,zone=0,index=0,color=0):
        if op in ('untap_step','upkeep_step'):
            self.steps.append(step(op,player=player))
            return
        if op in ('end_combat_step','advance_scheduled_turn'):
            self.steps.append(step(op,value=value))
            return
        if op=='activate_response':
            self.steps.append(step(op,ref=ref,value=value))
            return
        if op=='assert_counter':
            self.steps.append(step(op,ref=ref,counter_kind=prop,value=value))
            return
        vals=dict(player=player,value=value,index=index,color=color)
        if ref:
            vals['ref']=ref
        if other:
            vals['other']=other
        if prop:
            vals['property']=prop
        if op.startswith('assert_zone'):
            vals['zone']=ZONE_NAMES[zone]
        self.steps.append(step(op,**vals))

    def observe(self,ref,prop,value):
        self.emit('assert_card',ref,prop=prop,value=value)

    def count(self,ref,value,kind='plus1'):
        self.emit('assert_counter',ref,prop=kind,value=value)

    def stats(self,ref,boost=0):
        record = self.oracle[self.objects[ref]['name']]
        for stat in ('power','toughness'):
            self.observe(ref,stat,int(record[stat])+boost)

    def move(self,ref,zone):
        self.objects[ref]['zone'] = zone

    def pool(self,seat,vals=ZERO,*,fund=False):
        for color,value in enumerate(vals):
            self.emit('set_mana' if fund else 'assert_mana',player=seat,value=value,color=color)
        if fund:
            self.emit('refresh')

    def choices(self):
        self.emit('assert_unused_choices',value=0)
        self.emit('assert_choices_consumed')

    def receipt(self,*,mana=None):
        self.emit('assert_stack')
        for seat in (0,1):
            self.emit('assert_life',player=seat,value=self.life[seat])
            self.pool(seat,ZERO if mana is None else mana[seat])
            for zone,num in ZONES.items():
                counts = Counter(item['name'] for item in self.objects.values()
                                 if item['zone']==zone and item['player']==seat)
                self.emit('assert_zone',player=seat,zone=num,value=counts.total())
                for name,count in sorted(counts.items()):
                    self.emit('assert_zone_multiplicity',player=seat,zone=num,index=self.rows[name]['csvid'],value=count)

    def pending(self,ref,*,response=False,target=None,above_activation=False):
        item = self.objects[ref]
        self.pool(item['player'],cost_from_oracle(self.oracle[item['name']]),fund=True)
        if target:
            self.emit('choose_target',target,player=item['player'])
        self.emit('cast_response' if response else 'cast',ref,value=1)
        self.choices()
        self.emit('assert_stack',value=2 if response or above_activation else 1)
        self.pool(item['player'])

    def settle(self,*,response=False):
        self.emit('resolve_response' if response else 'resolve')
        self.emit('refresh')
        self.choices()
        self.emit('assert_stack')

    def cast(self,ref,zone,*,target=None):
        self.pending(ref,target=target)
        self.settle()
        self.move(ref,zone)

    def countered(self):
        self.pending('source')
        self.emit('announce_spell','source')
        self.pending('counter',response=True)
        self.settle(response=True)
        self.move('source','graveyard')
        self.move('counter','graveyard')
        self.go(self.foe)
        self.go(self.owner)
        self.receipt()

    def go(self,seat,*,target=None,dialog=None):
        assert seat==1-self.active
        self.emit('advance_turn')
        self.emit('untap_step',player=seat)
        if target:
            self.emit('choose_target',target,player=seat)
        if dialog is not None:
            self.emit('choose_dialog',player=seat,value=dialog)
        self.emit('upkeep_step',player=seat)
        self.choices()
        self.emit('assert_stack')
        self.emit('turn',player=seat)
        self.active = seat


class Board(PaidBoard):
    def witnesses(self):
        if self.id in FOLLOWERS:
            self.follower_witnesses()
            return
        p,q,mode = self.owner,self.foe,self.mode
        if self.id==PRAETOR:
            if mode in ('thrull','nonthrull','once_reset','opposing_upkeep'):
                if p==0 or mode!='nonthrull':
                    self.add('thrull',THRULL,p)
                self.add('bear',BEAR,p)
                if mode=='once_reset':
                    self.add('second',THRULL,p)
            if mode=='combat':
                self.add('blocker',BEAR,q)
        elif self.id==FEASTER:
            if mode in ('own','decline','repeat','countered'):
                self.add('own_creature',BEAR,p,'graveyard')
            if mode in ('own','decline','noncreature','countered'):
                self.add('own_spell',BOLT,p,'graveyard')
            if mode=='repeat':
                self.add('second',SPIDER,p,'graveyard')
            if mode in ('own','foreign','countered'):
                self.add('foe_creature',SPIDER,q,'graveyard')
        elif self.id==FEAST:
            if mode!='no_creature':
                self.add('host',BEAR,p)
                self.add('unselected',SPIDER,p)
            self.add('opposing',BEAR,q)
            if mode in ('foe_upkeep','own_loss','owner_upkeep','no_creature'):
                self.add('burn',BOLT,q if mode=='owner_upkeep' else p,'hand')
            if mode=='life_payment':
                self.add('leech',LEECH,q)
        elif self.id==AURA:
            self.add('host',BEAR,q if mode=='foreign' else p)
            self.add('untouched',BEAR,q if mode!='foreign' else p)
            if mode=='host_dies':
                self.add('removal',MURDER,q,'hand')
            if mode=='aura_gone':
                self.add('removal',NATURALIZE,q,'hand')

    def go(self,seat,*,decisions=None,leave_upkeep=False):
        assert seat==1-self.active
        self.emit('advance_turn')
        self.emit('untap_step',player=seat)
        if decisions:
            decisions()
        self.emit('upkeep_step',player=seat)
        self.choices()
        self.emit('assert_stack')
        if not leave_upkeep:
            self.emit('turn',player=seat)
        self.active = seat

    def actual_countered(self):
        self.pending('source',target='host' if self.id==AURA else None)
        self.emit('announce_spell','source')
        self.pending('counter',response=True)
        self.settle(response=True)
        self.move('source','graveyard')
        self.move('counter','graveyard')
        self.go(self.foe)
        self.go(self.owner)
        if self.id==AURA:
            self.growth('host',0)
        self.receipt()

    def growth(self,ref,count):
        self.count(ref,count)
        self.stats(ref,count)

    def combat(self,ref,blocker,hit):
        self.emit('begin_attackers')
        self.emit('attack',ref,value=1)
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        self.emit('block',blocker,ref,value=1)
        self.emit('advance_combat')
        self.emit('combat_damage')
        self.settle()
        self.observe(ref,'damage',0 if self.id==PRAETOR else 2)
        self.emit('end_combat_step')
        self.settle()
        self.move(blocker,'graveyard')
        self.life[self.foe] -= hit

    def ebon_size(self,power,toughness):
        self.observe('source','power',power)
        self.observe('source','toughness',toughness)

    def ebon_sacrifice(self,ref,*,power,toughness):
        p = self.owner
        self.emit('can_activate','source',value=1)
        if p==0:
            self.emit('choose_target',ref,player=p)
        self.emit('activate','source',value=1)
        self.choices()
        self.emit('assert_stack',value=1)
        self.move(ref,'graveyard')
        self.emit('assert_zone_multiplicity',player=p,zone=ZONES['graveyard'],
                  index=self.rows[self.objects[ref]['name']]['csvid'],
                  value=sum(o['zone']=='graveyard' and o['player']==p and o['name']==self.objects[ref]['name']
                            for o in self.objects.values()))
        self.settle()
        self.ebon_size(power,toughness)
        self.emit('can_activate','source',value=0)
        self.receipt()

    def praetor(self):
        p,q,mode = self.owner,self.foe,self.mode
        self.cast('source','battlefield')
        self.ebon_size(5,5)
        self.emit('can_activate','source',value=0)
        self.go(q,leave_upkeep=mode=='opposing_upkeep')
        self.ebon_size(5,5)
        if mode=='opposing_upkeep':
            self.emit('can_activate','source',value=0)
            self.receipt()
            return
        self.go(p,leave_upkeep=mode!='combat')
        self.ebon_size(3,3)
        if mode=='combat':
            self.combat('source','blocker',1)
            self.receipt()
            return
        use_thrull = mode!='nonthrull'
        self.ebon_sacrifice('thrull' if use_thrull else 'bear',power=5+int(use_thrull),toughness=5)
        if mode=='once_reset':
            self.go(q)
            self.ebon_size(6,5)
            self.go(p,leave_upkeep=True)
            self.ebon_size(4,3)
            self.ebon_sacrifice('second',power=7,toughness=5)

    def grave_choice(self,ref):
        self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[ref]['name']]['csvid'])

    def feaster(self):
        self.cast('source','battlefield')
        self.growth('source',0)
        self.go(self.foe)
        self.growth('source',0)
        self.observe('source','tapped',0)
        target = {'own':'own_creature','foreign':'foe_creature','repeat':'own_creature'}.get(self.mode)
        def choose():
            if self.mode=='own':
                self.emit('choose_player',player=self.owner,value=self.owner)
            if target:
                self.grave_choice(target)
            elif self.mode in ('noncreature','decline'):
                self.emit('choose_zone',player=self.owner,value=-1)
        self.go(self.owner,decisions=choose)
        if target:
            self.move(target,'exile')
        self.growth('source',int(bool(target)))
        self.observe('source','tapped',int(not target))
        self.receipt()
        if self.mode=='repeat':
            self.go(self.foe)
            self.growth('source',1)
            self.go(self.owner,decisions=lambda:self.grave_choice('second'))
            self.move('second','exile')
            self.growth('source',2)
            self.observe('source','tapped',0)
            self.receipt()

    def burn(self,player):
        by = self.objects['burn']['player']
        self.pool(by,cost_from_oracle(self.oracle[BOLT]),fund=True)
        self.emit('choose_player',player=by,value=player)
        self.emit('cast','burn',value=1)
        self.choices()
        self.emit('assert_stack',value=1)
        self.pool(by)
        self.settle()
        self.move('burn','graveyard')
        self.life[player] -= 3

    def feast_sizes(self,count):
        if 'host' in self.objects:
            self.growth('host',count)
            self.growth('unselected',0)
        self.growth('opposing',0)
        self.receipt()

    def feast(self):
        self.cast('source','battlefield')
        p,q,mode = self.owner,self.foe,self.mode
        self.feast_sizes(0)
        def choose():
            self.emit('choose_target','host',player=p)
        if mode in ('foe_upkeep','own_loss','no_creature'):
            self.burn(p if mode=='own_loss' else q)
        across_foe = mode=='foe_upkeep'
        self.go(q,decisions=choose if across_foe else None)
        self.feast_sizes(int(across_foe))
        if mode=='owner_upkeep':
            self.burn(q)
        if mode=='life_payment':
            self.emit('can_activate','leech',value=1)
            self.emit('activate','leech',value=1)
            self.choices()
            self.life[q] -= 2
            self.settle()
            self.stats('leech',2)
        across_owner = mode in ('owner_upkeep','life_payment')
        self.go(p,decisions=choose if across_owner else None)
        self.feast_sizes(int(across_foe or across_owner))

    def aura(self):
        self.cast('source','battlefield',target='host')
        p,q,mode = self.owner,self.foe,self.mode
        self.growth('host',0)
        self.go(q)
        self.growth('host',0)
        self.go(p)
        self.growth('host',1)
        self.growth('untouched',0)
        self.receipt()
        if mode in ('host_dies','aura_gone'):
            self.cast('removal','graveyard',target='host' if mode=='host_dies' else 'source')
            self.move('source','graveyard')
            if mode=='host_dies':
                self.move('host','graveyard')
            self.go(q)
            self.go(p)
            if mode=='aura_gone':
                self.growth('host',1)
        else:
            self.go(q)
            self.growth('host',1)
            self.go(p)
            self.growth('host',2)
            if mode=='combat':
                self.combat('host','untouched',0)
            else:
                self.growth('untouched',0)
        self.receipt()

    def follower_witnesses(self):
        p,q,mode = self.owner,self.foe,self.mode
        if self.id==URN:
            if mode=='tapped':
                self.add('tap',TWIDDLE,q,'hand')
        elif self.id==HARBINGER:
            self.add('own',SPIDER,p)
            self.add('foe',SPIDER,q)
            self.add('small',ELF,q)
            self.add('artifact',ARTIFACT,p)
        elif self.id==HOMARID:
            if mode=='combat':
                self.add('blocker',MEMNITE,q)
        elif self.id==ALLURE:
            self.add('victim',ELF if mode=='one' else BEAR,q)
            self.add('own',ELF,p)
            self.add('too_large',SPIDER,q)
            if mode=='loss':
                self.add('removal',MURDER,q,'hand')
        elif self.id==REFRAIN:
            self.add('spell',BEAR,q,'hand')
        elif self.id==LIVING:
            self.add('host',ARTIFACT,q if mode=='foreign_host' else p)
            self.add('burn',BOLT,q,'hand')
        elif self.id==LOTUS:
            self.add('host',BEAR,p)
        elif self.id==ARIA:
            big = {'below':BALOTH,'gain':BRONTODON,'win':COLOSSUS}[mode]
            self.add('big',big,p)
            self.add('small',BEAR,p)
            self.add('opposing',BRONTODON,q)
            self.add('artifact',ARTIFACT,p)
            if mode=='win':
                for i in range(8):
                    self.add(f'growth_{i}',HUNGER,p,'hand')
        elif self.id==BANSHEE:
            self.add('own',SPIDER,p)
            self.add('foe',SPIDER,q)
            self.add('black',ZOMBIE,q)
            self.add('dual',LEECH,p)
            self.add('artifact',ARTIFACT,p)
            if mode=='combat':
                self.add('blocker',WALL,q)
        elif self.id==REVEL:
            self.add('opposing',BEAR,q)
        elif self.id==UNBOUND:
            for i,name in enumerate(('Island','Swamp','Mountain','Forest','Plains','Island','Swamp')):
                self.add(f'deck_{i}',name,p,'library')
            if mode=='removed':
                self.add('removal',NATURALIZE,q,'hand')
        elif self.id==KITSUNE:
            if mode in ('own_name','foreign_name'):
                self.add('tails',TAILS,p if mode=='own_name' else q)
        elif self.id==BOILER:
            for seat in (p,q):
                self.add(f'creature_{seat}',BEAR,seat)
                self.add(f'artifact_{seat}',ARTIFACT,seat)
                self.add(f'land_{seat}','Forest',seat)
            self.add('survivor',RELIC,q)
            self.add('enchantment',FERVOR,q)
        elif self.id==KEG:
            for seat in (p,q):
                self.add(f'zero_{seat}',MEMNITE,seat)
                self.add(f'two_{seat}',BEAR,seat)
                self.add(f'artifact_{seat}',ARTIFACT,seat)
                self.add(f'land_{seat}','Forest',seat)
            self.add('enchantment',FERVOR,q)
            self.add('survivor',RELIC,q)

    def upkeep(self,*,accept=False,target=None,leave=False):
        self.go(self.foe)
        def choices():
            if accept and self.owner==0:
                self.emit('choose_trigger','source',player=self.owner)
            if target:
                self.emit('choose_target',target,player=self.owner)
        self.go(self.owner,decisions=choices,leave_upkeep=leave)

    def activation(self,fee=None,*,target=None):
        if fee is not None:
            self.pool(self.owner,fee,fund=True)
        self.emit('can_activate','source',value=1)
        if target:
            self.emit('choose_target',target,player=self.owner)
        self.emit('activate','source',value=1)
        self.choices()
        self.emit('assert_stack',value=1)
        self.pool(self.owner)

    def negative(self,ref,amount):
        self.count(ref,amount,'minus1')
        self.stats(ref,-amount)

    def basic_combat(self,ref,blocker):
        self.emit('begin_attackers')
        self.emit('attack',ref,value=1)
        self.emit('finish_attackers')
        self.emit('begin_blockers')
        self.emit('block',blocker,ref,value=1)
        self.emit('advance_combat')
        self.observe(ref,'blocked',1)
        self.emit('combat_damage')
        self.settle()
        self.emit('end_combat_step')
        self.settle()

    def entry(self,*,target=None):
        self.cast('source','battlefield',target=target)

    def urn(self):
        self.entry()
        self.count('source',0,'charge')
        amount = {'zero':0,'one':1,'two':2,'decline':0,'tapped':1}[self.mode]
        for _ in range(2 if self.mode=='two' else int(self.mode!='zero')):
            self.upkeep(accept=self.mode!='decline')
        self.count('source',amount,'charge')
        if self.mode=='tapped':
            self.pending('tap',target='source')
            self.emit('choose_dialog',player=self.foe,value=0)
            self.settle()
            self.move('tap','graveyard')
            self.observe('source','tapped',1)
            self.emit('can_activate','source',value=0)
        else:
            self.activation()
            self.move('source','graveyard')
            self.settle()
            self.life[self.owner] += amount
        self.receipt()

    def harbinger(self):
        self.entry()
        maximum = 3 if self.mode=='expiry' else 2
        for n in range(1,maximum+1):
            self.upkeep()
            if n<3:
                self.negative('source',n)
            else:
                self.move('source','graveyard')
            if n==1:
                self.move('small','graveyard')
            for ref in ('own','foe'):
                self.negative(ref,n)
            self.count('artifact',0,'minus1')
            self.receipt()
        if maximum==3:
            self.upkeep()
            self.negative('own',3)
            self.negative('foe',3)
            self.receipt()

    def homarid(self):
        self.entry()
        self.stats('source',-1)
        self.go(self.foe)
        self.stats('source',-1)
        self.go(self.owner)
        self.stats('source')
        if self.mode=='combat':
            self.combat('source','blocker',0)
            self.receipt()
            return
        for boost in (1,0,-1):
            self.upkeep()
            self.stats('source',boost)
            self.receipt()

    def allure(self):
        self.entry()
        cycles = 1 if self.mode=='one' else 2
        for _ in range(cycles):
            self.upkeep(accept=True)
        if self.mode=='own_probe':
            self.emit('probe_activation_target','source','own',value=1,index=-1)
            self.receipt()
            return
        self.emit('probe_activation_target','source','too_large',value=int(cycles>=2),index=-1)
        self.activation(target='victim')
        self.move('source','graveyard')
        if self.mode=='loss':
            self.pending('removal',target='victim',above_activation=True)
            self.settle()
            self.move('removal','graveyard')
            self.move('victim','graveyard')
        else:
            self.settle()
            name = self.objects['victim']['name']
            self.objects['victim']['zone']='controlled'
            self.objects['gained']=dict(name=name,player=self.owner,zone='battlefield')
            self.emit('bind_permanent_copy','gained',player=self.owner,value=self.rows[name]['csvid'])
            self.stats('gained')
        self.receipt()

    def refrain(self):
        self.entry()
        tax = 0 if self.mode=='zero' else 2
        for _ in range(tax):
            self.upkeep(accept=True)
        self.go(self.foe)
        self.pending('spell')
        self.emit('announce_spell','spell')
        paid = self.mode=='paid'
        if paid:
            self.pool(self.foe,[tax,0,0,0,0,0],fund=True)
        self.emit('activate_response','source',value=1)
        self.choices()
        self.emit('assert_stack',value=2)
        self.move('source','graveyard')
        if paid:
            self.emit('choose_dialog',player=self.foe,value=0)
        self.settle(response=True)
        self.move('spell','battlefield' if paid or tax==0 else 'graveyard')
        self.receipt()

    def living(self):
        self.entry(target='host')
        victim = self.foe if self.mode=='opposing_damage' else self.owner
        self.burn(victim)
        self.receipt()
        for n in range(3):
            self.upkeep(accept=self.mode not in ('decline','opposing_damage'))
            if victim==self.owner and self.mode!='decline':
                self.life[self.owner] += 1
            self.receipt()
        self.upkeep()
        self.receipt()

    def lotus(self):
        self.entry()
        amount = 2
        for _ in range(amount):
            self.upkeep(accept=True)
        color = {'black':1,'blue':2,'green':3,'red':4,'white':5}[self.mode]
        self.emit('can_activate','source',value=1)
        self.emit('choose_color',player=self.owner,value=color)
        self.emit('activate','source',value=1)
        self.move('source','graveyard')
        self.choices()
        self.emit('assert_stack')
        produced = [0]*6
        produced[color] = amount
        self.observe('host','in_play',1)
        pools = [ZERO.copy(),ZERO.copy()]
        pools[self.owner] = produced
        self.receipt(mana=pools)

    def aria(self):
        self.entry()
        if self.mode=='win':
            for i in range(8):
                self.cast(f'growth_{i}','graveyard',target='big')
            self.count('big',8)
            self.stats('big',8)
        self.go(self.foe)
        def upkeep_terminal():
            self.emit('advance_turn')
            self.emit('untap_step',player=self.owner)
            self.emit('upkeep_step',player=self.owner)
            self.choices()
            self.active=self.owner
        if self.mode=='win':
            upkeep_terminal()
            self.emit('advance_scheduled_turn',value=-1)
        else:
            self.go(self.owner)
            amount = int(self.mode=='gain')
            for ref in ('big','small'):
                self.growth(ref,amount)
            self.growth('opposing',0)
            self.count('artifact',0)
            if self.mode=='gain':
                self.life[self.owner] += 10
            self.receipt()

    def banshee(self):
        self.entry()
        self.upkeep()
        for ref in ('own','foe'):
            self.negative(ref,1)
        for ref in ('source','black','dual'):
            self.negative(ref,0)
        self.count('artifact',0,'minus1')
        self.receipt()
        if self.mode=='combat':
            self.basic_combat('source','blocker')
            self.negative('blocker',6)
            self.observe('blocker','damage',0)
            self.observe('source','damage',0)
            self.receipt()

    def revel(self):
        self.entry()
        amount = 0 if self.mode=='zero' else 2
        for _ in range(amount):
            self.upkeep(accept=True)
        self.activation([0,0,0,1,0,0])
        self.move('source','graveyard')
        self.settle()
        for i in range(amount):
            ref=f'token_{i}'
            self.emit('bind_permanent_copy',ref,player=self.owner,index=i,value=BEAST_ID)
            self.objects[ref]=dict(name=BEAST,player=self.owner,zone='battlefield')
        self.emit('assert_zone_multiplicity',player=self.owner,zone=ZONES['battlefield'],index=BEAST_ID,value=amount)
        if amount:
            for prop,val in (('token',1),('color',8),('subtype_Beast',1),('power',3),('toughness',3)):
                self.emit('assert_matching_permanents',prop=prop,player=self.owner,index=BEAST_ID,value=val)
        self.receipt()

    def unbound(self):
        self.entry()
        drawn=0
        for count in range(1,4):
            self.upkeep()
            self.count('source',count,'lore')
            for n in range(drawn,drawn+count):
                self.move(f'deck_{n}','hand')
            drawn += count
            self.receipt()
            if self.mode=='removed':
                self.cast('removal','graveyard',target='source')
                self.move('source','graveyard')
                self.upkeep()
                self.receipt()
                return

    def kitsune(self):
        self.entry()
        self.emit('can_activate','source',value=0)
        for n in (1,2):
            self.upkeep()
            if 'tails' in self.objects:
                self.life[self.owner] += n
            self.receipt()
        self.activation()
        self.observe('source','tapped',1)
        self.settle()
        self.life[self.owner] += 1
        self.emit('can_activate','source',value=0)
        self.receipt()
        self.upkeep()
        if 'tails' in self.objects:
            self.life[self.owner] += 2
        self.receipt()

    def boiler(self):
        self.entry()
        self.upkeep()
        if self.mode=='remove':
            self.activation([1,1,0,1,0,0])
            self.emit('choose_dialog',player=self.owner,value=1)
            self.settle()
            loops=3
        elif self.mode=='add':
            self.activation([1,1,0,1,0,0])
            self.emit('choose_dialog',player=self.owner,value=0)
            self.settle()
            loops=1
        else:
            loops=2
        self.receipt()
        for _ in range(loops):
            self.upkeep()
        for ref,item in self.objects.items():
            if item['zone']=='battlefield' and not ref.startswith('land_') and ref!='survivor':
                self.move(ref,'graveyard')
        self.receipt()

    def keg(self):
        self.entry()
        amount=0 if self.mode=='zero' else 2
        for _ in range(amount):
            self.upkeep(accept=True)
        self.activation()
        self.move('source','graveyard')
        self.settle()
        for seat in (self.owner,self.foe):
            if amount==0:
                self.move(f'zero_{seat}','graveyard')
            else:
                self.move(f'two_{seat}','graveyard')
                self.move(f'artifact_{seat}','graveyard')
        self.receipt()

    def run(self):
        self.emit('turn',player=self.owner)
        self.emit('present_ai_dialogs',value=1)
        for seat in (0,1):
            self.pool(seat,fund=True)
        self.receipt()
        if self.mode=='countered':
            self.actual_countered()
        else:
            methods={PRAETOR:self.praetor,FEASTER:self.feaster,FEAST:self.feast,AURA:self.aura,
                     URN:self.urn,HARBINGER:self.harbinger,HOMARID:self.homarid,ALLURE:self.allure,
                     REFRAIN:self.refrain,LIVING:self.living,LOTUS:self.lotus,ARIA:self.aria,BANSHEE:self.banshee,
                     REVEL:self.revel,UNBOUND:self.unbound,KITSUNE:self.kitsune,BOILER:self.boiler,KEG:self.keg}
            methods[self.id]()
