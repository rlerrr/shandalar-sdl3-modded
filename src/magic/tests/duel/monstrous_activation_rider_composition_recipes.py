"""Whole Monstrosity cards through real paid activation and native combat."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import copy,json
from inspired_untap_reward_composition_recipes import Board as PaidBoard
from recipes import cost_from_oracle

FAMILY='monstrous_activation_rider_composition'
PREFIX='MonstrousActivationRiderCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
EMBER,HUNDRED,BROOD,POLUK,SEAL,KRAKEN=13428,13463,13911,13516,13544,13549
DOMESTIC,SLIME=16348,16533
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);GONE=-1
ZONES=('hand','battlefield','library','graveyard','exile');ZERO=(0,)*6
FIXED={EMBER:((5,0,0,0,2,0),3),HUNDRED:((3,0,0,0,0,3),3),SEAL:((5,0,2,0,0,0),3),KRAKEN:((6,0,2,0,0,0),4)}
FIXED[SLIME]=((4,0,0,2,0,0),3)
MODES={
 EMBER:('three_lands','zero_lands','one_land','two_lands','four_lands','cleanup','reentry','source_bounced_pending','repeat_action','replay','short_ability','wrong_color','short_mana','countered'),
 HUNDRED:('reach_after','reach_before','multi_two','multi_three','vigilance','counters_removed','cleanup','repeat_action','replay','short_ability','wrong_color','short_mana','countered'),
 BROOD:('x_zero','x_one','x_two','x_three','two_pending','source_bounced_pending','counters_removed','cleanup','repeat_admission','reentry','replay','short_ability','wrong_color','short_mana','countered'),
 POLUK:('x_zero','single_one','single_three','split_three','damage_back_once','no_enemy','source_bounced_pending','counters_removed','repeat_admission','replay','short_ability','wrong_color','short_mana','countered'),
 SEAL:('no_island','foe_island','own_island','own_land','foe_land','no_lands','source_removed','original_mana','islandwalk','repeat_action','replay','short_ability','wrong_color','short_mana','countered'),
 KRAKEN:('zero_targets','one_target','two_targets','four_targets','already_tapped','two_untaps','manual_untap','target_returned','source_removed','source_dies','source_control','repeat_action','replay','short_ability','wrong_color','short_mana','countered')}
MODES.update({
 DOMESTIC:('trample_before','x_zero','x_one','x_two','x_three','counters_removed','cleanup','tapped_activation','reentry','repeat_admission','replay','short_ability','wrong_color','short_mana','countered'),
 SLIME:('copy','copy_activation','copy_survives_source','copy_bounced','copy_killed','cleanup','reentry','repeat_action','replay','short_ability','wrong_color','short_mana','countered')})
HELD_VARIANTS={
 EMBER:('source_bounced_pending_0','source_bounced_pending_1'),
 POLUK:('source_bounced_pending_0','source_bounced_pending_1'),
 BROOD:('source_bounced_pending_0','source_bounced_pending_1','two_pending_0','two_pending_1')}
DEFAULT={EMBER:'three_lands',HUNDRED:'reach_after',BROOD:'x_two',POLUK:'single_three',SEAL:'foe_land',KRAKEN:'four_targets'}
DEFAULT.update({DOMESTIC:'x_two',SLIME:'copy'})
WITNESSES={'Grizzly Bears','Hill Giant','Armored Cancrix','Giant Spider','Phyrexian Walker','Air Elemental','Forest','Island',
 'Twiddle','Unsummon','Murder','Donate','Evacuation','Shock','Counterspell','Vampire Hexmage','Hunger of the Howlpack','River Boa','Fog'}
HYDRA=dict(name='Hydra',color=8,artifact=0,token=1)
SLIME_COPY=dict(name='Splitting Slime',power=3,toughness=3,color=8,artifact=0,token=1,plus1=0)
GAPS={c:[
 'Whole pinned normal card, actual source cast and fees, actual +1/+1 counters, real native combat/turns. No counter, monstrous, phase, history or token setters.',
 'Monstrous status is independent of counters. The exact native flag is unobserved; actual riders and real counter removal/reentry are independent evidence. No Oracle activation restriction is invented from the source helper.',
 'EVENT_BECAME_MONSTROUS is dispatched inline during activation resolution. Independent triggered-ability stack identity, counterability, target-announcement priority and source-leaves-between-trigger/resolution windows remain original held drafts.',
 'Only actual offered choices and proper actors are queued. No unused/protocol/AI-policy knowns. Both seats are real; arbitrary AI identity, multiplayer and terminal exit inside unsupported boundaries are unobserved.'
 ] for c in MODES}
GAPS[EMBER]+=['Each player sacrifices up to the three lands they actually have. AI homogeneous Forest pools avoid guessed sacrifice preference; human picks actual controlled lands. Original-owner and arbitrary mixed-identity AI land preferences are not claimed.']
GAPS[HUNDRED]+=['Real Vigilance, Flying/Reach and2/3 additional blocks are observed. After complete multi-block declaration a paid Evacuation removes all combatants before damage, avoiding guessed overassignment. Printed99 remains pinned; exact100/101 boundary is a held capacity draft.']
GAPS[BROOD]+=['Runtime Hydra uses native registry plus full producing Oracle. X0/1/2/3, source presence and two pending paid activations retain exact once-only became-monstrous rewards. Direct Hydra subtype alias and raw monstrous flag are unobserved; exact native identity/Create-clause typing remain pinned. Already-monstrous variable-X admission uses the actual funded query without queuing an unoffered X; the subsequent paid repeat draft is held.']
GAPS[POLUK]+=['Valid bounded point picks allocateX across actual opposing creatures. Real paid Shock at the still-live source closes native pending damage before exact reciprocal receipts. Correct zero-target/decline at nonzeroX is an original held selector-loop draft; no repeated speculative Cancel or hard-error known. Already-monstrous variable-X repeat is admission-only, with original actual-paid draft held.']
GAPS[SEAL]+=['Actual opponent Island gate, legal own/opposing land conversion, actual Islandwalk and retained original Forest G mana observe type addition. Source-independent conversion persists. Added-U host/provider discovery remains an explicit gap; no fake actor or synthetic legacy.']
GAPS[KRAKEN]+=['Actual optional0/1/2/4 target picks, real consecutive target-controller untaps, paid manual untap, new target object, source death/bounce/control change. Four targets distinct; fifth/unselected witness remains independent. Exact responses inside inline target-pick loop remain held.']

GAPS[DOMESTIC]+=['ExactXGGG single-X cost/triple-green floor and typedX0/1/2/3. Actual Trample is tested with a legally returned blocker after full declaration, avoiding overassignment policy. Real Hexmage removes all counters while Trample remains; raw monstrous flag is unobserved. Variable-X repeat is funded admission only; original paid-repeat draft held.']
GAPS[SLIME]+=['Runtime copy uses actual primary CSVID/whole Oracle, no fabricated token Oracle. Natural6/6 with3 counters coexists with fresh3/3 token0 counters; actual copied-token activation creates a further fresh3/3 copy, proving no inherited monstrous status. Before token-only CSVID-wide receipts, the natural source is actually paid-returned after all preceding source/copy behavior receipts. Exact copy counters/stats use actual ordinals; only two explicit paid generations are staged.']

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if not pin or c not in MODES or pin['registry']['csvid']!=c or not exact(pin['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):
        raise ValueError('whole pinned normal Monstrosity source required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],mechanism='paid_monstrous_full_rider')
def variants(s):return [f'{m}_{p}' for m in MODES[s['csvid']] for p in (0,1) if f'{m}_{p}' not in HELD_VARIANTS.get(s['csvid'],())]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid']) if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:
        raise ValueError('exact whole-card Monstrosity declaration required')
    v=d.get('variants')
    if type(v) is not list or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses','native_tokens'} or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid'] for x in p['sources'].values()}!=set(MODES):raise ValueError('exact Monstrosity pilot scope required')
    for group in ('sources','witnesses'):
        for n,pin in p[group].items():
            if not exact(pin['oracle'],oracle.get(n)) or not exact(pin['registry'],rows.get(n)):raise ValueError('changed whole pin: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])
    token=p['native_tokens'].get('Hydra',{})
    if set(p['native_tokens'])!={'Hydra','Splitting Slime'} or not exact(token.get('registry'),rows['Hydra']) or token.get('derived_expectations')!=HYDRA or not exact(token.get('producer_oracle'),oracle['Hydra Broodmaster']):raise ValueError('real Hydra identity/whole producing Oracle required')
    copied=p['native_tokens'].get('Splitting Slime',{})
    if not exact(copied.get('registry'),rows['Splitting Slime']) or copied.get('derived_expectations')!=SLIME_COPY or not exact(copied.get('producer_oracle'),oracle['Splitting Slime']):raise ValueError('whole primary-derived runtime copy identity required')

class Board(PaidBoard):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.level=0;self.monster=False;self.shuffles=[0,0];self.copies=[];self.deck=[];self.ended=False;self.created=[];self.locks=[];self.islands=[]
        if c==SLIME:self.token_levels={}
        self.add('ally','Grizzly Bears',p)
        if c==DOMESTIC:
            self.add('blocker','Phyrexian Walker',q);self.add('return_blocker','Unsummon',p,HAND)
            if m=='tapped_activation':self.add('tap_source','Twiddle',p,HAND)
        elif c==SLIME:
            self.add('return_original','Unsummon',p,HAND)
            if m=='reentry':self.add('return_original_again','Unsummon',p,HAND)
            if m=='copy_bounced':self.add('return_copy','Unsummon',p,HAND)
            if m=='copy_killed':self.add('kill_copy','Murder',p,HAND)
        elif c==EMBER:
            count={'zero_lands':0,'one_land':1,'two_lands':2,'four_lands':4}.get(m,3)
            self.land_refs=[[],[]]
            for seat in (0,1):
                for i in range(count):
                    r=f'land{seat}_{i}';self.add(r,'Forest',seat);self.land_refs[seat].append(r)
            self.add('enemy','Hill Giant',q)
        elif c==HUNDRED:
            n=3 if m=='multi_three' else 2 if m=='multi_two' else 1
            self.attack_refs=[]
            for i in range(n):
                r=f'attacker{i}';self.add(r,'Phyrexian Walker' if n>1 else 'Air Elemental',q);self.attack_refs.append(r)
            if n>1:self.add('evacuate','Evacuation',p,HAND)
        elif c==POLUK:
            if m!='no_enemy':self.add('victim0','Armored Cancrix',q)
            if m=='split_three':self.add('victim1','Giant Spider',q)
            if m not in ('no_enemy','x_zero','source_bounced_pending','short_ability','wrong_color','short_mana','countered'):self.add('settle_damage','Shock',p,HAND)
        elif c==SEAL:
            if m!='no_lands':
                self.add('land','Island' if m=='foe_island' else 'Forest',q if m not in ('own_land','original_mana','own_island') else p)
            if m=='own_island':self.add('foe_land','Forest',q)
            self.add('enemy','Hill Giant',q)
            if m in ('islandwalk','source_removed'):self.add('walker','River Boa',p,HAND)
            if m=='original_mana':self.add('spend','Fog',p,HAND)
        elif c==KRAKEN:
            for i in range(5):self.add(f'target{i}','Grizzly Bears',q)
            if m=='already_tapped':self.add('tap_target','Twiddle',p,HAND)
            if m=='manual_untap':self.add('untap_target','Twiddle',p,HAND)
            if m=='target_returned':self.add('return_target','Unsummon',p,HAND)
            if m=='source_dies':self.add('kill_source','Murder',p,HAND)
            if m=='source_control':self.add('donate','Donate',p,HAND)
        if m in ('source_bounced_pending','source_removed','source_control','reentry'):self.add('return_source','Unsummon',p,HAND)
        if m=='counters_removed':self.add('hexmage','Vampire Hexmage',p,HAND)
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        for e in self.entities.values():
            if 'power' in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def start(self):
        if self.id!=EMBER or self.scene!='short_mana':return super().start()
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.emit('observe_search_filters',value=1)
        self.fund(0,ZERO);self.fund(1,ZERO)
        # Real Forests can pay missing generic, but cannot pay the missing R.
        fee=list(cost_from_oracle(self.oracle[self.name]));fee[4]-=1
        self.fund(self.owner,fee);self.emit('cast','source',value=0);self.state();return False
    def stats(self,r):
        n=self.level if r=='source' else 0;a,b=self.base.get(r,(None,None));return a+n,b+n
    def resolve(self,response=False,remaining=0):
        self.emit('resolve_response' if response else 'resolve');self.emit('refresh');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=remaining)
    def state(self):
        self.emit('assert_stack',value=0);self.observe_mana();names=sorted({n for n,p,z in self.cards.values()})
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p])
            for z in range(5):
                counts=Counter(n for n,s,where in self.cards.values() if s==p and where==z)
                self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
        for r,e in self.entities.items():
            if self.cards[r][2]!=FIELD:continue
            # AI's identical Forest choices are checked by exact typed zone
            # multiplicities, never guessed old active-slot identities.
            if self.id==EMBER and r.startswith('land1_'):continue
            self.at(r,'in_play',1)
            if 'power' in e:
                a,b=(e['power'],e['toughness']) if r in self.created else self.stats(r)
                self.at(r,'power',a);self.at(r,'toughness',b)
            for prop in ('tapped','sick','damage'):
                if prop in e:self.at(r,prop,e[prop])
        if self.cards['source'][2]==FIELD:self.emit('assert_counter','source',counter_kind='plus1',value=self.level)
        for r in self.created:
            if self.cards[r][2]==FIELD:
                if self.id==SLIME:
                    self.emit('assert_counter',r,counter_kind='plus1',value=self.token_levels[r])
                    if self.cards['source'][2]!=FIELD:
                        for prop in ('color','artifact','token'):self.emit('assert_matching_permanents',player=self.owner,index=self.id,prop=prop,value=SLIME_COPY[prop])
                        self.emit('assert_matching_permanents',player=self.owner,index=self.id,prop='subtype_Ooze',value=1)
                else:
                    for prop in ('color','artifact','token'):self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Hydra']['csvid'],prop=prop,value=HYDRA[prop])
    def x(self):
        if self.id not in (BROOD,POLUK,DOMESTIC):return FIXED[self.id][1]
        return 0 if self.scene=='x_zero' else 1 if self.scene in ('x_one','single_one') else 3 if self.scene in ('x_three','single_three','split_three','damage_back_once') or self.id==POLUK and self.mode=='replay' else 2
    def fee(self,x=None):
        if self.id in FIXED:return list(FIXED[self.id][0])
        x=self.x() if x is None else x
        return [x,0,0,3,0,0] if self.id==DOMESTIC else [2*x,0,0,1,0,0]
    def targets(self):
        c,m=self.id,self.scene
        if c==POLUK:
            if m=='no_enemy':return []
            return ['victim0','victim0','victim1'] if m=='split_three' else ['victim0']*self.x()
        if c==SEAL:return [] if 'land' not in self.cards else ['land']
        if c==KRAKEN:
            n=0 if m=='zero_targets' else 1 if m in ('one_target','already_tapped','manual_untap','target_returned','source_removed','source_dies','source_control') else 2 if m in ('two_targets','two_untaps') else 4
            return [f'target{i}' for i in range(n)]
        return []
    def reward_choices(self):
        c,p=self.id,self.owner
        if c==EMBER:
            for r in [r for r in self.land_refs[0] if self.cards[r][2]==FIELD][:3]:self.emit('choose_target',r,player=0)
        else:
            targets=self.targets()
            for r in targets:self.emit('choose_target',r,player=p)
            if c==KRAKEN and len(targets)<4:self.emit('choose_optional_target','ally',player=p)
    def activate(self,*,x=None,response=False):
        p=self.owner;x=self.x() if x is None else x;self.fund(p,self.fee(x));self.emit('require_can_activate','source',value=1)
        if self.id in (BROOD,POLUK,DOMESTIC):self.emit('choose_x',player=p,value=x)
        self.emit('activate_response' if response else 'activate','source',value=1);self.pools[p]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=2 if response else 1)
    def reward(self,x=None):
        x=self.x() if x is None else x
        if self.cards['source'][2]!=FIELD or self.monster:return
        self.monster=True;self.level+=FIXED[self.id][1] if self.id in FIXED else x
        c=self.id
        if c==EMBER:
            for seat in (0,1):
                for r in self.land_refs[seat][:3]:
                    if self.cards[r][2]==FIELD:self.move(r,GRAVE)
        elif c==BROOD:
            for i in range(x):
                r=f'hydra{len(self.created)}';self.cards[r]=['Hydra',self.owner,FIELD];self.owners[r]=self.owner
                self.entities[r]=dict(power=x,toughness=x,tapped=0,sick=1,damage=0);self.created.append(r)
                self.emit('bind_permanent_copy',r,player=self.owner,value=self.rows['Hydra']['csvid'],index=len(self.created)-1)
        elif c==SLIME:self.create_slime_copy()
        elif c==POLUK:
            totals=Counter(self.targets())
            for r,n in totals.items():self.entities[r]['damage']+=n;self.entities['source']['damage']+=self.stats(r)[0]
        elif c==SEAL:
            if self.targets():self.islands.append(self.targets()[0])
        elif c==KRAKEN:
            self.locks=list(self.targets())
            for r in self.locks:self.entities[r]['tapped']=1
            if len(self.targets())<4:self.emit('assert_forced_target_choices',value=0)
    def settle_reward(self,*,response=False,x=None):
        self.reward_choices();self.resolve(response);self.reward(x)
        if self.id==POLUK and self.targets() and self.cards['source'][2]==FIELD:
            self.spell('settle_damage','source')
        self.state()
    def repeat_action(self):
        # Printed Monstrosity has no activate-only-if-not-monstrous restriction.
        # The current variable-X rejection does not offer X. Keep its exact
        # admission query separate from the held paid-action draft.
        self.fund(self.owner,self.fee());self.emit('require_can_activate','source',value=1)
        if self.id in (BROOD,POLUK,DOMESTIC):self.state();return
        self.emit('activate','source',value=1);self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1)
        self.resolve();self.state()
    def bounce_source(self,response=False):
        if response:
            self.cast_start('return_source','source',response=True);self.resolve(True,remaining=1);self.move('return_source',GRAVE);self.move('source',HAND)
        else:self.spell('return_source','source')
        self.locks=[]
    def next_turn(self,*,reward=False):
        assert not reward;self.fund(0,ZERO);self.fund(1,ZERO);self.advance();self.ended=False
        for e in self.entities.values():
            if 'damage' in e:e['damage']=0
        self.emit('untap_step',player=self.active)
        for r,(n,p,z) in self.cards.items():
            if p==self.active and z==FIELD and r not in self.locks:self.entities[r]['tapped']=0
        self.emit('turn',player=self.active,value=0);self.resolve();self.state()
    def remove_counters(self):
        self.cast_start('hexmage');self.resolve();self.move('hexmage',FIELD);self.entities['hexmage']['sick']=1
        self.fund(self.owner,ZERO);self.emit('require_can_activate','hexmage',value=1);self.emit('choose_target','source',player=self.owner);self.emit('activate','hexmage',value=1)
        self.move('hexmage',GRAVE);self.emit('assert_stack',value=1);self.resolve();self.level=0;self.state()
    def fight(self,attacker,blockers=(),*,attack_allowed=True,reject_block=False,evacuate=False):
        self.emit('begin_attackers');self.emit('attack',attacker,value=int(attack_allowed))
        if attack_allowed:self.entities[attacker]['tapped']=int(not(attacker=='source' and self.id==HUNDRED))
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        for b in blockers:self.emit('block',b,other=attacker,value=int(not reject_block))
        self.emit('advance_combat');self.resolve()
        if attack_allowed:self.at(attacker,'blocked',int(bool(blockers) and not reject_block))
        if evacuate:self.evacuate()
        self.emit('combat_damage')
        if attack_allowed and self.cards[attacker][2]==FIELD:
            if not blockers or reject_block:self.life[1-self.active]-=max(0,self.stats(attacker)[0])
            else:
                assert len(blockers)==1;b=blockers[0];ap=self.stats(attacker)[0];bp=self.stats(b)[0]
                self.entities[b]['damage']+=max(0,ap);self.entities[attacker]['damage']+=max(0,bp)
                if self.entities[b]['damage']>=self.stats(b)[1]:self.move(b,GRAVE)
                if self.entities[attacker]['damage']>=self.stats(attacker)[1]:self.move(attacker,GRAVE)
        self.emit('refresh');self.state();self.emit('end_combat');self.resolve();self.state()
    def evacuate(self):
        self.cast_start('evacuate');self.resolve();self.move('evacuate',GRAVE)
        for r,(n,p,z) in self.cards.items():
            if z==FIELD and 'Creature' in self.oracle.get(n,{}).get('type_line',''):self.move(r,HAND)
    def multiblock(self):
        self.next_turn();self.emit('begin_attackers')
        for r in self.attack_refs:self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        for r in self.attack_refs:self.emit('block','source',other=r,value=1)
        self.emit('advance_combat');self.resolve();self.at('source','blocking_count',len(self.attack_refs));self.state()
        self.evacuate();self.emit('combat_damage');self.emit('refresh');self.state();self.emit('end_combat');self.resolve();self.state()
    def hundred(self):
        m=self.scene
        if m=='reach_before':self.next_turn();self.fight('attacker0',['source'],reject_block=True);self.next_turn()
        if m=='vigilance':self.mature()
        self.activate();self.settle_reward()
        if m=='counters_removed':self.remove_counters()
        if m in ('multi_two','multi_three'):self.multiblock()
        elif m=='vigilance':self.fight('source')
        else:self.next_turn();self.fight('attacker0',['source'])
    def seal(self):
        m=self.scene
        if m in ('islandwalk','source_removed'):
            self.cast_start('walker');self.resolve();self.move('walker',FIELD);self.entities['walker']['sick']=1
        self.mature()
        if m in ('no_island','foe_island','own_island'):
            self.fight('source',attack_allowed=m=='foe_island');return
        self.activate();self.settle_reward()
        if m=='source_removed':self.bounce_source()
        if m=='original_mana':
            self.emit('require_can_activate','land',value=1);self.emit('activate','land',value=1);self.entities['land']['tapped']=1;self.pools[self.owner][3]=1
            self.emit('assert_stack',value=0);self.observe_mana();self.spell('spend',actual_pool=True);self.state()
        elif m in ('islandwalk','source_removed'):self.fight('walker',['enemy'],reject_block=True)
        else:self.fight('source',attack_allowed=bool(self.islands and self.cards[self.islands[0]][1]==self.foe))
    def kraken(self):
        m,p,q=self.scene,self.owner,self.foe
        if m=='already_tapped':self.twiddle('tap_target','target0',False)
        self.activate();self.settle_reward()
        if m=='manual_untap':self.twiddle('untap_target','target0',True)
        elif m=='source_removed':self.bounce_source();self.next_turn()
        elif m=='source_dies':
            self.cast_start('kill_source','source');self.resolve();self.move('kill_source',GRAVE);self.move('source',GRAVE);self.locks=[];self.next_turn()
        elif m=='source_control':
            self.fund(p,cost_from_oracle(self.oracle['Donate']));self.emit('choose_player',player=p,value=q);self.emit('choose_target','source',player=p)
            self.emit('cast','donate',value=1);self.pools[p]=list(ZERO);self.observe_mana();self.resolve();self.move('donate',GRAVE)
            self.cards['source'][1]=q;self.entities['source'].pop('sick',None);self.emit('bind_permanent','source',player=q,value=self.id);self.locks=[];self.next_turn()
            self.bounce_source();self.state()
        elif m=='target_returned':
            self.spell('return_target','target0');self.locks.remove('target0');self.next_turn();self.emit('bind_hand','target0',player=q,value=self.rows['Grizzly Bears']['csvid'])
            self.cast_start('target0');self.resolve();self.move('target0',FIELD);self.entities['target0'].update(tapped=0,sick=1,damage=0);self.state()
        elif m in ('two_untaps','four_targets','two_targets','one_target','zero_targets','already_tapped'):
            self.next_turn();self.next_turn();self.next_turn()
    def create_slime_copy(self):
        ordinal=sum(n==self.name and z==FIELD for n,p,z in self.cards.values());r=f'copy{len(self.created)}'
        self.cards[r]=[self.name,self.owner,FIELD];self.owners[r]=self.owner;self.entities[r]=dict(power=3,toughness=3,tapped=0,sick=1,damage=0)
        self.token_levels[r]=0;self.created.append(r);self.emit('bind_permanent_copy',r,player=self.owner,value=self.id,index=ordinal)
    def isolate_slime_identity(self):
        if self.cards['source'][2]==FIELD:
            r='return_original' if self.cards['return_original'][2]==HAND else 'return_original_again'
            self.spell(r,'source');self.emit('bind_hand','source',player=self.owner,value=self.id)
        self.state()
    def activate_copy(self):
        r='copy0';self.fund(self.owner,self.fee());self.emit('require_can_activate',r,value=1);self.emit('activate',r,value=1)
        self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve()
        self.token_levels[r]=3;self.entities[r]['power']=6;self.entities[r]['toughness']=6;self.create_slime_copy();self.state()
    def trample_after_return(self):
        self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block','blocker',other='source',value=1)
        self.emit('advance_combat');self.resolve();self.at('source','blocked',1)
        self.spell('return_blocker','blocker');self.state();self.emit('combat_damage')
        if self.monster:self.life[self.foe]-=self.stats('source')[0]
        self.emit('refresh');self.state();self.emit('end_combat');self.resolve();self.state()
    def domestic(self):
        m=self.scene
        if m in ('trample_before','x_zero','x_one','x_two','x_three','counters_removed','cleanup'):self.mature()
        if m=='tapped_activation':self.twiddle('tap_source','source',False)
        if m!='trample_before':self.activate();self.settle_reward()
        if m=='counters_removed':self.remove_counters()
        if m=='reentry':
            self.bounce_source();self.emit('bind_hand','source',player=self.owner,value=self.id);self.cast_start('source');self.resolve();self.move('source',FIELD)
            self.level=0;self.monster=False;self.entities['source'].update(tapped=0,sick=1,damage=0);self.state();self.activate();self.settle_reward()
        if m=='cleanup':self.clean();self.mature()
        if m in ('trample_before','x_zero','x_one','x_two','x_three','counters_removed','cleanup'):self.trample_after_return()
        if m=='repeat_admission':self.repeat_action()
    def slime(self):
        m=self.scene;self.activate();self.settle_reward()
        if m=='copy_survives_source':self.isolate_slime_identity();self.activate_copy()
        elif m=='copy_activation':self.activate_copy()
        elif m in ('copy_bounced','copy_killed'):
            self.isolate_slime_identity()
            r='return_copy' if m=='copy_bounced' else 'kill_copy';self.cast_start(r,'copy0');self.resolve();self.move(r,GRAVE);self.cards['copy0'][2]=GONE;self.state()
        elif m=='reentry':
            self.isolate_slime_identity();self.cast_start('source');self.resolve();self.move('source',FIELD)
            self.level=0;self.monster=False;self.entities['source'].update(tapped=0,sick=1,damage=0);self.state();self.activate();self.settle_reward()
        elif m=='cleanup':self.clean();self.next_turn()
        elif m=='repeat_action':self.repeat_action()
        self.isolate_slime_identity()
    def scenario(self):
        c,m=self.id,self.scene
        if m in ('short_ability','wrong_color'):
            fee=self.fee();color=next(i for i in range(1,6) if fee[i]);fee[color]-=1
            if m=='wrong_color':fee[0]+=1
            self.fund(self.owner,fee);self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.state();return
        if c==DOMESTIC:self.domestic();return
        if c==SLIME:self.slime();return
        if c==HUNDRED:self.hundred()
        elif c==SEAL:self.seal()
        elif c==KRAKEN:self.kraken()
        else:
            self.activate()
            if m=='source_bounced_pending':
                self.bounce_source(response=True);self.resolve();self.state();return
            if m=='two_pending':
                self.activate(x=1,response=True);self.resolve(True,remaining=1);self.reward(x=1)
                self.emit('assert_counter','source',counter_kind='plus1',value=1)
                self.emit('assert_zone_multiplicity',player=self.owner,zone=FIELD,index=self.rows['Hydra']['csvid'],value=1)
                self.resolve();self.state()
            else:self.settle_reward()
            if m=='counters_removed':self.remove_counters()
            if m=='reentry':
                self.bounce_source();self.emit('bind_hand','source',player=self.owner,value=c);self.cast_start('source');self.resolve();self.move('source',FIELD)
                self.level=0;self.monster=False;self.entities['source'].update(tapped=0,sick=1,damage=0);self.state();self.activate();self.settle_reward()
        if m=='cleanup':self.clean()
        if m in ('repeat_action','repeat_admission'):self.repeat_action()
    def run(self):
        if not self.start():return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        self.scenario();self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        m,p=v.rsplit('_',1);b=Board(rows[name],m,int(p),rows,oracle);b.run()
        setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z]) for r,p,z,i,f in b.setup];assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,m,p),card=name,fixture='empty_main',seed=916,setup=setup,steps=b.steps,
            _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out
