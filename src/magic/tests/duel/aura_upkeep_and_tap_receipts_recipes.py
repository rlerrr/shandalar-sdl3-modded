"""Real paid typed Auras and deterministic mandatory tap/upkeep receipts."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from counter_condition_recurrence_recipes import exact
from aura_damage_and_lifecycle_riders_recipes import Board as AuraBoard
from activated_pump_discard_counter_costs_recipes import ZERO,ZONES,ZONE_NAMES
from recipes import cost_from_oracle
FAMILY='aura_upkeep_and_tap_receipts'
PROFILE=Path(__file__).with_name('data')/'aura_upkeep_and_tap_receipts_wave9_profiles.json'
POSSESSION,BLIGHT,GROUND,CURSED,FEEDBACK,PUTRESCENCE,SHACKLE,MINE=516,582,10893,53,82,11346,795,2227
BRINK,WARP,WANDER,FLARE=10734,278,276,1919
UPKEEP=(CURSED,FEEDBACK,WARP,WANDER,FLARE)
COMMON=('own','foreign','remove_aura','leave_host','countered','unfunded','short','wrong_color','lost_target','replay')
MODES={
 CURSED:(*COMMON,'first_upkeep','foreign_upkeep','opposing_upkeep','two_upkeeps','prevented_upkeep','tapped_not_upkeep'),
 FEEDBACK:(*COMMON,'first_upkeep','foreign_upkeep','opposing_upkeep','two_upkeeps','prevented_upkeep','unrelated_tap'),
 POSSESSION:(*COMMON,'tap','foreign_tap','already_tapped','untap_only','other_tap','second_tap','same_tap','tap_ability','foreign_tap_ability','nontap_ability','prevented_damage'),
 BLIGHT:(*COMMON,'tap','foreign_tap','already_tapped','untap_only','other_tap','indestructible'),
 GROUND:(*COMMON,'tap','foreign_tap','already_tapped','untap_only','other_tap','second_tap','mana_black','foreign_mana_black','black_spend','wrong_red_spend','removed_restore_red','prevented_life_loss'),
 PUTRESCENCE:(*COMMON,'tap','foreign_tap','already_tapped','untap_only','other_tap','second_tap','same_tap','tap_ability'),
 SHACKLE:(*COMMON,'tap','foreign_tap','already_tapped','untap_only','other_tap','persistent','second_tap','same_tap'),
 MINE:(*COMMON,'first_two','third_tap','three_upkeeps','mixed_threshold','host_upkeep_not_owner','already_tapped','untap_only','other_tap','prevented_last')}
FOLLOWERS={BRINK:(*COMMON,'tap','foreign_tap','creature_tap','foreign_creature_tap','already_tapped','untap_only','other_tap','indestructible'),
 WARP:MODES[CURSED],WANDER:MODES[CURSED],FLARE:(*COMMON,'first_upkeep','foreign_upkeep','opposing_upkeep','two_upkeeps','remove_keeps_counters','lethal_boundary')}
MODES.update(FOLLOWERS)
MODELS={CURSED:'land_controller_upkeep_damage',FEEDBACK:'enchantment_controller_upkeep_damage',POSSESSION:'artifact_tap_or_nonTap_activation_damage',
 BLIGHT:'land_tap_destroy',GROUND:'Swamp_intrinsic_mana_and_tap_life_loss',PUTRESCENCE:'artifact_tap_poison',SHACKLE:'tap_persistent_minus0_minus2_counter',MINE:'three_ore_owner_upkeep_or_land_tap_threshold',BRINK:'creature_or_land_tap_destroy',WARP:'artifact_controller_upkeep_damage',WANDER:'creature_controller_upkeep_damage',FLARE:'plus2_power_and_controller_upkeep_minus0_minus1_counter'}
WITNESSES=frozenset(('Boomerang', 'Counterspell', 'Darksteel Citadel', 'Forest', 'Hill Giant', 'Holy Strength', 'Island', 'Millstone', 'Mountain', 'Naturalize', 'Plains', 'Shock', 'Spined Wurm', 'Swamp', 'Triskelion', 'Twiddle', 'Unholy Strength', "Urza's Armor"))
GAPS=(
 'Specialty -0/-2 and ore named counter observers are absent. Original direct-observer drafts remain unsupported; independent real tap/upkeep counts, persistent asymmetric P/T and exact third-event/death boundaries observe behavior without claiming direct numeric counter identity.',
 'Contaminated Ground has no named Swamp-ref subtype getter. Actual intrinsicB output, originalR loss/restoration and paid color-specific spells observe the type/ability change; no raw is_basic/supertype inference or guessed temporary-IID name alias.',
 'Mandatory tap/upkeep effects resolve inline in existing wrappers. Independent trigger-response priority and event multiplicity are not inferred from final totals. No optional AI payment/target identity is forced, and no protocol/unused-choice failure is a rules known.',
 'Orcish Mine uses ordinary land for the zero-ore destruction boundary. The source risks repeated zero-ore STATIC_EFFECTS damage if land survives; indestructible-land last-counter behavior remains an explicit untested component, never a normalized repeated-damage or budget expectation.',
 'Manual casts, real Twiddle dialogs, native activations and actual turn/untap/upkeep are used. Both seeded pools are cleared. No synthetic counter, tap, callback, death-history or control-state setters.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed normal whole typed Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=MODELS[csvid])
def variants(shape):return[f'{m}_{p}'for p in(0,1)for m in MODES[shape['csvid']]]
def validate_variants(shape,chosen):
    if type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape)):raise ValueError('distinct supported variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact typed declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses'}or set(p['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in p['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in p.items():
        for n,v in pins.items():
            if not exact(oracle.get(n),v['oracle'])or not exact(rows.get(n),v['registry']):raise ValueError('Oracle/registry changed:'+n)
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card'or rows[n]['handler']in(None,'NULL','0'):raise ValueError('implemented normal card required')
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source identity required')
    result=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        result.append(dict(name=f'AuraUpkeepAndTapReceiptsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9014,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS)+(['Essence Flare has no named -0/-1 counter observer. Actual counted recipient-upkeep visits, asymmetric P/T, persistence after Aura removal and fourth-upkeep death observe behavior; no direct numeric counter identity is claimed.']if csvid==FLARE else[]))))
    return result

class Board(AuraBoard):
    def __init__(self,*a):
        self.poison=[0,0];self.ore=None;self.tap_counters=0;self.host_prepared=False;self.unholy=False;self.mine_removals=0;self.upkeep_counters=0
        super().__init__(*a)
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode
        hp=q if m in('foreign','foreign_upkeep','foreign_tap','foreign_tap_ability','foreign_mana_black','host_upkeep_not_owner','foreign_creature_tap')else p
        land=self.id in(BLIGHT,GROUND,CURSED,MINE)or(self.id==BRINK and m not in('creature_tap','foreign_creature_tap'))
        host='Mountain'if land else'Holy Strength'if self.id==FEEDBACK else'Spined Wurm'if self.id==FLARE else'Hill Giant'if self.id in(SHACKLE,WANDER,BRINK)else'Millstone'
        if m=='indestructible':host='Darksteel Citadel'
        if self.id==POSSESSION and m=='nontap_ability':host='Triskelion'
        self.add('host',host,hp,'hand'if host in('Holy Strength','Triskelion')else'battlefield')
        self.add('other','Spined Wurm',p)
        if self.id==FEEDBACK:self.add('recipient','Hill Giant',hp)
        if m=='remove_aura'or m in('persistent','removed_restore_red','remove_keeps_counters'):self.add('removal','Naturalize',p,'hand')
        if m=='leave_host':self.add('bounce','Boomerang',p,'hand')
        if m=='lost_target':self.add('bounce','Boomerang',q,'hand')
        if m in('prevented_upkeep','prevented_damage','prevented_life_loss','prevented_last'):self.add('player_armor',"Urza's Armor",hp,'hand')
        pre=m in('already_tapped','untap_only')or(land and m in('unfunded','short','wrong_color'))
        if pre:self.add('pre','Twiddle',p,'hand')
        taps=set()
        if self.id not in UPKEEP and m in('remove_aura','replay','tap','foreign_tap','other_tap','second_tap','same_tap','persistent','creature_tap','foreign_creature_tap','indestructible','prevented_damage','prevented_life_loss'):taps.add('tap1')
        if self.id in UPKEEP and m in('tapped_not_upkeep','unrelated_tap'):taps.add('tap1')
        if m in('second_tap','same_tap'):taps.add('tap2')
        if m in('first_two','third_tap','host_upkeep_not_owner','prevented_last'):
            taps.update(('tap1','tap2'))
            if m!='first_two':taps.add('tap3')
        if m=='mixed_threshold':taps.update(('tap1','tap2'))
        # Never emit fixture objects from a set; stable physical slot order matters.
        for ref in('tap1','tap2','tap3'):
            if ref in taps:self.add(ref,'Twiddle',p,'hand')
        untaps=[]
        if m in('untap_only','second_tap','first_two','third_tap','host_upkeep_not_owner','prevented_last','removed_restore_red'):untaps.append('untap1')
        if m in('third_tap','host_upkeep_not_owner','prevented_last'):untaps.append('untap2')
        for ref in untaps:self.add(ref,'Twiddle',p,'hand')
        if m=='black_spend':self.add('black_spell','Unholy Strength',p,'hand')
        if m=='wrong_red_spend':self.add('red_spell','Shock',p,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def bonus(self,r):
        b=super().bonus(r)
        if self.id==FEEDBACK and self.host_prepared and self.live('host')and r=='recipient':b=[b[0]+1,b[1]+2]
        if self.id==SHACKLE and r=='host':b[1]-=2*self.tap_counters
        if self.id==FLARE and r=='host':
            b[0]+=2 if self.enhanced('host')else 0;b[1]-=self.upkeep_counters
        if self.unholy and r=='other':b=[b[0]+2,b[1]+1]
        return b
    def damage_receipts(self):
        for r in self.objects:
            if self.live(r)and self.creature(r):self.observe(r,'damage',self.marks.get(r,0))
    def state(self):
        self.emit('assert_stack',value=0)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_poison',player=p,value=self.poison[p]);self.pool(p)
            for z,num in ZONES.items():
                items=[(r,o)for r,o in self.objects.items()if o['zone']==z and o['player']==p]
                self.emit('assert_zone',player=p,zone=num,value=len(items))
                # Raw zone identity uses temporary IID for a land-type replacement.
                # Its physical name is not an Oracle rename; no Swamp-ID alias assertion.
                counts=Counter(o['name']for r,o in items if not(self.id==GROUND and z=='battlefield'and r=='host'and self.enhanced('host')))
                for n,c in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=num,index=self.rows[n]['csvid'],value=c)
        for r in self.objects:
            if not self.live(r):continue
            self.observe(r,'in_play',1);self.observe(r,'tapped',int(self.tapped[r]))
            if self.creature(r):
                self.observe(r,'power',self.stat(r,'power'));self.observe(r,'toughness',self.stat(r,'toughness'))
                self.count(r,self.plus.get(r,0),'plus1');self.count(r,0,'minus1')
    def go(self,p,**kw):
        super().go(p,**kw)
        if self.enhanced('host'):
            if self.id in UPKEEP and self.id!=FLARE and p==self.objects['host']['player']:self.packet(p,1,'source')
            if self.id==FLARE and p==self.objects['host']['player']:self.upkeep_counters+=1;self.deaths()
            if self.id==MINE and p==self.owner:self.remove_ore()
    def remove_ore(self):
        assert self.enhanced('host')and self.ore>0
        self.ore-=1;self.mine_removals+=1
        if self.ore==0:
            p=self.objects['host']['player'];self.remove_from_field('host','graveyard');self.packet(p,2,'source')
    def tap_event(self,r):
        old=self.tapped[r];self.tapped[r]=True
        if old or not self.enhanced(r):return
        hp=self.objects[r]['player']
        if self.id==POSSESSION:self.packet(hp,2,'source')
        if self.id in(BLIGHT,BRINK)and self.objects[r]['name']!='Darksteel Citadel':self.remove_from_field(r,'graveyard')
        if self.id==GROUND:self.life[hp]-=2
        if self.id==PUTRESCENCE:self.poison[hp]+=1
        if self.id==SHACKLE:self.tap_counters+=1;self.deaths()
        if self.id==MINE:self.remove_ore()
    def twiddle(self,ref,target='host',*,untap=False):
        self.pending(ref,target=target);self.emit('choose_dialog',player=self.objects[ref]['player'],value=int(untap));self.settle();self.move(ref,'graveyard')
        if untap:self.tapped[target]=False
        else:self.tap_event(target)
        self.state()
    def attach_source(self):
        if self.active!=self.owner:self.go(self.owner)
        self.cast('source','battlefield');self.attached='host'
        if self.id==MINE:self.ore=3
        self.state()
    def prepare_host(self):
        if self.objects['host']['zone']=='hand':
            p=self.objects['host']['player']
            if self.active!=p:self.go(p)
            self.cast('host','battlefield',target='recipient'if self.id==FEEDBACK else None)
            self.host_prepared=True
            if self.objects['host']['name']=='Triskelion':self.plus['host']=3
            self.state()
    def replay(self,action):
        self.emit('capture');self.emit('record_state')
        names=('objects','life','mana','tapped','attached','minus','plus','marks','temp','armor','plate','equipment','caltrops','player_armor','damage_history','active','poison','ore','tap_counters','host_prepared','unholy','mine_removals','upkeep_counters')
        saved=deepcopy([getattr(self,n)for n in names]);action();self.emit('restore');self.emit('assert_recorded_state')
        for n,v in zip(names,deepcopy(saved)):setattr(self,n,v)
        action()
    def tap_ability(self):
        hp=self.objects['host']['player'];target=1-hp
        self.pool(hp,[2,0,0,0,0,0],fund=True);self.emit('choose_player',player=hp,value=target);self.emit('activate','host',value=1);self.mana[hp]=ZERO.copy()
        self.tap_event('host');self.choices();self.emit('assert_stack',value=1);self.pool(hp);self.settle()
        for i in(0,1):self.move(f'library{target}_{i}','graveyard')
        self.state()
    def nontap_ability(self):
        hp=self.objects['host']['player'];self.emit('choose_target','other',player=hp);self.emit('activate','host',value=1);self.plus['host']-=1
        self.packet(hp,2,'source');self.choices();self.emit('assert_stack',value=1);self.count('host',2);self.observe('host','tapped',0);self.pool(hp);self.settle()
        self.packet('other',1,'host');self.deaths();self.damage_receipts();self.state()
    def native_land_tap(self):
        hp=self.objects['host']['player'];color=1 if self.enhanced('host')else 4
        self.emit('activate','host',value=1);self.mana[hp][color]+=1;self.tap_event('host');self.choices();self.emit('assert_stack',value=0);self.state()
    def event(self):
        if self.id in UPKEEP:self.age_for(self.objects['host']['player']);self.state()
        else:self.twiddle('tap1')
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        self.prepare_host();m=self.mode;hp=self.objects['host']['player']
        if 'player_armor'in self.objects:self.player_armor_cast()
        if 'pre'in self.objects:self.twiddle('pre')
        if m in('unfunded','short','wrong_color'):self.negative();return
        if m=='countered':self.countered();self.state();return
        if m=='lost_target':self.lose_pending_target();return
        self.attach_source()
        if m=='remove_aura':self.remove_aura();self.event();return
        if m=='leave_host':
            self.cast('bounce','graveyard',target='host');self.remove_from_field('host','hand');self.state();return
        if m=='replay':self.replay(self.event);return
        if self.id in UPKEEP:
            if m in('first_upkeep','foreign_upkeep','prevented_upkeep'):self.age_for(hp);self.state()
            if m=='two_upkeeps':
                for _ in range(2):self.age_for(hp);self.state()
            if m=='remove_keeps_counters':self.age_for(hp);self.state();self.remove_aura()
            if m=='lethal_boundary':
                for _ in range(4):self.age_for(hp);self.state()
            if m=='opposing_upkeep':
                if self.active==1-hp:self.go(hp)
                self.go(1-hp);self.state()
            if m in('tapped_not_upkeep','unrelated_tap'):self.twiddle('tap1','other'if self.id==FEEDBACK else'host')
            return
        if m in('tap','foreign_tap','creature_tap','foreign_creature_tap','other_tap','indestructible','prevented_damage','prevented_life_loss'):self.twiddle('tap1','other'if m=='other_tap'else'host')
        if m=='untap_only':self.twiddle('untap1',untap=True)
        if m in('second_tap','same_tap'):
            self.twiddle('tap1')
            if m=='second_tap':self.twiddle('untap1',untap=True)
            self.twiddle('tap2')
        if m=='persistent':self.twiddle('tap1');self.remove_aura()
        if m in('tap_ability','foreign_tap_ability'):self.tap_ability()
        if m=='nontap_ability':self.nontap_ability()
        if self.id==GROUND:
            if m in('mana_black','foreign_mana_black','black_spend','wrong_red_spend','removed_restore_red'):self.native_land_tap()
            if m=='black_spend':
                # Spend exactly the B actually produced; do not refill the pool.
                self.emit('choose_target','other',player=self.owner);self.emit('cast','black_spell',value=1);self.mana[self.owner][1]-=1
                self.choices();self.emit('assert_stack',value=1);self.pool(self.owner);self.settle();self.move('black_spell','battlefield');self.unholy=True;self.state()
            if m=='wrong_red_spend':self.emit('cast','red_spell',value=0);self.choices();self.state()
            if m=='removed_restore_red':
                # Previously observed unspent B is cleared for the next paid fixture action.
                self.pool(hp,ZERO,fund=True);self.remove_aura();self.twiddle('untap1',untap=True);self.native_land_tap()
        if self.id==MINE:
            if m in('first_two','third_tap','host_upkeep_not_owner','prevented_last'):
                if m=='host_upkeep_not_owner':self.go(hp);self.state()
                self.twiddle('tap1');self.twiddle('untap1',untap=True);self.twiddle('tap2')
                if m!='first_two':self.twiddle('untap2',untap=True);self.twiddle('tap3')
            if m=='three_upkeeps':
                for _ in range(3):self.age_for(self.owner);self.state()
            if m=='mixed_threshold':
                self.twiddle('tap1');self.age_for(self.owner);self.state();self.twiddle('tap2')
