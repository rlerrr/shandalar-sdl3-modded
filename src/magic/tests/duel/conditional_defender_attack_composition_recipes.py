"""Whole pinned conditional Defender permissions through actual paid combat."""
from pathlib import Path
from functools import lru_cache
import json
from recipes import cost_from_oracle
from landwalk_suppression_combat_riders_recipes import Board as Ledger

FAMILY='conditional_defender_attack_composition';PREFIX='ConditionalDefenderAttackCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
OGRE,PILLAR,SPIRE,WATCHER=12782,13784,11532,14921
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
MODES={OGRE:('gate',),PILLAR:('enchanted',),SPIRE:('metalcraft',),WATCHER:('formidable',)}
CONTROL=[(c,m,p)for c in MODES for m in MODES[c]for p in(0,1)]
WITNESSES={'Azorius Guildgate','Holy Strength','Memnite','Ornithopter','Darksteel Relic','Grizzly Bears','Walking Corpse'}
GAPS={c:[
 'Sparse paid-effect controls only; not full matrix certification. Full exact source Oracle and registry, real qualifying Gate/Aura/artifact arrivals or actual owned power8, real paid source and printedG activation, scheduled aging, completed declarations and ordinary damage. No type/keyword/counter/history/attack-state setters.',
 'Direct Defender/Gate aliases and an independent Aura attachment getter are not claimed. Gate is the actual pinned registered Gate land; Aura uses actual paid target/entry and independent+1/+2. Actual attack eligibility and resulting combat are the permission witnesses.',
 'All actual creature casts use a legal own main and real fees; zero-cost artifact witnesses use exact{0}, not fabricated artifact counts. Artifact and Creature preliminary raw CAN_CAST callbacks are not complete legal casting probes.',
 'Opposing-controller gates, unenchanted/other-Aura/Pacifism, threshold transitions, postdeclaration departure, real expiry/reentry/replay and negative-power Formidable are retained whole-card matrix intentions, not weakened or claimed by these controls.',
 'No multiplayer, inaccessible inside-callback priority or arbitrary AI optional repeat/mode inference. An unoffered input or strategy is never a rules-known signature.'
 ]for c in MODES}

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if c not in MODES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal conditional Defender required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],power=int(r['power']),toughness=int(r['toughness']),condition={OGRE:'owned_gate',PILLAR:'enchanted',SPIRE:'owned_artifacts_three',WATCHER:'owned_power_eight_paid_green_until_eot'}[c])
def variants(s):return [f'{m}_{p}'for m in MODES[s['csvid']]for p in(0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('whole exact conditional Defender declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    pin=profiles()
    if set(pin)!={'sources','witnesses'}or set(pin['witnesses'])!=WITNESSES or {x['registry']['csvid']for x in pin['sources'].values()}!=set(MODES):raise ValueError('whole exact Defender source/witness scope required')
    for group in('sources','witnesses'):
        for n,x in pin[group].items():
            if not exact(x['oracle'],oracle.get(n))or not exact(x['registry'],rows.get(n)):raise ValueError('whole pin changed: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])

class Board(Ledger):
    def build(self):
        self.shape=classify(self.oracle[self.name],self.id);self.enchanted=False
        if self.id==OGRE:self.add('gate','Azorius Guildgate',self.owner,HAND)
        if self.id==PILLAR:self.add('aura','Holy Strength',self.owner,HAND)
        if self.id==SPIRE:
            for r,n in(('artifact0','Memnite'),('artifact1','Ornithopter'),('artifact2','Darksteel Relic')):self.add(r,n,self.owner,HAND)
        if self.id==WATCHER:
            for r,n in(('ally0','Grizzly Bears'),('ally1','Walking Corpse'),('ally2','Memnite')):self.add(r,n,self.owner,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        p,t=self.base[r]
        if r=='source':
            if self.id==PILLAR and self.enchanted:p+=1;t+=2
            if self.id==SPIRE and sum(who==self.owner and z==FIELD and 'Artifact'in self.oracle[n]['type_line']for n,who,z in self.cards.values())>=3:p+=2;t+=2
        return p,t
    def state(self):
        super().state()
        if self.cards['source'][2]==FIELD:self.emit('assert_counter','source',counter_kind='plus1',value=0)
    def paid_entry(self,r,target=None):
        n,p,z=self.cards[r];assert z==HAND
        if self.oracle[n]['mana_cost']=='{0}':
            self.fund(p,ZERO);self.emit('cast',r,value=1);self.observe_mana();self.emit('assert_stack',value=1)
        else:self.cast_start(r,target)
        self.resolve();self.move(r,FIELD)
        if 'Creature'in self.oracle[n]['type_line']:self.entities[r]['sick']=1
        if r=='aura':self.enchanted=True
        self.state()
    def qualify(self):
        if self.id==OGRE:
            self.emit('play_land','gate',value=1);self.move('gate',FIELD);self.entities['gate']['tapped']=1;self.state()
        elif self.id==PILLAR:self.paid_entry('aura','source')
        elif self.id==SPIRE:
            for r in('artifact0','artifact1','artifact2'):self.paid_entry(r)
        elif self.id==WATCHER:
            for r in('ally0','ally1','ally2'):self.paid_entry(r)
    def pay_permission(self):
        assert self.id==WATCHER and sum(self.stats(r)[0]for r,e in self.entities.items()if self.cards[r][1]==self.owner and self.cards[r][2]==FIELD and 'power'in e)==8
        self.fund(self.owner,(0,0,0,1,0,0));self.emit('can_activate','source',value=1);self.emit('activate','source',value=1)
        self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.state()
    def combat(self):
        self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.at('source','attacking',1);self.emit('begin_blockers');self.emit('advance_combat');self.resolve();self.at('source','blocked',0)
        self.emit('combat_damage');self.life[self.foe]-=self.stats('source')[0];self.emit('refresh');self.resolve();self.state()
        self.emit('end_combat');self.resolve();self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        self.paid_entry('source');self.qualify();self.next_turn();self.next_turn()
        if self.id==WATCHER:self.pay_permission()
        self.combat();self.emit('assert_unused_choices',value=0)

# The original positive controls above are retained byte-semantically. New
# variants use a separate board and never change their setup or receipts.
POSITIVE={c:MODES[c][0]for c in MODES}
COMMON=('baseline','source_fresh','source_tapped','source_block','source_reentry','next_turn','short_fee','countered','replay')
EXTRA={
 OGRE:('foe_gate','ordinary_land','gate_removed','gate_reentry','removed_after_attack'),
 PILLAR:('other_aura','foe_aura','aura_removed','pacifism','removed_after_attack'),
 SPIRE:('two_artifacts','foe_artifacts','artifact_leaves','tapped_artifact','removed_after_attack'),
 WATCHER:('power_seven','foe_power','threshold_no_payment','short_activation','paid_then_power_lost','growth_threshold','negative_power')}
for c in MODES:MODES[c]+=COMMON+EXTRA[c]
WITNESSES.update({'Kraken Hatchling','Forest','Boomerang','Unsummon','Disenchant','Pacifism','Twiddle','Counterspell','Giant Growth','Hill Giant','Char-Rumbler'})
MATRIX_GAPS=[
 'Whole exact normal printed source and bounded witness records. Actual lawful main casts, actual owned/foreign Gate/Aura/artifact/power conditions and completed attack/block/combat, source fees andG activation, scheduled turn/untap lifecycle. No counter/keyword/type/permission/history setter.',
 'Actual attack eligibility is the permission witness; direct Defender/Gate aliases and independent Aura-attachment getter are not claimed. A0-power intrinsic Kraken Hatchling completes negative declarations without changing artifact or power thresholds or assuming AI damage allocation.',
 'Condition loss before declaration reimposes Defender; loss after legal declaration does not undo an attacker. Spire damage uses actual current power. Watcher condition is an activation restriction, while a resolved permission lasts until cleanup even after power loss. Permission grants no Haste and removes no independent Pacifism restriction.',
 'Real source bounce uses owner-hand rebind; source reentry is a new sick object. Holy Strength goes to graveyard when its host leaves. No transformed-CSVID observer or source identity alias is used. Exact physical ledgers and supported counter0 on live source only.',
 'Optional no-benefit AI repeats, multiplayer and responses above a pending activation without an actual supported spell priority are held. No callback injection or guessed optional selector. Negative activation guards retain correct Oracle payment/admission, but no unexecuted tail is independently certified if an earlier prerequisite differs.',
 'Formidable negative-power intent uses real paid printed-1/3 Char-Rumbler. Printed sum includes its negative power; the positive-only production helper is a source caution, not an inferred known before actual capture. Witness Double strike/pump is not claimed as extra enrolled coverage.'
]

class MatrixBoard(Board):
    def build(self):
        super().build();self.scene=POSITIVE[self.id]if self.mode=='replay'else self.mode
        self.aura_target=None;self.temp={};self.permission=False;m=self.scene;p,q=self.owner,self.foe
        deny={'baseline','source_tapped','source_fresh','ordinary_land','foe_gate','gate_removed','other_aura','aura_removed','pacifism','two_artifacts','foe_artifacts','artifact_leaves','power_seven','foe_power','threshold_no_payment','short_activation','negative_power'}
        if m in deny or m=='next_turn'and self.id==WATCHER or m=='source_reentry'and self.id in(PILLAR,WATCHER):self.add('standby','Kraken Hatchling',p)
        if m=='source_block':self.add('enemy','Hill Giant',q)
        if m in('source_tapped','tapped_artifact'):self.add('tap_spell','Twiddle',p,HAND)
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        if m=='ordinary_land':self.add('ordinary','Forest',p,HAND)
        if m in('gate_removed','gate_reentry')or m=='removed_after_attack'and self.id==OGRE:self.add('return_condition','Boomerang',p,HAND)
        if m in('aura_removed','removed_after_attack')and self.id==PILLAR:self.add('remove_aura','Disenchant',p,HAND)
        if m in('artifact_leaves','paid_then_power_lost')or m=='removed_after_attack'and self.id==SPIRE:self.add('return_condition','Unsummon',p,HAND)
        if m=='source_reentry':self.add('return_source','Unsummon',p,HAND)
        if m=='growth_threshold':self.add('growth','Giant Growth',p,HAND)
        if m=='other_aura':self.add('other','Grizzly Bears',p)
        if m=='pacifism':self.replace('aura','Pacifism')
        if m=='negative_power':self.replace('ally1','Hill Giant');self.replace('ally2','Char-Rumbler')
        if m=='foe_gate':self.rehome('gate',q)
        if m=='foe_aura':self.rehome('aura',q)
        if m=='foe_artifacts':
            for r in('artifact0','artifact1','artifact2'):self.rehome(r,q)
        if m=='foe_power':
            for r in('ally0','ally1','ally2'):self.rehome(r,q)
            self.add('foe_extra','Hill Giant',q,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def replace(self,r,n):
        p,z=self.cards[r][1:];self.setup=[s for s in self.setup if s[0]!=r];del self.cards[r];del self.entities[r];del self.owners[r];self.add(r,n,p,z)
    def rehome(self,r,p):
        self.cards[r][1]=p;self.owners[r]=p;self.setup=[(ref,p if ref==r else who,z,c,f)for ref,who,z,c,f in self.setup]
    def stats(self,r):
        p,t=super().stats(r)
        if self.aura_target==r and r!='source'and self.cards['aura'][2]==FIELD:p+=1;t+=2
        a,b=self.temp.get(r,(0,0));return p+a,t+b
    def paid_entry(self,r,target=None):
        n,p,z=self.cards[r];assert z==HAND
        if self.oracle[n]['mana_cost']=='{0}':
            self.fund(p,ZERO);self.emit('cast',r,value=1);self.observe_mana();self.emit('assert_stack',value=1)
        else:self.cast_start(r,target)
        self.resolve();self.move(r,FIELD)
        if 'Creature'in self.oracle[n]['type_line']:self.entities[r]['sick']=1
        if r=='aura':self.aura_target=target;self.enchanted=target=='source'and n=='Holy Strength'
        self.state()
    def play_gate(self):
        self.emit('play_land','gate',value=1);self.move('gate',FIELD);self.entities['gate']['tapped']=1;self.state()
    def qualify(self):
        m=self.scene
        if m in('baseline','source_block','ordinary_land'):return
        if self.id==OGRE:self.play_gate()
        elif self.id==PILLAR:self.paid_entry('aura','other'if m=='other_aura'else'source')
        elif self.id==SPIRE:
            for r in(('artifact0','artifact1')if m=='two_artifacts'else('artifact0','artifact1','artifact2')):self.paid_entry(r)
        elif self.id==WATCHER:
            for r in(('ally0','ally1')if m in('power_seven','growth_threshold')else('ally0','ally1','ally2')):self.paid_entry(r)
            if m=='foe_power':self.paid_entry('foe_extra')
    def instant(self,r,target):
        self.cast_start(r,target);self.resolve();self.move(r,GRAVE)
        n=self.cards[r][0]
        if n in('Unsummon','Boomerang'):
            self.move(target,HAND)
            if target=='source':
                self.permission=False
                if self.id==PILLAR and self.cards['aura'][2]==FIELD:self.move('aura',GRAVE);self.enchanted=False;self.aura_target=None
        elif n=='Disenchant':self.move(target,GRAVE);self.enchanted=False;self.aura_target=None
        elif n=='Twiddle':self.entities[target]['tapped']=1
        elif n=='Giant Growth':self.temp[target]=(3,3)
        self.state()
    def tap_spell(self,target):
        self.cast_start('tap_spell',target);self.emit('choose_dialog',player=self.owner,value=0);self.resolve();self.move('tap_spell',GRAVE);self.entities[target]['tapped']=1;self.state()
    def drop_condition(self):
        if self.id==OGRE:self.instant('return_condition','gate')
        elif self.id==PILLAR:self.instant('remove_aura','aura')
        elif self.id==SPIRE:self.instant('return_condition','artifact0')
    def pay_permission(self):
        total=sum(self.stats(r)[0]for r,e in self.entities.items()if self.cards[r][1]==self.owner and self.cards[r][2]==FIELD and 'power'in e);assert total>=8
        self.fund(self.owner,(0,0,0,1,0,0));self.emit('can_activate','source',value=1);self.emit('activate','source',value=1)
        self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.permission=True;self.state()
    def reject_activation(self,*,empty=False):
        self.fund(self.owner,ZERO if empty else(0,0,0,1,0,0));self.emit('can_activate','source',value=0);self.emit('activate','source',value=0)
        # Resolve only the actual stack if a wrong native admission occurred;
        # this keeps the correct rejection/resource receipts protocol-clean.
        self.resolve();self.state();self.fund(self.owner,ZERO);self.observe_mana()
    def combat(self,allowed=True,after_declaration=False):
        self.emit('begin_attackers');self.emit('attack','source',value=int(allowed))
        if allowed:self.entities['source']['tapped']=1
        else:self.emit('attack','standby',value=1);self.entities['standby']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.at('source','attacking',int(allowed))
        if after_declaration:self.drop_condition();self.at('source','attacking',1)
        self.emit('begin_blockers');self.emit('advance_combat');self.resolve()
        if allowed:self.at('source','blocked',0)
        self.emit('combat_damage')
        if allowed:self.life[self.foe]-=self.stats('source')[0]
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def source_block(self):
        self.next_turn();self.emit('begin_attackers');self.emit('attack','enemy',value=1);self.entities['enemy']['tapped']=1;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block','source',other='enemy',value=1);self.emit('advance_combat');self.resolve();self.at('enemy','blocked',1);self.emit('combat_damage')
        sp,st=self.stats('source');ep,et=self.stats('enemy')
        if sp>=et:self.move('enemy',GRAVE)
        else:self.entities['enemy']['damage']=sp
        if ep>=st:self.move('source',GRAVE)
        else:self.entities['source']['damage']=ep
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def cleanup(self):
        self.emit('cleanup');self.temp.clear();self.permission=False
        for e in self.entities.values():
            if 'damage'in e:e['damage']=0
        self.emit('refresh');self.resolve();self.state()
    def scenario(self):
        m,c=self.scene,self.id
        if m=='short_fee':
            fee=cost_from_oracle(self.oracle[self.name]);fee[0]-=1;assert fee[0]>=0;self.fund(self.owner,fee);self.emit('cast','source',value=0);self.state();return
        if m=='countered':
            self.cast_start('source');self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('source',GRAVE);self.move('counter',GRAVE);self.state();return
        self.paid_entry('source')
        foreign=m in('foe_gate','foe_aura','foe_artifacts','foe_power')
        if foreign:self.next_turn()
        self.qualify()
        if m=='ordinary_land':self.emit('play_land','ordinary',value=1);self.move('ordinary',FIELD);self.state()
        if m=='source_block':self.source_block();return
        if m=='source_fresh':
            if self.id==WATCHER:self.pay_permission()
            self.combat(False);return
        if foreign:self.next_turn()
        else:self.next_turn();self.next_turn()
        allowed=m not in('baseline','source_tapped','ordinary_land','foe_gate','gate_removed','other_aura','aura_removed','pacifism','two_artifacts','foe_artifacts','artifact_leaves','power_seven','foe_power','threshold_no_payment','short_activation','negative_power')
        if m=='source_tapped':self.tap_spell('source')
        if m=='tapped_artifact':self.tap_spell('artifact0')
        if m in('gate_removed','aura_removed','artifact_leaves'):self.drop_condition()
        if m=='gate_reentry':self.drop_condition();self.emit('bind_hand','gate',player=self.owner,value=self.rows['Azorius Guildgate']['csvid']);self.play_gate()
        if m=='growth_threshold':self.instant('growth','ally0')
        if c==WATCHER:
            if m in('power_seven','foe_power','negative_power'):self.reject_activation()
            elif m=='short_activation':self.reject_activation(empty=True)
            elif m not in('baseline','threshold_no_payment'):self.pay_permission()
            if m=='paid_then_power_lost':self.instant('return_condition','ally2')
        if m=='source_reentry':
            self.instant('return_source','source');self.emit('bind_hand','source',player=self.owner,value=c);self.paid_entry('source');self.next_turn();self.next_turn();allowed=c not in(PILLAR,WATCHER)
        self.combat(allowed,after_declaration=m=='removed_after_attack')
        if m=='growth_threshold':self.cleanup()
        if m=='next_turn':self.next_turn();self.next_turn();self.permission=False;self.combat(c!=WATCHER)
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        self.scenario();self.state()
        if self.mode=='replay':
            import copy
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=(Board if mode==POSITIVE[cid]else MatrixBoard)(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=925,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid]if mode==POSITIVE[cid]else MATRIX_GAPS)))
    return out
