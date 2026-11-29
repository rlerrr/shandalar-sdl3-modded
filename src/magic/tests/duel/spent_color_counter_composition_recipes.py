"""Paid spent-color counters and actual artifact/creature effects."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import copy,json
from inspired_untap_reward_composition_recipes import Board as PaidBoard
from recipes import cost_from_oracle
FAMILY='spent_color_counter_composition';PREFIX='SpentColorCounterCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
EXPLOSIVES,BRACERS,PRISM,MANTA=7046,7096,7099,7122
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
MODES={EXPLOSIVES:('detonate_two',),BRACERS:('equip_four',),PRISM:('mana_green',),MANTA:('flying_reach',)}
CONTROL=[(EXPLOSIVES,'detonate_two',0),(BRACERS,'equip_four',1),(PRISM,'mana_green',0),(MANTA,'flying_reach',1)]
WITNESSES={'Island','Grizzly Bears','Hill Giant','Giant Spider','Darksteel Relic','Darksteel Myr','Mind Stone','Seal of Cleansing','Forest','Fog','Counterspell','Unsummon','Disperse','Shock','Dark Ritual','Silence'}
GAPS={c:[
 'Actual colors spent on legal own-main casts, not printed card color, total mana or injected mana_paid/counters. Clear both fixture pools; real Human X/mana selectors only, exact payment and actual after-entry counters. Zero/hand observer sentinel is not a rules result.',
 'Independent casting/entry replacement priority, arbitrary reducers/additional costs, free/foreign-grant casts and multiplayer remain explicit original drafts. No fabricated callbacks, source-ready flags, tokens, counters or history. AI policy choices are not knowns.',
 'Sunburst active USE_MANA_PAID_FOR_SUNBURST uses num_colors_paid, not inactive combination DIALOG. Current direct counters are readonly after real entry. Raw pending-hand includes stack source and is not separately observed here.'
 ]for c in MODES}
GAPS[EXPLOSIVES]+=['Actual X, charge count and2+sacrifice board destruction with exact nonland/MV/indestructible predicates; no inferred legitimate counter/refund from an absent pending object. Native source does its own X charge; source-only cost leads require actual capture.']
GAPS[BRACERS]+=['Actual Artifact Equipment and paid2 equip to legal own creature; exact current charge-derived host PT and source/host identity. Raw attachment coordinate getter absent; real target/payment and host-specific effects remain receipts.']
GAPS[PRISM]+=['Remove one real charge for actual chosen colored mana, without tapping; observe exact pool then actually spend the produced mana. Any color excludes C. Unsupported direct AI chosen-color paths, if no actual selector is offered, must be held rather than strategy known.']
GAPS[MANTA]+=['Actual0/0 Artifact Creature with permanent plus1 Sunburst and Flying. Real aging, ground/Reach blocks and complete damage/death; direct Fish alias absent and untested. No same-handler Myr identity substitution.']
def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    p=profiles()['sources'].get(r.get('name'))
    if not p or c not in MODES or p['registry']['csvid']!=c or not exact(p['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('exact whole normal spent-color source required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],mechanism='actual_colors_spent_entry_counters')
def variants(s):return [f'{m}_{p}'for m in MODES[s['csvid']]for p in (0,1)]
def spec(d,r):
    p=profiles()['sources'].get(r.get('name'));s=classify(r,p['registry']['csvid'])if p else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact spent-color declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses'}or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid']for x in p['sources'].values()}!=set(MODES):raise ValueError('exact pilot records required')
    for group in p.values():
        for n,x in group.items():
            if not exact(x['oracle'],oracle.get(n))or not exact(x['registry'],rows.get(n)):raise ValueError('whole source/witness changed: '+n)
            if n in p['sources']:classify(oracle[n],rows[n]['csvid'])

class Board(PaidBoard):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene=self.mode;self.count=0;self.host=None;self.ended=False
        self.add('ally','Grizzly Bears',p);self.add('enemy','Giant Spider'if self.mode=='flying_reach'else 'Hill Giant',q)
        if c==EXPLOSIVES:
            self.add('bear_foe','Grizzly Bears',q);self.add('stone','Mind Stone',p);self.add('seal','Seal of Cleansing',q);self.add('land','Forest',p);self.add('zero','Darksteel Relic',q);self.add('indestructible','Darksteel Myr',q)
        if c==PRISM:self.add('spend','Fog',p,HAND)
        for e in self.entities.values():
            e['damage']=0 if 'power'in e else e.get('damage',0)
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def source_pool(self):
        if self.id in (EXPLOSIVES,PRISM):return (0,1,1,0,0,0)
        if self.id==BRACERS:return (0,1,1,1,1,0)
        return (0,1,1,1,1,1)
    def stats(self,r):
        a,b=self.base[r];extra=self.count if r=='source'and self.id==MANTA or r==self.host and self.cards['source'][2]==FIELD else 0
        return a+extra,b+extra
    def state(self):
        self.emit('assert_stack',value=0);self.observe_mana();names=sorted({n for n,p,z in self.cards.values()})
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p])
            for z in range(5):
                counts=Counter(n for n,s,where in self.cards.values()if s==p and where==z);self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
        for r,e in self.entities.items():
            if self.cards[r][2]!=FIELD:continue
            self.at(r,'in_play',1)
            if 'power'in e:a,b=self.stats(r);self.at(r,'power',a);self.at(r,'toughness',b)
            for prop in ('tapped','sick','damage'):
                if prop in e:self.at(r,prop,e[prop])
        if self.cards['source'][2]==FIELD:self.emit('assert_counter','source',counter_kind='plus1'if self.id==MANTA else 'charge',value=self.count)
    def start(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        pool=self.source_pool();self.fund(self.owner,pool)
        if self.id==EXPLOSIVES:self.emit('choose_x',player=self.owner,value=sum(pool))
        if self.owner==0 and self.id!=EXPLOSIVES:
            for color in range(1,6):
                for _ in range(pool[color]):self.emit('choose_mana',player=0,color=color)
        self.emit('cast','source',value=1);self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1)
        self.resolve();self.move('source',FIELD);self.count=sum(n>0 for n in pool[1:])
        if self.id==MANTA:self.entities['source']['sick']=1
        self.state()
    def detonate(self):
        self.fund(self.owner,(2,0,0,0,0,0));self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.pools[self.owner]=list(ZERO);self.move('source',GRAVE)
        self.observe_mana();self.emit('assert_stack',value=1);self.resolve()
        for r,(n,p,z)in self.cards.items():
            if z==FIELD and 'Land'not in self.oracle[n]['type_line']and self.oracle[n]['cmc']==self.count and n not in ('Darksteel Relic','Darksteel Myr'):self.move(r,GRAVE)
        self.state()
    def equip(self):
        self.fund(self.owner,(2,0,0,0,0,0));self.emit('require_can_activate','source',value=1);self.emit('choose_target','ally',player=self.owner);self.emit('activate','source',value=1)
        self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.host='ally';self.state()
    def prism(self):
        self.emit('require_can_activate','source',value=1);self.emit('choose_color',player=self.owner,value=3);self.emit('activate','source',value=1)
        self.count-=1;self.pools[self.owner][3]+=1;self.emit('assert_stack',value=0);self.state()
        self.emit('cast','spend',value=1);self.pools[self.owner][3]-=1;self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.move('spend',GRAVE);self.state()
    def next_turn(self,*,reward=False):
        assert not reward;self.fund(0,ZERO);self.fund(1,ZERO);self.advance();self.emit('untap_step',player=self.active)
        for r,(n,p,z)in self.cards.items():
            if z==FIELD:
                self.entities[r]['damage']=0
                if p==self.active:self.entities[r]['tapped']=0
        self.emit('turn',player=self.active,value=0);self.resolve();self.state()
    def combat(self):
        self.mature();self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block','enemy',other='source',value=1)
        self.emit('advance_combat');self.resolve();self.at('source','blocked',1);self.emit('combat_damage')
        self.entities['source']['damage']=2;self.move('enemy',GRAVE);self.emit('refresh');self.state();self.emit('end_combat');self.resolve();self.state()
    def run(self):
        self.start()
        if self.id==EXPLOSIVES:self.detonate()
        elif self.id==BRACERS:self.equip()
        elif self.id==PRISM:self.prism()
        else:self.combat()
        self.emit('assert_unused_choices',value=0)
CONTROL_MODE={c:mode for c,mode,p in CONTROL}
MODES.update({
 EXPLOSIVES:('detonate_two','x_zero','one_color','three_colors','five_colors','repeated','detonate_zero','detonate_three','countered','replay'),
 BRACERS:('equip_four','one_color','two_colors','colorless','reequip','host_leaves','source_leaves','countered','cleanup','replay'),
 PRISM:('mana_green','one_color','colorless','mana_black','mana_blue','mana_red','mana_white','exhaust','zero_charge','countered','replay'),
 MANTA:('flying_reach','one_color','two_colors','five_colors','repeated','colorless','flying_ground','cleanup','countered','recast','replay','short_fee')})

class MatrixBoard(Board):
    def build(self):
        super().build();self.scene=CONTROL_MODE[self.id]if self.mode=='replay'else self.mode;c,p,q=self.id,self.owner,self.foe;m=self.scene;self.second_cast=False
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        if m in ('host_leaves','recast'):self.add('return','Unsummon',p,HAND)
        if m=='source_leaves':self.add('return','Disperse',p,HAND)
        if c==PRISM:
            n=dict(mana_black='Dark Ritual',mana_blue='Unsummon',mana_red='Shock',mana_white='Silence').get(m,'Fog')
            if n!='Fog':self.rename('spend',n)
        if c==MANTA and m=='flying_reach'and self.cards['enemy'][0]!='Giant Spider':self.rename('enemy','Giant Spider')
        if c==MANTA and m=='flying_ground':self.rename('enemy','Hill Giant')
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def source_pool(self):
        c,m=self.id,self.scene
        if self.second_cast:return (0,5,0,0,0,0)
        if c==EXPLOSIVES:
            if m in ('x_zero','detonate_zero'):return ZERO
            if m in ('one_color','repeated'):return (0,2,0,0,0,0)
            if m in ('three_colors','detonate_three'):return (0,1,1,1,0,0)
            if m=='five_colors':return (0,1,1,1,1,1)
        if c==BRACERS:
            if m=='one_color':return (0,4,0,0,0,0)
            if m=='two_colors':return (0,2,2,0,0,0)
            if m=='colorless':return (4,0,0,0,0,0)
        if c==PRISM:
            if m=='one_color':return (0,2,0,0,0,0)
            if m in ('colorless','zero_charge'):return (2,0,0,0,0,0)
        if c==MANTA:
            if m in ('one_color','repeated'):return (0,5,0,0,0,0)
            if m=='two_colors':return (0,3,2,0,0,0)
            if m=='colorless':return (5,0,0,0,0,0)
        return super().source_pool()
    def start(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.scene=='short_fee':self.fund(self.owner,(4,0,0,0,0,0));self.emit('cast','source',value=0);self.state();return False
        pool=self.source_pool();self.fund(self.owner,pool)
        if self.id==EXPLOSIVES:self.emit('choose_x',player=self.owner,value=sum(pool))
        if self.owner==0 and self.id!=EXPLOSIVES:
            for color in range(1,6):
                for _ in range(pool[color]):self.emit('choose_mana',player=0,color=color)
        self.emit('cast','source',value=1);self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1)
        if self.scene=='countered':
            self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('counter',GRAVE);self.move('source',GRAVE);self.state();return False
        self.resolve();self.move('source',FIELD);self.count=sum(n>0 for n in pool[1:]);self.entities['source'].update(tapped=0,damage=0)
        if self.id==MANTA:
            self.entities['source']['sick']=1
            if self.count==0:self.move('source',GRAVE)
        self.state();return True
    def support(self,target):
        self.cast_start('return',target);self.resolve();self.move('return',GRAVE);self.move(target,HAND)
        if target=='source':self.count=0;self.host=None
        if target==self.host:self.host=None
        self.emit('bind_hand',target,player=self.owners[target],value=self.rows[self.cards[target][0]]['csvid']);self.at(target,'in_hand',1);self.state()
    def equip_to(self,target):
        self.fund(self.owner,(2,0,0,0,0,0));self.emit('require_can_activate','source',value=1);self.emit('choose_target',target,player=self.owner);self.emit('activate','source',value=1)
        self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.host=target;self.state()
    def produce(self,color):
        self.emit('require_can_activate','source',value=1);self.emit('choose_color',player=self.owner,value=color);self.emit('activate','source',value=1);self.count-=1;self.pools[self.owner][color]+=1;self.emit('assert_stack',value=0);self.state()
    def spend(self,color):
        n=self.cards['spend'][0]
        if n=='Unsummon':self.emit('choose_target','ally',player=self.owner)
        if n=='Shock':self.emit('choose_player',player=self.owner,value=self.foe)
        self.emit('cast','spend',value=1);self.pools[self.owner][color]-=1;self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.move('spend',GRAVE)
        if n=='Dark Ritual':self.pools[self.owner][1]+=3
        elif n=='Shock':self.life[self.foe]-=2
        elif n=='Unsummon':self.move('ally',HAND);self.emit('bind_hand','ally',player=self.owner,value=self.rows['Grizzly Bears']['csvid']);self.at('ally','in_hand',1)
        self.state()
    def clean(self):
        self.emit('cleanup');self.emit('refresh');self.ended=True
        for e in self.entities.values():
            if 'damage'in e:e['damage']=0
        self.state()
    def fly(self):
        self.mature();self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');allowed=self.scene=='flying_reach';self.emit('block','enemy',other='source',value=int(allowed));self.emit('advance_combat');self.resolve();self.at('source','blocked',int(allowed));self.emit('combat_damage')
        if allowed:self.entities['source']['damage']=2;self.move('enemy',GRAVE)
        else:self.life[self.foe]-=self.count
        self.emit('refresh');self.state();self.emit('end_combat');self.resolve();self.state()
    def scenario(self):
        c,m=self.id,self.scene
        if c==EXPLOSIVES:
            if m.startswith('detonate_'):self.detonate()
        elif c==BRACERS:
            self.equip_to('ally')
            if m=='reequip':
                # A second own creature is used; never equip an opposing target.
                self.equip_to('second_host')
            elif m=='host_leaves':self.support('ally')
            elif m=='source_leaves':self.support('source')
            elif m=='cleanup':self.clean()
        elif c==PRISM:
            if m=='exhaust':self.produce(3);self.produce(3);self.emit('require_can_activate','source',value=0);self.state()
            elif m in ('colorless','zero_charge'):self.emit('require_can_activate','source',value=0);self.state()
            elif m.startswith('mana_'):color=dict(mana_black=1,mana_blue=2,mana_green=3,mana_red=4,mana_white=5)[m];self.produce(color);self.spend(color)
        elif c==MANTA:
            if m.startswith('flying_'):self.fly()
            elif m=='cleanup':self.clean()
            elif m=='recast':self.support('source');self.second_cast=True;self.start()
    def run(self):
        if self.id==BRACERS and self.scene=='reequip':
            self.add('second_host','Hill Giant',self.owner);self.entities['second_host']['damage']=0;self.base['second_host']=(3,3)
        if not self.start():self.emit('assert_unused_choices',value=0);return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        self.scenario();self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)


MYR,ELF,STALWART,WANDERER=7134,15443,15459,15490
FOLLOWERS=(MYR,ELF,STALWART,WANDERER)
FOLLOWER_CONTROL=[(MYR,'ground_block',0),(ELF,'flying_reach',0),(STALWART,'three_colors',1),(WANDERER,'trample',1)]
CONTROL_MODE.update({c:m for c,m,p in FOLLOWER_CONTROL})
MODES.update({
 MYR:('ground_block','one_color','two_colors','three_colors','repeated','colorless','cleanup','countered','recast','replay','short_fee'),
 ELF:('flying_ground','flying_reach','x_zero','three_colors','five_colors','repeated','generic_colorless','cleanup','countered','recast','replay','short_fee'),
 STALWART:('one_color','two_colors','three_colors','generic_colorless','ground_block','cleanup','countered','recast','replay','short_fee'),
 WANDERER:('one_color','two_colors','three_colors','four_colors','generic_colorless','trample','vigilance','cleanup','countered','recast','replay','short_fee')})
for c in FOLLOWERS:
    GAPS[c]=[
     'Whole independently pinned physical creature and printed keyword/base stats. Actual paid legal own-main cast, distinct colors spent and readonly after-entry plus1 counters; no mana_paid, X, counter or creature-ready setter.',
     'Both actual seats and real cleanup/aging/return/recast/counterspell. Independent entry/counter trigger priority, arbitrary cost reducers, free/nonhand casts and multiplayer remain original unexecuted drafts; no AI no-action or unavailable raw observer known.',
     'Direct Myr/Elf/Scout/Ally/Elemental subtype aliases are not separately asserted; whole Oracle and native registry remain pinned. Printed Flying/Vigilance/Trample use actual aged combat, exact legal blocks and surviving damage/player loss.']
GAPS[MYR]+=['Suntouched Myr shares Manta callback but has no Flying; actual ground blocker is legal. All-C paid3 enters0/0 and dies; same-color3 yields only one permanent counter.']
GAPS[ELF]+=['Real XGU with fixed G/U paid and typed actual X; native scripted-X payment auto-spends remaining pool, without unoffered generic clicks. X0 gives two colors/counters; colored or C generic remainder distinguishes distinct colors from total.']
GAPS[STALWART]+=['Printed0/1 with2G; G alone, C generic and additional distinct colors yield1/2/3 counters. Actual3/4 versus3/3 combat survives with3 damage.']
GAPS[WANDERER]+=['Printed2/2 with3G; Vigilance leaves actual attacker untapped, Trample gives independently checked blocked damage and player spill. Default ordinary native assignment is observed; arbitrary player-selected overassignment/allocation is not independently controlled.']

class FollowerBoard(MatrixBoard):
    def build(self):
        super().build()
        if self.scene=='flying_reach':self.rename('enemy','Giant Spider')
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.real_pip_providers=self.id==ELF and self.scene!='short_fee' and sum(self.source_pool())>2
        if self.real_pip_providers:
            self.add('fixed_blue','Island',self.owner);self.add('fixed_green','Forest',self.owner)
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        a,b=self.base[r];extra=self.count if r=='source'else 0
        return a+extra,b+extra
    def state(self):
        self.emit('assert_stack',value=0);self.observe_mana();names=sorted({n for n,p,z in self.cards.values()})
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p])
            for z in range(5):
                counts=Counter(n for n,s,where in self.cards.values()if s==p and where==z);self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
        for r,e in self.entities.items():
            if self.cards[r][2]!=FIELD:continue
            self.at(r,'in_play',1)
            if 'power'in e:a,b=self.stats(r);self.at(r,'power',a);self.at(r,'toughness',b)
            for prop in ('tapped','sick','damage'):
                if prop in e:self.at(r,prop,e[prop])
        if self.cards['source'][2]==FIELD:self.emit('assert_counter','source',counter_kind='plus1',value=self.count)
    def source_pool(self):
        c,m=self.id,self.scene
        if self.second_cast:
            return {MYR:(0,3,0,0,0,0),ELF:(0,0,1,1,0,0),STALWART:(0,0,0,3,0,0),WANDERER:(0,0,0,4,0,0)}[c]
        if c==MYR:
            if m=='colorless':return (3,0,0,0,0,0)
            if m in ('one_color','repeated'):return (0,3,0,0,0,0)
            if m=='two_colors':return (0,2,1,0,0,0)
            return (0,1,1,1,0,0)
        if c==ELF:
            if m=='x_zero':return (0,0,1,1,0,0)
            if m=='three_colors':return (0,1,1,1,0,0)
            if m=='repeated':return (0,0,1,4,0,0)
            if m=='generic_colorless':return (3,0,1,1,0,0)
            return (0,1,1,1,1,1)
        if c==STALWART:
            if m=='one_color':return (0,0,0,3,0,0)
            if m=='two_colors':return (0,0,1,2,0,0)
            if m=='generic_colorless':return (2,0,0,1,0,0)
            return (0,1,1,1,0,0)
        if m=='one_color':return (0,0,0,4,0,0)
        if m=='two_colors':return (0,0,1,3,0,0)
        if m=='three_colors':return (0,1,1,2,0,0)
        if m=='generic_colorless':return (3,0,0,1,0,0)
        return (0,1,1,1,1,0)
    def start(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.scene=='short_fee':
            pool={MYR:(2,0,0,0,0,0),ELF:(0,0,0,1,0,0),STALWART:(2,0,0,0,0,0),WANDERER:(3,0,0,0,0,0)}[self.id]
            self.fund(self.owner,pool);self.emit('cast','source',value=0);self.state();return False
        pool=self.source_pool();actual_pool=list(pool)
        if self.real_pip_providers and not self.second_cast:actual_pool[2]-=1;actual_pool[3]-=1
        self.fund(self.owner,actual_pool)
        if self.id==ELF:
            self.emit('choose_x',player=self.owner,value=sum(pool)-2)
            if self.real_pip_providers and not self.second_cast and self.owner==0:
                self.emit('choose_mana_source','fixed_blue');self.emit('choose_mana_source','fixed_green')
        elif self.owner==0:
            fixed=cost_from_oracle(self.oracle[self.name])
            for color in range(1,6):
                for _ in range(pool[color]-fixed[color]):self.emit('choose_mana',player=0,color=color)
        self.emit('cast','source',value=1);self.pools[self.owner]=list(ZERO)
        if self.real_pip_providers and not self.second_cast:
            self.entities['fixed_blue']['tapped']=1;self.entities['fixed_green']['tapped']=1
        self.observe_mana();self.emit('assert_stack',value=1)
        if self.scene=='countered':
            self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('counter',GRAVE);self.move('source',GRAVE);self.state();return False
        self.resolve();self.move('source',FIELD);self.count=sum(n>0 for n in pool[1:]);self.entities['source'].update(tapped=0,damage=0,sick=1)
        if self.stats('source')[1]<=0:self.move('source',GRAVE)
        self.state();return True
    def creature_combat(self):
        self.mature();self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=int(self.id!=WANDERER)
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        allowed=self.scene not in ('flying_ground','vigilance')
        if self.scene!='vigilance':self.emit('block','enemy',other='source',value=int(allowed))
        self.emit('advance_combat');self.resolve();self.at('source','blocked',int(allowed));self.state();self.emit('combat_damage')
        power,toughness=self.stats('source')
        if allowed:
            ep,et=self.stats('enemy');self.entities['source']['damage']=ep
            if power>=et:self.move('enemy',GRAVE)
            else:self.entities['enemy']['damage']=power
            if ep>=toughness:self.move('source',GRAVE)
            if self.id==WANDERER:self.life[self.foe]-=max(0,power-et)
        else:self.life[self.foe]-=power
        self.emit('refresh');self.state();self.emit('end_combat');self.resolve();self.state()
    def scenario(self):
        if self.scene in ('ground_block','flying_ground','flying_reach','trample','vigilance'):self.creature_combat()
        elif self.scene=='cleanup':self.clean()
        elif self.scene=='recast':self.support('source');self.second_cast=True;self.start()


def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={x['csvid']:n for n,x in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=(FollowerBoard if cid in FOLLOWERS else Board if mode==CONTROL_MODE[cid] else MatrixBoard)(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=919,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,
            _recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out
