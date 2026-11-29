"""Uncalibrated whole-card Unleash composition draft; real actions only."""
from pathlib import Path
from functools import lru_cache
import copy,json
from landwalk_suppression_combat_riders_recipes import Board as PaidLedger
from recipes import cost_from_oracle

FAMILY='unleash_combat_rider_composition';PREFIX='UnleashCombatRiderCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZONES=('hand','battlefield','library','graveyard','exile');ZERO=(0,)*6
GIANT,HELLSTEED,IMPS,EXAVA,DRAKE,THUG,ASSASSIN=12670,12674,12678,13147,13200,12835,12852
IDS=(GIANT,HELLSTEED,IMPS,EXAVA,DRAKE,THUG,ASSASSIN)
FIRST={HELLSTEED,EXAVA,THUG};INTRINSIC_HASTE={HELLSTEED,EXAVA};FLYING={IMPS,DRAKE}
COMMON=('rider_control','accept','decline','block_accept','block_decline','clear_block','external_counter','minus_only_block','temporary_power_block','piper_accept','piper_decline','reentry','short_fee','wrong_color','countered','replay')
MODES={c:COMMON for c in IDS}
MODES[IMPS]+= ('rider_decline','rider_external_counter','rider_counter_removed')
MODES[EXAVA]+= ('team_zero_counter','team_counter_removed','team_source_removed','opposing_counter')
CONTROL=[(c,'rider_control',i%2)for i,c in enumerate(IDS)]
WITNESSES={'Burst of Strength','Elvish Piper','Vampire Hexmage','Fume Spitter','Giant Growth','Unsummon','Murder','Counterspell','Grizzly Bears','Rumbling Baloth','Giant Spider','Kraken Hatchling','Armored Cancrix','Phyrexian Walker'}
GAPS=[
 'Uncalibrated draft only. No accepted checkpoint is invented; future root context and Native controls precede canonical packet admission.',
 'Whole pinned normal primary and witness records; real legal paid casts, actual entry DIALOG0/1, real counter-changing spells/sacrifice abilities and actual combat/turn gates. No counter, history, ability or callback setters.',
 'Oracle permits overassigning damage to a blocker. Trample spill here describes the native chosen single-blocker minimum/excess transport; allocation alone is not a unique Oracle requirement or an AI-policy known.',
 'Haste is proved by actual fresh attack admission, not a cleared raw sickness bit. Exava self-exclusion is masked by its intrinsic Haste and remains independently unobserved.',
 'Other simultaneous replacement effects, multiplayer, arbitrary multiblocker allocation, inside-callback response priority, exact trigger-category/counterability and uncontrolled legendary/AI chooser intents remain held.',
 'Actual Piper entry uses native real_put_into_play; its production EVENT_CAST_SPELL dispatch is source evidence, never a manufactured test callback. Current counter blocking uses any actual plus counter, not remembered entry choice.'
]

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if c not in MODES or not pin or pin['registry']['csvid']!=c or not exact(r,pin['oracle'])or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal Unleash rider required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],power=int(r['power']),toughness=int(r['toughness']),keywords=list(r['keywords']),mechanism='optional_entry_current_counter_block_and_printed_combat_riders')
def variants(s):return[f'{m}_{p}'for m in MODES[s['csvid']]for p in(0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('whole exact Unleash rider declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported draft variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses'}or set(p['witnesses'])!=WITNESSES or{x['registry']['csvid']for x in p['sources'].values()}!=set(IDS):raise ValueError('exact draft seven-source/witness scope required')
    for group in('sources','witnesses'):
        for name,pin in p[group].items():
            if not exact(pin['oracle'],oracle.get(name))or not exact(pin['registry'],rows.get(name)):raise ValueError('whole pin changed: '+name)
            if group=='sources':classify(oracle[name],rows[name]['csvid'])

class Board(PaidLedger):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene='rider_control'if self.mode=='replay'else self.mode;m=self.scene
        self.plus={};self.minus={};self.temp={};self.haste_grant=False
        if m.startswith('block_')or m in('clear_block','external_counter','minus_only_block','temporary_power_block'):self.add('attacker','Phyrexian Walker',q)
        rider=m.startswith('rider_')or m.startswith('team_')or m=='opposing_counter'
        if rider:
            if c in(GIANT,):self.add('blocker','Grizzly Bears',q)
            elif c==IMPS:self.add('ground','Kraken Hatchling',q);self.add('blocker','Giant Spider',q)
            elif c==DRAKE:self.add('ground','Kraken Hatchling',q)
            elif c in(HELLSTEED,EXAVA):self.add('blocker','Rumbling Baloth',q)
            elif c==THUG:self.add('blocker','Grizzly Bears',q)
            else:self.add('blocker','Armored Cancrix',q)
        if c==EXAVA and rider:
            self.add('ally','Grizzly Bears',q if m=='opposing_counter'else p,HAND)
            if m!='team_zero_counter':self.add('growth','Burst of Strength',p,HAND)
            if m in('team_source_removed','opposing_counter'):self.add('anchor','Phyrexian Walker',q if m=='opposing_counter'else p)
        if m in('external_counter','rider_external_counter'):
            self.add('growth','Burst of Strength',p,HAND)
        if m in('clear_block','rider_counter_removed','team_counter_removed'):self.add('remover','Vampire Hexmage',p,HAND)
        if m=='minus_only_block':self.add('minus_source','Fume Spitter',p,HAND)
        if m=='temporary_power_block':self.add('temporary','Giant Growth',p,HAND)
        if m.startswith('piper_'):self.add('piper','Elvish Piper',p,HAND)
        if m=='reentry':self.add('bounce','Unsummon',p,HAND)
        if m=='team_source_removed':self.add('kill','Murder',p,HAND)
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        for r,e in self.entities.items():
            if 'power'in e:e['damage']=0;self.plus[r]=self.minus[r]=0;self.temp[r]=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        a,b=self.base[r];n=self.plus.get(r,0)-self.minus.get(r,0)+self.temp.get(r,0);return a+n,b+n
    def state(self):
        # A Haste permission need not clear STATE_SUMMONSICK_BOTH. Keep it as
        # an internal model for action eligibility, not an asserted keyword.
        saved={r:e.pop('sick')for r,e in self.entities.items()if'sick'in e}
        super().state()
        for r,sick in saved.items():self.entities[r]['sick']=sick
        for r in self.plus:
            if self.cards[r][2]==FIELD:
                self.emit('assert_counter',r,counter_kind='plus1',value=self.plus[r]);self.emit('assert_counter',r,counter_kind='minus1',value=self.minus[r])
    def entry(self,r,*,accept=None):
        assert self.cards[r][1]==self.active
        if r=='source':self.emit('choose_dialog',player=self.owner,value=int(not accept))
        self.cast_start(r);self.resolve();self.move(r,FIELD);self.entities[r]['sick']=1
        if r=='source':self.plus[r]=int(bool(accept))
        self.state()
    def grow(self,r):
        self.cast_start('growth',r);self.resolve();self.move('growth',GRAVE);self.plus[r]+=1;self.entities[r]['tapped']=0;self.state()
    def remove_counters(self,r):
        self.entry('remover');self.fund(self.owner,ZERO);self.emit('require_can_activate','remover',value=1);self.emit('choose_target',r,player=self.owner);self.emit('activate','remover',value=1)
        self.move('remover',GRAVE);self.emit('assert_stack',value=1);self.resolve();self.plus[r]=self.minus[r]=0;self.state()
    def minus_counter(self):
        self.entry('minus_source');self.fund(self.owner,ZERO);self.emit('require_can_activate','minus_source',value=1);self.emit('choose_target','source',player=self.owner);self.emit('activate','minus_source',value=1)
        self.move('minus_source',GRAVE);self.emit('assert_stack',value=1);self.resolve();self.minus['source']=1;self.state()
    def haste(self,r):
        if r=='source':return self.id in INTRINSIC_HASTE
        return self.id==EXAVA and self.cards['source'][2]==FIELD and self.cards[r][1]==self.cards['source'][1]and self.plus.get(r,0)>0
    def fight(self,attackers,*,blocker=None,ground=False,rejected=()):
        self.emit('begin_attackers')
        for r in rejected:self.emit('attack',r,value=0)
        for r in attackers:
            assert not self.entities[r].get('sick')or self.haste(r)
            assert self.cards[r][1]==self.active
            self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        source_attack='source'in attackers
        if ground:self.emit('block','ground',other='source',value=0)
        if blocker:self.emit('block',blocker,other=attackers[0],value=1)
        self.emit('advance_combat');self.resolve()
        for r in attackers:self.at(r,'blocked',int(bool(blocker and r==attackers[0])))
        self.emit('combat_damage')
        for r in attackers:
            ap,at=self.stats(r)
            if not blocker or r!=attackers[0]:self.life[1-self.cards[r][1]]-=max(0,ap);continue
            bp,bt=self.stats(blocker);first=r=='source'and self.id in FIRST
            death=r=='source'and self.id==ASSASSIN
            trample=r=='source'and(self.id==GIANT or self.id==IMPS and self.plus[r]>0)
            to_blocker=min(max(0,ap),max(0,bt))if trample else max(0,ap)
            killed=to_blocker>=bt or death and to_blocker>0
            if trample:self.life[1-self.cards[r][1]]-=max(0,ap-to_blocker)
            if killed:self.move(blocker,GRAVE)
            else:self.entities[blocker]['damage']+=to_blocker
            if not(first and killed):
                if self.entities[r]['damage']+max(0,bp)>=at:self.move(r,GRAVE)
                else:self.entities[r]['damage']+=max(0,bp)
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def defense(self):
        self.next_turn()
        if self.scene=='temporary_power_block':
            self.cast_start('temporary','source');self.resolve();self.move('temporary',GRAVE);self.temp['source']=3;self.state()
        self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.entities['attacker']['tapped']=1;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        allowed=self.plus['source']==0;self.emit('block','source',other='attacker',value=int(allowed));self.emit('advance_combat');self.resolve();self.at('attacker','blocked',int(allowed));self.emit('combat_damage')
        if allowed:
            ap,_=self.stats('source');_,bt=self.stats('attacker')
            if ap>=bt or self.id==ASSASSIN and ap>0:self.move('attacker',GRAVE)
            else:self.entities['attacker']['damage']+=max(0,ap)
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def piper_entry(self,accept):
        self.entry('piper');self.next_turn();self.next_turn();self.fund(self.owner,(0,0,0,1,0,0));self.emit('require_can_activate','piper',value=1);self.emit('activate','piper',value=1)
        self.entities['piper']['tapped']=1;self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1)
        self.emit('choose_zone_card',player=self.owner,value=self.id);self.emit('choose_dialog',player=self.owner,value=int(not accept));self.resolve();self.move('source',FIELD);self.plus['source']=int(accept);self.entities['source']['sick']=1
        self.emit('bind_permanent_copy','source',player=self.owner,value=self.id,index=0);self.state()
    def rider(self):
        c,m=self.id,self.scene
        if c==EXAVA:
            if m=='opposing_counter':
                self.next_turn();self.entry('ally');self.grow('ally');self.fight(['anchor'],rejected=['ally']);return
            self.entry('ally')
            if m!='team_zero_counter':self.grow('ally')
            if m=='team_counter_removed':self.remove_counters('ally')
            if m=='team_source_removed':
                self.cast_start('kill','source');self.resolve();self.move('kill',GRAVE);self.move('source',GRAVE);self.state();self.fight(['anchor'],rejected=['ally']);return
            active=['source','ally']if self.plus['ally']else['source'];rejected=[]if self.plus['ally']else['ally']
            self.fight(active,blocker='blocker',rejected=rejected);return
        if c not in INTRINSIC_HASTE:self.next_turn();self.next_turn()
        self.fight(['source'],blocker='blocker'if'blocker'in self.cards else None,ground='ground'in self.cards)
    def run(self):
        m=self.scene;self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        if m in('short_fee','wrong_color'):
            due=list(cost_from_oracle(self.oracle[self.name]));i=next(i for i in range(1,6)if due[i]);due[i]-=1
            if m=='wrong_color':due[2 if i!=2 else 5]+=1
            self.fund(self.owner,due);self.emit('cast','source',value=0);self.state();self.emit('assert_unused_choices',value=0);return
        if m.startswith('piper_'):self.piper_entry(m=='piper_accept')
        else:
            decline=m in('decline','block_decline','external_counter','minus_only_block','temporary_power_block','rider_decline','rider_external_counter')or m=='rider_control'and self.id in(HELLSTEED,DRAKE,THUG)
            if m=='countered':
                self.emit('choose_dialog',player=self.owner,value=0);self.cast_start('source');self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('counter',GRAVE);self.move('source',GRAVE);self.state()
            else:self.entry('source',accept=not decline)
        if m in('external_counter','rider_external_counter'):self.grow('source')
        if m in('clear_block','rider_counter_removed'):self.remove_counters('source')
        if m=='minus_only_block':self.minus_counter()
        if m=='reentry':
            self.cast_start('bounce','source');self.resolve();self.move('bounce',GRAVE);self.move('source',HAND);self.plus['source']=self.minus['source']=0;self.emit('bind_hand_copy','source',player=self.owner,value=self.id,index=0);self.state();self.entry('source',accept=False)
        if m.startswith('block_')or m in('clear_block','external_counter','minus_only_block','temporary_power_block'):self.defense()
        if m.startswith('rider_')or m.startswith('team_')or m=='opposing_counter':self.rider()
        if m=='temporary_power_block':self.emit('cleanup');self.temp['source']=0;self.emit('refresh');self.resolve();self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for variant in selected:
        mode,p=variant.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run();assert all(flags==0 for r,who,z,i,flags in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=928,setup=[dict(ref=r,name=names[i],player=who,zone=ZONES[z])for r,who,z,i,flags in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS)))
    return out
