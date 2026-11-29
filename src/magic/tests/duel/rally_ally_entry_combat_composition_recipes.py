"""Whole pinned Rally Allies through actual paid entry and combat effects."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import json
from recipes import cost_from_oracle
from inspired_untap_reward_composition_recipes import Board as PaidBoard
FAMILY='rally_ally_entry_combat_composition';PREFIX='RallyAllyEntryCombatCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
HASTE,MENACE,GROVE,HERO,TAP,DOUBLE,PUMP=15292,15327,15340,15349,15361,15410,15458
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
MODES={HASTE:('fresh_haste',),MENACE:('single_block',),GROVE:('paid_plant',),HERO:('team_indestructible',),TAP:('opposing_tap',),DOUBLE:('team_double_strike',),PUMP:('team_pump',)}
CONTROL=[(HASTE,'fresh_haste',0),(MENACE,'single_block',1),(GROVE,'paid_plant',0),(HERO,'team_indestructible',1),(TAP,'opposing_tap',0),(DOUBLE,'team_double_strike',1),(PUMP,'team_pump',0)]
WITNESSES={'Grizzly Bears','Hill Giant','Doom Blade'}
PLANT=dict(name='Plant',power=1,toughness=1,color=8,artifact=0,token=1)
GAPS={c:[
 'Whole pinned normal Ally source. Actual paid legal own-main source/other Ally entry, current-own-team snapshot, actual targets/payments/combat and real cleanup; no injected ETB/history, keyword, type, counter or token setup.',
 'Independent trigger-priority/counterability/response inside entry and simultaneous Rally ordering remain original unexecuted drafts. Both supported actual seats; no AI optional no-action or unoffered-input known.',
 'Source and already controlled non-Ally creatures are recipients; own non-Ally and opposing Ally entry are distinct negative trigger scopes. Actual Changeling entry is a typed Ally witness, never a type setter. A noncreature Ally positive needs an implemented actual witness; do not manufacture one.'
 ]for c in MODES}
GAPS[HASTE]+=['Fresh actual paid source/Bears attacks establish Haste without using raw sickness flags as a proxy. Raw sick-bit mutation by native Haste is transport and not independently asserted while haste is active; printed attack permission is checked.']
GAPS[MENACE]+=['Actual one eligible blocker rejection and paired declaration, with real Human per-point combat-damage targets when offered. Native block admission can reject lone blocker immediately; do not require a temporary illegal assignment or infer AI allocation.']
GAPS[GROVE]+=['Actual optional trigger acceptance plus real resolving1 payment; printed1/1 green Plant is runtime-created only. Honest native token registry plus whole primary Create clause; no fabricated token Oracle. Unsupported direct Plant subtype alias/reveal visibility are not claimed. Human trigger-pass decline and fee-cancel/AI preference are distinct boundaries.']
GAPS[HERO]+=['Actual own-team creature survives a paid destroy spell; indestructible does not prevent actual bounce/exile. Real cleanup restores destruction eligibility; no internal keyword bookkeeping baseline.']
GAPS[TAP]+=['Actual required opposing-creature target and real tapped state, empty callback and later natural untap. No illegal own target or nonexistent mandatory selector is queued.']
GAPS[DOUBLE]+=['Actual current-own-team first/normal combat damage and exact life/death/marked damage. Complete attacker/blocker declaration, advance, damage and end lifecycle, including expiry and opposing/late-recipient controls.']
GAPS[PUMP]+=['Actual temporary+1/+1 to current own creatures, stacking from separate actual own Ally entries and real cleanup. Permanent counters and late-arriving creatures are not substitutes.']
def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if not pin or c not in MODES or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('exact whole normal Rally primary required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],mechanism='actual_Ally_entry_current_team_effect')
def variants(s):return [f'{m}_{p}'for m in MODES[s['csvid']]for p in (0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole Rally declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses','native_tokens'}or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid']for x in p['sources'].values()}!=set(MODES):raise ValueError('whole exact pilot source/witness scope required')
    for group in ('sources','witnesses'):
        for n,x in p[group].items():
            if not exact(x['oracle'],oracle.get(n))or not exact(x['registry'],rows.get(n)):raise ValueError('whole pin changed: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])
    t=p['native_tokens'].get('Plant',{})
    if set(p['native_tokens'])!={'Plant'}or 'oracle'in t or not exact(t.get('registry'),rows['Plant'])or t.get('expected')!=PLANT or not exact(t.get('producer_oracle'),oracle['Grovetender Druids']):raise ValueError('native Plant/whole actual producing Oracle required')
class Board(PaidBoard):
    def build(self):
        self.effect=False;self.bonus={}
        self.add('ally','Grizzly Bears',self.owner,HAND if self.id==HASTE else FIELD);self.add('enemy','Hill Giant',self.foe)
        if self.id==HERO:self.add('destroy','Doom Blade',self.foe,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):a,b=self.base[r];n=self.bonus.get(r,0);return a+n,b+n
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
                if prop in e and not(prop=='sick'and self.id==HASTE and self.effect and self.cards[r][1]==self.owner):self.at(r,prop,e[prop])
        if 'plant'in self.cards and self.cards['plant'][2]==FIELD:
            for prop in ('color','artifact','token'):self.emit('assert_matching_permanents',player=self.owner,index=self.rows['Plant']['csvid'],prop=prop,value=PLANT[prop])
    def play_ally(self):self.cast_start('ally');self.resolve();self.move('ally',FIELD);self.entities['ally']['sick']=1;self.state()
    def play_source(self):
        fee=cost_from_oracle(self.oracle[self.name]);pool=list(fee)
        if self.id==GROVE:pool[0]+=1
        self.fund(self.owner,pool);self.emit('cast','source',value=1);self.pools[self.owner]=[a-b for a,b in zip(pool,fee)];self.observe_mana();self.emit('assert_stack',value=1)
        if self.id==GROVE and self.owner==0:self.emit('choose_trigger','source',player=self.owner,value=0)
        if self.id==TAP:self.emit('choose_target','enemy',player=self.owner)
        self.resolve();self.move('source',FIELD);self.entities['source']['sick']=1;self.effect=True
        if self.id==TAP:self.entities['enemy']['tapped']=1
        if self.id==PUMP:
            for r,(n,p,z)in self.cards.items():
                if p==self.owner and z==FIELD and 'power'in self.entities[r]:self.bonus[r]=1
        if self.id==GROVE:
            self.pools[self.owner][0]-=1;self.cards['plant']=['Plant',self.owner,FIELD];self.owners['plant']=self.owner;self.entities['plant']=dict(power=1,toughness=1,tapped=0,sick=1,damage=0);self.base['plant']=(1,1)
            self.emit('bind_permanent','plant',player=self.owner,value=self.rows['Plant']['csvid'])
        self.state()
    def combat(self):
        refs=['source','ally']if self.id==HASTE else ['ally'];self.emit('begin_attackers')
        for r in refs:self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        if self.id==MENACE:self.emit('block','enemy',other='ally',value=0)
        self.emit('advance_combat');self.resolve()
        for r in refs:self.at(r,'blocked',0)
        self.emit('combat_damage');self.life[self.foe]-=sum(self.stats(r)[0]for r in refs)*(2 if self.id==DOUBLE else 1)
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.id==HASTE:self.play_ally()
        self.play_source()
        if self.id in (HASTE,MENACE,DOUBLE):self.combat()
        elif self.id==HERO:self.cast_start('destroy','ally');self.resolve();self.move('destroy',GRAVE);self.state()
        self.emit('assert_unused_choices',value=0)
DEFAULT={c:m for c,m,p in CONTROL}
MODES.update({
 HASTE:('fresh_haste','own_ally','changeling','nonally_late','opposing_ally','source_departed','repeat','cleanup_boundary','replay','countered','short_fee'),
 MENACE:('single_block','own_ally','changeling','nonally_late','opposing_ally','source_departed','pair','expires','replay','countered','short_fee'),
 GROVE:('paid_plant','own_ally','changeling','nonally','opposing_ally','repeat','decline','cancel_fee','unfunded','token_attack','token_source_departed','expires','replay','countered','short_fee'),
 HERO:('team_indestructible','own_ally','changeling','nonally_late','opposing_ally','source_departed','source_destroy','team_damage','expires','replay','countered','short_fee'),
 TAP:('opposing_tap','own_ally','changeling','nonally','opposing_ally','already_tapped','empty','repeat','untap','source_departed','replay','countered','short_fee'),
 DOUBLE:('team_double_strike','own_ally','changeling','nonally_late','opposing_ally','source_departed','blocked_first','expires','replay','countered','short_fee'),
 PUMP:('team_pump','own_ally','changeling','nonally_late','opposing_ally','repeat','source_departed','expires','combat_pump','replay','countered','short_fee')})
WITNESSES.update({'Stonework Puma','Amoeboid Changeling','Goblin Chariot','Eye of Nowhere','Twiddle','Counterspell','Pyroclasm','Wall of Wood','Wall of Earth','Expedite','Forest'})
def variants(s):return [f'{m}_{p}'for m in MODES[s['csvid']]for p in (0,1)if not(s['csvid']==GROVE and m in ('decline','cancel_fee')and p==1)and not(s['csvid']in(HASTE,MENACE)and m=='opposing_ally')]

class MatrixBoard(Board):
    def build(self):
        super().build();self.scene=DEFAULT[self.id]if self.mode=='replay'else self.mode;self.recipients=set();self.plants=[];self.actual_turn=self.owner;m=self.scene;c=self.id;p=self.owner;q=self.foe
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        if m in ('source_departed','token_source_departed'):self.add('return','Eye of Nowhere',p,HAND)
        if m in ('own_ally','changeling','nonally','nonally_late','opposing_ally','repeat'):
            name='Amoeboid Changeling'if m=='changeling'else 'Goblin Chariot'if m in ('nonally','nonally_late')else 'Stonework Puma'
            if c==HASTE and m=='nonally_late':name='Grizzly Bears'
            self.add('entry0',name,q if m=='opposing_ally'else p,HAND)
        if m=='repeat':self.add('entry1','Stonework Puma',p,HAND)
        if m=='cleanup_boundary':self.add('late','Grizzly Bears',p,HAND)
        if c in (MENACE,DOUBLE)and m in ('own_ally','changeling'):self.add('haste_spell','Expedite',p,HAND);self.add('haste_draw','Forest',p,LIBRARY)
        if c==DOUBLE and m=='opposing_ally':self.add('haste_spell','Expedite',q,HAND);self.add('haste_draw','Forest',q,LIBRARY)
        if c==TAP and m in ('nonally','own_ally','changeling','already_tapped'):self.add('ready','Twiddle',p,HAND)
        if c==TAP and m=='repeat':self.add('enemy2','Grizzly Bears',q);self.add('ready','Twiddle',p,HAND)
        if c==TAP and m=='empty':
            self.cards.pop('enemy');self.entities.pop('enemy');self.owners.pop('enemy');self.setup=[x for x in self.setup if x[0]!='enemy']
        if c==MENACE and m=='pair':
            self.rename('enemy','Wall of Wood');self.add('second','Wall of Earth',q)
        if c==DOUBLE and m=='blocked_first':self.rename('enemy','Grizzly Bears')
        if c==HERO:
            if m=='team_damage':self.add('sweep','Pyroclasm',p,HAND)
            if m=='expires':self.add('destroy_after','Doom Blade',q,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def state(self):
        super().state()
        for p in (0,1):self.emit('assert_zone_multiplicity',player=p,zone=FIELD,index=self.rows['Plant']['csvid'],value=sum(self.cards[r][1]==p and self.cards[r][2]==FIELD for r in self.plants))
    def spawn(self):
        r='plant'if not self.plants else 'plant'+str(len(self.plants));self.cards[r]=['Plant',self.owner,FIELD];self.owners[r]=self.owner;self.entities[r]=dict(power=1,toughness=1,tapped=0,sick=1,damage=0);self.base[r]=(1,1)
        if not self.plants:self.emit('bind_permanent',r,player=self.owner,value=self.rows['Plant']['csvid'])
        else:self.emit('bind_permanent_copy',r,player=self.owner,value=self.rows['Plant']['csvid'],index=len(self.plants))
        self.plants.append(r)
    def queue_rally(self,target='enemy'):
        if self.id==TAP and target in self.cards:self.emit('choose_target',target,player=self.owner)
        if self.id==GROVE and self.owner==0:
            if self.scene=='decline':self.emit('choose_priority',player=0,value=-2)
            elif self.scene!='unfunded':self.emit('choose_trigger','source',player=0,value=0)
            if self.scene=='cancel_fee':self.emit('choose_cancel_mana',player=0)
    def apply_rally(self,target='enemy'):
        self.effect=True
        if self.id==TAP:
            if target in self.cards:self.entities[target]['tapped']=1
        elif self.id==GROVE:
            if self.scene not in ('decline','cancel_fee','unfunded'):self.pools[self.owner][0]-=1;self.spawn()
        else:
            for r,(n,p,z)in self.cards.items():
                if p==self.owner and z==FIELD and 'power'in self.entities[r]:
                    self.recipients.add(r)
                    if self.id==HASTE:self.entities[r].pop('sick',None)
                    if self.id==PUMP:self.bonus[r]=self.bonus.get(r,0)+1
    def pending(self,r,*,rally=False,target='enemy'):
        n,p,z=self.cards[r];fee=cost_from_oracle(self.oracle[n]);pool=list(fee)
        if rally and self.id==GROVE:
            if self.scene=='cancel_fee':pool[1]+=1
            elif self.scene!='unfunded':pool[0]+=1
        self.fund(p,pool);self.emit('cast',r,value=1);self.pools[p]=[a-b for a,b in zip(pool,fee)];self.observe_mana();self.emit('assert_stack',value=1)
        if r=='source'and self.scene=='countered':
            self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('counter',GRAVE);self.move('source',GRAVE);self.state();return False
        if rally:self.queue_rally(target)
        self.resolve();self.move(r,FIELD);self.entities[r]['sick']=1
        if 'Haste'in self.oracle[n].get('keywords',[]):self.entities[r].pop('sick',None)
        if rally:self.apply_rally(target)
        self.state();return True
    def play_source(self):return self.pending('source',rally=True)
    def entry(self,r='entry0',*,rally=True,target='enemy'):return self.pending(r,rally=rally,target=target)
    def twiddle(self,target,*,tap=False):
        self.cast_start('ready',target);self.emit('choose_dialog',player=self.owner,value=0 if tap else 1);self.resolve();self.move('ready',GRAVE);self.entities[target]['tapped']=int(tap);self.state()
    def haste_entry(self):
        self.cast_start('haste_spell','entry0');self.resolve();self.move('haste_spell',GRAVE);self.move('haste_draw',HAND);self.entities['entry0'].pop('sick',None)
        self.state()
    def bounce(self):
        self.cast_start('return','source');self.resolve();self.move('return',GRAVE);self.move('source',HAND);self.bonus.pop('source',None);self.recipients.discard('source');self.emit('bind_hand','source',player=self.owner,value=self.id);self.at('source','in_hand',1);self.state()
    def next_turn(self):
        self.fund(0,ZERO);self.fund(1,ZERO);self.emit('advance_scheduled_turn',value=1-self.active);self.active=1-self.active;self.effect=False;self.recipients.clear();self.bonus.clear()
        for r,(n,p,z)in self.cards.items():
            if z==FIELD:
                if 'damage'in self.entities[r]:self.entities[r]['damage']=0
                if p==self.active:
                    self.entities[r]['tapped']=0
                    if 'sick'in self.entities[r]:self.entities[r]['sick']=0
        self.emit('untap_step',player=self.active);self.emit('turn',player=self.active,value=0);self.resolve();self.state()
    def fight(self,refs=('ally',),*,blocked=False,rejected=False,pair=False,rejected_attacker=None,blocker='enemy'):
        self.emit('begin_attackers')
        for r in refs:self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        if rejected_attacker:self.emit('attack',rejected_attacker,value=0)
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');attacker=refs[0]
        if blocked or rejected or pair:self.emit('block',blocker,other=attacker,value=int(blocked or pair))
        if pair:self.emit('block','second',other=attacker,value=1)
        self.emit('advance_combat');self.resolve()
        for r in refs:self.at(r,'blocked',int((blocked or pair)and r==attacker))
        if pair and self.owner==0:self.emit('choose_target','enemy',player=0);self.emit('choose_target','second',player=0)
        self.emit('combat_damage')
        for r in refs:
            power,toughness=self.stats(r);double=self.id==DOUBLE and r in self.recipients
            if r==attacker and (blocked or pair):
                if pair:
                    for b in ('enemy','second'):
                        if self.owner==0:self.entities[b]['damage']=1
                        else:self.entities[b].pop('damage',None)
                else:
                    ep,et=self.stats(blocker);lethal_first=double and power>=et
                    if power*(2 if double else 1)>=et:self.move(blocker,GRAVE)
                    else:self.entities[blocker]['damage']=power*(2 if double else 1)
                    if not lethal_first:
                        self.entities[r]['damage']=ep
                        if ep>=toughness:self.move(r,GRAVE)
            else:self.life[1-self.cards[r][1]]-=power*(2 if double else 1)
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def destroy(self,target='ally',r='destroy',*,survives=True):
        self.cast_start(r,target);self.resolve();self.move(r,GRAVE)
        if not survives:self.move(target,GRAVE)
        self.state()
    def scenario(self):
        c,m=self.id,self.scene
        if m in ('own_ally','changeling','nonally','nonally_late','repeat'):
            if c==TAP and m!='repeat':self.twiddle('enemy')
            self.entry(rally=m not in ('nonally','nonally_late'),target='enemy2'if c==TAP and m=='repeat'else 'enemy')
            if m=='repeat':
                if c==TAP:self.twiddle('enemy2')
                self.entry('entry1',target='enemy2'if c==TAP else 'enemy')
            if c in (MENACE,DOUBLE)and m in ('own_ally','changeling'):self.haste_entry()
        elif m=='opposing_ally':
            self.next_turn()
            if c==GROVE:self.fund(self.owner,(1,0,0,0,0,0))
            self.entry(rally=False)
            if c==DOUBLE:self.haste_entry()
        elif m in ('source_departed','token_source_departed'):self.bounce()
        elif m in ('expires','untap','cleanup_boundary'):
            self.next_turn()
            if m!='untap':self.next_turn()
            if m=='cleanup_boundary':self.entry('late',rally=False)
        if c==HASTE:
            if m in ('nonally_late','cleanup_boundary'):self.fight(rejected_attacker='entry0'if m=='nonally_late'else 'late')
            elif m in ('own_ally','changeling'):self.fight(('ally','entry0'))
            elif m=='repeat':self.fight(('ally','entry0','entry1'))
            elif m!='opposing_ally':self.fight()
        elif c==MENACE:
            if m in ('own_ally','changeling'):self.fight(('entry0',),rejected=True)
            elif m=='nonally_late':self.fight(('entry0',),blocked=True)
            elif m!='opposing_ally':self.fight(blocked=m=='expires',rejected=m not in ('expires','pair'),pair=m=='pair')
        elif c==DOUBLE:
            if m in ('own_ally','changeling','nonally_late'):self.fight(('entry0',))
            elif m=='opposing_ally':self.fight(('entry0',),blocked=True,blocker='ally')
            else:self.fight(blocked=m=='blocked_first')
        elif c==HERO:
            if m in ('own_ally','changeling'):self.destroy('entry0')
            elif m=='nonally_late':self.destroy('entry0',survives=False)
            elif m=='source_destroy':self.destroy('source')
            elif m=='team_damage':
                self.cast_start('sweep');self.resolve();self.move('sweep',GRAVE)
                for r,(n,p,z)in self.cards.items():
                    if z==FIELD and 'power'in self.entities[r]:
                        self.entities[r]['damage']+=2
                        if self.stats(r)[1]<=self.entities[r]['damage']and r not in self.recipients:self.move(r,GRAVE)
                self.state()
            elif m=='expires':self.destroy(r='destroy_after',survives=False)
            elif m=='opposing_ally':self.destroy(survives=False)
            else:self.destroy()
        elif c==PUMP and m=='combat_pump':self.fight()
        elif c==GROVE and m=='token_attack':
            self.fight(rejected_attacker='plant');self.next_turn();self.next_turn();self.fight(('plant',))
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.scene=='short_fee':
            fee=cost_from_oracle(self.oracle[self.name]);fee[next(i for i,n in enumerate(fee)if n)]-=1;self.fund(self.owner,fee);self.emit('cast','source',value=0);self.state();self.emit('assert_unused_choices',value=0);return
        if self.id==HASTE:self.play_ally()
        if self.id==TAP and self.scene=='already_tapped':self.twiddle('enemy',tap=True)
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        if not self.play_source():self.emit('assert_unused_choices',value=0);return
        self.scenario();self.state()
        if self.mode=='replay':
            import copy
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)


# Exact released Rally followers; original seven dispatch and receipts stay unchanged.
FIRST,LIFE,VIGILANCE,TRAMPLE,BIGPUMP=15359,15364,15370,15391,15460
FOLLOWERS=(FIRST,LIFE,VIGILANCE,TRAMPLE,BIGPUMP)
COMMON=('own_ally','changeling','nonally_late','source_departed','expires','repeat','source_combat','replay','countered','short_fee')
MODES.update({FIRST:('team_first_strike',)+COMMON,LIFE:('team_lifelink','blocked_lifelink','prevented')+COMMON,VIGILANCE:('team_vigilance','attack_then_block')+COMMON,TRAMPLE:('team_trample',)+COMMON,BIGPUMP:('team_big_pump','opposing_ally','combat_pump')+COMMON})
FOLLOW_CONTROL=[(FIRST,'team_first_strike',0),(LIFE,'blocked_lifelink',1),(VIGILANCE,'attack_then_block',0),(TRAMPLE,'team_trample',1),(BIGPUMP,'repeat',0)]
DEFAULT.update({FIRST:'team_first_strike',LIFE:'team_lifelink',VIGILANCE:'team_vigilance',TRAMPLE:'team_trample',BIGPUMP:'team_big_pump'})
WITNESSES.update({'Elvish Mystic','Fog'})
for cid in FOLLOWERS:
    GAPS[cid]=list(GAPS[PUMP][:3])+['Actual paid current-team snapshot, other own Ally/Changeling and real non-Ally entry, source departure, cleanup, repeat, counterspell, insufficient printed fee and snapshot/AI replay. No injected keyword or synthetic trigger.']
    GAPS[cid]+=['Independent wrong-owner optional-trigger admission/direct keyword getter and simultaneous trigger order remain unobserved. Noncreature Ally needs a real implemented witness. No unsupported offturn creature cast or arbitrary keyword/type setter.']
GAPS[FIRST]+=['Real equal-power blocker dies in first strike before dealing normal damage; late nonrecipient and cleanup regain simultaneous damage. No internal keyword-bit assertion.']
GAPS[LIFE]+=['Actual damage heals its source controller exactly once regardless repeated grants; lethal blocked damage still gains life, while real paid Fog prevents both damage and life gain.']
GAPS[VIGILANCE]+=['Actual attack leaves the recipient untapped; an opponent-turn attack can then be legally blocked by that same creature. Cleanup and late nonrecipient attacks tap normally.']
GAPS[TRAMPLE]+=['Actual single eligible blocker receives lethal assigned damage and defending player receives excess. Human multi-block allocation remains separately held; no AI exact optional overassignment claim.']
GAPS[BIGPUMP]+=['Actual +2/+2 temporary current-team reward stacks for each separate own Ally entry, excludes late nonrecipients and opposing entry, and expires at real cleanup. No permanent counters.']

class FollowerBoard(MatrixBoard):
    def build(self):
        super().build();c,m,p,q=self.id,self.scene,self.owner,self.foe
        if c==FIRST:self.rename('enemy','Grizzly Bears')
        if c==TRAMPLE:self.rename('enemy','Elvish Mystic')
        if m=='source_combat':self.add('entry0','Stonework Puma',p,HAND)
        if m in ('own_ally','changeling'):
            self.add('haste_spell','Expedite',p,HAND);self.add('haste_draw','Forest',p,LIBRARY)
        if m=='prevented':self.add('fog','Fog',p,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def apply_rally(self,target='enemy'):
        super().apply_rally(target)
        if self.id==BIGPUMP:
            for r,(n,p,z)in self.cards.items():
                if p==self.owner and z==FIELD and 'power'in self.entities[r]:self.bonus[r]=self.bonus.get(r,0)+2
    def follower_fight(self,attacker='ally',*,blocked=False,prevented=False):
        c=self.id;power,toughness=self.stats(attacker);linked=attacker in self.recipients
        vigilant=c==VIGILANCE and linked
        self.emit('begin_attackers');self.emit('attack',attacker,value=1)
        if not vigilant:self.entities[attacker]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        if blocked:self.emit('block','enemy',other=attacker,value=1)
        self.emit('advance_combat');self.resolve();self.at(attacker,'blocked',int(blocked));self.at(attacker,'tapped',int(not vigilant))
        if prevented:self.cast_start('fog');self.resolve();self.move('fog',GRAVE);self.state()
        self.emit('combat_damage')
        if not prevented:
            if blocked:
                ep,et=self.stats('enemy');spill=max(0,power-et)if c==TRAMPLE and linked else 0;dealt=power-spill
                if dealt>=et:self.move('enemy',GRAVE)
                else:self.entities['enemy']['damage']=dealt
                if not(c==FIRST and linked and dealt>=et):
                    self.entities[attacker]['damage']=ep
                    if ep>=toughness:self.move(attacker,GRAVE)
                self.life[self.foe]-=spill
                if c==LIFE and linked:self.life[self.owner]+=power
            else:
                self.life[self.foe]-=power
                if c==LIFE and linked:self.life[self.owner]+=power
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def block_next_turn(self):
        self.next_turn();self.emit('begin_attackers');self.emit('attack','enemy',value=1);self.entities['enemy']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block','ally',other='enemy',value=1)
        self.emit('advance_combat');self.resolve();self.at('enemy','blocked',1);self.emit('combat_damage')
        ap,at=self.stats('ally');ep,et=self.stats('enemy');self.entities['enemy']['damage']=ap;self.entities['ally']['damage']=ep
        if ap>=et:self.move('enemy',GRAVE)
        if ep>=at:self.move('ally',GRAVE)
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def scenario(self):
        c,m=self.id,self.scene
        if m in ('own_ally','changeling','nonally_late','repeat'):
            self.entry(rally=m!='nonally_late')
            if m=='repeat':self.entry('entry1')
            if m in ('own_ally','changeling'):self.haste_entry()
        elif m=='source_departed':self.bounce()
        elif m=='expires':self.next_turn();self.next_turn()
        elif m=='source_combat':self.next_turn();self.next_turn();self.entry()
        elif m=='opposing_ally':self.next_turn();self.entry(rally=False);return
        attacker='entry0'if m in ('own_ally','changeling','nonally_late')else 'source'if m=='source_combat'else 'ally'
        blocked=c in (FIRST,TRAMPLE)or m=='blocked_lifelink'
        self.follower_fight(attacker,blocked=blocked,prevented=m=='prevented')
        if m=='attack_then_block':self.block_next_turn()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.scene=='short_fee':
            fee=cost_from_oracle(self.oracle[self.name]);fee[next(i for i,n in enumerate(fee)if n)]-=1;self.fund(self.owner,fee);self.emit('cast','source',value=0);self.state();self.emit('assert_unused_choices',value=0);return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        if not self.play_source():self.emit('assert_unused_choices',value=0);return
        self.scenario();self.state()
        if self.mode=='replay':
            import copy
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)


def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={x['csvid']:n for n,x in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=(FollowerBoard if cid in FOLLOWERS else Board if mode==DEFAULT[cid] else MatrixBoard)(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=921,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out
