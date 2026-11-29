"""Pinned tap/untap-cost pump abilities and full source rider composition."""
from collections import Counter
from functools import lru_cache
import copy
import json
from pathlib import Path
from generate_cases import OPS
from recipes import cost_from_oracle
from defensive_creature_recipes import reviewed_payment
PROFILE=Path(__file__).with_name("data")/"activated_pump_tap_costs_wave9_profiles.json"

FAMILY,PREFIX,SEED='activated_pump_tap_costs','ActivatedPumpTapCostsRecipe',903
BELBE,SWORD,PENDEL,DUERGAR,MASK=4670,3439,740,9774,2692
MODES={BELBE:('x_zero','x_three','enemy_x_two','tapped','target_removed','cleanup_replay'),
       SWORD:('own','foreign','tapped','nonlegendary','cleanup','target_removed'),
       PENDEL:('own_one','foreign_one','mana','wrong_stats','tapped','target_changed'),
       DUERGAR:('attack_red','attack_white','enemy_attack','attacker_scope','fresh_tapped','untapped','wrong_color'),
       MASK:('own_end','foreign_illegal','borrowed_owner','target_removed','source_removed','leaves_before_end','tapped','short_mana')}
CONTROLS=((BELBE,'x_zero',0),(BELBE,'x_three',1),(SWORD,'foreign',0),(SWORD,'nonlegendary',1),
          (PENDEL,'mana',0),(PENDEL,'target_changed',1),(DUERGAR,'attack_red',0),(DUERGAR,'attack_white',1),
          (MASK,'borrowed_owner',0),(MASK,'leaves_before_end',1))
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5)
ZERO=(0,)*6
BEAR,GIANT,SMALL,LEGEND='Grizzly Bears','Hill Giant',"Mons's Goblin Raiders",'Isamaru, Hound of Konda'
TAP,GROW,BOUNCE,SPEND,LAND='Twiddle','Giant Growth','Unsummon','Fog','Forest'
WITNESSES={BEAR,GIANT,SMALL,LEGEND,TAP,GROW,BOUNCE,SPEND,LAND}
BOUNDARIES={BELBE:['X is limited to 0/2/3 in this calibration; no setters or artificial taps.'],
    SWORD:['The source is a Legendary Artifact, not Equipment; no invented equip action.'],
    PENDEL:['The pump selector is independently contrasted with a real paid mana activation and ordinary land allowance.'],
    DUERGAR:['No artificial untap-cost state: source is tapped by actual attack or paid Twiddle. Untap-symbol sickness is tested separately.'],
    MASK:['The actual cleanup/end-step path observes the next end-step return. No fabricated priority inside an unresolved spell is used.']}


def label(cid,mode,p):return f'{PREFIX}_{cid}_{mode}_{p}'


class Board:
    def __init__(self,row,mode,p,rows,oracle):
        self.id,self.name,self.mode,self.owner,self.foe=row['csvid'],row['name'],mode,p,1-p
        self.rows,self.oracle=rows,oracle
        self.setup,self.steps,self.cards,self.owners=[],[],{},{}
        self.entities={}
        self.pools=[list(ZERO),list(ZERO)]
        self.life=[20,20]
        self.active=p
        self.add('source',self.name,p,HAND)
        self.build()

    def add(self,ref,name,p,z=FIELD,*,borrowed=False):
        assert ref not in self.cards
        self.setup.append((ref,p,z,self.rows[name]['csvid'],16 if borrowed else 0))
        self.cards[ref]=[name,p,z]
        self.owners[ref]=1-p if borrowed else p
        if 'Creature' in self.oracle[name]['type_line']:
            self.entities[ref]=dict(power=int(self.oracle[name]['power']),toughness=int(self.oracle[name]['toughness']),tapped=0,sick=0)
        else:self.entities[ref]=dict(tapped=0)

    def build(self):
        p,q,c,m=self.owner,self.foe,self.id,self.mode
        self.add('ally',LEGEND if c==SWORD else SMALL if c==PENDEL and m!='wrong_stats' else GIANT if c==BELBE else BEAR,p,borrowed=c==MASK and m=='borrowed_owner')
        self.add('enemy',LEGEND if c==SWORD else SMALL if c==PENDEL else GIANT if c==BELBE else BEAR,q)
        self.add('noncreature',LAND,q)
        if c==SWORD:self.add('nonlegend',BEAR,p)
        if m in ('tapped','fresh_tapped','enemy_attack','attacker_scope') or c==DUERGAR and m=='wrong_color':self.add('tap_spell',TAP,q,HAND)
        if m in ('target_removed','leaves_before_end'):self.add('bounce_spell',BOUNCE,q,HAND)
        if c==PENDEL:
            self.add('land_limit',LAND,p,HAND)
            if m=='mana':self.add('spend',SPEND,p,HAND)
            if m=='target_changed':self.add('growth',GROW,q,HAND)
        if c==DUERGAR:self.add('bystander',BEAR,p)

    def emit(self,op,ref='',other='',prop='',*,player=0,value=0,zone=0,index=0,color=0):
        assert op in OPS
        self.steps.append((op,ref,other,prop,player,value,zone,index,color))
    def at(self,ref,prop,value):self.emit('assert_card',ref,prop=prop,value=value)
    def mana(self,op,p,pool):
        for c,n in enumerate(pool):self.emit(op,player=p,color=c,value=n)
    def fund(self,p,pool):
        self.pools[p]=list(pool);self.mana('set_mana',p,pool);self.emit('refresh')
    def observe_mana(self):
        for p in (0,1):self.mana('assert_mana',p,self.pools[p])
    def move(self,ref,z):
        self.cards[ref][2]=z
        if z!=FIELD:self.cards[ref][1]=self.owners[ref]
    def resolve(self):
        self.emit('resolve');self.emit('refresh');self.emit('assert_unused_choices');self.emit('assert_stack')
    def source_cost(self):
        if self.id==DUERGAR:return reviewed_payment(self.oracle[self.name],dict(payment_colors=['W' if self.mode=='attack_white' else 'R']))[0]
        return cost_from_oracle(self.oracle[self.name])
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
        self.move(ref,FIELD if 'Creature' in self.oracle[name]['type_line'] or 'Artifact' in self.oracle[name]['type_line'] else GRAVE)
        if ref=='source' and self.id==DUERGAR:self.entities[ref]['sick']=1
    def start(self):
        self.emit('turn',player=self.owner)
        self.emit('present_ai_dialogs',value=1)
        self.fund(0,ZERO);self.fund(1,ZERO)
        if self.id==PENDEL:
            self.emit('play_land','source',value=1);self.move('source',FIELD)
            self.emit('play_land','land_limit',value=0)
            self.emit('assert_stack')
        else:self.cast('source')
        self.state()
    def state(self):
        self.emit('assert_stack');self.observe_mana()
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p])
            for z in range(5):
                counts=Counter(n for n,s,zone in self.cards.values() if s==p and zone==z)
                self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n,count in sorted(counts.items()):self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=count)
        for ref,props in self.entities.items():
            if self.cards[ref][2]!=FIELD:continue
            self.at(ref,'in_play',1)
            for prop,n in props.items():self.at(ref,prop,n)
    def advance(self):
        assert not any(self.pools[0]) and not any(self.pools[1])
        self.emit('advance_turn');self.active=1-self.active
        for ref,item in self.cards.items():
            if item[1]==self.active and item[2]==FIELD and 'sick' in self.entities[ref]:self.entities[ref]['sick']=0
    def age(self):self.advance();self.advance()
    def tap_source(self):
        self.cast('tap_spell','source',resolve=False)
        self.emit('choose_dialog',player=self.foe,value=0)
        self.resolve();self.move('tap_spell',GRAVE);self.entities['source']['tapped']=1
        self.at('source','tapped',1)
    def probe(self,ref,value,mode=-1):self.emit('probe_activation_target','source',other=ref,index=mode,value=value)
    def activate(self,target=None,x=0,*,hybrid='R',mana=False):
        p,c=self.owner,self.id
        pool=(x,0,0,0,0,0) if c==BELBE else (3,0,0,0,0,0) if c==MASK else (1,0,0,0,int(hybrid=='R'),int(hybrid=='W')) if c==DUERGAR else ZERO
        self.fund(p,pool)
        self.emit('require_can_activate','source',value=1)
        if c==BELBE:self.emit('choose_x',player=p,value=x)
        if c==PENDEL:self.emit('choose_activation_mode','source',prop='Produce mana' if mana else 'Pump an 1/1',player=p,color=3)
        if target:self.emit('choose_target',target,player=p)
        self.emit('activate','source',value=1)
        if c==PENDEL:self.emit('require_activation_mode',value=1)
        self.pools[p]=list(ZERO)
        self.entities['source']['tapped']=0 if c==DUERGAR else 1
        if mana:
            self.pools[p][3]=1
            self.emit('assert_stack');self.observe_mana();self.at('source','tapped',1)
        else:
            self.emit('assert_stack',value=1);self.observe_mana();self.at('source','tapped',self.entities['source']['tapped'])
    def effect(self,target,dp,dt):
        self.resolve()
        if self.cards[target][2]==FIELD:
            self.entities[target]['power']+=dp;self.entities[target]['toughness']+=dt
        self.state()
    def cleanup(self,*,return_target=None):
        self.emit('cleanup');self.emit('refresh')
        for ref,e in self.entities.items():
            if 'power' in e:
                e['power']=int(self.oracle[self.cards[ref][0]]['power']);e['toughness']=int(self.oracle[self.cards[ref][0]]['toughness'])
        if return_target and self.cards[return_target][2]==FIELD:self.move(return_target,HAND)
        self.state()
    def bounced_response(self,target):
        # Ordinary Unsummon is legal while an activation is pending. It needs
        # no spell-parent context override and resolve settles the real LIFO stack.
        self.cast('bounce_spell',target,resolve=False)
        self.emit('assert_stack',value=2)
        self.resolve();self.move('bounce_spell',GRAVE);self.move(target,HAND)

    def belbe(self):
        m,p=self.mode,self.owner
        if m=='tapped':
            self.tap_source();self.fund(p,(2,0,0,0,0,0))
            self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.state();return
        x=0 if m=='x_zero' else 3 if m in ('x_three','cleanup_replay') else 2
        target='enemy' if m=='enemy_x_two' else 'ally'
        cut=len(self.steps)
        if m=='cleanup_replay':self.emit('capture');cut=len(self.steps)
        self.activate(target,x)
        if m=='target_removed':self.bounced_response(target);self.state()
        else:self.effect(target,-x,x)
        if m=='cleanup_replay':
            self.cleanup();tail=copy.deepcopy(self.steps[cut:])
            self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore')
            self.steps.extend(tail);self.emit('assert_recorded_state')

    def sword(self):
        m=self.mode
        if m=='tapped':
            self.tap_source();self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.state();return
        if m=='nonlegendary':self.probe('nonlegend',0);self.probe('noncreature',0);self.state();return
        target='enemy' if m=='foreign' else 'ally'
        self.activate(target)
        if m=='target_removed':self.bounced_response(target);self.state()
        else:self.effect(target,2,2)
        if m=='cleanup':self.cleanup()

    def pendel(self):
        m,p=self.mode,self.owner
        if m=='tapped':
            self.tap_source();self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.state();return
        if m=='wrong_stats':self.probe('ally',0,1);self.state();return
        if m=='mana':
            self.activate(mana=True)
            self.cast('spend',fund=False)
            self.state();return
        target='enemy' if m=='foreign_one' else 'ally'
        self.activate(target)
        if m=='target_changed':
            self.cast('growth',target,resolve=False)
            self.emit('assert_stack',value=2)
            self.resolve();self.move('growth',GRAVE)
            self.entities[target]['power']+=3;self.entities[target]['toughness']+=3
            self.state();self.cleanup()
        else:self.effect(target,1,2);self.cleanup()

    def duergar(self):
        m,p,q=self.mode,self.owner,self.foe
        if m!='fresh_tapped':self.age()
        if m=='untapped':
            self.fund(p,(1,0,0,0,1,0));self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.state();return
        if m in ('fresh_tapped','wrong_color'):
            self.tap_source();self.fund(p,(1,0,0,0,1,0) if m=='fresh_tapped' else (2,0,0,0,0,0))
            self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.state();return
        if m=='enemy_attack':self.advance()
        if m in ('enemy_attack','attacker_scope'):self.tap_source()
        attackers=('enemy',) if m=='enemy_attack' else ('ally',) if m=='attacker_scope' else ('source','ally')
        self.emit('begin_attackers')
        for ref in attackers:self.emit('attack',ref,value=1);self.entities[ref]['tapped']=1
        self.emit('finish_attackers')
        self.activate(hybrid='W' if m=='attack_white' else 'R')
        self.resolve()
        for ref in attackers:self.entities[ref]['power']+=1
        for ref in ('source','ally','enemy','bystander'):
            self.at(ref,'power',self.entities[ref]['power']);self.at(ref,'toughness',self.entities[ref]['toughness'])
        self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage')
        damaged=p if m=='enemy_attack' else q
        self.life[damaged]-=sum(self.entities[ref]['power'] for ref in attackers)
        self.emit('end_combat');self.state();self.cleanup()

    def mask(self):
        m,p=self.mode,self.owner
        if m=='foreign_illegal':self.fund(p,(3,0,0,0,0,0));self.probe('enemy',0);self.state();return
        if m in ('tapped','short_mana'):
            if m=='tapped':self.tap_source()
            self.fund(p,(3 if m=='tapped' else 2,0,0,0,0,0));self.emit('require_can_activate','source',value=0);self.emit('activate','source',value=0);self.state();return
        self.activate('ally')
        if m=='target_removed':self.bounced_response('ally');self.state();self.cleanup();return
        if m=='source_removed':self.emit('destroy','source');self.emit('refresh');self.move('source',GRAVE)
        self.effect('ally',2,2)
        if m=='leaves_before_end':
            self.cast('bounce_spell','ally');self.move('ally',HAND);self.state()
        self.cleanup(return_target='ally')

    def run(self):
        self.start()
        {BELBE:self.belbe,SWORD:self.sword,PENDEL:self.pendel,DUERGAR:self.duergar,MASK:self.mask}[self.id]()


NEXUS,CELESTIAL,WARZONE,BURROWS,TRAINEE,HEART,OKINA=6860,1886,11430,6154,11610,2296,7329
PANG,ELDER,PUFFER,RUNE,MASTER,STAFF,XUN,ANABA=4225,8627,4555,356,5137,6982,4292,2176
FOLLOW_MODES={
 NEXUS:('mana','animate_cleanup','flying','pump_self','pump_foreign','wrong_subtype'),
 CELESTIAL:('sacrifice','indestructible','borrowed_owner','foreign_illegal','source_removed'),
 WARZONE:('mana','own_attack','enemy_attack','control_hit'),
 BURROWS:('mana','own','foreign','wrong_subtype','tapped'),
 TRAINEE:('power_two','power_three','power_four','foreign','fresh'),
 HEART:('no_forest','foreign_forest','pay_forest','mana','foreign'),
 OKINA:('mana','own','foreign','nonlegendary','tapped'),
 PANG:('own','foreign','fresh','opponent_turn','after_attackers'),
 ELDER:('team','changed_target','fresh','tapped'),
 PUFFER:('x_zero','x_three','indestructible','foreign_illegal','leaves'),
 RUNE:('attack','enemy_attack','victim_exile','no_regenerate','later_death','target_leaves','not_attacking','tapped'),
 MASTER:('team','bounce_own','bounce_foreign','fresh','short_mana'),
 STAFF:('own_attack','enemy_attack','prevent_two_hits','prevention_tapped','noncombat'),
 XUN:('own','foreign_illegal','fresh','opponent_turn','after_attackers'),
 ANABA:('own','foreign','changeling','self_illegal','fresh'),
}
ALL_MODES=MODES|FOLLOW_MODES
HUMAN_ONLY=set()
ANIMATED='Blinkmoth'
COUNTER='Hunger of the Howlpack'
MYR,MINOTAUR,CHANGELING,SKELETON,WURM='Darksteel Myr','Hurloon Minotaur','Amoeboid Changeling','Drudge Skeletons','Scaled Wurm'
WITNESSES|={ANIMATED,COUNTER,MYR,MINOTAUR,CHANGELING,SKELETON,WURM,'Swamp','Sol Ring','Lightning Bolt'}
VIRTUAL={ANIMATED:6861}
GAPS={**BOUNDARIES,NEXUS:['The derived native Blinkmoth row has no standalone Oracle record; its full characteristics and abilities are pinned by the physical Nexus Oracle. No separate home/card coverage is claimed. Fresh-animation summoning sickness is not independently isolated in this expansion.'],
 WARZONE:['Multiplayer simultaneous control recipients are outside a duel. A real ordinary combat hit tests the printed transfer.'],
 RUNE:['Actual creature combat, regeneration prohibition, immediate/later exile and source sacrifice are modeled. Multiple simultaneous damaged recipients and source control changes remain untested.'],
 HEART:['The Forest replacement uses the real normal land play, not an entry setter. No multiplayer replacement ordering is fabricated.'],
 TRAINEE:['The exact four-power gate is established through two real permanent +1/+1 counters, with no deaths or morbid condition.'],
 STAFF:['Prevention is checked separately for each of two real creature combat hits and contrasted with actual noncombat damage.'],
}


class FollowBoard(Board):
    def __init__(self,*a):
        self.pc={}
        self.form={}
        super().__init__(*a)
        self.physical_name=self.name

    def build(self):
        p,q,c,m=self.owner,self.foe,self.id,self.mode
        ally=LEGEND if c==OKINA else SMALL if c==ELDER else MINOTAUR if c==ANABA and m!='changeling' else CHANGELING if c==ANABA else MYR if c in (CELESTIAL,PUFFER) and m=='indestructible' else GIANT if c==RUNE else BEAR
        self.add('ally',ally,p,borrowed=m=='borrowed_owner')
        self.add('enemy',LEGEND if c==OKINA else SMALL if c==ELDER else MINOTAUR if c==ANABA else GIANT if c==RUNE else BEAR,q)
        self.add('noncreature','Forest',q)
        if c in (BURROWS,OKINA,ANABA):self.add('wrong',BEAR,p)
        if c==BURROWS:
            self.cards['ally'][0]=SMALL;self.cards['enemy'][0]=SMALL
            for ref in ('ally','enemy'):
                self.setup=[(r,s,z,self.rows[SMALL]['csvid'] if r==ref else cid,f) for r,s,z,cid,f in self.setup]
                self.entities[ref].update(power=1,toughness=1)
        if c in (NEXUS,ELDER,MASTER,STAFF,WARZONE):self.add('bystander',BEAR,p)
        if c==NEXUS and m in ('pump_foreign','wrong_subtype'):self.add('other_nexus',self.name,q,HAND)
        if c==HEART and m!='no_forest':self.add('forest','Forest',q if m=='foreign_forest' else p)
        if m=='tapped' or c==STAFF and m=='prevention_tapped':self.add('tap_spell',TAP,q,HAND)
        if c in (NEXUS,BURROWS,HEART,OKINA,WARZONE) and m=='mana':self.add('spend','Sol Ring' if c in (NEXUS,BURROWS,WARZONE) else SPEND,p,HAND)
        if c==TRAINEE:
            self.add('counter_0',COUNTER,p,HAND);self.add('counter_1',COUNTER,p,HAND)
        if c==ELDER and m=='changed_target':self.add('growth',GROW,q,HAND)
        if c in (CELESTIAL,PUFFER) and m=='leaves' or c==RUNE and m=='target_leaves':self.add('bounce_spell',BOUNCE,q,HAND)
        if c==MASTER and m.startswith('bounce'):pass
        if c==STAFF and m in ('prevent_two_hits','prevention_tapped'):self.add('enemy_2',BEAR,q)
        if c==STAFF and m=='noncombat':self.add('bolt','Lightning Bolt',q,HAND)
        if c==RUNE and m in ('victim_exile','no_regenerate','later_death'):
            self.add('blocker',SKELETON if m=='no_regenerate' else WURM if m=='later_death' else BEAR,q)
            if m=='no_regenerate':self.add('regeneration_land','Swamp',q)
            if m=='later_death':self.add('bolt','Lightning Bolt',p,HAND)

    def state(self):
        super().state()
        for ref,n in self.pc.items():
            if self.cards[ref][2]==FIELD:self.at(ref,'plus1_counters',n)
        for ref in self.form:
            if self.cards[ref][2]==FIELD:
                self.form_receipt(ref,'artifact',1);self.form_receipt(ref,'color',0)

    def start(self):
        self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1)
        self.fund(0,ZERO);self.fund(1,ZERO)
        if 'Land' in self.oracle[self.name]['type_line']:
            if self.id==HEART and self.mode not in ('no_forest','foreign_forest') and self.owner==0:self.emit('choose_target','forest',player=0)
            self.emit('play_land','source',value=1)
            self.emit('refresh');self.emit('assert_unused_choices');self.emit('assert_stack')
            if self.id==HEART and self.mode in ('no_forest','foreign_forest'):self.move('source',GRAVE)
            else:
                self.move('source',FIELD)
                if self.id==HEART:self.move('forest',GRAVE)
        else:self.cast('source')
        if 'Creature' in self.oracle[self.name]['type_line']:self.entities['source']['sick']=1
        self.state()

    def action(self,target=None,*,pool=ZERO,mode=None,x=None,ref='source',taps=True,mana_color=None):
        p=self.cards[ref][1]
        self.fund(p,pool);self.emit('require_can_activate',ref,value=1)
        if mode:self.emit('choose_activation_mode',ref,prop=mode,player=p,color=0 if mana_color is None else mana_color)
        if x is not None:self.emit('choose_x',player=p,value=x)
        if target:self.emit('choose_target',target,player=p)
        self.emit('activate',ref,value=1)
        if mode:self.emit('require_activation_mode',value=1)
        self.pools[p]=list(ZERO)
        if taps:self.entities[ref]['tapped']=1
        if mana_color is None:self.emit('assert_stack',value=1)
        else:self.emit('assert_stack');self.pools[p][mana_color]=1
        self.observe_mana()

    def cleanup(self,*,grave=None,exile=None):
        self.emit('cleanup');self.emit('refresh')
        for ref,e in self.entities.items():
            if ref in self.form:
                self.cards[ref][0]=self.physical_name
                e.pop('power',None);e.pop('toughness',None);e.pop('sick',None)
            elif 'power' in e:
                e['power']=int(self.oracle[self.cards[ref][0]]['power'])+self.pc.get(ref,0)
                e['toughness']=int(self.oracle[self.cards[ref][0]]['toughness'])+self.pc.get(ref,0)
        self.form={}
        if grave and self.cards[grave][2]==FIELD:self.move(grave,GRAVE)
        if exile and self.cards[exile][2]==FIELD:self.move(exile,EXILE)
        self.state()

    def begin(self,refs):
        self.emit('begin_attackers')
        for r in refs:self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers')

    def damage(self,refs,*,blocker=None,legal=True,damage=None,source_leaves=False,unused=None):
        self.emit('begin_blockers')
        if blocker:self.emit('block',blocker,other=refs[0],value=int(legal))
        self.emit('advance_combat');self.emit('combat_damage')
        if unused is not None:self.emit('assert_unused_choices',value=unused)
        if damage is None:damage=sum(self.entities[r]['power'] for r in refs) if not blocker or not legal else 0
        self.life[1-self.active]-=damage
        self.emit('end_combat')

    def counter_source(self,n):
        for i in range(n):
            self.cast(f'counter_{i}','source')
            self.pc['source']=i+1
            self.entities['source']['power']+=1;self.entities['source']['toughness']+=1
            self.at('source','plus1_counters',i+1)

    def simple(self):
        c,m,p=self.id,self.mode,self.owner
        if 'Creature' in self.oracle[self.name]['type_line'] and m!='fresh':self.age()
        if c==HEART and m in ('no_forest','foreign_forest'):
            self.emit('require_can_activate','source',value=0);self.state();return
        if m=='tapped':
            self.tap_source();self.emit('require_can_activate','source',value=0);self.state();return
        if m=='fresh':self.emit('require_can_activate','source',value=0);self.state();return
        if m=='mana':
            color=0 if c==BURROWS else 3
            self.action(mode='Produce mana' if c==HEART else None,mana_color=color)
            self.cast('spend',fund=False);self.state();return
        if m in ('wrong_subtype','nonlegendary','self_illegal','foreign_illegal'):
            pool=(1,0,0,0,1,0) if c==BURROWS else (0,0,0,1,0,0) if c==OKINA else ZERO
            self.fund(p,pool)
            target='source' if m=='self_illegal' else 'enemy' if m=='foreign_illegal' else 'wrong'
            self.probe(target,0,1 if c in (BURROWS,OKINA) else -1);self.state();return
        if m=='opponent_turn':
            self.advance();self.emit('require_can_activate','source',value=0);self.state();return
        if m=='after_attackers':
            self.begin(('ally',));self.emit('require_can_activate','source',value=0)
            self.damage(('ally',));self.state();return
        target='enemy' if m=='foreign' else 'ally'
        dp,dt={BURROWS:(2,0),HEART:(1,1),OKINA:(1,1),PANG:(0,2),XUN:(2,0),ANABA:(1,1)}[c]
        pool=(1,0,0,0,1,0) if c==BURROWS else (0,0,0,1,0,0) if c==OKINA else ZERO
        mode='Pump a Goblin' if c==BURROWS else 'Pump a creature' if c==HEART else 'Pump a Legend' if c==OKINA else None
        self.action(target,pool=pool,mode=mode);self.effect(target,dp,dt);self.cleanup()

    def trainee(self):
        m=self.mode
        if m!='fresh':self.age()
        self.counter_source(1 if m=='power_three' else 0 if m=='power_two' else 2)
        if m in ('power_two','power_three','fresh'):
            self.emit('require_can_activate','source',value=0);self.state();return
        target='enemy' if m=='foreign' else 'ally'
        self.action(target);self.effect(target,4,4);self.cleanup()

    def elder(self):
        m=self.mode
        if m!='fresh':self.age()
        if m=='fresh':self.emit('require_can_activate','source',value=0);self.state();return
        if m=='tapped':self.tap_source();self.emit('require_can_activate','source',value=0);self.state();return
        self.action()
        if m=='changed_target':
            self.cast('growth','ally',resolve=False);self.emit('assert_stack',value=2)
            self.resolve();self.move('growth',GRAVE)
            self.entities['ally']['power']+=3;self.entities['ally']['toughness']+=3
        else:self.resolve()
        for ref in ('source','ally'):
            if (self.entities[ref]['power'],self.entities[ref]['toughness'])==(1,1):
                self.entities[ref]['power']+=1;self.entities[ref]['toughness']+=2
        self.state();self.cleanup()

    def delayed(self):
        c,m=self.id,self.mode
        if m=='foreign_illegal':
            self.fund(self.owner,(3,0,0,0,0,0));self.probe('enemy',0);self.state();return
        amount=0 if m=='x_zero' else 3
        self.action('ally',pool=(amount,0,0,0,0,0),x=amount if c==PUFFER else None)
        if m=='source_removed':self.emit('destroy','source');self.emit('refresh');self.move('source',GRAVE)
        self.effect('ally',amount,amount)
        if m=='leaves':self.cast('bounce_spell','ally');self.move('ally',HAND);self.state()
        self.cleanup(grave='ally' if c==CELESTIAL or m!='indestructible' else None)

    def team(self):
        c,m,p,q=self.id,self.mode,self.owner,self.foe
        if c==MASTER:
            if m!='fresh':self.age()
            if m in ('fresh','short_mana'):
                self.fund(p,(0,0,0,1 if m=='short_mana' else 2,0,0));self.emit('require_can_activate','source',value=0);self.state();return
            if m.startswith('bounce'):
                target='enemy' if m=='bounce_foreign' else 'ally'
                self.action(target,pool=(0,0,2,0,0,0),mode='Bounce a creature');self.resolve();self.move(target,HAND);self.state();return
            self.action(pool=(0,0,0,2,0,0),mode='Pump all your creatures');self.resolve()
            for ref in ('source','ally','bystander'):
                self.entities[ref]['power']+=2;self.entities[ref]['toughness']+=2
            self.state();self.cleanup();return
        if m=='mana':
            self.action(mode='Get mana' if p==1 else None,mana_color=0);self.cast('spend',fund=False);self.state();return
        enemy=m in ('enemy_attack','control_hit','prevent_two_hits','prevention_tapped','noncombat')
        if enemy:self.advance()
        if m=='prevention_tapped':self.tap_source()
        if m=='noncombat':
            self.fund(q,(0,0,0,0,1,0));self.emit('choose_player',player=q,value=p)
            self.emit('cast','bolt',value=1);self.pools[q]=list(ZERO);self.observe_mana();self.resolve();self.move('bolt',GRAVE);self.life[p]-=3;self.state();return
        refs=('enemy','enemy_2') if m in ('prevent_two_hits','prevention_tapped') else ('enemy',) if enemy else ('ally',)
        self.begin(refs)
        pumping=m in ('own_attack','enemy_attack')
        if pumping:
            cost=1 if c==WARZONE else 2
            self.action(pool=(cost,0,0,0,0,0),mode='Pump attacking creatures' if c==WARZONE else None)
            self.resolve()
            for ref in refs:self.entities[ref]['power']+=1
            for ref in ('ally','enemy','bystander'):self.at(ref,'power',self.entities[ref]['power'])
        amount=sum(self.entities[r]['power'] for r in refs)
        if c==STAFF and m=='prevent_two_hits':amount-=len(refs)
        self.damage(refs,damage=amount)
        if c==WARZONE and enemy:
            self.cards['source'][1]=q
            self.emit('bind_permanent_copy','source',player=q,value=c);self.at('source','in_play',1)
        self.state();self.cleanup()

    def form_receipt(self,ref,prop,value):
        self.emit('assert_matching_permanents',player=self.cards[ref][1],index=self.rows[ANIMATED]['csvid'],prop=prop,value=value)

    def animate(self,ref):
        self.action(pool=(1,0,0,0,0,0),mode='Animate',ref=ref,taps=False)
        self.resolve();self.cards[ref][0]=ANIMATED;self.entities[ref].update(power=1,toughness=1)
        self.form[ref]=True
        self.at(ref,'power',1);self.at(ref,'toughness',1);self.form_receipt(ref,'artifact',1);self.form_receipt(ref,'color',0)

    def nexus(self):
        m=self.mode
        if m=='mana':
            self.action(mode='Generate mana',mana_color=0);self.cast('spend',fund=False);self.state();return
        if m in ('pump_foreign','wrong_subtype'):
            self.advance();self.emit('play_land','other_nexus',value=1);self.move('other_nexus',FIELD);self.advance()
        else:self.age()
        if m in ('pump_foreign','wrong_subtype'):self.animate('other_nexus')
        else:self.animate('source')
        if m=='wrong_subtype':
            self.fund(self.owner,(1,0,0,0,0,0));self.probe('ally',0,2);self.state();self.cleanup();return
        if m.startswith('pump_'):
            target='other_nexus' if m=='pump_foreign' else 'source'
            self.action(target,pool=(1,0,0,0,0,0),mode='Pump a Blinkmoth');self.resolve()
            self.entities[target]['power']=2;self.entities[target]['toughness']=2
        if m=='flying':
            self.begin(('source',));self.damage(('source',),blocker='enemy',legal=False)
        self.state();self.cleanup()

    def rune(self):
        m,p,q=self.mode,self.owner,self.foe
        enemy=m in ('enemy_attack','not_attacking')
        if enemy:self.advance()
        if m=='tapped':self.tap_source()
        refs=('enemy',) if enemy else ('ally',)
        self.begin(refs)
        if m=='not_attacking':
            self.fund(p,(3,0,0,0,0,0));self.probe('ally',0)
            self.damage(refs);self.state();return
        if m=='tapped':
            self.fund(p,(3,0,0,0,0,0));self.emit('require_can_activate','source',value=0)
            self.damage(refs);self.state();return
        target=refs[0]
        self.action(target,pool=(3,0,0,0,0,0));self.resolve();self.entities[target]['power']+=2
        self.at(target,'power',self.entities[target]['power'])
        block=m in ('victim_exile','no_regenerate','later_death')
        self.emit('begin_blockers')
        if block:self.emit('block','blocker',other=target,value=1)
        self.emit('advance_combat')
        if m=='no_regenerate':
            self.emit('choose_regeneration','blocker')
            if q==0:self.emit('choose_mana_source','regeneration_land')
        self.emit('combat_damage')
        if m=='no_regenerate':self.emit('assert_unused_choices',value=2 if q==0 else 1);self.at('regeneration_land','tapped',0)
        if block:
            if m=='later_death':
                self.move(target,GRAVE);self.move('source',GRAVE);self.at('blocker','damage',5)
            else:
                self.move('blocker',EXILE);self.at(target,'damage',1 if m=='no_regenerate' else 2)
        else:self.life[1-self.active]-=self.entities[target]['power']
        self.emit('end_combat');self.state()
        if m=='later_death':
            # Five damage from the pumped Hill Giant leaves the 7/6 Wurm alive;
            # a later real Bolt kills it while the Rune effect must still exile it.
            self.cast('bolt','blocker');self.move('blocker',EXILE);self.state()
        if m=='target_leaves':
            self.cast('bounce_spell',target);self.move(target,HAND);self.move('source',GRAVE);self.state()
        self.cleanup()

    def run(self):
        self.start()
        if self.id in (TRAINEE,ELDER,NEXUS,RUNE):
            {TRAINEE:self.trainee,ELDER:self.elder,NEXUS:self.nexus,RUNE:self.rune}[self.id]()
        elif self.id in (CELESTIAL,PUFFER):self.delayed()
        elif self.id in (MASTER,STAFF,WARZONE):self.team()
        else:self.simple()

ZONES = ('hand','battlefield','library','graveyard','exile')
ZONE_OPS = {'assert_zone','assert_zone_multiplicity','assert_zone_card'}
INDEXED = {'probe_activation_target','assert_zone_multiplicity','assert_matching_permanents','bind_permanent_copy','assert_zone_card'}
SEATED = ZONE_OPS | INDEXED | {
    'set_mana','assert_mana','assert_life','set_life','assert_energy','turn','untap_step','upkeep_step','choose_trigger_source',
    'choose_x','choose_color','choose_regeneration','choose_priority','choose_optional_zone','choose_trigger','choose_done_target','choose_cancel_target','choose_target','choose_player','choose_dialog','choose_zone_card','choose_number','discard_policy','assert_shuffle_count',
}
VALUED = ZONE_OPS | INDEXED | {
    'set_mana','assert_mana','assert_life','set_life','assert_energy','turn','assert_stack','assert_card','assert_unused_choices','cast',
    'set_life','assert_energy','choose_x','choose_color','choose_regeneration','choose_trigger','choose_optional_zone','present_ai_dialogs','can_target_creature','require_can_activate','require_activation_mode','probe_activation_target','can_activate','activate','attack','block','can_finish_attackers','play_land','choose_player','choose_dialog',
    'choose_zone_card','choose_number','discard_policy','assert_discard_choices','assert_shuffle_count','can_cast',
}


def operation(row):
    op,ref,other,prop,player,value,zone,index,color = row
    step = dict(op=op)
    if ref:
        step['ref'] = ref
    if other:
        step['other'] = other
    if prop:
        step['mode_label' if op=='choose_activation_mode' else 'counter_kind' if op=='assert_counter' else 'property'] = prop
    if op=='choose_activation_mode':
        step.update(player=player,fallback_color=color,allow_auto_nonmana=bool(value))
    if op=='assert_counter':step['value']=value
    if op in SEATED:
        step['player'] = player
    if op in VALUED:
        step['value'] = value
    if op in ZONE_OPS:
        step['zone'] = ZONES[zone]
    if op in INDEXED:
        step['index'] = index
    if op in ('set_mana','assert_mana'):
        step['color'] = color
    return step


@lru_cache(maxsize=1)
def profiles():
    return json.loads(PROFILE.read_bytes())


def exact(actual,pinned):
    return json.dumps(actual,sort_keys=True,ensure_ascii=False)==json.dumps(pinned,sort_keys=True,ensure_ascii=False)


def classify(record,csvid):
    pin = profiles()['sources'].get(record.get('name'))
    if (not pin or not exact(record,pin['oracle']) or csvid not in ALL_MODES
            or pin['registry']['csvid']!=csvid or record.get('layout')!='normal'
            or record.get('selected_face') or record.get('card_faces')):
        raise ValueError('whole pinned normal tap-cost pump primary required')
    return dict(csvid=csvid,mana_cost=record['mana_cost'])


def variants(shape):
    csvid = shape['csvid']
    return [f'{mode}_{seat}' for mode in ALL_MODES[csvid]
            for seat in ((0,) if (csvid,mode) in HUMAN_ONLY else (0,1))]


def validate_variants(shape,selected):
    if (type(selected) is not list or not selected or any(type(mode) is not str for mode in selected)
            or len(set(selected))!=len(selected) or set(selected)-set(variants(shape))):
        raise ValueError('distinct supported tap-cost pump variants required')


def spec(declaration,record):
    pin = profiles()['sources'].get(record.get('name'))
    if not pin:
        raise ValueError('pinned tap-cost pump primary required')
    shape = classify(record,pin['registry']['csvid'])
    if (declaration.get('family')!=FAMILY or type(declaration.get('version')) is not int
            or declaration['version']!=2 or declaration.get('oracle_text')!=record['oracle_text']
            or not exact(declaration.get('params'),shape)):
        raise ValueError('exact declared tap-cost pump parameters required')
    validate_variants(shape,declaration.get('variants'))
    return dict(shape,family=FAMILY)


def validate_witnesses(oracle,rows):
    pinned = profiles()
    if (set(pinned)!={'sources','witnesses'} or set(pinned['witnesses'])!=WITNESSES
            or {pin['registry']['csvid'] for pin in pinned['sources'].values()}!=ALL_MODES.keys()):
        raise ValueError('complete tap-cost pump source and witness pins required')
    generated = VIRTUAL
    for group,entries in pinned.items():
        for name,pin in entries.items():
            record,row = oracle.get(name),rows.get(name,{})
            if not exact(record,pin['oracle']) or not exact(row,pin['registry']):
                raise ValueError('tap-cost pump source or witness changed: '+name)
            if group=='sources':
                if row.get('kind')!='card' or row.get('handler') in (None,'0','NULL','card_dummy'):
                    raise ValueError('implemented tap-cost pump primary required')
                classify(record,row['csvid'])
            elif name in generated:
                if record is not None or row['csvid']!=VIRTUAL[name]:
                    raise ValueError('exact token identity required: '+name)
            elif record is None or record['layout']!='normal' or row['kind']!='card':
                raise ValueError('normal typed tap-cost pump witness required: '+name)


def expand(name,csvid,declaration,shape,selected,rows,oracle):
    if rows[name]['csvid']!=csvid or shape['csvid']!=csvid:
        raise ValueError('exact registered tap-cost pump source required')
    validate_variants(shape,selected)
    validate_witnesses(oracle,rows)
    result = []
    names = {rows[n]['csvid']:n for n in WITNESSES|{name}}
    for variant in selected:
        mode,seat = variant.rsplit('_',1)
        primary = rows[name]
        board = (FollowBoard if csvid in FOLLOW_MODES else Board)(primary,mode,int(seat),rows,oracle)
        board.run()
        setup = [dict(name=names[cid],ref=ref,player=player,zone=ZONES[zone],**({'state':['opponent_owned']} if flags==16 else {}))
                 for ref,player,zone,cid,flags in board.setup]
        result.append(dict(name=label(csvid,mode,seat),card=name,fixture='empty_main',seed=SEED,
                           setup=setup,steps=[operation(step) for step in board.steps],
                           _recipe=dict(family=FAMILY,version=2,variant=variant,params=declaration['params'],
                                        oracle_text=declaration['oracle_text'],untested_components=GAPS.get(csvid,[]))))
    return result
