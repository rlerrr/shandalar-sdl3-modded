"""Actual paid entry rewards: life, damage, paid draw, mana and name gates."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from activated_pump_discard_counter_costs_recipes import PaidBoard
from counter_condition_recurrence_recipes import exact
from recipes import cost_from_oracle,step

FAMILY='entry_resource_trigger_rewards'
PROFILE=Path(__file__).with_name('data')/'entry_resource_trigger_rewards_wave9_profiles.json'
CHORUS,ANKH,ELECTRO,MENTOR,CARNIVAL,SUTURE,MURASA,GUARDIAN=3693,5,10532,12020,4109,11694,10615,19647
COMMON=('source_only','own_entry','opposing_entry','nonmatching','two_entries','countered','unfunded','replay')
EXTRA={CHORUS:('toughness_eight','source_gone'),ANKH:('prevented','source_gone'),
       ELECTRO:('no_fee','decline','power_five','player_target','lifelink_source'),
       MENTOR:('no_fee','decline','power_three','token_entry'),CARNIVAL:('spend_black','loss_unprevented'),
       SUTURE:('decline','opposing_decline','loss_unprevented'),MURASA:('decline','own_target'),
       GUARDIAN:('same_battlefield','same_graveyard','foreign_graveyard','token_entry')}
HUMAN_ONLY={(cid,m) for cid in (ELECTRO,MENTOR,SUTURE,MURASA) for m in ('decline','opposing_decline')}
GAPS=(
 'Entry wrappers resolve triggers inline; response priority after trigger creation and simultaneous entrants are not exercised.',
 'Human optional refusal uses the actual omitted trigger acceptance; automatic AI refusal is not forced.',
 'Damage observations cover creature and player recipients and entrant lifelink attribution; planeswalker targeting is not independently exercised.',
)
WITNESSES = frozenset(('Angel', 'Assault Suit', 'Chatter of the Squirrel', 'Cliffside Lookout', 'Control Magic', 'Counterspell', 'Darksteel Relic', 'Disenchant', 'Divination', 'Dragon Hatchling', 'Elvish Mystic', 'Epiphany Storm', 'Forest', 'Giant Growth', 'Giant Spider', 'Grizzly Bears', 'Healing Salve', 'Hill Giant', 'Island', 'Jhessian Zombies', 'Lightning Bolt', 'Mahamoti Djinn', 'Mountain', 'Murder', 'Plains', 'Rumbling Baloth', 'Safe Passage', 'Scaled Wurm', 'Shivan Dragon', 'Shrink', 'Spined Wurm', 'Squire', 'Squirrel', 'Swamp', 'Twiddle', 'Walking Atlas', 'Walking Corpse', 'Wall of Stone', 'Whip of Erebos', 'Wind Drake', 'Woodland Changeling', 'Wu Light Cavalry'))
ZERO=[0]*6
ZONE_NAMES={0:'hand',1:'battlefield',2:'library',3:'graveyard',4:'exile'}

@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))

def classify(record,csvid):
    if (type(csvid)is not int or csvid not in EXTRA or record.get('layout')!='normal'
        or record.get('card_faces') or record.get('selected_face')):raise ValueError('reviewed normal whole primary required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'])

def variants(shape):
    cid=shape['csvid']
    return [f'{m}_{p}' for p in (0,1) for m in COMMON+EXTRA[cid] if p==0 or (cid,m) not in HUMAN_ONLY]

def validate_variants(shape,chosen):
    if (type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)
        or len(set(chosen))!=len(chosen) or set(chosen)-set(variants(shape))):raise ValueError('distinct supported variants required')

def spec(declaration,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('complete pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if (declaration.get('family')!=FAMILY or type(declaration.get('version'))is not int or declaration['version']!=2
        or not exact(declaration.get('params'),shape) or declaration.get('oracle_text')!=record['oracle_text']):
        raise ValueError('exact typed family declaration required')
    validate_variants(shape,declaration.get('variants'));return dict(shape,family=FAMILY)

def validate_witnesses(oracle,rows):
    data=profiles()
    if (set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES
        or {p['registry']['csvid'] for p in data['sources'].values()}!=set(EXTRA)):raise ValueError('exact source/witness population required')
    for group,pins in data.items():
        for name,pin in pins.items():
            row=rows.get(name,{})
            if (not exact(oracle.get(name),pin['oracle']) or not exact(row,pin['registry'])
                or row.get('kind')!='card'
                or row.get('handler')in(None,'NULL','0') or oracle[name].get('layout')!=('token' if name in('Squirrel','Angel') else 'normal')):
                raise ValueError('Oracle/registry changed: '+name)
            if group=='sources':
                if row['handler']=='card_dummy':raise ValueError('substantive primary required')
                classify(oracle[name],row['csvid'])

def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid'] or profiles()['sources'][name]['registry']['csvid']!=csvid:
        raise ValueError('exact source identity required')
    result=[]
    for v in chosen:
        mode,seat=v.rsplit('_',1);b=Board(rows[name],int(seat),mode,rows,oracle);b.run()
        result.append(dict(name=f'EntryResourceTriggerRewardsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9008,
            setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],
            oracle_text=declaration['oracle_text'],untested_components=list(GAPS))))
    return result

class Board(PaidBoard):
    def __init__(self,*args):
        self.mana=[ZERO.copy(),ZERO.copy()];self.marked={};self.prevented=set()
        super().__init__(*args)

    def emit(self,op,ref='',other='',prop='',*,player=None,value=None,zone=None,index=None,color=None):
        values={k:v for k,v in (('player',player),('value',value),('index',index),('color',color))if v is not None}
        if ref:values['ref']=ref
        if other:values['other']=other
        if prop:values['counter_kind' if op=='assert_counter' else 'property']=prop
        if zone is not None:values['zone']=ZONE_NAMES.get(zone,zone)
        self.steps.append(step(op,**values))

    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        self.add('home','Cliffside Lookout' if self.id==MURASA else 'Grizzly Bears',p)
        self.add('away','Scaled Wurm',q)
        name={ANKH:'Forest',MURASA:'Cliffside Lookout',CARNIVAL:'Elvish Mystic'}.get(self.id,'Squire')
        if m=='nonmatching':name='Grizzly Bears' if self.id==MURASA else 'Squire' if self.id==ANKH else 'Darksteel Relic'
        if m=='toughness_eight':name='Wall of Stone'
        if m=='power_five':name='Spined Wurm'
        if m=='power_three':name='Hill Giant'
        if m=='same_battlefield':name='Grizzly Bears'
        if m=='own_target':self.add('own_victim','Scaled Wurm',p)
        seat=q if m in ('opposing_entry','opposing_decline') or (m=='loss_unprevented' and self.id==SUTURE) else p
        self.add('first',name,seat,'hand')
        if m in ('two_entries','spend_black','source_gone'):
            self.add('second',name,p,'hand')
            if self.id==ANKH:self.add('atlas','Walking Atlas',p)
        if m in ('same_graveyard','foreign_graveyard'):self.add('grave_match',name,p if m=='same_graveyard' else q,'graveyard')
        if m=='source_gone':self.add('removal','Murder' if self.id==MURASA else 'Disenchant',p,'hand')
        if m in ('prevented','loss_unprevented'):self.add('passage','Safe Passage',q if self.id==SUTURE else p,'hand')
        if m=='lifelink_source':self.add('whip','Whip of Erebos',p,'hand')
        if m=='spend_black':self.add('murder','Murder',p,'hand')
        if m=='token_entry':self.add('sprout','Chatter of the Squirrel',p,'hand')
        for seat in (0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):
                self.add(f'library{seat}_{i}',n,seat,'library')

    def pool(self,seat,vals=None,*,fund=False):
        if vals is None:vals=self.mana[seat]
        super().pool(seat,vals,fund=fund)
        if fund:self.mana[seat]=list(vals)

    def pending(self,ref,*,response=False,target=None):
        obj=self.objects[ref];p=obj['player'];o=self.oracle[obj['name']]
        cost=ZERO.copy()if o['mana_cost']=='{0}'else cost_from_oracle(o)
        # Keep Carnival's already-produced black mana while paying a real green creature cost.
        residual=self.mana[p].copy()if self.id==CARNIVAL and obj['name']=='Elvish Mystic' else ZERO.copy()
        self.pool(p,[a+b for a,b in zip(cost,residual)],fund=True)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast_response'if response else 'cast',ref,value=1)
        self.mana[p]=residual;self.choices();self.emit('assert_stack',value=2 if response else 1);self.pool(p)

    def eligible(self,ref):
        if ref!='source' and self.objects['source']['zone']!='battlefield':return False
        o=self.objects[ref];record=self.oracle[o['name']];creature='Creature'in record['type_line'];own=o['player']==self.owner
        if self.id==ANKH:return 'Land'in record['type_line']
        if self.id==CARNIVAL:return creature
        if self.id==SUTURE:return creature and ref!='source'
        if self.id==MURASA:return creature and own and 'Ally'in record['type_line']
        if not own or not creature or ref=='source':return False
        if self.id==MENTOR:return int(record['power'])<=2
        if self.id==GUARDIAN:
            return not o.get('token') and not any(k!=ref and a['player']==self.owner and a['name']==o['name']
                and a['zone']in('battlefield','graveyard') and 'Creature'in self.oracle[a['name']]['type_line'] for k,a in self.objects.items())
        return True

    def queue_entry(self,ref,take=True):
        if not self.eligible(ref):return
        if self.id in(ELECTRO,MENTOR,SUTURE,MURASA) and self.owner==0 and take:
            self.emit('choose_trigger'if ref=='source'else 'choose_trigger_source','source',player=0)
        if self.id in(ELECTRO,MENTOR):
            fee=([2,0,0,0,1,0]if self.id==ELECTRO else [1,0,0,0,0,0])if self.mode!='no_fee' else ZERO.copy()
            self.pool(self.owner,fee,fund=True)
        if take and self.id in(ELECTRO,MURASA) and self.mode!='no_fee':
            if self.mode=='player_target':self.emit('choose_player',player=self.owner,value=self.foe)
            else:self.emit('choose_target','own_victim'if self.mode=='own_target'else 'away',player=self.owner)

    def draw(self):
        ref=next(k for k,o in self.objects.items()if o['player']==self.owner and o['zone']=='library')
        self.move(ref,'hand')

    def damage(self,target,n,source):
        if target in self.prevented:return
        if isinstance(target,int):self.life[target]-=n
        else:
            self.marked[target]=self.marked.get(target,0)+n
            if self.marked[target]>=int(self.oracle[self.objects[target]['name']]['toughness']):self.move(target,'graveyard')
        if self.mode=='lifelink_source' and self.objects[source]['player']==self.owner:self.life[self.owner]+=n

    def apply_entry(self,ref,take=True):
        valid=self.eligible(ref);self.move(ref,'battlefield')
        if not valid:return
        own=self.objects[ref]['player']==self.owner;record=self.oracle[self.objects[ref]['name']]
        if self.id==CHORUS:self.life[self.owner]+=int(record['toughness'])
        elif self.id==ANKH:self.damage(self.objects[ref]['player'],2,'source')
        elif self.id==CARNIVAL:self.life[self.owner]-=1;self.mana[self.owner][1]+=1
        elif take:
            if self.id==SUTURE:self.life[self.owner if own else self.foe]+=1 if own else -1
            elif self.id in(ELECTRO,MENTOR) and self.mode!='no_fee':
                self.mana[self.owner]=ZERO.copy()
                if self.id==MENTOR:self.draw()
                else:self.damage(self.foe if self.mode=='player_target'else 'away',int(record['power']),ref)
            elif self.id==MURASA:
                n=sum(o['zone']=='battlefield'and o['player']==self.owner and 'Ally'in self.oracle[o['name']]['type_line'] for o in self.objects.values())
                self.damage('own_victim'if self.mode=='own_target'else 'away',n,'source')
            elif self.id==GUARDIAN:self.draw()

    def observe_board(self):
        self.emit('refresh')
        for r,n in self.marked.items():
            if self.objects[r]['zone']=='battlefield':self.observe(r,'damage',n)
        self.receipt()

    def enter(self,ref,*,take=True,atlas=False):
        obj=self.objects[ref]
        if 'Land'in self.oracle[obj['name']]['type_line']:
            if atlas:
                self.emit('require_can_activate','atlas',value=1);self.emit('activate','atlas',value=1)
                self.emit('assert_stack',value=1);self.observe('atlas','tapped',1)
                self.emit('choose_zone_card',player=self.owner,value=self.rows[obj['name']]['csvid']);self.emit('resolve')
            else:self.emit('play_land',ref,value=1)
            self.apply_entry(ref,take)
        else:
            self.pending(ref);self.queue_entry(ref,take);self.emit('resolve');self.apply_entry(ref,take)
        self.choices();self.emit('assert_stack',value=0);self.observe_board()

    def go(self,seat,**kwargs):
        super().go(seat,**kwargs);self.mana=[ZERO.copy(),ZERO.copy()];self.marked.clear();self.prevented.clear()

    def token_entry(self):
        self.pending('sprout')
        self.objects['token']=dict(name='Squirrel',player=self.owner,zone='hand',token=True)
        self.queue_entry('token');self.emit('resolve');self.move('sprout','graveyard');self.apply_entry('token')
        cid=self.rows['Squirrel']['csvid'];self.emit('bind_permanent_copy','token',player=self.owner,index=0,value=cid)
        for prop,n in(('token',1),('power',1),('toughness',1),('color',8),('subtype_Squirrel',1)):
            self.emit('assert_matching_permanents',prop=prop,player=self.owner,index=cid,value=n)
        self.choices();self.observe_board()

    def run(self):
        p,q,m=self.owner,self.foe,self.mode
        self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for seat in(0,1):self.pool(seat,ZERO,fund=True)
        if m=='unfunded':
            self.emit('cast','source',value=0);self.choices();self.observe('source','in_hand',1);self.observe_board();return
        if m=='countered':self.countered();self.enter('first');return
        self.enter('source')
        if m=='source_only':return
        if m=='lifelink_source':self.cast('whip','battlefield')
        if m in('opposing_entry','opposing_decline'):self.go(q)
        if m in('prevented','loss_unprevented'):
            if self.objects['passage']['player']!=self.active:self.go(self.foe)
            self.cast('passage','graveyard');self.prevented.add(self.objects['passage']['player'])
        if m=='token_entry':self.token_entry();return
        if m=='replay':
            self.emit('capture');self.emit('record_state');saved=deepcopy((self.objects,self.life,self.mana,self.marked,self.prevented))
            self.enter('first');self.emit('restore');self.emit('assert_recorded_state')
            self.objects,self.life,self.mana,self.marked,self.prevented=deepcopy(saved);self.enter('first');return
        self.enter('first',take=m not in('decline','opposing_decline'))
        if m=='source_gone':
            self.cast('removal','graveyard',target='source');self.move('source','graveyard');self.observe_board()
        if m in('two_entries','source_gone','spend_black'):self.enter('second',atlas=self.id==ANKH)
        if m=='spend_black':
            assert self.mana[p][1]==2
            self.pool(p,[1,2,0,0,0,0],fund=True);self.emit('choose_target','away',player=p)
            self.emit('cast','murder',value=1);self.mana[p]=ZERO.copy();self.pool(p);self.choices()
            self.emit('assert_stack',value=1);self.emit('resolve');self.move('murder','graveyard');self.move('away','graveyard')
            self.choices();self.observe_board()

# Additive follower grammar. The calibrated eight retain their original class,
# variants, expansion metadata and exact operation sequence above.
PilotBoard=Board
PILOT_IDS=frozenset(EXTRA)
_pilot_variants=variants
_pilot_expand=expand
CHARGE,FLASH,SEEKER,DIRE,PACKLEADER,HAGRA,LAIR,LIFEGIFT,ONDU,PANDEMONIUM,BONDS,HARVEST,ARCHER,TEMUR=(
 6054,2935,10508,9515,11126,10560,5024,7509,10625,3529,9629,12471,10682,14402)
IGNUS,JUSTICE,SURGE,TREAD,ZOZU,TEMPEST,BOND,TREMORS,AUTHORITY,GENIUS,FIREWEAVER,CURSE,FEROCIDON,WELCOME=(
 11393,12504,11867,10102,7433,14889,15117,14940,16291,16486,16488,17049,17493,18873)
CAO,DONG,SCOUT,COUNCIL,MAGA,MALFEGOR,BOMBERS,ATARKA,LINVALA,TISHANA,AZOR,BELZENLOK,TORGAAR=(
 4270,4307,8208,8057,7687,10168,3396,14894,15633,17566,18162,18388,18542)
SELF_IDS=frozenset((CAO,DONG,COUNCIL,MAGA,MALFEGOR,ATARKA,LINVALA,TISHANA,AZOR,BELZENLOK,TORGAAR))
WATCH_IDS=frozenset((CHARGE,FLASH,SEEKER,DIRE,PACKLEADER,HAGRA,LAIR,LIFEGIFT,ONDU,PANDEMONIUM,BONDS,HARVEST,
 ARCHER,TEMUR,IGNUS,JUSTICE,SURGE,TREAD,ZOZU,TEMPEST,BOND,TREMORS,AUTHORITY,GENIUS,FIREWEAVER,CURSE,FEROCIDON,WELCOME,SCOUT,BOMBERS))
WATCH_BASE=('source_only','own_entry','opposing_entry','nonmatching','two_entries','countered','unfunded','replay')
FOLLOW_EXTRAS={
 CHARGE:('decline','lifelink_source'),FLASH:('fragile','prevented'),SEEKER:('decline','loss_unprevented'),
 DIRE:('black_entry','both_colors','blue_payment','black_payment','draw_opponent','discard_self','decline'),
 PACKLEADER:('below_threshold','threshold','decline'),HAGRA:('own_target','decline','loss_unprevented'),LAIR:('below_threshold','threshold'),
 LIFEGIFT:('decline',),ONDU:('decline',),PANDEMONIUM:('decline','lifelink_source'),BONDS:('loss_unprevented',),
 HARVEST:('token_excluded','decline','trample'),ARCHER:('no_flyers','decline'),TEMUR:('below_threshold','fresh_haste','opposing_sick'),
 IGNUS:('next_turn_reset','prevented'),JUSTICE:('own_target',),SURGE:('own_target','lifelink_source'),TREAD:('below_threshold','threshold','decline','lifelink_source'),
 ZOZU:('prevented',),TEMPEST:('flying_only','ground_dragon','fresh_haste','expiry','lifelink_source'),BOND:('below_threshold','threshold'),
 TREMORS:('prevented',),AUTHORITY:('untap_next_turn',),GENIUS:('decline','no_hand'),FIREWEAVER:('empty_hand',),CURSE:('enchant_self','loss_unprevented'),
 FEROCIDON:('prevented','own_gain_denied','foe_gain_denied','menace_one','menace_two'),WELCOME:(),SCOUT:('cannot_sacrifice',),BOMBERS:('cannot_sacrifice','own_target'),
 CAO:('horsemanship_ground','horsemanship_blocker','loss_unprevented'),DONG:('own_lifelink_target','prevented','power_changed','no_targets'),
 COUNCIL:('blink','activation_short','self_sacrifice'),MAGA:('x_one','own_target','loss_unprevented'),MALFEGOR:('empty_hand','two_cards','few_creatures','flying'),
 ATARKA:('split','no_targets','flying','trample'),LINVALA:('life_only','creatures_only','tie','flying','angel_flying'),TISHANA:('more_creatures','hand_changes','no_maximum'),
 AZOR:('next_turn_lock','lock_expires','own_spell','attack_paid','attack_zero','attack_decline','flying'),
 BELZENLOK:('repeat','nonland_first','prevented','flying','trample'),TORGAAR:('sac_one','sac_two','own_target','decline'),
}
FOLLOW_MODES={cid:(('entry','countered','unfunded','replay')if cid in SELF_IDS else WATCH_BASE)+FOLLOW_EXTRAS[cid]for cid in SELF_IDS|WATCH_IDS}
FOLLOW_MODES[GENIUS]=tuple(m for m in FOLLOW_MODES[GENIUS]if m!='two_entries')
EXTRA.update({cid:()for cid in FOLLOW_MODES})
FOLLOW_HUMAN={(cid,m)for cid in FOLLOW_MODES for m in FOLLOW_MODES[cid]if m in('decline','attack_zero','attack_decline')}
FOLLOW_HUMAN|={(HAGRA,'own_target'),(COUNCIL,'self_sacrifice')}
FOLLOW_GAPS={
 DIRE:('Optional draw/discard uses the actual offered player selector; separate response priority to the temporary trigger legacies is not exercised.',),
 ATARKA:('Zero-target cancellation and planeswalker recipients are not exercised; actual five-point division and opposing creature restrictions are covered.',),
 BOMBERS:('Planeswalker recipients and priority between mandatory trigger creation and inline resolution are not exercised.',),
 TISHANA:('Maximum-hand-size production discard is exercised for AI seat1 only; the driver exposes no bounded human discard-phase entry.',),
 AZOR:('The next-turn restriction is queried through the actual public cast-permission path; no priority is fabricated within attack declaration.',),
 COUNCIL:('AI self-sacrifice preference is not forced. Its blink control uses a paid Assault Suit and one legal creature cost; human self-sacrifice is separate.',),
 HAGRA:('AI preferred-player selection is not forced to target its own controller; the legal self-target contrast uses the human selector.',),
 FIREWEAVER:('The implementation presents an unprinted damage/decline dialog when a hand card remains; tests accept that actual offer and retain mandatory Oracle damage without one.',),
}

def variants(shape):
    cid=shape['csvid']
    if cid in PILOT_IDS:return _pilot_variants(shape)
    return [f'{m}_{p}'for p in(0,1)for m in FOLLOW_MODES[cid]
        if (p==0 or(cid,m)not in FOLLOW_HUMAN)and not(cid==TISHANA and m=='no_maximum'and p==0)]

def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    if csvid in PILOT_IDS:return _pilot_expand(name,csvid,declaration,shape,chosen,rows,oracle)
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if shape['csvid']!=csvid or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact follower identity required')
    result=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=FollowerBoard(rows[name],int(p),mode,rows,oracle);b.run()
        result.append(dict(name=f'EntryResourceTriggerRewardsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9008,
            setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],
            untested_components=list(GAPS+FOLLOW_GAPS.get(csvid,())))))
    return result

OPTIONAL_WATCH=frozenset((CHARGE,SEEKER,PACKLEADER,HAGRA,LIFEGIFT,ONDU,HARVEST,ARCHER,TEMUR,TREAD,GENIUS))
LAND_WATCH=frozenset((LIFEGIFT,BONDS,IGNUS,ZOZU))
FOE_WATCH=frozenset((SEEKER,BONDS,IGNUS,AUTHORITY,CURSE))
DRAW_THRESHOLD={PACKLEADER:3,LAIR:4,TEMUR:4,BOND:3,TREAD:5}

class FollowerBoard(PilotBoard):
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        self.x=1 if m=='x_one'else 3
        self.temp={};self.lands_seen=[0,0];self.token_refs=[];self.discarded=[]
        # The hand-size production-turn control needs no combat witnesses.
        # Removing unrelated attackers/blockers avoids expensive AI battle
        # searches while leaving the actual draw/discard rules unchanged.
        if not(self.id==TISHANA and m=='no_maximum'):
            self.add('home','Cliffside Lookout'if self.id in(HAGRA,ONDU,ARCHER)else'Dragon Hatchling'if self.id==TEMPEST
                else'Darksteel Relic'if self.id==COUNCIL and p==1 and m=='blink'else'Grizzly Bears',p)
            self.add('away','Mahamoti Djinn'if self.id==ARCHER and m!='no_flyers'else'Scaled Wurm',q,
                'graveyard'if self.id in(ATARKA,DONG)and m=='no_targets'else'battlefield')
        if self.id in SELF_IDS:
            self.self_witnesses();return
        name={CHARGE:'Rumbling Baloth',FLASH:'Hill Giant',DIRE:'Wind Drake',PACKLEADER:'Hill Giant',HAGRA:'Cliffside Lookout',
            LAIR:'Rumbling Baloth',LIFEGIFT:'Forest',ONDU:'Cliffside Lookout',BONDS:'Forest',ARCHER:'Cliffside Lookout',TEMUR:'Rumbling Baloth',
            IGNUS:'Forest',JUSTICE:'Squire',TREAD:'Spined Wurm',ZOZU:'Forest',TEMPEST:'Shivan Dragon',BOND:'Hill Giant',
            GENIUS:'Darksteel Relic',FIREWEAVER:'Darksteel Relic',SCOUT:'Hill Giant'}.get(self.id,'Squire')
        if m=='nonmatching':name='Grizzly Bears'if self.id in(CHARGE,HAGRA,ONDU,ARCHER,JUSTICE)else'Squire'if self.id in LAND_WATCH else'Darksteel Relic'if self.id not in(GENIUS,FIREWEAVER)else'Squire'
        if m=='below_threshold':name={PACKLEADER:'Grizzly Bears',LAIR:'Hill Giant',TEMUR:'Hill Giant',BOND:'Grizzly Bears',TREAD:'Rumbling Baloth'}[self.id]
        if m=='threshold':name={PACKLEADER:'Hill Giant',LAIR:'Rumbling Baloth',BOND:'Hill Giant',TREAD:'Spined Wurm'}[self.id]
        if m=='fragile':name='Squire'
        if m in('black_entry','discard_self'):name='Walking Corpse'
        if m=='both_colors':name='Jhessian Zombies'
        if m=='flying_only':name='Wind Drake'
        if m=='ground_dragon':name='Woodland Changeling'
        seat=q if m in('opposing_entry','opposing_sick')or(self.id in FOE_WATCH and m not in('own_entry','nonmatching'))else p
        if self.id==CURSE and m=='enchant_self':seat=p
        self.add('first',name,seat,'hand')
        if m in('two_entries','next_turn_reset'):self.add('second',name,seat,'hand')
        if self.id in LAND_WATCH:self.add('atlas','Walking Atlas',seat)
        if self.id==DIRE or(self.id==GENIUS and m!='no_hand')or(self.id==FIREWEAVER and m!='empty_hand'):
            self.add('pitch','Forest',p,'hand')
            if self.id==GENIUS and m=='two_entries':self.add('pitch2','Forest',p,'hand')
        if self.id==DIRE:self.add('foe_pitch','Forest',q,'hand')
        if m=='own_target':self.add('own_victim','Scaled Wurm',p)
        if m in('prevented','loss_unprevented'):self.add('passage','Safe Passage',q if self.id in(CHARGE,SEEKER,HAGRA,BONDS,IGNUS,TREMORS,CURSE)else seat,'hand')
        if m=='lifelink_source':self.add('whip','Whip of Erebos',p,'hand')
        if m=='token_excluded':self.add('sprout','Chatter of the Squirrel',p,'hand')
        if m in('own_gain_denied','foe_gain_denied'):self.add('heal','Healing Salve',p if m=='own_gain_denied'else q,'hand')
        if m in('menace_one','menace_two','trample'):
            self.add('blocker','Wall of Stone'if self.id==FEROCIDON else'Grizzly Bears',q)
            if m=='menace_two':self.add('blocker2','Wall of Stone',q)
        if m=='cannot_sacrifice':self.add('suit','Assault Suit',p,'hand')
        if m=='expiry':
            self.add('grant','Epiphany Storm',p,'hand');self.add('tap_pitch','Forest',p,'hand');self.add('untapper','Twiddle',q,'hand')
            self.add('steal','Control Magic',q,'hand');self.add('foreign_grant','Epiphany Storm',q,'hand');self.add('foreign_pitch','Forest',q,'hand')
        if m=='menace_two'and p==0:self.add('reduce','Shrink',p,'hand')
        self.libraries()

    def libraries(self):
        for p in(0,1):
            for i,n in enumerate(('Island','Forest','Mountain','Plains','Swamp','Island','Forest','Mountain','Plains','Swamp','Island','Forest')):
                self.add(f'library{p}_{i}',n,p,'library')

    def self_witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        if self.id==MALFEGOR:
            n=0 if m in('empty_hand','flying')else 2 if m in('two_cards','few_creatures')else 1
            for i in range(n):self.add(f'pitch{i}','Forest',p,'hand')
            if m=='two_cards':self.add('sac2','Scaled Wurm',q)
        if self.id==ATARKA and m=='split':self.add('other_target','Wall of Stone',q)
        if self.id==LINVALA:
            if m not in('creatures_only','tie','flying'):self.add('bolt','Lightning Bolt',p,'hand')
            if m not in('life_only','tie','flying'):
                self.add('extra1','Grizzly Bears',q);self.add('extra2','Grizzly Bears',q)
        if self.id==TISHANA:
            for i in range(8 if m=='no_maximum'else 2):self.add(f'held{i}','Scaled Wurm',p,'hand')
            if m=='more_creatures':self.add('other_home','Squire',p)
            if m=='hand_changes':self.add('pitch_spell','Darksteel Relic',p,'hand')
        if self.id==AZOR:
            self.add('own_spell','Giant Growth',p,'hand')
            self.add('foe_spell','Divination'if m=='next_turn_lock'else'Giant Growth',q,'hand')
        if self.id==COUNCIL:
            self.add('fuel','Squire',p)
            if p==1 and m=='blink':self.add('suit','Assault Suit',p,'hand')
        if self.id==TORGAAR and m=='sac_two':self.add('fuel2','Squire',p)
        if m in('prevented','loss_unprevented'):self.add('passage','Safe Passage',p if self.id in(CAO,BELZENLOK)else q,'hand')
        if m=='own_lifelink_target':self.add('whip','Whip of Erebos',q,'hand')
        if m=='power_changed':self.add('growth','Giant Growth',q,'hand')
        if m in('horsemanship_ground','horsemanship_blocker','flying','trample','angel_flying'):
            self.add('blocker','Wu Light Cavalry'if m=='horsemanship_blocker'else'Giant Spider'if m=='trample'else'Wall of Stone',q)
        if self.id==BELZENLOK:
            sequence=('Squire','Forest','Island')if m=='nonland_first'else('Forest','Hill Giant','Island','Squire','Mountain')if m=='repeat'else('Forest','Island','Squire','Mountain')
            for seat in(0,1):
                for i,n in enumerate(sequence+('Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
        else:self.libraries()

    def draw_for(self,p,n=1):
        for _ in range(n):self.move(next(r for r,o in self.objects.items()if o['player']==p and o['zone']=='library'),'hand')

    def keywords(self,ref,key):return key in self.oracle[self.objects[ref]['name']].get('keywords',())
    def subtype(self,ref,kind):return kind in self.oracle[self.objects[ref]['name']]['type_line']or self.keywords(ref,'Changeling')
    def live(self,ref):return self.objects[ref]['zone']=='battlefield'
    def creature(self,ref):return 'Creature'in self.oracle[self.objects[ref]['name']]['type_line']
    def power(self,ref):
        if ref=='angel':return 3
        if ref=='source'and self.id==MAGA:return self.x
        if ref=='source'and self.id==TISHANA:return sum(o['zone']=='hand'and o['player']==self.owner for o in self.objects.values())
        return int(self.oracle[self.objects[ref]['name']]['power'])+self.temp.get(ref,[0,0])[0]
    def toughness(self,ref):
        if ref=='angel':return 3
        if ref=='source'and self.id in(MAGA,TISHANA):return self.power(ref)
        return int(self.oracle[self.objects[ref]['name']]['toughness'])+self.temp.get(ref,[0,0])[1]
    def count_type(self,p,subtype=None):
        return sum(self.live(r)and o['player']==p and self.creature(r)and(not subtype or self.subtype(r,subtype))for r,o in self.objects.items())

    def pending(self,ref,*,response=False,target=None):
        obj=self.objects[ref];p=obj['player'];o=self.oracle[obj['name']]
        if ref=='source'and self.id==DIRE:fee=[3,2,0,0,0,0]if self.mode=='black_payment'else[3,0,2,0,0,0]
        elif ref=='source'and self.id==MAGA:fee=[self.x,3,0,0,0,0]
        elif ref=='source'and self.id==TORGAAR:fee=[6-2*({'sac_one':1,'sac_two':2}.get(self.mode,0)),2,0,0,0,0]
        else:fee=ZERO.copy()if o['mana_cost']=='{0}'else cost_from_oracle(o)
        self.pool(p,fee,fund=True)
        if ref=='source'and self.id==MAGA:self.emit('choose_x',player=p,value=self.x)
        if ref=='source'and self.id==TORGAAR:
            sac=self.mode in('sac_one','sac_two')
            # The production DIALOG autochooses a sole legal human option;
            # opt-in AI dialogs still expose it. AI sacrifice selection itself
            # is automatic, with the exact entire legal creature set bounded.
            if not sac or p==1:self.emit('choose_dialog',player=p,value=0 if sac else 1)
            if sac and p==0:
                self.emit('choose_target','home',player=p)
                if self.mode=='sac_two':self.emit('choose_target','fuel2',player=p)
        if ref=='source'and self.id==CURSE:self.emit('choose_player',player=p,value=p if self.mode=='enchant_self'else self.foe)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast_response'if response else'cast',ref,value=1);self.mana[p]=ZERO.copy()
        if ref=='source'and self.id==TORGAAR and self.mode in('sac_one','sac_two'):
            self.move('home','graveyard')
            if self.mode=='sac_two':self.move('fuel2','graveyard')
        self.choices();self.emit('assert_stack',value=2 if response else 1);self.pool(p)

    def eligible(self,ref):
        if ref!='source'and not self.live('source'):return False
        if self.id in SELF_IDS:return ref=='source'
        o=self.objects[ref];own=o['player']==self.owner;creature=self.creature(ref);record=self.oracle[o['name']]
        if self.id in LAND_WATCH:return 'Land'in record['type_line']and(self.id not in(BONDS,IGNUS)or not own)
        if self.id in(GENIUS,FIREWEAVER):return own and'Artifact'in record['type_line']
        if not creature:return False
        if self.id in(FLASH,PANDEMONIUM):return True
        if self.id==LAIR:return self.power(ref)>=4
        if self.id in(FEROCIDON,SCOUT,BOMBERS):return ref!='source'
        if self.id in(SEEKER,AUTHORITY):return not own
        if self.id==CURSE:return o['player']==(self.owner if self.mode=='enchant_self'else self.foe)
        if not own:return False
        if self.id==CHARGE:return 'Beast'in record['type_line']
        if self.id in(HAGRA,ONDU,ARCHER):return 'Ally'in record['type_line']
        if ref=='source':return False
        if self.id==JUSTICE:return 'Human'in record['type_line']
        if self.id==DIRE:return bool(set(record.get('colors',()))&{'U','B'})
        if self.id==HARVEST:return not o.get('token')
        if self.id in DRAW_THRESHOLD:return self.power(ref)>=DRAW_THRESHOLD[self.id]
        if self.id==TEMPEST:return self.keywords(ref,'Flying')or self.subtype(ref,'Dragon')
        return True

    def target(self,ref):
        if self.id==ARCHER:return 'away'
        if self.id==PANDEMONIUM:return 1-self.objects[ref]['player']
        if self.id==BOMBERS and self.mode=='own_target':return self.owner
        if self.mode=='own_target':return 'own_victim'
        return self.foe

    def queue_entry(self,ref,take=True):
        if not self.eligible(ref):return
        if self.id in SELF_IDS:return self.queue_self(take)
        chooser=self.objects[ref]['player']if self.id==PANDEMONIUM else self.owner
        hand=any(o['zone']=='hand'and o['player']==self.owner and r!=ref for r,o in self.objects.items())
        if self.id in OPTIONAL_WATCH and chooser==0 and take and(self.id!=GENIUS or hand):self.emit('choose_trigger'if ref=='source'else'choose_trigger_source','source',player=0)
        if not take:
            if self.id==PANDEMONIUM:self.emit('choose_cancel_target',player=chooser)
            elif self.id==DIRE:
                for _ in range(int('U'in self.oracle[self.objects[ref]['name']].get('colors',()))+int('B'in self.oracle[self.objects[ref]['name']].get('colors',()))):self.emit('choose_cancel_target',player=self.owner)
            return
        if self.id==HAGRA and chooser==0:self.emit('choose_player',player=chooser,value=self.owner if self.mode=='own_target'else self.foe)
        if self.id in(CHARGE,PANDEMONIUM,JUSTICE,SURGE,TREAD,BOMBERS)or(self.id==TEMPEST and self.subtype(ref,'Dragon')):
            target=self.target(ref)
            self.emit('choose_player',player=chooser,value=target)if isinstance(target,int)else self.emit('choose_target',target,player=chooser)
        if self.id==ARCHER and self.mode!='no_flyers':self.emit('choose_target','away',player=self.owner)
        if self.id==DIRE:
            colors=self.oracle[self.objects[ref]['name']].get('colors',())
            if self.mode=='both_colors'and self.owner==0:
                # This actual human response ordering offers the black
                # legacy first. Target the opponent's lone held Forest for
                # discard, then the source controller for the blue draw.
                self.emit('choose_player',player=self.owner,value=self.foe)
                self.emit('choose_player',player=self.owner,value=self.owner)
                return
            if 'U'in colors:self.emit('choose_player',player=self.owner,value=self.foe if self.mode=='draw_opponent'else self.owner)
            if 'B'in colors:
                who=self.owner if self.mode=='discard_self'else self.foe;self.emit('choose_player',player=self.owner,value=who)
                if who==0:self.emit('choose_zone_card',player=who,value=self.rows['Forest']['csvid'])
        if self.id==GENIUS and any(o['zone']=='hand'and o['player']==self.owner and r!=ref for r,o in self.objects.items()):
            self.emit('choose_dialog',player=self.owner,value=0)
            if self.owner==0:self.emit('choose_zone_card',player=self.owner,value=self.rows['Forest']['csvid'])
        if self.id==FIREWEAVER and self.mode!='empty_hand':self.emit('choose_dialog',player=self.owner,value=0)

    def apply_entry(self,ref,take=True):
        valid=self.eligible(ref);self.move(ref,'battlefield')
        if self.id in SELF_IDS:
            if valid:self.apply_self(take)
            return
        if not valid:return
        p=self.owner;other=self.objects[ref]['player'];target=self.target(ref)
        if self.id==FLASH:self.hit(ref,2)
        elif self.id==FEROCIDON:self.hit(other,1)
        elif self.id==AUTHORITY:self.life[p]+=1
        elif self.id==CURSE:self.life[other]-=1;self.life[p]+=1
        elif self.id==BONDS:self.life[other]-=2;self.life[p]+=2
        elif self.id==ZOZU:self.hit(other,2)
        elif self.id==IGNUS:
            if self.lands_seen[other]>1:self.hit(other,3)
        elif self.id in(SCOUT,BOMBERS):
            if self.mode!='cannot_sacrifice':self.move('source','graveyard')
            if self.id==BOMBERS:self.hit(target,3)
            elif self.mode!='cannot_sacrifice':self.hit(ref,4)
        elif self.id==JUSTICE:self.hit(target,1)
        elif self.id==SURGE:self.hit(target,self.power(ref),entrant=True)
        elif self.id in(TREMORS,FIREWEAVER):self.hit(self.foe,1)
        elif self.id==WELCOME:self.life[p]+=1
        elif self.id==BOND:self.draw_for(p)
        elif self.id==TEMPEST:
            if self.subtype(ref,'Dragon'):self.hit(target,self.count_type(p,'Dragon'),entrant=True)
        elif take:
            if self.id==CHARGE:self.hit(target,4,entrant=True)
            elif self.id==SEEKER:self.life[self.foe]-=1
            elif self.id==HAGRA:self.life[p if self.mode=='own_target'else self.foe]-=self.count_type(p,'Ally')
            elif self.id==ONDU:self.life[p]+=self.count_type(p,'Ally')
            elif self.id==LIFEGIFT:self.life[p]+=1
            elif self.id in(PACKLEADER,HARVEST,TEMUR,LAIR):self.draw_for(other if self.id==LAIR else p)
            elif self.id==PANDEMONIUM:self.hit(1-other,self.power(ref),entrant=True)
            elif self.id==TREAD:self.hit(target,5)
            elif self.id==ARCHER and self.mode!='no_flyers':self.hit('away',self.count_type(p,'Ally'))
            elif self.id==DIRE:
                colors=self.oracle[self.objects[ref]['name']].get('colors',())
                if'U'in colors:self.draw_for(self.foe if self.mode=='draw_opponent'else p)
                if'B'in colors:
                    who=p if self.mode=='discard_self'else self.foe
                    self.move(next(r for r,o in self.objects.items()if o['player']==who and o['zone']=='hand'and o['name']=='Forest'),'graveyard')
            elif self.id==GENIUS:
                candidates=[r for r,o in self.objects.items()if o['zone']=='hand'and o['player']==p]
                if candidates:
                    r=next(r for r in candidates if self.objects[r]['name']=='Forest');self.move(r,'graveyard');self.draw_for(p)

    def hit(self,target,n,entrant=False):
        if target in self.prevented:return
        if isinstance(target,str)and self.objects[target]['player']in self.prevented:
            self.marked.setdefault(target,0)
            return
        if isinstance(target,int):self.life[target]-=n
        else:
            self.marked[target]=self.marked.get(target,0)+n
            if self.marked[target]>=self.toughness(target):self.move(target,'graveyard')
        if entrant and self.mode=='lifelink_source':self.life[self.owner]+=n

    def observe_board(self):
        self.emit('refresh')
        for ref,n in self.marked.items():
            if self.live(ref):self.observe(ref,'damage',n)
        if self.live('source')and self.creature('source'):
            for prop,n in(('power',self.power('source')),('toughness',self.toughness('source'))):self.observe('source',prop,n)
            if self.id==MAGA:self.count('source',self.x)
        if self.id==AUTHORITY and self.live('source'):
            for ref in('first','second'):
                if ref in self.objects and self.live(ref):self.observe(ref,'tapped',int(self.objects[ref]['player']==self.foe))
        self.receipt()

    def enter(self,ref,*,take=True,atlas=False):
        item=self.objects[ref];land='Land'in self.oracle[item['name']]['type_line']
        if land:
            if atlas:
                self.emit('require_can_activate','atlas',value=1);self.emit('activate','atlas',value=1);self.emit('assert_stack',value=1)
                self.emit('choose_zone_card',player=item['player'],value=self.rows[item['name']]['csvid']);self.queue_entry(ref,take);self.emit('resolve')
            else:
                self.queue_entry(ref,take);self.emit('play_land',ref,value=1)
            self.lands_seen[item['player']]+=1;self.apply_entry(ref,take)
        else:
            self.pending(ref);self.queue_entry(ref,take);self.emit('resolve');self.apply_entry(ref,take)
        self.choices();self.emit('assert_stack',value=0)
        if self.id==BELZENLOK:self.emit('assert_forced_zone_choices',value=0)
        self.observe_board()

    def go(self,seat,**kwargs):
        PaidBoard.go(self,seat,**kwargs);self.mana=[ZERO.copy(),ZERO.copy()];self.marked.clear();self.prevented.clear();self.temp.clear();self.lands_seen=[0,0]

    def replay(self,action):
        self.emit('capture');self.emit('record_state')
        saved=deepcopy((self.objects,self.life,self.mana,self.marked,self.prevented,self.temp,self.lands_seen))
        action();self.emit('restore');self.emit('assert_recorded_state')
        self.objects,self.life,self.mana,self.marked,self.prevented,self.temp,self.lands_seen=deepcopy(saved);action()

    def age_source(self):
        if self.active==self.owner:self.go(self.foe)
        self.go(self.owner)

    def combat(self,*,ref='source',blocked=False,illegal=False,two=False,fresh=False):
        if not fresh:self.age_source()
        if self.id==FEROCIDON and self.mode=='menace_two'and self.owner==0:
            # Real paid Shrink gives -2/3 (zero effective combat damage).
            # This pair proves the minimum-two-blocker rule, not a particular
            # positive-power multi-block damage allocation UI or ordering.
            self.cast('reduce','graveyard',target='source');self.temp['source']=[-5,0];self.observe_board()
        self.emit('begin_attackers');self.emit('attack',ref,value=1);self.emit('finish_attackers');self.choices()
        self.emit('begin_blockers')
        if blocked or illegal:
            self.emit('block','blocker',ref,value=1 if self.id==FEROCIDON and self.mode=='menace_one'else 0 if illegal else 1)
        if two:self.emit('block','blocker2',ref,value=1)
        if blocked:
            self.observe('blocker','blocking_count',1)
            if two:self.observe('blocker2','blocking_count',1)
        self.emit('advance_combat')
        if self.id==FEROCIDON and self.mode=='menace_one':self.observe('blocker','blocking_count',0)
        if self.id==FEROCIDON and self.mode=='menace_two'and self.owner==0:
            self.observe('blocker','blocking_count',1);self.observe('blocker2','blocking_count',1)
        self.emit('combat_damage');self.emit('resolve');self.choices()
        if not blocked or illegal:self.life[self.foe]-=self.power(ref)
        else:
            n=self.power(ref);t=self.toughness('blocker');trample=self.keywords(ref,'Trample')
            # With two indestructive Walls, the ordering of the chosen damage
            # assignment is not an Oracle restriction. Keep both live-block
            # receipts and the actual zero player/source damage; do not infer
            # one particular Wall's damage from an unselected AI ordering.
            if not two:self.hit('blocker',min(n,t)if trample else n)
            self.hit(ref,self.power('blocker'))
            if trample:self.life[self.foe]-=max(0,n-t)
        self.emit('end_combat_step',value=0);self.emit('resolve');self.choices();self.observe_board()

    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        if self.id in SELF_IDS:return self.run_self()
        m=self.mode
        if m=='unfunded':self.emit('cast','source',value=0);self.choices();self.observe_board();return
        if m=='countered':self.countered();return
        self.enter('source')
        if m=='source_only':return
        if m=='lifelink_source':self.cast('whip','battlefield')
        if m=='cannot_sacrifice':
            self.cast('suit','battlefield');self.pool(self.owner,[3,0,0,0,0,0],fund=True)
            self.emit('choose_target','source',player=self.owner);self.emit('activate','suit',value=1);self.mana[self.owner]=ZERO.copy()
            self.emit('assert_stack',value=1);self.emit('resolve');self.choices();self.temp['source']=[2,2];self.observe_board()
        if self.objects['first']['player']!=self.active:self.go(self.foe)
        if m in('prevented','loss_unprevented'):
            self.cast('passage','graveyard');self.prevented.add(self.objects['passage']['player'])
        if m=='token_excluded':
            self.cast('sprout','graveyard');self.objects['token']=dict(name='Squirrel',player=self.owner,zone='battlefield',token=True)
            self.emit('bind_permanent_copy','token',player=self.owner,index=0,value=self.rows['Squirrel']['csvid']);self.observe_board();return
        if m=='replay':self.replay(lambda:self.enter('first'));return
        take=m!='decline';self.enter('first',take=take)
        if m=='two_entries':self.enter('second',atlas=self.id in LAND_WATCH)
        if m=='next_turn_reset':
            self.go(1-self.active);self.go(1-self.active);self.enter('second')
        if m=='untap_next_turn':
            p=self.objects['first']['player'];self.go(1-p);self.go(p);self.observe('first','tapped',0)
        if m in('fresh_haste','expiry'):
            if m=='expiry':
                # Observe genuine tap permission in first main while this
                # just-entered flying Dragon has Tempest's temporary haste.
                # Raw sickness flags while haste is active are not the rule.
                self.cast('grant','battlefield',target='first')
                self.pool(self.owner,[0,0,0,0,1,0],fund=True)
                self.emit('can_activate','grant',value=1);self.pool(self.owner)
                # Query-only fixture funds are reset before phase/turn entry;
                # all actually paid cast costs remain independently observed.
                self.pool(self.owner,ZERO,fund=True)
            self.emit('begin_attackers');self.emit('attack','first',value=1);self.emit('finish_attackers');self.choices()
            self.observe('first','attacking',1);self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve')
            self.life[self.foe]-=self.power('first');self.emit('end_combat_step',value=0);self.emit('resolve');self.choices();self.observe_board()
            if m=='expiry':
                # A complete real next turn expires haste. Actual control
                # transfer makes this same object newly controlled, without
                # another entry/Tempest trigger. Twiddle legally untaps the
                # combat-tapped creature in its new controller's first main.
                self.go(self.foe);self.cast('steal','battlefield',target='first')
                self.objects['first']['player']=self.foe
                self.emit('bind_permanent_copy','first',player=self.foe,index=0,value=self.rows[self.objects['first']['name']]['csvid'])
                self.pool(self.foe,[0,0,1,0,0,0],fund=True)
                self.emit('choose_target','first',player=self.foe);self.emit('cast','untapper',value=1)
                self.mana[self.foe]=ZERO.copy();self.emit('choose_dialog',player=self.foe,value=1)
                self.emit('resolve');self.move('untapper','graveyard');self.choices();self.pool(self.foe)
                self.observe('first','sick',1);self.observe('first','tapped',0)
                # Same-controller provider/recipient avoids a foreign-actor
                # execution query. The actual new-control sickness is live.
                self.cast('foreign_grant','battlefield',target='first')
                self.pool(self.foe,[0,0,0,0,1,0],fund=True);self.emit('can_activate','foreign_grant',value=0)
                self.observe_board();self.pool(self.foe,ZERO,fund=True)
                # After its next actual controller turn the same ability is
                # available, excluding a dead Aura or bad query as the zero.
                self.go(self.owner);self.go(self.foe)
                self.pool(self.foe,[0,0,0,0,1,0],fund=True);self.emit('can_activate','foreign_grant',value=1)
                self.observe('first','sick',0);self.observe('first','tapped',0);self.observe_board()
        if m=='opposing_sick':
            self.emit('begin_attackers');self.emit('attack','first',value=0);self.emit('finish_attackers');self.choices()
        if m in('own_gain_denied','foe_gain_denied'):
            p=self.objects['heal']['player'];self.pool(p,[0,0,0,0,0,1],fund=True)
            self.emit('choose_dialog',player=p,value=1);self.emit('choose_player',player=p,value=p)
            self.emit('cast','heal',value=1);self.mana[p]=ZERO.copy();self.emit('resolve');self.move('heal','graveyard');self.choices();self.observe_board()
        if m in('trample','menace_one','menace_two'):
            self.combat(blocked=m in('trample','menace_two'),illegal=m=='menace_one',two=m=='menace_two')

    def queue_self(self,take=True):
        p,q,m=self.owner,self.foe,self.mode
        if self.id==DONG and m!='no_targets':self.emit('choose_target','away',player=p)
        elif self.id==MAGA:self.emit('choose_player',player=p,value=p if m=='own_target'else q)
        elif self.id==MALFEGOR:
            n=sum(o['player']==p and o['zone']=='hand'and r!='source'for r,o in self.objects.items())
            if p==0:
                for _ in range(n):self.emit('choose_zone_card',player=p,value=self.rows['Forest']['csvid'])
            if q==0:
                for ref in('away','sac2'):
                    if n>0 and ref in self.objects:self.emit('choose_target',ref,player=q);n-=1
        elif self.id==ATARKA and m!='no_targets':
            for i in range(5):self.emit('choose_target','other_target'if m=='split'and i>=3 else'away',player=p)
        elif self.id==TORGAAR and take:
            if p==0:self.emit('choose_trigger','source',player=0)
            self.emit('choose_player',player=p,value=p if m=='own_target'else q)
        elif self.id==BELZENLOK:
            # Raw show_deck permits ordinary Cancel but supplies no selection
            # policy, so choose_optional_zone is unsupported for this prompt.
            # The current helper returns -1 after the first actual display.
            # Acknowledge that real pair only; independent Oracle repeat,
            # hand/exile/library and life receipts still demand every effect.
            # If a future engine fixes repetition, this driver cannot yet
            # conditionally acknowledge the additional informational views.
            self.emit('choose_zone',player=self.active,value=-1)
            self.emit('choose_zone',player=1-self.active,value=-1)

    def add_angel(self):
        self.objects['angel']=dict(name='Angel',player=self.owner,zone='battlefield',token=True)
        cid=self.rows['Angel']['csvid'];self.emit('bind_permanent_copy','angel',player=self.owner,index=0,value=cid)
        for prop,n in(('token',1),('power',3),('toughness',3),('color',32),('subtype_Angel',1)):
            self.emit('assert_matching_permanents',prop=prop,player=self.owner,index=cid,value=n)
        # Flying is observed by a real ground block attempt in its own variant.

    def apply_self(self,take=True):
        p,q,m=self.owner,self.foe,self.mode
        if self.id==CAO:self.life[p]-=3
        elif self.id==DONG and m!='no_targets':
            n=self.power('away');self.hit(q,n)
            if m=='own_lifelink_target'and q not in self.prevented:self.life[q]+=n
        elif self.id==COUNCIL:self.life[q]-=1;self.life[p]+=1
        elif self.id==MAGA:self.life[p if m=='own_target'else q]-=self.x
        elif self.id==MALFEGOR:
            held=[r for r,o in self.objects.items()if o['player']==p and o['zone']=='hand']
            for ref in held:self.move(ref,'graveyard')
            victims=[r for r,o in self.objects.items()if o['player']==q and self.live(r)and self.creature(r)]
            for ref in victims[:len(held)]:self.move(ref,'graveyard')
        elif self.id==ATARKA and m!='no_targets':
            self.hit('away',3 if m=='split'else 5)
            if m=='split':self.hit('other_target',2)
        elif self.id==LINVALA:
            if self.life[q]>self.life[p]:self.life[p]+=5
            if self.count_type(q)>self.count_type(p):self.add_angel()
        elif self.id==TISHANA:self.draw_for(p,self.count_type(p))
        elif self.id==BELZENLOK:
            gained=0
            while True:
                ref=next(r for r,o in self.objects.items()if o['player']==p and o['zone']=='library')
                record=self.oracle[self.objects[ref]['name']]
                if'Land'in record['type_line']:self.move(ref,'exile');continue
                self.move(ref,'hand');gained+=1
                if record['cmc']<4:break
            self.hit(p,gained)
        elif self.id==TORGAAR and take:self.life[p if m=='own_target'else q]=10

    def player_spell(self,ref,who,amount):
        p=self.objects[ref]['player'];self.pool(p,cost_from_oracle(self.oracle[self.objects[ref]['name']]),fund=True)
        self.emit('choose_player',player=p,value=who);self.emit('cast',ref,value=1);self.mana[p]=ZERO.copy()
        self.emit('assert_stack',value=1);self.pool(p);self.emit('resolve');self.move(ref,'graveyard');self.life[who]-=amount;self.choices()

    def council_activation(self):
        p=self.owner;m=self.mode
        if m=='activation_short':
            self.pool(p,ZERO,fund=True);self.emit('can_activate','source',value=0);self.observe_board();return
        if p==1 and m=='blink':
            self.cast('suit','battlefield');self.pool(p,[3,0,0,0,0,0],fund=True)
            self.emit('choose_target','source',player=p);self.emit('activate','suit',value=1);self.mana[p]=ZERO.copy()
            self.emit('resolve');self.choices();self.temp['source']=[2,2];self.observe_board()
        self.pool(p,[1,0,0,0,0,0],fund=True);self.emit('require_can_activate','source',value=1)
        ref='source'if m=='self_sacrifice'else'fuel'
        if p==0:self.emit('choose_target',ref,player=p)
        self.emit('activate','source',value=1);self.move(ref,'graveyard');self.mana[p]=ZERO.copy()
        self.pool(p);self.emit('assert_stack',value=1);self.emit('resolve');self.choices()
        if m=='self_sacrifice':self.observe_board();return
        self.move('source','exile');self.observe_board()
        # cleanup invokes the complete production end_turn_phase wrapper.
        self.emit('cleanup');self.move('source','battlefield');self.temp.pop('source',None);self.life[self.foe]-=1;self.life[p]+=1
        self.emit('bind_permanent_copy','source',player=p,index=0,value=self.id);self.choices();self.observe_board()

    def azor_rider(self):
        p,q,m=self.owner,self.foe,self.mode
        if m=='own_spell':
            self.cast('own_spell','graveyard',target='home');self.temp['home']=[3,3];self.observe('home','power',5);self.observe_board();return
        if m in('next_turn_lock','lock_expires'):
            self.go(q)
            if m=='lock_expires':self.go(p);self.go(q)
            if m=='next_turn_lock':
                # can_cast/require_can_cast only dispatch the local raw
                # EVENT_CAN_CAST callback. Test the actual complete public
                # cast operation instead. This untargeted spell has no cast
                # choices: an erroneous allowance remains ordinary cast,
                # stack, hand and payment failures without target-plan errors.
                self.pool(q,[2,0,1,0,0,0],fund=True)
                self.emit('cast','foe_spell',value=0);self.choices();self.emit('assert_stack',value=0)
                self.pool(q);self.observe('foe_spell','in_hand',1);self.observe_board()
            else:
                self.pool(q,[0,0,0,1,0,0],fund=True)
                self.emit('choose_target','away',player=q);self.emit('cast','foe_spell',value=1);self.mana[q]=ZERO.copy()
                self.emit('resolve');self.move('foe_spell','graveyard');self.temp['away']=[3,3];self.choices();self.observe('away','power',10);self.observe_board()
            return
        self.age_source();n=0 if m=='attack_zero'else 2
        self.pool(p,[n,0,2,0,0,1],fund=True)
        self.emit('begin_attackers');self.emit('attack','source',value=1)
        if m!='attack_decline':
            if p==0:self.emit('choose_trigger','source',player=0)
            self.emit('choose_x',player=p,value=n)
        self.emit('finish_attackers')
        if m!='attack_decline':self.mana[p]=ZERO.copy();self.life[p]+=n;self.draw_for(p,n)
        self.choices();self.emit('assert_stack',value=0);self.observe_board()
        self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.life[q]-=6
        # The declined payment remained unspent before blocking, as already
        # observed above. The real combat phase transition empties that pool.
        if m=='attack_decline':self.mana[p]=ZERO.copy()
        self.emit('end_combat_step',value=0);self.emit('resolve');self.choices();self.observe_board()

    def run_self(self):
        p,q,m=self.owner,self.foe,self.mode
        if m=='unfunded':self.emit('cast','source',value=0);self.choices();self.observe_board();return
        if m=='countered':self.countered();return
        if self.id==LINVALA and'bolt'in self.objects:self.player_spell('bolt',p,3)
        if m in('prevented','loss_unprevented'):
            self.cast('passage','graveyard');self.prevented.add(self.objects['passage']['player'])
        if m=='own_lifelink_target':self.go(q);self.cast('whip','battlefield');self.go(p)
        if m=='power_changed':self.cast('growth','graveyard',target='away');self.temp['away']=[3,3]
        action=lambda:self.enter('source',take=m!='decline')
        if m=='replay':self.replay(action);return
        action()
        if self.id==COUNCIL and m in('blink','activation_short','self_sacrifice'):self.council_activation()
        if self.id==TISHANA and m=='hand_changes':self.cast('pitch_spell','battlefield');self.observe_board()
        if self.id==TISHANA and m=='no_maximum':
            # All eight held Wurms remain uncastable on the actual AI turn.
            # Their conservation, rather than inferred P/T, proves no discard.
            # One real source creature draws one at entry: hand9 before the
            # production turn; the normal draw then one possible land play
            # still leaves >7. Without the printed maximum-hand-size clause,
            # at least one of the eight held Wurms would have to be discarded.
            # The existing API bounds scripted work at 200k..2M; allow1M for
            # two complete production turns, not an unbounded retry/baseline.
            self.emit('set_budget',value=1000000)
            self.emit('ai_turns',value=2);self.emit('assert_stack',value=0);self.choices()
            self.emit('assert_zone_multiplicity',player=p,zone='hand',index=self.rows['Scaled Wurm']['csvid'],value=8)
            self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=self.rows['Scaled Wurm']['csvid'],value=0)
        if self.id==AZOR and m in('next_turn_lock','lock_expires','own_spell','attack_paid','attack_zero','attack_decline'):self.azor_rider()
        if m in('horsemanship_ground','horsemanship_blocker','flying','trample','angel_flying'):
            if m=='angel_flying':self.combat(ref='angel',illegal=True);return
            self.combat(blocked=m in('horsemanship_blocker','trample'),illegal=m in('horsemanship_ground','flying'))

def Board(record,owner,mode,rows,oracle):
    return (PilotBoard if record['csvid']in PILOT_IDS else FollowerBoard)(record,owner,mode,rows,oracle)
