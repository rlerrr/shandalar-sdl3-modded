"""Whole pinned Bloodthirst/Renown via real paid damage and combat history."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from inspired_untap_reward_composition_recipes import Board as PaidBoard
FAMILY='combat_damage_counter_history_riders';PREFIX='CombatDamageCounterHistoryRidersRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
LORD,CROC,WOOD,SKULK,GOBLIN,RELIC,WARDENS=11784,11825,8105,8132,15139,15207,15244
WURM=8022
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
MODES={LORD:('vampire_grant',),CROC:('bloodthirst',),WOOD:('bloodthirst_x',),SKULK:('bloodthirst',),GOBLIN:('renown',),RELIC:('equipment_search',),WARDENS:('renown_draw',)}
CONTROL=[(LORD,'vampire_grant',0),(CROC,'bloodthirst',1),(WOOD,'bloodthirst_x',0),(SKULK,'bloodthirst',1),(GOBLIN,'renown',0),(RELIC,'equipment_search',0),(WARDENS,'renown_draw',1)]
WITNESSES={'Shock','Child of Night','Bonesplitter','Forest','Island','Mountain','Mind Stone'}
GAPS={c:[
 'Whole pinned normal physical primary; actual paid legal own-main casts and settled real damage/completed combat, not injected traps/history, renowned flags or counters. Readonly plus1 only after actual entry.',
 'Previous-turn history requires real advance_scheduled_turn; no lightweight stale-summary inference. Exact first-combat-player hit, permanent counter, repeat/recast and printed riders are the full planned model, not synthetic callbacks.',
 'Independent trigger-priority/counterability, simultaneous Renown ordering, terminal exits and multiplayer remain explicit original drafts. Direct renowned flag observer is absent; actual counters/repeat/rider behavior are evidence. Optional AI decline/no-action is never a known.'
 ]for c in MODES}
GAPS[LORD]+=['Printed3/3 Vampire with Bloodthirst3/Flying and actual cast-Vampire grant. Native subtype/cast paths, source-before-spell and real counters are independent of injected grant or printed color.']
GAPS[CROC]+=['Independent2/2 Crocodile alias has Bloodthirst1 and native Islandwalk; do not substitute Vampire identity or omit actual basic/nonbasic defending Island scope.']
GAPS[WOOD]+=['Printed3/3 cannot be countered, BloodthirstX equals actual opponent damage and protection from instants. Direct illegal-target injection is held; real paid Counterspell and nontargeted instant/sorcery damage are planned independent witnesses.']
GAPS[SKULK]+=['Printed1/1 Bloodthirst1 with strictly lower-power block restriction; actual lower/equal/higher blocker contrast, not an AI strategic no-block or toughness comparison.']
GAPS[GOBLIN]+=['Renown1 is actual first combat-player damage; renowned-only Menace uses complete real one/two-blocker declaration, repeat hit/cleanup/reentry. No renowned setter or category proxy.']
GAPS[RELIC]+=['Actual Renown1 optional Equipment search/physical hand/reveal/shuffle. Human accepted/declined/fail-to-find and actual offered legal equipment; no unoffered filter sentinel/notice ACK/forced AI policy known.']
GAPS[WARDENS]+=['Renown2 plus actual mandatory draw when any own creature becomes renowned; exact source/other/foe scope and library/hand identities. Rebind physical references after actual draw if reused.']
def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if not pin or c not in MODES or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('exact whole normal combat-history primary required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],mechanism='actual_damage_history_and_first_combat_hit_counters')
def variants(s):return [f'{m}_{p}'for m in MODES[s['csvid']]for p in (0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses'}or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid']for x in p['sources'].values()}!=set(MODES):raise ValueError('exact pilot source/witness scope required')
    for group in p.values():
        for n,x in group.items():
            if not exact(x['oracle'],oracle.get(n))or not exact(x['registry'],rows.get(n)):raise ValueError('whole pin changed: '+n)
            if n in p['sources']:classify(oracle[n],rows[n]['csvid'])
class Board(PaidBoard):
    def build(self):
        self.counters={};self.shuffles=[0,0];self.deck=[];self.renowned=False
        if self.id in (LORD,CROC,WOOD,SKULK,WURM):self.add('hit','Shock',self.owner,HAND)
        if self.id==LORD:self.add('vampire','Child of Night',self.owner,HAND)
        names=['Bonesplitter','Forest','Mind Stone']if self.id==RELIC else ['Forest','Island','Mountain']if self.id==WARDENS else []
        for i,n in enumerate(names):r='deck'+str(i);self.add(r,n,self.owner,LIBRARY);self.deck.append(r)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):a,b=self.base[r];n=self.counters.get(r,0);return a+n,b+n
    def state(self):
        self.emit('assert_stack',value=0);self.observe_mana();names=sorted({n for n,p,z in self.cards.values()})
        for p in (0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.emit('assert_shuffle_count',player=p,value=self.shuffles[p])
            for z in range(5):
                counts=Counter(n for n,s,where in self.cards.values()if s==p and where==z);self.emit('assert_zone',player=p,zone=z,value=counts.total())
                for n in names:self.emit('assert_zone_multiplicity',player=p,zone=z,index=self.rows[n]['csvid'],value=counts[n])
        for r,e in self.entities.items():
            if self.cards[r][2]!=FIELD:continue
            self.at(r,'in_play',1)
            if 'power'in e:a,b=self.stats(r);self.at(r,'power',a);self.at(r,'toughness',b)
            for prop in ('tapped','sick','damage'):
                if prop in e:self.at(r,prop,e[prop])
            if r in ('source','vampire'):self.emit('assert_counter',r,counter_kind='plus1',value=self.counters.get(r,0))
        if self.deck and self.shuffles[self.owner]==0:
            live=[r for r in self.deck if self.cards[r][2]==LIBRARY]
            for i,r in enumerate(live):self.emit('assert_zone_card',player=self.owner,zone=LIBRARY,index=i,value=self.rows[self.cards[r][0]]['csvid'])
    def paid_hit(self):
        self.cast_start('hit',self.foe);self.resolve();self.move('hit',GRAVE);self.life[self.foe]-=2;self.state()
    def play(self,r='source'):
        self.cast_start(r);self.resolve();self.move(r,FIELD);self.entities[r]['sick']=1
        if r=='vampire':self.counters[r]=3
        else:self.counters[r]={LORD:3,CROC:1,WOOD:2,SKULK:1,WURM:1}.get(self.id,0)
        self.state()
    def next_turn(self,*,reward=False):
        assert not reward;self.fund(0,ZERO);self.fund(1,ZERO);self.emit('advance_scheduled_turn',value=1-self.active);self.active=1-self.active
        for r,(n,p,z)in self.cards.items():
            if z==FIELD:
                if 'damage'in self.entities[r]:self.entities[r]['damage']=0
                if p==self.active:
                    self.entities[r]['tapped']=0
                    if 'sick'in self.entities[r]:self.entities[r]['sick']=0
        self.emit('untap_step',player=self.active);self.emit('turn',player=self.active,value=0);self.resolve();self.state()
    def hit_combat(self):
        self.mature();power=self.stats('source')[0];self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.resolve();self.at('source','blocked',0)
        if self.id==RELIC:
            if self.owner==0:self.emit('choose_trigger','source',value=0)
            self.emit('choose_zone_card',player=self.owner,value=self.rows['Bonesplitter']['csvid'])
        self.emit('combat_damage');self.life[self.foe]-=power;self.counters['source']={GOBLIN:1,RELIC:1,WARDENS:2}[self.id];self.renowned=True
        if self.id==RELIC:self.move('deck0',HAND);self.shuffles[self.owner]+=1
        if self.id==WARDENS:self.move('deck0',HAND)
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.id in (LORD,CROC,WOOD,SKULK,WURM):self.paid_hit()
        self.play()
        if self.id==LORD:self.play('vampire')
        elif self.id in (GOBLIN,RELIC,WARDENS):self.hit_combat()
        self.emit('assert_unused_choices',value=0)
DEFAULT={c:m for c,m,p in CONTROL}
MODES.update({
 LORD:('vampire_grant','no_damage','own_damage','prior_turn','nonvampire','enemy_vampire','source_leaves','flying_ground','flying_reach','cleanup','replay','short_fee','countered'),
 CROC:('bloodthirst','no_damage','own_damage','prior_turn','island_basic','island_nonbasic','no_island','own_island','cleanup','recast','replay','short_fee','countered'),
 WOOD:('bloodthirst_x','no_damage','six_damage','own_damage','prior_turn','uncounterable','protection_instant','sorcery_damage','cleanup','recast','replay','short_fee'),
 SKULK:('bloodthirst','no_damage','own_damage','prior_turn','lower_block','equal_block','higher_block','dynamic_power','cleanup','recast','replay','short_fee','countered'),
 GOBLIN:('renown','blocked','noncombat','repeat','menace_before','menace_single','menace_pair','recast','cleanup','replay','short_fee','countered'),
 RELIC:('equipment_search','decline','no_equipment','empty','blocked','noncombat','repeat','recast','cleanup','replay','short_fee','countered'),
 WARDENS:('renown_draw','other_own','other_foe','blocked','noncombat','repeat','recast','cleanup','replay','short_fee','countered')})
WITNESSES.update({'Grizzly Bears','Giant Spider','Hill Giant','Phyrexian Walker','Wall of Wood','Wall of Earth','Underground Sea','Counterspell','Eye of Nowhere','Giant Growth',"Soul's Fire",'Volcanic Fallout','Pyroclasm','Goblin Glory Chaser'})
def variants(s):return [f'{m}_{p}'for m in MODES[s['csvid']]for p in (0,1)if not(s['csvid']==RELIC and m=='decline'and p==1)]

class MatrixBoard(Board):
    def build(self):
        super().build();self.scene=DEFAULT[self.id]if self.mode=='replay'else self.mode;self.damage_taken=[0,0];self.temp={};self.known_renown=set();m=self.scene;c=self.id;p=self.owner;q=self.foe
        if m in ('countered','uncounterable'):self.add('counter','Counterspell',q,HAND)
        if m in ('recast','source_leaves'):self.add('return','Eye of Nowhere',p,HAND)
        if m=='six_damage':self.add('hit1','Shock',p,HAND);self.add('hit2','Shock',p,HAND)
        if m=='noncombat':self.add('noncombat',"Soul's Fire",p,HAND)
        if m=='dynamic_power':self.add('pump','Giant Growth',p,HAND)
        if m in ('protection_instant','sorcery_damage'):self.add('sweep','Volcanic Fallout'if m=='protection_instant'else 'Pyroclasm',p,HAND)
        if c==LORD and m=='nonvampire':self.rename('vampire','Grizzly Bears')
        if c==LORD and m=='enemy_vampire':self.cards['vampire'][1]=q;self.owners['vampire']=q;self.setup=[(r,q if r=='vampire'else who,z,i,f)for r,who,z,i,f in self.setup]
        if c==LORD and m=='enemy_vampire':self.add('foreign_hit','Shock',q,HAND);self.add('scope_hit','Shock',p,HAND)
        if m in ('flying_ground','flying_reach','island_basic','island_nonbasic','no_island','own_island','lower_block','equal_block','higher_block','dynamic_power','blocked','menace_before','menace_single','menace_pair'):
            name='Giant Spider'if m=='flying_reach'else 'Phyrexian Walker'if m=='lower_block'else 'Grizzly Bears'if m=='equal_block'else 'Wall of Wood'if m in ('blocked','menace_before','menace_single','menace_pair')else 'Hill Giant'
            if c==WURM and m in ('equal_block','higher_block','dynamic_power'):name='Spined Wurm'if m=='equal_block'else 'Craw Wurm'
            self.add('enemy',name,q)
        if m=='menace_pair':self.add('second','Wall of Earth',q)
        if m in ('island_basic','island_nonbasic','own_island'):self.add('walk_land','Underground Sea'if m=='island_nonbasic'else 'Island',p if m=='own_island'else q)
        if c==RELIC and m in ('no_equipment','empty'):
            for r in self.deck:self.cards.pop(r);self.owners.pop(r);self.entities.pop(r,None)
            old=set(self.deck);self.setup=[x for x in self.setup if x[0]not in old];self.deck=[]
            if m=='no_equipment':
                for i,n in enumerate(['Mind Stone','Forest']):r='noeq'+str(i);self.add(r,n,p,LIBRARY);self.deck.append(r)
        if c==WARDENS and m in ('other_own','other_foe'):self.add('other','Goblin Glory Chaser',p if m=='other_own'else q,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        a,b=self.base[r];n=self.counters.get(r,0)+self.temp.get(r,0);return a+n,b+n
    def state(self):
        super().state()
        if 'other'in self.cards and self.cards['other'][2]==FIELD:self.emit('assert_counter','other',counter_kind='plus1',value=self.counters.get('other',0))
    def paid_hit(self,r='hit',who=None):
        who=self.owner if self.scene=='own_damage'else self.foe if who is None else who
        self.cast_start(r,who);self.resolve();self.move(r,GRAVE);self.life[who]-=2;self.damage_taken[who]+=2;self.state()
    def play(self,r='source'):
        self.cast_start(r)
        if r=='source'and self.scene in ('countered','uncounterable'):
            self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('counter',GRAVE)
            if self.scene=='countered':self.move('source',GRAVE);self.state();return False
        else:self.resolve()
        self.move(r,FIELD);self.entities[r]['sick']=1;damage=self.damage_taken[self.foe]
        if r=='source':self.counters[r]=damage if self.id==WOOD else (3 if self.id==LORD else 1)if self.id in (LORD,CROC,SKULK,WURM)and damage>0 else 0
        elif r=='vampire':self.counters[r]=3 if self.cards[r][0]=='Child of Night'and self.cards[r][1]==self.owner and self.cards['source'][2]==FIELD and damage>0 else 0
        else:self.counters[r]=0
        self.state();return True
    def next_turn(self,*,reward=False):
        self.temp.clear();super().next_turn(reward=reward);self.damage_taken=[0,0]
    def clean(self):
        self.emit('cleanup');self.emit('refresh');self.temp.clear()
        for e in self.entities.values():
            if 'damage'in e:e['damage']=0
        self.state()
    def bounce(self):
        self.cast_start('return','source');self.resolve();self.move('return',GRAVE);self.move('source',HAND);self.counters['source']=0;self.known_renown.discard('source')
        self.emit('bind_hand','source',player=self.owner,value=self.id);self.at('source','in_hand',1);self.state()
    def noncombat(self):
        p=self.owner;power=self.stats('source')[0]
        from recipes import cost_from_oracle
        fee=cost_from_oracle(self.oracle["Soul's Fire"]);self.fund(p,fee);self.emit('choose_target','source',player=p);self.emit('choose_player',player=p,value=self.foe)
        self.emit('cast','noncombat',value=1);self.pools[p]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.move('noncombat',GRAVE);self.life[self.foe]-=power;self.damage_taken[self.foe]+=power;self.state()
    def renowned_effect(self,r):
        if r in self.known_renown:return
        self.known_renown.add(r);self.counters[r]+=2 if r=='source'and self.id==WARDENS else 1
        if r=='source'and self.id==RELIC and self.scene!='decline':
            if self.scene not in ('empty','no_equipment'):self.move('deck0',HAND)
            self.shuffles[self.owner]+=1
        if self.id==WARDENS and self.cards[r][1]==self.owner:
            ref=next(r for r in self.deck if self.cards[r][2]==LIBRARY);self.move(ref,HAND)
    def combat(self,r='source',style='unblocked'):
        self.mature();actor=self.cards[r][1];recipient=1-actor
        if self.scene=='dynamic_power':
            self.cast_start('pump','source');self.resolve();self.move('pump',GRAVE);self.temp['source']=3;self.state()
        self.emit('begin_attackers');self.emit('attack',r,value=1);self.entities[r]['tapped']=1;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        allowed=style in ('blocked','pair')
        if style!='unblocked':self.emit('block','enemy',other=r,value=int(allowed))
        if style=='pair':self.emit('block','second',other=r,value=1)
        self.emit('advance_combat');self.resolve();self.at(r,'blocked',int(allowed));power,toughness=self.stats(r)
        new_renown=r not in self.known_renown and self.id in (GOBLIN,RELIC,WARDENS)
        if not allowed and new_renown and r=='source'and self.id==RELIC:
            if self.owner==0:
                if self.scene=='decline':self.emit('choose_priority',player=self.owner,value=-2)
                else:self.emit('choose_trigger','source',value=0)
            if self.scene not in ('decline','empty'):
                if self.scene=='no_equipment':self.emit('choose_optional_zone',player=self.owner,value=self.rows['Bonesplitter']['csvid'])
                else:self.emit('choose_zone_card',player=self.owner,value=self.rows['Bonesplitter']['csvid'])
        if style=='pair'and self.owner==0:
            self.emit('choose_target','enemy',player=0);self.emit('choose_target','second',player=0)
        self.emit('combat_damage')
        if allowed:
            if style=='pair':
                # Human actual clicks allocate1 each; AI allocation is not forced.
                for b in ('enemy','second'):
                    if self.owner==0:self.entities[b]['damage']=1
                    else:self.entities[b].pop('damage',None)
            else:
                ep,et=self.stats('enemy');self.entities[r]['damage']=ep
                if ep>=toughness:self.move(r,GRAVE)
                if power>=et:self.move('enemy',GRAVE)
                else:self.entities['enemy']['damage']=power
        else:
            self.life[recipient]-=power;self.damage_taken[recipient]+=power
            if new_renown:self.renowned_effect(r)
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def scenario(self):
        c,m=self.id,self.scene
        if c==LORD:
            if m in ('vampire_grant','no_damage','own_damage','prior_turn','nonvampire'):self.play('vampire')
            elif m=='enemy_vampire':self.next_turn();self.paid_hit('foreign_hit',self.owner);self.paid_hit('scope_hit',self.foe);self.play('vampire')
            elif m=='source_leaves':self.bounce();self.play('vampire')
            elif m.startswith('flying_'):self.combat(style='blocked'if m=='flying_reach'else 'rejected')
        elif c==CROC and m in ('island_basic','island_nonbasic','no_island','own_island'):self.combat(style='rejected'if m in ('island_basic','island_nonbasic')else 'blocked')
        elif c in (SKULK,WURM) and m in ('lower_block','equal_block','higher_block','dynamic_power'):self.combat(style='rejected'if m in ('lower_block','dynamic_power')else 'blocked')
        elif c==WOOD and m in ('protection_instant','sorcery_damage'):
            self.cast_start('sweep');self.resolve();self.move('sweep',GRAVE)
            if m=='protection_instant':self.life[0]-=2;self.life[1]-=2;self.damage_taken[0]+=2;self.damage_taken[1]+=2
            else:self.entities['source']['damage']=2
            self.state()
        elif c in (GOBLIN,RELIC,WARDENS):
            if m=='noncombat':self.noncombat()
            elif m in ('other_own','other_foe'):
                if m=='other_foe':self.next_turn()
                self.play('other');self.combat('other')
            elif m in ('blocked','menace_before'):self.combat(style='blocked')
            else:
                self.combat()
                if m=='repeat':self.combat()
                elif m=='menace_single':self.combat(style='rejected')
                elif m=='menace_pair':self.combat(style='pair')
        if m=='cleanup':self.clean()
        if m=='recast':
            self.next_turn();self.next_turn();self.bounce();self.play()
    def run(self):
        from recipes import cost_from_oracle
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.scene=='short_fee':
            fee=cost_from_oracle(self.oracle[self.name]);fee[next(i for i,n in enumerate(fee)if n)]-=1;self.fund(self.owner,fee);self.emit('cast','source',value=0);self.state();self.emit('assert_unused_choices',value=0);return
        if self.id in (LORD,CROC,WOOD,SKULK,WURM)and self.scene!='no_damage':
            self.paid_hit()
            if self.scene=='six_damage':self.paid_hit('hit1');self.paid_hit('hit2')
            if self.scene=='prior_turn':self.next_turn();self.next_turn()
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        if not self.play():self.emit('assert_unused_choices',value=0);return
        self.scenario();self.state()
        if self.mode=='replay':
            import copy
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)


MODES[WURM]=MODES[SKULK]
DEFAULT[WURM]='bloodthirst'
FOLLOWER_CONTROL=[(WURM,'lower_block',0)]
WITNESSES.update({'Spined Wurm','Craw Wurm'})
GAPS[WURM]=GAPS[SKULK][:-1]+['Independent printed Battering Wurm4/3 at6G, Bloodthirst1 and strictly lower-power blocking restriction. Same active primary as Skarrgan Pit-Skulk preserves actual Wurm identity/base stats/cost and has no Trample. Real5/4 after opponent damage; equal5-power Spined Wurm and higher6-power Craw Wurm, not Skulk2-power thresholds. Actual temporary power8 is distinct from printed4 and permanent counter1.']

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={x['csvid']:n for n,x in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=(Board if mode==DEFAULT[cid] else MatrixBoard)(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=920,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out
