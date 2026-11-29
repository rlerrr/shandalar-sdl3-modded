"""Paid Equipment with Oracle-derived conditional stats and combat permissions."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from recipes import step,cost_from_oracle,COLORS
from counter_condition_recurrence_recipes import exact
from activated_pump_discard_counter_costs_recipes import PaidBoard,ZERO,ZONES,ZONE_NAMES

FAMILY='equipment_static_combat_conditions'
PROFILE=Path(__file__).with_name('data')/'equipment_static_combat_conditions_wave9_profiles.json'
ARMS,CLEAVER,HELM,PITCHFORK,CIRCLET,HORNS,GAUNTLETS,CHARIOT=12305,11896,11768,12068,11243,6827,6831,11079
COMMON=('equip','short_equip','offturn_equip','move','remove','countered','unfunded','replay','fresh')
MODES={ARMS:(*COMMON,'flying','lost_flying'),CLEAVER:(*COMMON,'human_hit','nonhuman_hit'),
 HELM:(*COMMON,'legendary','self_buff','lost_hexproof'),PITCHFORK:(*COMMON,'first_strike','nonhuman'),
 CIRCLET:(*COMMON,'capacity','removed_capacity','third_rejected','repeat_capacity'),
 HORNS:(*COMMON,'single_block','overblocked'),GAUNTLETS:(*COMMON,'skip_untap','free_untap','removed_untap','moved_untap'),
 CHARIOT:(*COMMON,'attack','nonwall_defender','bare_defender')}
EQUIP={ARMS:4,CLEAVER:3,HELM:1,PITCHFORK:1,CIRCLET:1,HORNS:1,GAUNTLETS:3,CHARIOT:3}
WITNESSES=frozenset(('Angelic Page', 'Chandler', 'Counterspell', 'Disenchant', 'Elvish Mystic', 'Forest', 'Giant Growth', 'Giant Spider', 'Goblin Piker', 'Grizzly Bears', 'Guardians of Meletis', 'Isamaru, Hound of Konda', 'Island', 'Jungle Shrine', 'Mountain', 'Ornithopter', 'Phyrexian Walker', 'Plains', 'Scaled Wurm', 'Spined Wurm', 'Squire', 'Stone Rain', 'Swamp', 'Tropical Island', 'Twiddle', 'Unsummon', 'Wall of Stone', 'Wall of Wood'))
GAPS=(
 'Production callbacks and real paid actions are exercised; raw local require_can_cast is not a global spell-legality observer.',
 'General positive-power damage allocation among multiple attackers/blockers is not exercised. Capacity tests commit actual declarations; repeat capacity uses a zero-power blocker to avoid that UI.',
 'No response priority is invented between attacker/blocker selection and the complete declaration wrapper.',
 'Hexproof uses native actual-source spell targetability and a real own spell; foreign granted-ability execution is not inferred.',
 'Color/type effects use existing shared-enum observations on unique actual recipients; multiplayer and all unrelated keyword interactions are outside scope.',
 'Mana-source cancellation and recipient control-transfer matrices are not independently exercised. Initial equip uses an actual own recipient and complete floating payment.',
 'An invalid maximum-one pair is removed by the existing full-declaration wrapper; this records that legal fallback, not a claim that rules mandate that particular repair choice.')

@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed normal Equipment required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],equip_generic=EQUIP[csvid])
def variants(shape):return[f'{m}_{p}'for p in(0,1)for m in MODES[shape['csvid']]]
def validate_variants(shape,chosen):
    if(type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape))):raise ValueError('distinct supported variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if(d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']):raise ValueError('exact typed declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses'}or set(data['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in data['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in data.items():
        for n,pin in pins.items():
            if not exact(oracle.get(n),pin['oracle'])or not exact(rows.get(n),pin['registry']):raise ValueError('Oracle/registry changed:'+n)
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card':raise ValueError('normal active card/vanilla witness required')
            if group=='sources'and rows[n]['handler']in(None,'NULL','0','card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact identity required')
    cases=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        gaps=list(GAPS)
        if csvid==HORNS and mode=='overblocked':gaps[-1]='Observed second-block rejection is fixture protocol, not a timing rules claim; the retained legal one-blocker assignment and correct resulting combat are tested.'
        cases.append(dict(name=f'EquipmentStaticCombatConditionsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9010,setup=b.setup,steps=b.steps,
            _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=gaps)))
    return cases

class Board(PaidBoard):
    def __init__(self,*a):
        self.mana=[ZERO.copy(),ZERO.copy()];self.tapped={};self.equipped=None;self.temp={}
        super().__init__(*a)
    def emit(self,op,ref='',other='',prop='',*,player=None,value=None,zone=None,index=None,color=None):
        d={k:v for k,v in(('player',player),('value',value),('index',index),('color',color))if v is not None}
        if ref:d['ref']=ref
        if other:d['other']=other
        if prop:d['property']=prop
        if zone is not None:d['zone']=ZONE_NAMES.get(zone,zone)
        self.steps.append(step(op,**d))
    def add(self,*a,**kw):super().add(*a,**kw);self.tapped[a[0]]=False
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        host='Squire'if self.id in(CLEAVER,PITCHFORK)and m!='nonhuman_hit'and m!='nonhuman'else'Grizzly Bears'
        if self.id==HELM and m in('legendary','self_buff','lost_hexproof','move','replay'):host='Isamaru, Hound of Konda'
        if self.id==CIRCLET and m in('capacity','removed_capacity','third_rejected','repeat_capacity'):host='Wall of Wood'
        if self.id==HORNS:host='Scaled Wurm'
        if self.id==CHARIOT:host='Guardians of Meletis'if m=='nonwall_defender'else'Wall of Wood'
        self.add('host',host,p,'hand'if m=='fresh'else'battlefield')
        self.add('other','Grizzly Bears'if host=='Squire'else'Squire',p)
        away='Wall of Wood'if self.id==ARMS else'Grizzly Bears'if self.id==HORNS else'Elvish Mystic'if m=='first_strike'else'Squire'
        self.add('away',away,q);self.add('away2','Grizzly Bears'if self.id==HORNS else'Squire',q);self.add('away3','Squire',q)
        if m in('remove','lost_flying','lost_hexproof','removed_capacity','removed_untap'):self.add('removal','Disenchant',p,'hand')
        if self.id==HELM:
            self.add('own_probe','Unsummon',p,'hand');self.add('foe_probe','Unsummon',q,'hand')
            if m=='self_buff':self.add('growth','Giant Growth',p,'hand')
        if m=='free_untap':self.add('twiddle','Twiddle',p,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def pool(self,p,vals=None,*,fund=False):
        if vals is None:vals=self.mana[p]
        super().pool(p,vals,fund=fund)
        if fund:self.mana[p]=list(vals)
    def pending(self,ref,*,response=False,target=None):
        p=self.objects[ref]['player'];fee=cost_from_oracle(self.oracle[self.objects[ref]['name']]);self.pool(p,fee,fund=True)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast_response'if response else'cast',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=2 if response else 1);self.pool(p)
    def live(self,r):return self.objects[r]['zone']=='battlefield'
    def human(self,r):return'Human'in self.oracle[self.objects[r]['name']]['type_line']
    def legendary(self,r):return'Legendary'in self.oracle[self.objects[r]['name']]['type_line']
    def bonus(self,r):
        base=self.temp.get(r,[0,0]).copy()
        if r!=self.equipped or not self.live('source'):return base
        add={ARMS:(2,2),CLEAVER:(3,0),HELM:(2,2),PITCHFORK:((1,1)if self.human(r)else(0,0)),CIRCLET:(0,0),HORNS:(0,0),GAUNTLETS:(4,2),CHARIOT:(2,2)}[self.id]
        return[a+b for a,b in zip(base,add)]
    def power(self,r):return int(self.oracle[self.objects[r]['name']]['power'])+self.bonus(r)[0]
    def state(self):
        self.emit('assert_stack',value=0)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.pool(p)
            for z,num in ZONES.items():
                counts=Counter(o['name']for o in self.objects.values()if o['zone']==z and o['player']==p)
                self.emit('assert_zone',player=p,zone=num,value=counts.total())
                for name,n in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=num,index=self.rows[name]['csvid'],value=n)
        for r,o in self.objects.items():
            if not self.live(r):continue
            self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
            if'Creature'in self.oracle[o['name']]['type_line']:
                for prop,b in zip(('power','toughness'),self.bonus(r)):self.observe(r,prop,int(self.oracle[o['name']][prop])+b)
        if self.id==ARMS and self.live('host'):
            o=self.objects['host'];enhanced=self.equipped=='host'and self.live('source');color=sum(1<<COLORS[c]for c in self.oracle[o['name']]['colors'])
            for prop,v in(('color',color|(1<<COLORS['W']) if enhanced else color),('subtype_Angel',int(enhanced)),('subtype_Bear',int('Bear'in self.oracle[o['name']]['type_line']))):
                self.emit('assert_matching_permanents',prop=prop,player=o['player'],index=self.rows[o['name']]['csvid'],value=v)
        if self.id==HELM and self.live('host'):
            protected=self.equipped=='host'and self.live('source')and self.legendary('host')
            self.emit('can_target_creature','own_probe',other='host',value=1);self.emit('can_target_creature','foe_probe',other='host',value=int(not protected))
    def equip(self,target='host',short=False):
        fee=EQUIP[self.id];self.pool(self.owner,[fee-int(short),0,0,0,0,0],fund=True);self.emit('can_activate','source',value=int(not short))
        if short:self.state();return
        self.emit('choose_target',target,player=self.owner);self.emit('activate','source',value=1);self.mana[self.owner]=ZERO.copy()
        self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.emit('resolve');self.emit('refresh');self.equipped=target;self.choices();self.state()
    def go(self,p,**kw):
        assert all(m==ZERO for m in self.mana);saved=self.tapped.copy();PaidBoard.go(self,p,**kw);self.temp.clear()
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:
                restricted=self.id==GAUNTLETS and self.live('source')and self.equipped==r
                self.tapped[r]=saved[r]if restricted else False
    def age(self):self.go(self.foe);self.go(self.owner)
    def remove(self):self.cast('removal','graveyard',target='source');self.move('source','graveyard');self.equipped=None;self.state()
    def replay(self,action):
        self.emit('capture');self.emit('record_state');saved=deepcopy((self.objects,self.life,self.mana,self.tapped,self.equipped,self.temp,self.active))
        action();self.emit('restore');self.emit('assert_recorded_state');self.objects,self.life,self.mana,self.tapped,self.equipped,self.temp,self.active=deepcopy(saved);action()
    def damage(self,*,life=0,dead=(),marks=()):
        self.emit('combat_damage');self.emit('resolve');self.choices();self.life[self.foe]-=life
        if self.id==CLEAVER and self.equipped=='host'and self.live('source')and self.human('host'):self.life[self.owner]+=life
        for r in dead:self.move(r,'graveyard')
        for r,n in marks:self.observe(r,'damage',n)
        self.emit('end_combat');self.state()
    def attack(self,*,allowed=True,block=False,overblock=False):
        self.emit('begin_attackers');self.emit('attack','host',value=int(allowed));self.emit('finish_attackers');self.choices();self.tapped['host']=allowed
        self.observe('host','attacking',int(allowed));self.emit('begin_blockers')
        if block:self.emit('block','away',other='host',value=int(not(self.id==ARMS and self.equipped=='host'and self.live('source'))))
        if overblock:self.emit('block','away2',other='host',value=0)
        self.emit('advance_combat');self.choices()
        if overblock:
            # The public legality wrapper handles the inner -1 sentinel:
            # an existing blocker makes a second assignment illegal. Retain
            # the actual first blocker through completed declaration/combat.
            self.observe('host','blocked',1);self.observe('away','blocking_count',1);self.observe('away2','blocking_count',0)
            self.damage(life=self.power('host')-2,dead=('away',),marks=(('host',2),));return
        if not allowed:self.damage();return
        if block and self.id==HORNS:self.damage(life=self.power('host')-2,dead=('away',),marks=(('host',2),));return
        if block and self.id==ARMS and not(self.equipped=='host'and self.live('source')):self.damage(marks=(('host',0),('away',self.power('host'))));return
        self.damage(life=self.power('host'))
    def capacity(self,*,bare=False,third=False,finish=False):
        self.emit('begin_attackers')
        for r in('away','away2')+ (('away3',)if third else()):self.emit('attack',r,value=1);self.tapped[r]=True
        self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        self.emit('block','host',other='away',value=1);self.emit('block','host',other='away2',value=int(not bare))
        if third:self.emit('block','host',other='away3',value=0)
        self.emit('advance_combat');self.choices();self.observe('host','blocking_count',1 if bare else 2)
        if finish:
            self.emit('combat_damage');self.emit('resolve');self.choices();self.observe('host','damage',2);self.emit('end_combat');self.state()
        else:self.state()
    def first_strike(self):
        self.go(self.foe);self.emit('begin_attackers');self.emit('attack','away',value=1);self.tapped['away']=True
        self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('block','host',other='away',value=1)
        self.emit('advance_combat');self.choices();self.emit('combat_damage');self.emit('resolve');self.choices();self.move('away','graveyard')
        self.observe('host','damage',0);self.emit('end_combat');self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        m=self.mode
        if m=='unfunded':self.emit('cast','source',value=0);self.choices();self.state();return
        if m=='countered':self.countered();self.state();return
        self.cast('source','battlefield');self.state()
        if m=='fresh':self.cast('host','battlefield')
        if m=='offturn_equip':self.go(self.foe);self.pool(self.owner,[EQUIP[self.id],0,0,0,0,0],fund=True);self.emit('can_activate','source',value=0);self.state();return
        if m=='replay':self.replay(lambda:self.equip());return
        if m=='short_equip':self.equip(short=True);return
        if m=='bare_defender':self.age();self.attack(allowed=False);return
        self.equip()
        if m=='move':self.equip('other');return
        if m in('remove','lost_flying','lost_hexproof'):self.remove()
        if m=='remove':
            if self.id==CHARIOT:self.age();self.attack(allowed=False)
            return
        if m=='fresh':self.attack(allowed=False);return
        if m in('flying','lost_flying','human_hit','nonhuman_hit','single_block','overblocked','attack','nonwall_defender'):
            self.age();self.attack(block=m in('flying','lost_flying','single_block','overblocked'),overblock=m=='overblocked');return
        if m=='self_buff':
            self.cast('growth','graveyard',target='host');self.temp['host']=[3,3];self.state();self.age();self.state();return
        if m in('first_strike','nonhuman')and self.id==PITCHFORK:self.first_strike();return
        if m in('capacity','removed_capacity','third_rejected','repeat_capacity'):
            if m=='removed_capacity':self.remove()
            self.go(self.foe);self.capacity(bare=m=='removed_capacity',third=m=='third_rejected',finish=m=='repeat_capacity')
            if m=='repeat_capacity':self.go(self.owner);self.go(self.foe);self.capacity()
            return
        if m in('skip_untap','free_untap','removed_untap','moved_untap'):
            self.age();self.attack()
            if m=='removed_untap':self.remove()
            if m=='moved_untap':self.equip('other')
            self.go(self.foe);self.go(self.owner);self.state()
            if m=='free_untap':
                self.pending('twiddle',target='host');self.emit('choose_dialog',player=self.owner,value=1);self.emit('resolve');self.move('twiddle','graveyard');self.tapped['host']=False;self.choices();self.state()

# Additive12-card expansion; calibrated pilot implementation stays unchanged.
PilotBoard=Board
PILOT_IDS=frozenset(MODES)
BRACERS,MATTOCK,DAGGER,CENSER,TENZA,CARAPACE,HOOD,PROWLER,STAFF,VANGUARD,CLOAK,BOOTS=12314,12203,12070,16000,7403,11431,12173,13522,13065,12500,6996,10690
MODES.update({
 BRACERS:(*COMMON,'human_hit','nonhuman_hit','angel'),MATTOCK:(*COMMON,'human_hit','nonhuman_hit'),
 DAGGER:(*COMMON,'human_hit','nonhuman_hit'),CENSER:(*COMMON,'human_hit','nonhuman_hit'),
 TENZA:(*COMMON,'legendary','red','redlegendary'),CARAPACE:(*COMMON,'cannot_block','removed_block'),
 HOOD:(*COMMON,'offcolor','shared_color','artifact'),PROWLER:(*COMMON,'wall','nonwall_defender','nonwall'),
 STAFF:(*COMMON,'ground_blocker','flying_blocker','reach_blocker'),
 VANGUARD:(*COMMON,'capacity','removed_capacity','third_rejected','repeat_capacity'),
 CLOAK:(*COMMON,'ground_blocker','flying_blocker','removed_block'),
 BOOTS:(*COMMON,'basic','nonbasic','basic_types','own_only','removed_land')})
EQUIP.update({BRACERS:2,MATTOCK:2,DAGGER:2,CENSER:2,TENZA:1,CARAPACE:3,HOOD:2,PROWLER:2,STAFF:3,VANGUARD:3,CLOAK:2,BOOTS:2})

class FollowerBoard(PilotBoard):
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        host='Squire'if self.id in(BRACERS,MATTOCK,DAGGER,CENSER)and m!='nonhuman_hit'else'Grizzly Bears'
        if self.id==BRACERS and m=='angel':host='Angelic Page'
        if self.id==TENZA:host='Isamaru, Hound of Konda'if m=='legendary'else'Goblin Piker'if m=='red'else'Chandler'if m=='redlegendary'else'Grizzly Bears'
        if self.id==VANGUARD and m in('capacity','removed_capacity','third_rejected','repeat_capacity'):host='Wall of Wood'
        if self.id==STAFF:host='Spined Wurm'
        self.add('host',host,p,'hand'if m=='fresh'else'battlefield');self.add('other','Grizzly Bears'if host=='Squire'else'Squire',p)
        away='Wall of Wood'
        if self.id==TENZA:away='Squire'
        if self.id==CARAPACE:away='Squire'
        if self.id==HOOD:away='Phyrexian Walker'if m=='artifact'else'Wall of Wood'if m=='shared_color'else'Wall of Stone'
        if self.id==PROWLER:away='Guardians of Meletis'if m=='nonwall_defender'else'Phyrexian Walker'if m=='nonwall'else'Wall of Wood'
        if self.id==STAFF:away='Ornithopter'if m=='flying_blocker'else'Giant Spider'if m=='reach_blocker'else'Wall of Stone'
        if self.id==VANGUARD:away='Squire'
        if self.id==CLOAK and m=='flying_blocker':away='Ornithopter'
        self.add('away',away,q);self.add('away2','Squire',q);self.add('away3','Squire',q)
        if m in('remove','removed_block','removed_capacity'):self.add('removal','Disenchant',p,'hand')
        if self.id==CLOAK:self.add('own_probe','Unsummon',p,'hand');self.add('foe_probe','Unsummon',q,'hand')
        if self.id==BOOTS:
            self.add('defland','Tropical Island'if m=='basic_types'else'Jungle Shrine'if m in('nonbasic','removed_land')else'Forest',q)
            # Fixture addition performs the real entry wrapper. A zero state
            # does not erase Jungle Shrine's printed enters-tapped result.
            if self.objects['defland']['name']=='Jungle Shrine':self.tapped['defland']=True
            if m=='own_only':self.add('ownland','Jungle Shrine',p);self.tapped['ownland']=True
            if m=='removed_land':self.add('land_removal','Stone Rain',p,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def bonus(self,r):
        base=self.temp.get(r,[0,0]).copy()
        if r!=self.equipped or not self.live('source'):return base
        add={BRACERS:(1,1),MATTOCK:((2,2)if self.human(r)else(1,1)),DAGGER:((3,0)if self.human(r)else(2,0)),
            CENSER:((2,1)if self.human(r)else(1,1)),TENZA:((3,3)if self.legendary(r)else(1,1)),
            CARAPACE:(2,2),HOOD:(0,0),PROWLER:(0,0),STAFF:(1,0),VANGUARD:(0,3),CLOAK:(0,0),BOOTS:(0,0)}[self.id]
        return[a+b for a,b in zip(base,add)]
    def vigilance(self,r):
        return self.equipped==r and self.live('source')and(self.id==CENSER or(self.id==BRACERS and(self.human(r)or'Angel'in self.oracle[self.objects[r]['name']]['type_line'])))
    def colors(self,r):return set(self.oracle[self.objects[r]['name']]['colors'])
    def state(self):
        super().state()
        if self.id==CLOAK and self.live('host'):
            shrouded=self.equipped=='host'and self.live('source')
            self.emit('can_target_creature','own_probe',other='host',value=int(not shrouded));self.emit('can_target_creature','foe_probe',other='host',value=int(not shrouded))
    def block_legal(self):
        if self.equipped!='host'or not self.live('source'):return True
        o=self.oracle[self.objects['away']['name']]
        if self.id==HOOD:return'Artifact'in o['type_line']or bool(self.colors('host')&self.colors('away'))
        if self.id==PROWLER:return'Wall'in o['type_line']
        if self.id==STAFF:return'Flying'not in o['keywords']
        if self.id==CLOAK:return False
        if self.id==BOOTS:return not(self.live('defland')and'Basic'not in self.oracle[self.objects['defland']['name']]['type_line'])
        return True
    def hit(self,*,allowed=True,block=False):
        self.emit('begin_attackers');self.emit('attack','host',value=int(allowed));self.emit('finish_attackers');self.choices()
        self.tapped['host']=allowed and not self.vigilance('host');self.observe('host','tapped',int(self.tapped['host']));self.observe('host','attacking',int(allowed))
        self.emit('begin_blockers');legal=block and allowed and self.block_legal()
        if block:self.emit('block','away',other='host',value=int(legal))
        self.emit('advance_combat');self.choices();self.observe('host','blocked',int(legal))
        self.emit('combat_damage');self.emit('resolve');self.choices()
        if allowed:
            if legal:
                hp=self.power('host');ap=self.power('away');ht=int(self.oracle[self.objects['host']['name']]['toughness'])+self.bonus('host')[1]
                at=int(self.oracle[self.objects['away']['name']]['toughness'])
                trample=self.id==TENZA and self.equipped=='host'and self.live('source')and'R'in self.colors('host')
                if trample:self.life[self.foe]-=max(0,hp-at)
                if hp>=at:self.move('away','graveyard')
                else:self.observe('away','damage',hp)
                if ap>=ht:self.move('host','graveyard');self.equipped=None
                else:self.observe('host','damage',ap)
            else:self.life[self.foe]-=self.power('host')
        self.emit('end_combat');self.state()
    def blocking(self):
        self.go(self.foe);self.emit('begin_attackers');self.emit('attack','away',value=1);self.tapped['away']=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        legal=self.equipped!='host'or not self.live('source');self.emit('block','host',other='away',value=int(legal))
        self.emit('advance_combat');self.choices();self.observe('host','blocking_count',int(legal));self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        m=self.mode
        if m=='unfunded':self.emit('cast','source',value=0);self.choices();self.state();return
        if m=='countered':self.countered();self.state();return
        self.cast('source','battlefield');self.state()
        if m=='fresh':self.cast('host','battlefield')
        if m=='offturn_equip':self.go(self.foe);self.pool(self.owner,[EQUIP[self.id],0,0,0,0,0],fund=True);self.emit('can_activate','source',value=0);self.state();return
        if m=='replay':self.replay(lambda:self.equip());return
        if m=='short_equip':self.equip(short=True);return
        self.equip()
        if m=='move':self.equip('other');return
        if m in('remove','removed_block'):self.remove()
        if m=='remove':return
        if m=='fresh':self.hit(allowed=False);return
        if self.id==CARAPACE:
            if m in('cannot_block','removed_block'):self.blocking()
            return
        if self.id==VANGUARD:
            if m in('capacity','removed_capacity','third_rejected','repeat_capacity'):
                if m=='removed_capacity':self.remove()
                self.go(self.foe);self.capacity(bare=m=='removed_capacity',third=m=='third_rejected',finish=m=='repeat_capacity')
                if m=='repeat_capacity':self.go(self.owner);self.go(self.foe);self.capacity()
            return
        if self.id in(BRACERS,MATTOCK,DAGGER,CENSER)and m in('human_hit','nonhuman_hit','angel'):
            self.age();self.hit();return
        if self.id==TENZA and m in('legendary','red','redlegendary'):
            self.age();self.hit(block='R'in self.colors('host'));return
        if self.id in(HOOD,PROWLER,STAFF,CLOAK,BOOTS)and m not in COMMON[:1]:
            if m=='removed_land':self.cast('land_removal','graveyard',target='defland');self.move('defland','graveyard');self.state()
            self.age();self.hit(block=True)

def Board(record,*args):return(PilotBoard if record['csvid']in PILOT_IDS else FollowerBoard)(record,*args)

_pilot_expand=expand
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    cases=_pilot_expand(name,csvid,declaration,shape,chosen,rows,oracle)
    if csvid not in PILOT_IDS:
        for case in cases:case['_recipe']['untested_components'][-1]='Combat permissions follow the complete native declaration path; no rules claim depends on when a provisional declaration is rejected.'
    return cases
