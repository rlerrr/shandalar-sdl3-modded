"""Paid base-stat and animation Auras; real histories, no synthetic type aliases."""
from pathlib import Path
from functools import lru_cache
import json
from recipes import COLORS
from counter_condition_recurrence_recipes import exact
from aura_damage_and_lifecycle_riders_recipes import Board as AuraBoard
from activated_pump_discard_counter_costs_recipes import ZERO
FAMILY='aura_base_stats_and_animation'
PROFILE=Path(__file__).with_name('data')/'aura_base_stats_and_animation_wave9_profiles.json'
CEDARS,FALLS,FIELDS,AWAKEN,ENSOUL,TOUCH,MUTATION,FREEZE=7470,7471,7473,13260,14094,16812,13613,18386
SPIRES,REDUCE,WRAPPINGS,FOWL=7475,14989,16948,17755
GENJU=(CEDARS,FALLS,FIELDS,SPIRES)
CONTROL_VARIANTS={CEDARS:('animate_0',),FALLS:('flying_block_1',),FIELDS:('life_player_0',),AWAKEN:('fresh_haste_1',),ENSOUL:('base_0',),TOUCH:('base_1',),MUTATION:('base_0',),FREEZE:('defender_1',)}
CONTROL_VARIANTS.update({SPIRES:('animate_1',),REDUCE:('base_0',),WRAPPINGS:('base_1',),FOWL:('base_0',)})
MODES={cid:tuple(v.rsplit('_',1)[0]for v in vs)for cid,vs in CONTROL_VARIANTS.items()}
BASE={CEDARS:(4,4),FALLS:(3,2),FIELDS:(2,5),AWAKEN:(7,7),ENSOUL:(5,5),TOUCH:(5,5),MUTATION:(0,1),FREEZE:(0,4)}
BASE.update({SPIRES:(6,1),REDUCE:(0,2),WRAPPINGS:(0,2),FOWL:(1,1)})
MODELS={CEDARS:'Forest_2mana_4_4_green_Spirit_until_eot_return',FALLS:'Island_2mana_3_2_blue_Flying_Spirit_until_eot_return',FIELDS:'Plains_2mana_2_5_white_Spirit_damage_gain_until_eot_return',AWAKEN:'Mountain_continuous7_7_red_Giant_Haste',ENSOUL:'artifact_continuous_base5_5_add_Creature',TOUCH:'artifact_continuous_base5_5_owner_grave_return',MUTATION:'creature_base0_1_Insect_artifact_indestructible_lose_others',FREEZE:'creature_base0_4_Defender_add_blue_Wall_lose_others'}
MODELS.update({SPIRES:'Mountain_2mana_6_1_red_Spirit_until_eot_return',REDUCE:'creature_base0_2_retain_colors_types_abilities',WRAPPINGS:'creature_base0_2_same_callback_retain_abilities',FOWL:'creature_base1_1_force_Bird_lose_all_abilities'})
WITNESSES=frozenset(('Boomerang', 'Borderland Behemoth', 'Counterspell', 'Damnation', 'Ethereal Armor', 'Fog', 'Forest', 'Fortified Area', 'Fume Spitter', 'Giant Growth', 'Grizzly Bears', 'Hill Giant', 'Hopeful Eidolon', 'Island', 'Millstone', 'Mountain', 'Naturalize', 'Plains', 'Prodigal Sorcerer', 'Shatter', 'Sol Ring', "Soul's Fire", 'Squire', 'Stone Rain', 'Suntail Hawk', 'Swamp', 'Swords to Plowshares', "Traveler's Amulet", 'Twiddle'))
GAPS=(
 'A single variant proves only its declared causal receipt, not complete coverage of every printed rider. Complete pilot acceptance requires the separate source lifecycle, expiry, grave-return/life and retained/lost ability cases.',
 'Current named properties include artifact/color/Spirit/Insect/Human/Wizard. Giant/Wall have no direct alias; full variants use independently pinned Borderland Behemoth/Fortified Area behavior, never guessed subtype names.',
 'Actual native dynamic type creation copies original carddata identity. Physical identities are checked after real play/animation; no guessed generated CSVID or internal callback/type/keyword/state setter.',
 'Genju activation belongs to the Aura controller, unlike a host-granted tap ability. Any foreign land is animated only through that real Aura action with its actual controller fee; no actor override is fabricated.',
 'Optional return dialogs require actual offered native choices. Unoffered AI decline, multiplayer and arbitrary response-priority permutations stay held; no protocol/unused-choice/budget/observer-sentinel knowns.',
 'All positive Enchantment/Creature/Artifact casts occur on their actual controller main turn. Both starting wallets are cleared, and fresh land histories use real play_land. BaseP/T is independent of actual additive counters/pumps; direct negative-power numeric getters remain outside scope.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal base-stat Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=MODELS[csvid],base=list(BASE[csvid]))
def variants(shape):
    cid=shape['csvid'];out=[f'{mode}_{p}'for p in(0,1)for mode in MODES[cid]]
    if cid in GENJU:out.append('return_decline_0')
    return out
def validate_variants(shape,chosen):
    if type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape)):raise ValueError('distinct reviewed variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact typed declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses'}or set(data['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in data['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in data.items():
        for n,v in pins.items():
            if not exact(oracle.get(n),v['oracle'])or not exact(rows.get(n),v['registry']):raise ValueError('Oracle/registry changed:'+n)
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card'or rows[n]['handler']in(None,'NULL','0'):raise ValueError('normal implemented card required')
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source identity required')
    out=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        out.append(dict(name=f'AuraBaseStatsAndAnimationRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9019,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS))))
    return out

class ControlBoard(AuraBoard):
    def __init__(self,*a):self.animated=False;super().__init__(*a)
    def witnesses(self):
        p,q=self.owner,self.foe
        host={CEDARS:'Forest',FALLS:'Island',FIELDS:'Plains',AWAKEN:'Mountain',ENSOUL:'Sol Ring',TOUCH:'Sol Ring',MUTATION:'Prodigal Sorcerer',FREEZE:'Hill Giant',SPIRES:'Mountain',REDUCE:'Prodigal Sorcerer',WRAPPINGS:'Prodigal Sorcerer',FOWL:'Prodigal Sorcerer'}[self.id]
        self.add('host',host,p,'hand'if self.id==AWAKEN else'battlefield');self.add('other','Grizzly Bears',p);self.add('away','Squire',q)
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def creature(self,r):
        if r=='host'and(self.animated or(self.id not in GENJU and self.enhanced(r))):return True
        return'Creature'in self.oracle[self.objects[r]['name']]['type_line']
    def stat(self,r,prop):
        base=BASE[self.id][int(prop=='toughness')]if r=='host'and(self.animated or(self.id not in GENJU and self.enhanced(r)))else int(self.oracle[self.objects[r]['name']].get(prop,0))
        return base+self.plus.get(r,0)-self.minus.get(r,0)+self.temp.get(r,[0,0])[int(prop=='toughness')]
    def colors(self,r):
        if r=='host':
            if self.animated:return{CEDARS:{'G'},FALLS:{'U'},FIELDS:{'W'},SPIRES:{'R'}}[self.id]
            if self.enhanced(r):
                if self.id==AWAKEN:return{'R'}
                if self.id==FREEZE:return set(self.oracle[self.objects[r]['name']]['colors'])|{'U'}
        return set(self.oracle[self.objects[r]['name']]['colors'])
    def artifact(self,r):return(r=='host'and self.enhanced(r)and self.id==MUTATION)or'Artifact'in self.oracle[self.objects[r]['name']]['type_line']
    def state(self):
        # Validate the expected live identities before dependent instance queries.
        for r,o in self.objects.items():
            if self.live(r):
                self.emit('require_card',r,prop='in_play',value=1);self.emit('require_card',r,prop='csvid',value=self.rows[o['name']]['csvid'])
        super().state()
        for r,o in self.objects.items():
            if self.live(r)and self.creature(r):
                self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop='color',value=sum(1<<COLORS[c]for c in sorted(self.colors(r))))
                self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop='artifact',value=int(self.artifact(r)))
        if self.animated:self.emit('assert_matching_permanents',player=self.objects['host']['player'],index=self.rows[self.objects['host']['name']]['csvid'],prop='subtype_Spirit',value=1)
        if self.enhanced('host')and self.id==MUTATION:
            for subtype,value in(('Insect',1),('Human',0),('Wizard',0)):self.emit('assert_matching_permanents',player=self.objects['host']['player'],index=self.rows[self.objects['host']['name']]['csvid'],prop='subtype_'+subtype,value=value)
    def attach_source(self):
        self.cast('source','battlefield');self.attached='host';self.state()
    def animate(self):
        self.pool(self.owner,[2,0,0,0,0,0],fund=True);self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.mana[self.owner]=ZERO.copy()
        self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.animated=True;self.state()
    def packet(self,target,n,source,*,combat=False):
        super().packet(target,n,source,combat=combat)
        if self.id==FIELDS and self.animated and source=='host'and n>0:self.life[self.objects['host']['player']]+=n
    def combat(self,*,block=False,allowed=True):
        self.emit('begin_attackers');self.emit('attack','host',value=int(allowed))
        if allowed:self.tapped['host']=True
        self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        legal=block and self.id!=FALLS and not(self.id==FOWL and self.mode=='restored_flying')
        if block and allowed:self.emit('block','away',other='host',value=int(legal))
        self.emit('advance_combat');self.choices();self.emit('combat_damage');self.emit('resolve');self.choices()
        if allowed:
            if legal:self.packet('away',self.stat('host','power'),'host',combat=True);self.packet('host',self.stat('away','power'),'away',combat=True)
            else:self.packet(self.foe,self.stat('host','power'),'host',combat=True)
        self.deaths();self.damage_receipts();self.emit('end_combat');self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        if self.id==AWAKEN:
            self.emit('play_land','host',value=1);self.move('host','battlefield');self.emit('bind_permanent','host',player=self.owner,value=self.rows['Mountain']['csvid']);self.choices()
        else:self.age_for(self.owner)
        self.attach_source()
        if self.id in GENJU:self.animate()
        if self.mode in('flying_block','life_player','fresh_haste'):self.combat(block=self.mode=='flying_block')
        if self.mode=='defender':self.combat(allowed=False)

# Broad cases are additive. The original eight control implementations are
# delegated unchanged so their already captured BODY/FULL pairs remain exact.
COMMON=('remove_aura','host_bounce','countered','source_short','lost_target','replay','growth','minus_counter','target_scope')
MODES={
 CEDARS:('animate',*COMMON,'expiry','removed_animation','fresh_denied','foreign_land','foreign_return','return_land','return_animated','bounce_no_return','other_land_death','mana_retained'),
 FALLS:('flying_block',*COMMON,'expiry','removed_animation','fresh_denied','foreign_land','foreign_return','return_land','return_animated','bounce_no_return','other_land_death','mana_retained'),
 FIELDS:('life_player',*COMMON,'expiry','removed_animation','fresh_denied','foreign_land','foreign_return','return_land','return_animated','bounce_no_return','other_land_death','mana_retained','life_blocked','life_noncombat','life_foreign','life_twice','life_prevented'),
 AWAKEN:('fresh_haste',*COMMON,'giant_type','retains_land','foreign_land'),
 ENSOUL:('base',*COMMON,'combat','mana_retained','other_artifact','foreign_recipient'),
 TOUCH:('base',*COMMON,'combat','mana_retained','dies_returns','foreign_dies_returns','bounce_not_death','exile_not_death','foreign_recipient'),
 MUTATION:('base',*COMMON,'indestructible','lost_ability','removed_ability','loses_enchantment','artifact_target','foreign_recipient'),
 FREEZE:('defender',*COMMON,'wall_type','lost_ability','removed_ability','retains_enchantment','blocked_defense','foreign_recipient'),
}

MODES.update({SPIRES:MODES[CEDARS],REDUCE:('base',*COMMON,'ability_retained','foreign_recipient','combat'),WRAPPINGS:('base',*COMMON,'ability_retained','foreign_recipient','combat'),FOWL:('base',*COMMON,'lost_ability','removed_ability','foreign_recipient','loses_flying','restored_flying')})

class Board(ControlBoard):
    def __init__(self,*a):
        self.fields_layers=0;self.return_to_hand=True;self.extra_enchantments=0;self.armor_target=None
        super().__init__(*a)
    def witnesses(self):
        super().witnesses();p,q,m=self.owner,self.foe,self.mode
        if m in tuple(v.rsplit('_',1)[0]for v in CONTROL_VARIANTS[self.id]):return
        # Awaken's original haste control uses a fresh actual land play. Other
        # branches start with a real battlefield Mountain and age it normally.
        if self.id==AWAKEN:
            self.objects['host']['zone']='battlefield'
            next(x for x in self.setup if x['ref']=='host')['zone']='battlefield'
        if m in('foreign_land','life_foreign','foreign_return','foreign_recipient','foreign_dies_returns'):
            self.objects['host']['player']=q;next(x for x in self.setup if x['ref']=='host')['player']=q
            self.objects['away']['player']=p;next(x for x in self.setup if x['ref']=='away')['player']=p
        if m=='fresh_denied':
            self.objects['host']['zone']='hand';next(x for x in self.setup if x['ref']=='host')['zone']='hand'
        if m in('lost_ability','removed_ability')and self.id==FREEZE:
            self.objects['host']['name']='Prodigal Sorcerer';next(x for x in self.setup if x['ref']=='host')['name']='Prodigal Sorcerer'
        if m in('loses_flying','restored_flying'):
            self.objects['host']['name']='Suntail Hawk';next(x for x in self.setup if x['ref']=='host')['name']='Suntail Hawk'
            if m=='restored_flying':self.add('removal','Naturalize',p,'hand')
        if m in('loses_enchantment','retains_enchantment'):
            self.objects['host']['name']='Hopeful Eidolon';next(x for x in self.setup if x['ref']=='host')['name']='Hopeful Eidolon'
            self.add('armor','Ethereal Armor',p,'hand')
        if m=='other_artifact':
            self.objects['host']['name']='Travelers Amulet' if 'Travelers Amulet'in self.rows else "Traveler's Amulet"
            next(x for x in self.setup if x['ref']=='host')['name']=self.objects['host']['name']
        additions={
          'remove_aura':('removal','Naturalize',p),'removed_animation':('removal','Naturalize',p),
          'host_bounce':('bounce','Boomerang',p),'bounce_no_return':('bounce','Boomerang',p),
          'bounce_not_death':('bounce','Boomerang',p),'lost_target':('bounce','Boomerang',q),
          'source_short':('twiddle','Twiddle',p),'growth':('growth','Giant Growth',p),
          'minus_counter':('fume','Fume Spitter',p),'giant_type':('behemoth','Borderland Behemoth',p),
          'wall_type':('walls','Fortified Area',p),'retains_land':('kill_land','Stone Rain',p),
          'return_land':('kill_land','Stone Rain',p),'return_animated':('kill_land','Stone Rain',p),'foreign_return':('kill_land','Stone Rain',p),
          'other_land_death':('kill_land','Stone Rain',p),'dies_returns':('kill_artifact','Shatter',p),'foreign_dies_returns':('kill_artifact','Shatter',p),
          'exile_not_death':('exile','Swords to Plowshares',p),'artifact_target':('kill_artifact','Shatter',p),
          'indestructible':('wipe','Damnation',p),'life_noncombat':('soul',"Soul's Fire",p),
          'life_foreign':('soul',"Soul's Fire",q),'life_prevented':('fog','Fog',p)}
        if m in additions:self.add(*additions[m],'hand')
        if m=='removed_ability':self.add('removal','Naturalize',p,'hand')
        if m=='other_land_death':self.add('different_land','Swamp',p)
        if m=='return_decline':self.add('kill_land','Stone Rain',p,'hand')
        if m=='target_scope':self.add('wrong_type','Swamp'if self.id in(*GENJU,AWAKEN)else'Grizzly Bears'if self.id in(ENSOUL,TOUCH)else'Forest',p)
        if m=='target_scope'and self.id in(*GENJU,AWAKEN,ENSOUL,TOUCH):
            # The generic creature-target test helper is not an Aura predicate.
            # Isolate real wrong-type permanents, query this Enchantment's own
            # production admission callback, then actually play/cast the legal
            # recipient and retain the original paid positive target intent.
            self.objects['host']['zone']='hand';next(x for x in self.setup if x['ref']=='host')['zone']='hand'
        if m in('mana_retained','retains_land'):self.add('millstone','Millstone',p,'hand')
        if m=='growth':
            # Only the real animated host can satisfy the paid spell's native
            # creature-target admission guard. No illegal selector is queued if
            # a source fails to make that permanent a creature.
            for ref in('other','away'):
                self.objects[ref]['zone']='hand';next(x for x in self.setup if x['ref']==ref)['zone']='hand'
    def stat(self,r,prop):
        value=super().stat(r,prop)
        if r=='behemoth'and self.enhanced('host'):value+=4
        if r=='host'and self.enhanced(r)and self.id==FREEZE and self.objects.get('walls',{}).get('zone')=='battlefield'and prop=='power':value+=1
        if r=='other'and self.objects.get('armor',{}).get('zone')=='battlefield':
            value+=sum(self.live(x)and 'Enchantment'in self.oracle[o['name']]['type_line']and not(x=='host'and self.enhanced(x)and self.id==MUTATION)for x,o in self.objects.items())
        return value
    def packet(self,target,n,source,*,combat=False):
        AuraBoard.packet(self,target,n,source,combat=combat)
        if self.id==FIELDS and self.animated and source=='host'and n>0:self.life[self.objects['host']['player']]+=n*max(1,self.fields_layers)
    def combat(self,**kw):
        defender=self.foe;self.foe=1-self.objects['host']['player']
        try:return super().combat(**kw)
        finally:self.foe=defender
    def animate(self):
        super().animate();self.fields_layers+=1
    def go(self,p,**kw):
        super().go(p,**kw);self.animated=False;self.fields_layers=0
    def remove_from_field(self,ref,zone,*,death=False):
        was_attached=ref=='host'and self.enhanced('host')
        super().remove_from_field(ref,zone,death=death)
        if ref=='host':
            self.animated=False
            if was_attached and death and self.id in GENJU and self.return_to_hand:self.move('source','hand')
            if was_attached and death and self.id==TOUCH:self.move('host','hand')
    def replay_action(self,action):
        from copy import deepcopy
        keys=('objects','life','mana','tapped','attached','minus','plus','marks','temp','damage_history','active','animated','fields_layers')
        saved=deepcopy({k:getattr(self,k)for k in keys});self.emit('capture');self.emit('record_state');action()
        self.emit('restore');self.emit('assert_recorded_state')
        for k,v in deepcopy(saved).items():setattr(self,k,v)
        action()
    def setup_main(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        if self.mode=='fresh_denied':
            self.emit('play_land','host',value=1);self.move('host','battlefield');self.emit('bind_permanent','host',player=self.owner,value=self.rows[self.objects['host']['name']]['csvid']);self.choices()
        else:self.age_for(self.owner)
    def bounce_host(self):
        self.cast('bounce','graveyard',target='host');self.remove_from_field('host','hand');self.state()
    def destroy_land(self,ref='host'):
        self.pending('kill_land',target=ref)
        if ref=='host'and self.id in GENJU:self.emit('choose_dialog',player=self.owner,value=0 if self.return_to_hand else 1)
        self.settle();self.move('kill_land','graveyard');self.remove_from_field(ref,'graveyard',death=True);self.state()
    def state(self):
        super().state()
        if self.id in(REDUCE,WRAPPINGS)and self.enhanced('host'):
            for subtype in('Human','Wizard'):
                self.emit('assert_matching_permanents',player=self.objects['host']['player'],index=self.rows[self.objects['host']['name']]['csvid'],prop='subtype_'+subtype,value=1)
        if self.id==FOWL and self.enhanced('host'):
            for subtype,value in(('Bird',1),('Human',0),('Wizard',0)):
                self.emit('assert_matching_permanents',player=self.objects['host']['player'],index=self.rows[self.objects['host']['name']]['csvid'],prop='subtype_'+subtype,value=value)
        # Printed activated abilities return only after the real Aura leaves.
        # The provider query is the ordinary source admission callback, not a
        # fabricated activation or a foreign host execution path.
        if self.mode in('lost_ability','removed_ability')and self.live('host'):
            self.emit('can_activate','host',value=int(not self.enhanced('host')and not self.tapped['host']))
    def run(self):
        # Exact previously captured controls, including their one-seat labels.
        if self.mode in tuple(v.rsplit('_',1)[0]for v in CONTROL_VARIANTS[self.id]):
            return super().run()
        m=self.mode;self.setup_main()
        if m=='source_short':
            # Physically tap the host's real intrinsic mana source before the
            # exact printed fee-minus-one cast attempt; no auto-mana loophole.
            self.pending('twiddle',target='host');self.emit('choose_dialog',player=self.owner,value=0);self.settle();self.move('twiddle','graveyard');self.tapped['host']=True
            fee=self.price('source');fee[next(i for i,x in enumerate(fee)if x)]-=1;self.pool(self.owner,fee,fund=True)
            self.emit('cast','source',value=0);self.choices();self.state();return
        if m=='countered':self.countered();self.state();return
        if m=='lost_target':self.lose_pending_target();return
        if m=='replay':
            def effect():
                self.attach_source()
                if self.id in GENJU:self.animate()
            self.replay_action(effect);return
        if m=='target_scope':
            if self.id in(*GENJU,AWAKEN,ENSOUL,TOUCH):
                self.pool(self.owner,self.price('source'),fund=True);self.emit('require_can_cast','source',value=0);self.pool(self.owner)
                self.pool(self.owner,ZERO,fund=True)
                if self.id in(*GENJU,AWAKEN):
                    self.emit('play_land','host',value=1);self.move('host','battlefield')
                else:self.cast('host','battlefield')
                self.emit('bind_permanent','host',player=self.owner,value=self.rows[self.objects['host']['name']]['csvid']);self.choices()
                self.pending('source')
            else:
                self.pending('source');self.emit('can_target_creature','source',other='host',value=1);self.emit('can_target_creature','source',other='wrong_type',value=0)
            self.settle();self.move('source','battlefield');self.attached='host';self.state();return
        if m in('loses_enchantment','retains_enchantment'):
            self.cast('armor','battlefield',target='other');self.state()
        if m=='giant_type':self.cast('behemoth','battlefield');self.state()
        if m=='wall_type':self.cast('walls','battlefield');self.state()
        self.attach_source()
        no_animation=m in('return_land','return_decline','other_land_death','bounce_no_return')
        if self.id in GENJU and not no_animation:self.animate()
        if m=='remove_aura':self.remove_aura();return
        if m=='removed_animation':
            self.remove_aura();self.combat();self.go(self.foe);self.state();self.go(self.owner);self.combat(allowed=False);return
        if m in('host_bounce','bounce_no_return','bounce_not_death'):self.bounce_host();return
        if m=='expiry':
            self.combat();self.go(self.foe);self.state();self.go(self.owner);self.combat(allowed=False);return
        if m=='fresh_denied':self.combat(allowed=False);return
        if m in('foreign_land','foreign_recipient'):
            self.go(self.foe)
            if self.id in GENJU:self.animate()
            self.combat(allowed=self.id!=FREEZE);return
        if m in('return_land','return_animated','foreign_return','other_land_death','retains_land'):
            self.destroy_land('different_land'if m=='other_land_death'else'host');return
        if m=='return_decline':self.return_to_hand=False;self.destroy_land();return
        if m in('mana_retained',):
            self.cast('millstone','battlefield')
            amount=2 if self.id in(ENSOUL,TOUCH)else 1
            self.emit('require_can_activate','host',value=1);self.emit('activate','host',value=1);self.tapped['host']=True;self.choices();self.emit('assert_stack',value=0)
            color=0 if amount==2 else COLORS[{'Forest':'G','Island':'U','Plains':'W','Mountain':'R'}[self.objects['host']['name']]]
            self.mana[self.owner][color]+=amount;self.pool(self.owner);self.state();return
        if m=='growth':
            self.pool(self.owner,self.price('growth'),fund=True);self.emit('require_can_cast','growth',value=1)
            self.emit('choose_target','host',player=self.owner);self.emit('cast','growth',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.pool(self.owner);self.emit('assert_stack',value=1)
            self.settle();self.move('growth','graveyard');self.temp['host']=[3,3];self.state();self.go(self.foe);self.state();return
        if m=='minus_counter':
            self.cast('fume','battlefield');self.emit('probe_activation_target','fume',other='host',index=-1,value=1)
            self.emit('choose_target','host',player=self.owner);self.emit('activate','fume',value=1);self.move('fume','graveyard');self.choices();self.emit('assert_stack',value=1)
            if self.id==SPIRES:self.emit('choose_dialog',player=self.owner,value=0)
            self.settle();self.minus['host']=1;self.deaths();self.state();return
        if m in('combat','life_blocked'):self.combat(block=m=='life_blocked');return
        if m in('dies_returns','foreign_dies_returns'):
            self.cast('kill_artifact','graveyard',target='host');self.remove_from_field('host','graveyard',death=True);self.state();return
        if m=='exile_not_death':
            power=self.stat('host','power');self.cast('exile','graveyard',target='host');self.life[self.owner]+=power;self.remove_from_field('host','exile');self.state();return
        if m=='artifact_target':
            # Indestructible permits targeting and the spell resolves; the
            # converted artifact creature survives an ordinary destroy effect.
            self.cast('kill_artifact','graveyard',target='host');self.state();return
        if m=='indestructible':
            self.cast('wipe','graveyard')
            for r in list(self.objects):
                if self.live(r)and self.creature(r)and r!='host':self.remove_from_field(r,'graveyard',death=True)
            self.state();return
        if m=='removed_ability':
            self.remove_aura();self.state();self.emit('choose_player',player=self.owner,value=self.foe);self.emit('activate','host',value=1);self.tapped['host']=True
            self.choices();self.emit('assert_stack',value=1);self.settle();self.packet(self.foe,1,'host');self.damage_receipts();self.state();return
        if m=='ability_retained':
            self.emit('require_can_activate','host',value=1);self.emit('choose_player',player=self.owner,value=self.foe);self.emit('activate','host',value=1);self.tapped['host']=True
            self.choices();self.emit('assert_stack',value=1);self.settle();self.packet(self.foe,1,'host');self.damage_receipts();self.state();return
        if m in('loses_flying','restored_flying'):
            if m=='restored_flying':self.remove_aura()
            self.combat(block=True);return
        if m=='blocked_defense':
            self.go(self.foe);self.emit('begin_attackers');self.emit('attack','away',value=1);self.tapped['away']=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('block','host',other='away',value=1)
            self.emit('advance_combat');self.choices();self.emit('combat_damage');self.emit('resolve');self.choices();self.packet('host',1,'away',combat=True);self.packet('away',0,'host',combat=True);self.deaths();self.damage_receipts();self.emit('end_combat');self.state();return
        if m in('life_noncombat','life_foreign'):
            if m=='life_foreign':self.go(self.foe);self.animate()
            self.soul_fire(1-self.objects['host']['player']);return
        if m=='life_twice':self.animate();self.combat();return
        if m=='life_prevented':
            self.cast('fog','graveyard');self.emit('begin_attackers');self.emit('attack','host',value=1);self.tapped['host']=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('advance_combat');self.choices();self.emit('combat_damage');self.emit('resolve');self.choices();self.emit('end_combat');self.state();return
