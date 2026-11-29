"""Paid static combat Auras with real typed blocks and legal protection probes."""
from functools import lru_cache
from pathlib import Path
from copy import deepcopy
import json
from counter_condition_recurrence_recipes import exact
from aura_damage_and_lifecycle_riders_recipes import Board as AuraBoard
from activated_pump_discard_counter_costs_recipes import ZERO
FAMILY='aura_combat_keywords_and_evasion'
PROFILE=Path(__file__).with_name('data')/'aura_combat_keywords_and_evasion_wave9_profiles.json'
VOLCANIC,INTIMIDATE,SEEKER,WARD,CLOAK,GROUNDED,TRICKS,COILS=11188,11977,781,12968,792,12387,12633,15463
DRYAD,OIL,RITE=11116,418,2017
LANDWALKS={VOLCANIC:'Mountain',DRYAD:'Forest',OIL:'Island',RITE:'Swamp'}
COMMON=('own','foreign','remove_aura','leave_host','countered','unfunded','short','wrong_color','lost_target','replay')
MODES={VOLCANIC:(*COMMON,'matching_land','wrong_land','attacker_only_land','typed_dual','removed_land','remove_then_block','other_attacker','foreign_combat'),
 INTIMIDATE:(*COMMON,'same_color','different_color','artifact_blocker','gold_shared','colorless_host','colored_host','remove_then_block','other_attacker','foreign_combat'),
 SEEKER:(*COMMON,'white_blocker','nonwhite_blocker','artifact_blocker','gold_white','red_shared','other_attacker','remove_then_block','foreign_combat'),
 WARD:(*COMMON,'multicolor_blocker','monocolor_blocker','artifact_blocker','gold_damage','mono_damage','multi_spell_probe','mono_spell_probe','multi_ability_probe','mono_ability','existing_gold_aura','existing_mono_aura','remove_allows_gold','foreign_combat'),
 CLOAK:(*COMMON,'untapped_spell','foreign_untapped_spell','tapped_spell','untap_restores','own_ability','opponent_ability','spell_fizzles_after_untap','remove_allows_target'),
 GROUNDED:(*COMMON,'ground_block','nonflyer','remove_restores','incoming_flyer','reach_block','other_flyer','foreign_combat'),
 TRICKS:(*COMMON,'ground_blocker','flying_blocker','artifact_blocker','gold_blocker','incoming','other_attacker','remove_then_block','foreign_combat'),
 COILS:(*COMMON,'ground_block','nonflyer','remove_restores','incoming_flyer','reach_block','other_flyer','zero_power','foreign_combat')}
for _id in(DRYAD,OIL,RITE):MODES[_id]=MODES[VOLCANIC]
MODELS={VOLCANIC:'printed_stats_and_defender_Mountainwalk',INTIMIDATE:'artifact_or_shared_color_blockers',SEEKER:'artifact_or_white_blockers',WARD:'protection_from_multicolored',
 CLOAK:'shroud_while_untapped',GROUNDED:'remove_Flying',TRICKS:'plus2_power_and_unblockable',COILS:'minus6_power_and_remove_Flying'}
MODELS.update({DRYAD:'defender_Forestwalk_without_stats',OIL:'defender_Islandwalk_without_stats',RITE:'defender_Swampwalk_without_stats'})
WITNESSES=frozenset(('Armadillo Cloak', 'Bayou', 'Boomerang', 'Counterspell', 'Evacuation', 'Forest', 'Giant Spider', 'Grizzly Bears', 'Hill Giant', 'Holy Strength', 'Island', 'Mountain', 'Naturalize', 'Phyrexian Hulk', 'Plains', 'Prodigal Pyromancer', 'Prodigal Sorcerer', 'Razorfin Hunter', 'Scaled Wurm', 'Seeds of Strength', 'Shock', "Soul's Fire", 'Sphinx of Magosi', 'Spined Wurm', 'Squire', 'Stone Rain', 'Suntail Hawk', 'Swamp', 'Twiddle', 'Volcanic Island', 'Watchwolf'))
GAPS=(
 'All source retention guards keep correct Oracle. If a real paid Aura does not remain in play, require_card stops before dependent target inputs; unexecuted combat/query/payment/replay tails are not claimed.',
 'Protection from multicolored has its proper source scope, including damage, targeting, blocking and Aura attachment. It is not blanket shroud or Artifact Ward. No prospective rules-known result is encoded.',
 'Untapped Spectral Cloak recipient cannot legally be targeted by Twiddle/Boomerang. Its actual printed Pyromancer ability taps it legally, Twiddle targets only while tapped, and untargeted Evacuation tests departure.',
 'Tightening Coils uses independently printed6/6 Flying Sphinx for exact0/6 and7/6 Scaled Wurm for exact1/6. Direct numeric negative-power observation remains an original held draft because the legacy getter clamps; zero damage never changes the printed-6 Oracle expectation.',
 'Defender land types use actual block legality and pinned basic/dual type lines. No raw is_basic/Basic-supertype inference or synthetic color/type/tap/history/counter setters.',
 'Complete declarations and resolution wrappers settle inline. Independent priority permutations, multiplayer, arbitrary color changes, optional AI preferences and positive-power multiblock allocation are outside scope; no protocol/unused-choice/budget knowns.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal combat Aura required')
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
        result.append(dict(name=f'AuraCombatKeywordsAndEvasionRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9016,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS))))
    return result

class Board(AuraBoard):
    def __init__(self,*a):self.gold_attached=None;self.mono_attached=None;super().__init__(*a)
    def witnesses(self):
        p,q,m=self.owner,self.foe,self.mode;hp=q if m in('foreign','foreign_combat','foreign_untapped_spell')else p
        host='Prodigal Pyromancer'if self.id==CLOAK else'Sphinx of Magosi'if self.id in(GROUNDED,COILS)else'Spined Wurm'if self.id==WARD else'Hill Giant'
        if m=='nonflyer':host='Scaled Wurm'
        if m=='gold_shared':host='Grizzly Bears'
        if m=='colorless_host':host='Phyrexian Hulk'
        if m=='colored_host':host='Watchwolf'
        self.add('host',host,hp);self.add('other','Suntail Hawk'if m=='other_flyer'else'Scaled Wurm',hp)
        away='Hill Giant'
        if self.id==INTIMIDATE:away='Grizzly Bears'if m in('different_color','foreign_combat')else'Hill Giant'
        if m in('same_color',):away='Hill Giant'
        if m in('white_blocker','colored_host'):away='Squire'
        if m in('nonwhite_blocker',):away='Grizzly Bears'
        if m in('artifact_blocker',):away='Phyrexian Hulk'
        if m in('gold_shared','gold_white','gold_blocker','multicolor_blocker'):away='Watchwolf'
        if self.id==SEEKER and m in('foreign_combat','other_attacker'):away='Grizzly Bears'
        if self.id==WARD and m=='foreign_combat':away='Watchwolf'
        if m in('flying_blocker','incoming_flyer'):away='Suntail Hawk'
        if m=='reach_block':away='Giant Spider'
        self.add('away',away,1-hp)
        if self.id in LANDWALKS:
            land_type=LANDWALKS[self.id]
            dual='Volcanic Island'if land_type in('Mountain','Island')else'Bayou'
            if m in('matching_land','typed_dual','removed_land','foreign_combat'):self.add('land',dual if m=='typed_dual'else land_type,1-hp)
            if m=='wrong_land':self.add('land','Mountain'if land_type=='Island'else'Island',1-hp)
            if m=='attacker_only_land':self.add('land',land_type,hp)
        if m=='removed_land':self.add('stone','Stone Rain',p,'hand')
        if m in('remove_aura','replay','remove_then_block','remove_restores','remove_allows_gold','remove_allows_target'):self.add('removal','Naturalize',p,'hand')
        if m=='leave_host':self.add('bounce','Evacuation'if self.id==CLOAK else'Boomerang',p,'hand')
        if m=='lost_target':self.add('bounce','Boomerang',q,'hand')
        if self.id==WARD:
            if m in('gold_damage','mono_damage'):
                self.add('dealer','Watchwolf'if m=='gold_damage'else'Hill Giant',1-hp);self.add('fire',"Soul's Fire",1-hp,'hand')
            if m in('multi_spell_probe','remove_allows_gold'):self.add('spell','Seeds of Strength',p,'hand')
            if m=='mono_spell_probe':self.add('spell','Shock',p,'hand')
            if m in('multi_ability_probe','mono_ability'):self.add('pinger','Razorfin Hunter'if m=='multi_ability_probe'else'Prodigal Pyromancer',p)
            if m=='existing_gold_aura':self.add('gold','Armadillo Cloak',p,'hand')
            if m=='existing_mono_aura':self.add('mono','Holy Strength',p,'hand')
        if self.id==CLOAK:
            if m in('untapped_spell','foreign_untapped_spell','tapped_spell','untap_restores','spell_fizzles_after_untap','remove_allows_target'):self.add('spell','Shock',p,'hand')
            if m in('untap_restores','spell_fizzles_after_untap'):self.add('untap','Twiddle',p,'hand')
            if m=='opponent_ability':self.add('pinger','Prodigal Sorcerer',1-hp)
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def bonus(self,r):
        b=super().bonus(r)
        if self.enhanced(r):
            x,y={VOLCANIC:(2,2),TRICKS:(2,0),COILS:(-6,0)}.get(self.id,(0,0));b=[b[0]+x,b[1]+y]
        if self.gold_attached==r and self.live('gold'):b=[b[0]+2,b[1]+2]
        if self.mono_attached==r and self.live('mono'):b=[b[0]+1,b[1]+2]
        return b
    def colors(self,r):return set(self.oracle[self.objects[r]['name']]['colors'])
    def artifact(self,r):return'Artifact'in self.oracle[self.objects[r]['name']]['type_line']
    def flying(self,r):
        return'Flying'in self.oracle[self.objects[r]['name']]['keywords']and not(self.enhanced(r)and self.id in(GROUNDED,COILS))
    def protection(self,target,source):return self.id==WARD and self.enhanced(target)and len(self.colors(source))>1
    def packet(self,target,n,source,*,combat=False):
        if not isinstance(target,int)and self.protection(target,source):return
        super().packet(target,n,source,combat=combat)
    def attach_source(self):
        if self.active!=self.owner:self.go(self.owner)
        self.cast('source','battlefield');self.attached='host'
        # Ordinary fatal receipt of actual retention, before any dependent plan.
        self.emit('require_card','source',prop='in_play',value=1)
        self.emit('require_card','source',prop='csvid',value=self.id)
        if self.id==WARD and self.gold_attached=='host':self.move('gold','graveyard');self.gold_attached=None
        self.state()
    def state(self):
        super().state()
        for r,o in self.objects.items():
            if self.live(r)and self.creature(r):self.emit('assert_matching_permanents',player=o['player'],index=self.rows[o['name']]['csvid'],prop='color',value=sum(1<<{'B':1,'U':2,'G':3,'R':4,'W':5}[c]for c in self.oracle[o['name']]['colors']))
    def replay(self,action):
        self.emit('capture');self.emit('record_state')
        names=('objects','life','mana','tapped','attached','minus','plus','marks','temp','armor','plate','equipment','caltrops','player_armor','damage_history','active','gold_attached','mono_attached')
        saved=deepcopy([getattr(self,n)for n in names]);action();self.emit('restore');self.emit('assert_recorded_state')
        for n,v in zip(names,deepcopy(saved)):setattr(self,n,v)
        action()
    def block_legal(self,attacker,blocker):
        if self.flying(attacker)and not(self.flying(blocker)or'Reach'in self.oracle[self.objects[blocker]['name']]['keywords']):return False
        if self.enhanced(attacker):
            if self.id in LANDWALKS:
                defender=1-self.objects[attacker]['player']
                if any(self.live(r)and o['player']==defender and LANDWALKS[self.id]in self.oracle[o['name']]['type_line']for r,o in self.objects.items()):return False
            if self.id==TRICKS:return False
            if self.id==INTIMIDATE and not(self.artifact(blocker)or self.colors(attacker)&self.colors(blocker)):return False
            if self.id==SEEKER and not(self.artifact(blocker)or'W'in self.colors(blocker)):return False
            if self.id==WARD and len(self.colors(blocker))>1:return False
        return True
    def combat(self,*,incoming=False,other=False):
        attacker='away'if incoming else'other'if other else'host';blocker='host'if incoming else'away';ap=self.objects[attacker]['player'];self.age_for(ap)
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.tapped[attacker]=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers')
        legal=self.block_legal(attacker,blocker);self.emit('block',blocker,other=attacker,value=int(legal));self.emit('advance_combat');self.choices();self.observe(attacker,'blocked',int(legal))
        self.emit('combat_damage');self.emit('resolve');self.choices()
        if legal:
            a,b=max(0,self.stat(attacker,'power')),max(0,self.stat(blocker,'power'));self.packet(blocker,a,attacker,combat=True);self.packet(attacker,b,blocker,combat=True)
        else:self.packet(1-ap,max(0,self.stat(attacker,'power')),attacker,combat=True)
        self.deaths();self.emit('end_combat');self.state()
    def activate_ping(self,r,target='other'):
        p=self.objects[r]['player'];self.emit('choose_target',target,player=p);self.emit('activate',r,value=1);self.tapped[r]=True;self.choices();self.emit('assert_stack',value=1);self.settle()
        self.packet(target,1,r);self.deaths();self.state()
    def spell_query(self,allowed):
        multi=self.objects['spell']['name']=='Seeds of Strength'
        if multi:
            self.pool(self.owner,self.price('spell'),fund=True)
            for _ in range(3):self.emit('choose_target','other',player=self.owner)
            self.emit('cast','spell',value=1);self.mana[self.owner]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(self.owner)
        else:self.pending('spell',target='other')
        self.emit('can_target_creature','spell',other='host',value=int(allowed));self.emit('can_target_creature','spell',other='other',value=1)
        self.settle();self.move('spell','graveyard')
        if multi:self.temp['other']=[3,3]
        else:self.packet('other',2,'spell');self.deaths()
        self.state()
    def fire(self):
        p=self.objects['fire']['player'];self.pool(p,self.price('fire'),fund=True);self.emit('choose_target','dealer',player=p);self.emit('choose_target','host',player=p)
        self.emit('cast','fire',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.move('fire','graveyard')
        self.packet('host',self.stat('dealer','power'),'dealer');self.deaths();self.state()
    def untap_host(self):
        self.pending('untap',target='host');self.emit('choose_dialog',player=self.owner,value=1);self.settle();self.move('untap','graveyard');self.tapped['host']=False;self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1)
        for p in(0,1):self.pool(p,ZERO,fund=True)
        m=self.mode;hp=self.objects['host']['player']
        if self.id==CLOAK:
            self.age_for(hp)
            if self.active!=self.owner:self.go(self.owner)
        if m in('unfunded','short','wrong_color'):self.negative();return
        if m=='countered':self.countered();self.state();return
        if m=='lost_target':self.lose_pending_target();return
        if m=='existing_gold_aura':self.cast('gold','battlefield',target='host');self.gold_attached='host';self.state()
        if m=='existing_mono_aura':self.cast('mono','battlefield',target='host');self.mono_attached='host';self.state()
        self.attach_source()
        if m=='remove_aura':self.remove_aura();return
        if m=='replay':self.replay(self.remove_aura);return
        if m=='leave_host':
            if self.id==CLOAK:
                self.cast('bounce','graveyard')
                for r in list(self.objects):
                    if self.live(r)and self.creature(r):self.remove_from_field(r,'hand')
            else:self.cast('bounce','graveyard',target='host');self.remove_from_field('host','hand')
            self.state();return
        if m in('own','foreign','existing_gold_aura','existing_mono_aura'):return
        if self.id==WARD:
            if m in('multicolor_blocker','monocolor_blocker','artifact_blocker','foreign_combat'):self.combat()
            if m in('gold_damage','mono_damage'):self.fire()
            if m in('multi_spell_probe','mono_spell_probe'):self.spell_query(m=='mono_spell_probe')
            if m=='remove_allows_gold':self.remove_aura();self.spell_query(True)
            if m in('multi_ability_probe','mono_ability'):
                self.age_for(self.owner);self.emit('probe_activation_target','pinger',other='host',index=-1,value=int(m=='mono_ability'));self.emit('probe_activation_target','pinger',other='other',index=-1,value=1)
                self.activate_ping('pinger','host'if m=='mono_ability'else'other')
            return
        if self.id==CLOAK:
            if m in('untapped_spell','foreign_untapped_spell'):self.spell_query(False)
            if m in('own_ability','tapped_spell','untap_restores','spell_fizzles_after_untap'):
                self.activate_ping('host')
                if m=='tapped_spell':self.spell_query(True)
                if m=='untap_restores':self.untap_host();self.spell_query(False)
                if m=='spell_fizzles_after_untap':
                    self.pending('spell',target='host');self.emit('announce_spell','spell');self.pending('untap',target='host',response=True);self.emit('choose_dialog',player=self.owner,value=1);self.settle(response=True)
                    self.move('untap','graveyard');self.move('spell','graveyard');self.tapped['host']=False;self.state()
            if m=='opponent_ability':
                self.age_for(1-hp);self.emit('probe_activation_target','pinger',other='host',index=-1,value=0);self.emit('probe_activation_target','pinger',other='other',index=-1,value=1);self.activate_ping('pinger')
            if m=='remove_allows_target':self.remove_aura();self.spell_query(True)
            return
        if m in('remove_then_block','remove_restores'):self.remove_aura()
        if m=='removed_land':self.cast('stone','graveyard',target='land');self.move('land','graveyard');self.state()
        self.combat(incoming=m in('incoming','incoming_flyer'),other=m in('other_attacker','other_flyer'))
