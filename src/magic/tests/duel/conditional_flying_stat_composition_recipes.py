"""Whole conditional-Flying rules through actual paid qualifying actions."""
from pathlib import Path
from functools import lru_cache
import json
from recipes import cost_from_oracle
from landwalk_suppression_combat_riders_recipes import Board as Ledger

FAMILY='conditional_flying_stat_composition';PREFIX='ConditionalFlyingStatCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
TINKER,BOGGART,STORMBLADE,OSPREY,GRIFFIN,APPRENTICE,LIGHTWALKER,CORSAIR=14064,9084,10268,4129,11816,10789,14952,18235
IDS=(TINKER,BOGGART,STORMBLADE,OSPREY,GRIFFIN,APPRENTICE,LIGHTWALKER,CORSAIR)
CONTROL=[(TINKER,'artifact',0),(BOGGART,'faerie',1),(STORMBLADE,'multicolor_UB',0),(OSPREY,'enchanted',1),(GRIFFIN,'griffin_creature',0),(APPRENTICE,'equipped',1),(LIGHTWALKER,'real_plus_counter',0),(CORSAIR,'attacking',1)]
MODES={c:(m,)for c,m,p in CONTROL}
MODEL={TINKER:('owned_artifact',0,0),BOGGART:('owned_faerie_permanent',1,1),STORMBLADE:('another_owned_multicolor_permanent',1,1),OSPREY:('actually_enchanted',0,0),GRIFFIN:('owned_griffin_creature',3,3),APPRENTICE:('actually_equipped',1,1),LIGHTWALKER:('actual_self_plus_counter',0,0),CORSAIR:('actually_attacking',0,0)}
WITNESSES={'Darksteel Relic','Scryb Sprites','Watchwolf','Holy Strength','Wild Griffin','Bonesplitter','Hunger of the Howlpack','Grizzly Bears'}
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
COLOR_BITS={'B':2,'U':4,'G':8,'R':16,'W':32}
GAPS={c:[
 'One actual paid positive predicate control only, not full matrix certification. Whole normal primary Oracle/registry and honest normal witnesses; complete negative/controller/lifetime/defense/alternate-cost and replay intentions remain for root-calibrated expansion.',
 'Real own-main source and qualifier casts, actual attachment/equip/counter spell or attack declaration, exact printed independent PT bonuses and mana/stack/zone/tap/life receipts. Scheduled turns mature the actual source. No Flying/state/counter/history setter or manufactured callback/token.',
 'No unentered keyword or counter sentinel, arbitrary AI allocation, unsupported partial-blocker priority, hidden layer read or automatic-trigger-category claim. Flying is actual ground-block rejection at completed combat. Whole conditional Oracle remains intact.'
 ]for c in IDS}
GAPS[TINKER]+=['Actual normal0 Darksteel Relic has no mana ability. Both typed artifact scopes and real qualifier loss await full matrix; no negative budget assumption ignores an untapped mana provider.']
GAPS[BOGGART]+=['Scryb Sprites is an actual normal Creature—Faerie, not the token-name Cloud Sprite. Full Oracle says Faerie PERMANENT; Kindred noncreature Faerie Tauntings remains an independent matrix intention, never narrowed to Creature.']
GAPS[STORMBLADE]+=['Printed hybrid {W/B}{U} keeps both legal UB and UW intentions. This actual control funds onlyUB, letting the source real custom charge_mana_multi_a pay its legal available branch. Source printed colors are B/U/W regardless of spent colors. Source alone does not qualify ANOTHER; the actualGW Watchwolf does. Both-funded strategic preference is not a rules-known expectation.']
GAPS[OSPREY]+=['ActualW Holy Strength attaches, adds its independent1/2 and enables source Flying. Equipment is not an Aura, and opposite-controller Auras/source loss remain separate whole-rule matrix intentions.']
GAPS[GRIFFIN]+=['Wild Griffin is a normal registered secondary card_dummy witness for printed Griffin creature type,2/2/Flying; not a newly enrolled substantive primary. This predicate needs a Griffin CREATURE, unlike Boggart any Faerie permanent.']
GAPS[APPRENTICE]+=['Real1 Bonesplitter cast and actual sorcery-speed equip1; independent Equipment2/0 plus intrinsic1/1 gives source4/2. No attached state setter or foreign Equip target. Reattach/removal and Equipment-controller-independent continuation remain matrix intentions.']
GAPS[LIGHTWALKER]+=['ActualG Hunger of the Howlpack in a fresh no-death turn puts one real plus counter. Independent counter1/1 makes3/2; the primary adds only Flying. Counter removal, actual Forced Adaptation upkeep route and other-creature-counter negatives await expansion. No synthetic Morbid tracker or raw hand counter read.']
GAPS[CORSAIR]+=['Actual source attack declaration enables Flying only while attacking. Rest/defense/end-combat/later-turn loss and fresh sickness contrasts remain original intentions. No preloaded attacking flag or keyword setter.']

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if c not in IDS or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal conditional Flying primary required')
    predicate,dp,dt=MODEL[c]
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],power=int(r['power']),toughness=int(r['toughness']),predicate=predicate,conditional_power=dp,conditional_toughness=dt)
def variants(s):return [f'{m}_{p}'for m in MODES[s['csvid']]for p in(0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole conditional Flying declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses'}or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid']for x in p['sources'].values()}!=set(IDS):raise ValueError('exact eight-pilot/whole-witness scope required')
    for group in('sources','witnesses'):
        for n,x in p[group].items():
            if not exact(x['oracle'],oracle.get(n))or not exact(x['registry'],rows.get(n))or x['oracle']['layout']!='normal':raise ValueError('whole normal pin changed: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])

class Board(Ledger):
    def build(self):
        c,p,q=self.id,self.owner,self.foe
        self.on=False;self.plus=0;self.equipped=False;self.enchanted=False;self.attack_declared=False
        qualifier={TINKER:'Darksteel Relic',BOGGART:'Scryb Sprites',STORMBLADE:'Watchwolf',OSPREY:'Holy Strength',GRIFFIN:'Wild Griffin',APPRENTICE:'Bonesplitter',LIGHTWALKER:'Hunger of the Howlpack'}
        if c in qualifier:self.add('qualifier',qualifier[c],p,HAND)
        self.add('ground','Grizzly Bears',q)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        p,t=self.base[r]
        if r=='source':
            if self.on:dp,dt=MODEL[self.id][1:];p+=dp;t+=dt
            if self.enchanted:p+=1;t+=2
            if self.equipped:p+=2
            p+=self.plus;t+=self.plus
        return p,t
    def fee(self,r):
        if r=='source'and self.id==STORMBLADE:return [0,1,1,0,0,0]
        rec=self.oracle[self.cards[r][0]]
        return list(ZERO)if rec['mana_cost']=='{0}'else cost_from_oracle(rec)
    def start(self,r,target=None):
        name,p,z=self.cards[r];assert z==HAND
        if 'Instant'not in self.oracle[name]['type_line']:assert p==self.active
        fee=self.fee(r);self.fund(p,fee)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast',r,value=1);self.pools[p]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1)
    def entry(self,r):
        self.start(r);self.resolve();self.move(r,FIELD)
        if 'Creature'in self.oracle[self.cards[r][0]]['type_line']:self.entities[r]['sick']=1
        if r=='qualifier'and self.id in(TINKER,BOGGART,STORMBLADE,GRIFFIN):self.on=True
        self.state()
    def state(self):
        super().state()
        if self.cards['source'][2]==FIELD:
            record=self.oracle[self.name]
            self.emit('assert_matching_permanents',player=self.owner,index=self.id,prop='artifact',value=int('Artifact'in record['type_line']))
            self.emit('assert_matching_permanents',player=self.owner,index=self.id,prop='color',value=sum(COLOR_BITS[c]for c in record['colors']))
            if self.id==LIGHTWALKER:self.emit('assert_counter','source',counter_kind='plus1',value=self.plus)
    def qualify(self):
        c=self.id
        if c==CORSAIR:return
        if c in(TINKER,BOGGART,STORMBLADE,GRIFFIN):self.entry('qualifier');return
        if c in(OSPREY,LIGHTWALKER):
            self.start('qualifier','source');self.resolve();self.move('qualifier',FIELD if c==OSPREY else GRAVE)
            if c==OSPREY:self.enchanted=True
            else:self.plus=1
            self.on=True;self.state();return
        self.entry('qualifier');self.fund(self.owner,(1,0,0,0,0,0));self.emit('require_can_activate','qualifier',value=1)
        self.emit('choose_target','source',player=self.owner);self.emit('activate','qualifier',value=1);self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1)
        self.resolve();self.equipped=True;self.on=True;self.state()
    def fight(self):
        assert self.active==self.owner and not self.entities['source']['sick']
        self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=1;self.attack_declared=True
        self.emit('finish_attackers');self.resolve();self.at('source','attacking',1)
        self.emit('begin_blockers');self.emit('block','ground',other='source',value=0)
        self.emit('advance_combat');self.resolve();self.at('source','blocked',0);self.at('ground','blocking_count',0)
        self.emit('combat_damage');self.life[self.foe]-=self.stats('source')[0]
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.attack_declared=False;self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        self.entry('source');self.qualify();self.next_turn();self.next_turn();self.fight();self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=932,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out

# Eight calibrated positives retain their original builder and metadata.
_positive_expand=expand
PILOT_IDS=IDS
CUB,TRAINEE,FISH=6782,8136,18686
FOLLOWERS=(CUB,TRAINEE,FISH);KIND={c:c for c in PILOT_IDS};KIND.update({CUB:APPRENTICE,TRAINEE:OSPREY,FISH:CORSAIR})
IDS=PILOT_IDS+FOLLOWERS
FOLLOW_CONTROL=[(CUB,'equipped',0),(TRAINEE,'enchanted',1),(FISH,'attacking',0)];FRESH_CONTROL=FOLLOW_CONTROL
for c in FOLLOWERS:
    parent=KIND[c];MODEL[c]=MODEL[parent];MODES[c]=MODES[parent];GAPS[c]=list(GAPS[parent])+['Exact registered callback follower: whole local printed mana/PT/type/color record supplies parameters, without a new semantic clause or inferred runtime pass.']
COMMON=('unqualified','flying_blocker','reach_blocker','defend_flyer','defend_ground','fresh_source','reentry','returned_after_attack','countered_source','short_source','control_change','replay')
PRESENCE=(TINKER,BOGGART,STORMBLADE,GRIFFIN)
for c in IDS:
    MODES[c]+=COMMON
    if KIND[c]!=CORSAIR:MODES[c]+=('qualifier_removed','after_attack','after_block','countered_qualifier')
    else:MODES[c]+=('repeat_attacks',)
    if KIND[c]in PRESENCE:MODES[c]+=('opposing_qualifier','nonqualifier','multiple_qualifiers')
    if KIND[c]in(OSPREY,APPRENTICE):MODES[c]+=('qualifier_on_other','multiple_qualifiers')
    if KIND[c]==APPRENTICE:MODES[c]+=('unattached','aura_only','short_equip','reattach')
    if KIND[c]==OSPREY:MODES[c]+=('equipment_only',)
MODES[TINKER]+=('artifact_creature',)
MODES[BOGGART]+=('faerie_noncreature',)
MODES[STORMBLADE]+=('multicolor_noncreature','color_identity_only','payment_UW')
MODES[LIGHTWALKER]+=('other_counter','two_counters','counter_removed','upkeep_counter')
WITNESSES.update({'Faerie Tauntings','Sterling Grove','Forced Adaptation','Vampire Hexmage','Griffin Sentinel','Sliver Construct','Selesnya Cluestone','Spellbook','Bone Saw','Unholy Strength','Giant Spider','Unsummon','Boomerang','Counterspell','Control Magic'})
MATRIX_GAPS=[
 'Whole exact eleven primary Oracle/registry records. Three followers use the exact pilot callbacks and rule text with only printed cost/PT/type/color parameters; they receive real controls and complete runtime outcomes, never inferred passes.',
 'Actual paid legal own-main spells, real Equip fees/targets, live typed/color/controller qualifiers, actual Hunger/Forced Adaptation counters and Vampire Hexmage removal, actual scheduled turns/upkeep, declared attack and completed block. No synthetic Flying/attachment/counter/history state.',
 'Faerie is any owned Faerie PERMANENT, including real Kindred Enchantment Faerie Tauntings; Griffin specifically needs a Griffin CREATURE. Source alone is not ANOTHER multicolored permanent, and multicolor identity alone is not multicolor card color.',
 'Independent Holy Strength/Unholy Strength and Equipment/counter PT are counted separately from the primary conditional bonus. Multiple qualifying permanents or attachments grant the primary bonus only once. Real Aura/Equipment owner versus host controller and new-object reentry are preserved.',
 'Esper custom UB and UW payments are measured separately with one affordable branch. The original both-funded preference intention stays held: no unoffered menu or prescribed AI payment preference is a rules-known claim.',
 'Ground/Flying/Reach and attack/defense/rest roles use actual combat, including Flying lost before or after a completed legal block. No raw keyword getter, partial-blocker priority, arbitrary multi-block allocation or fake attacking flag.',
 'The secondary normal Wild Griffin/Griffin Sentinel witnesses use printed native type/PT/Flying (and Sentinel vigilance when relevant); card_dummy is not enrolled as a substantive primary. Optional Faerie Tauntings search/life actions are never forced or inferred; its casts occur on its controller own turn.',
 'Forced Adaptation uses actual own upkeep after real scheduled turn and untap; Hunger counter1 uses a fresh no-death turn, with no fabricated Morbid tracker. Counter getters occur only on actual entered objects. Exact simultaneous trigger ordering/inside-callback priority and hidden layer state remain held.',
 'Reentry physically rebinds the original owner hand object and resets new-object tap/sickness/counters. Source control through real Control Magic retains real original ownership; independent Aura/Equipment may remain controlled by a different player.'
]

class FollowerBoard(Board):
    def build(self):
        c,p,q=KIND[self.id],self.owner,self.foe
        self.on=False;self.plus=0;self.equipped=False;self.enchanted=False;self.attack_declared=False
        name={OSPREY:'Holy Strength',APPRENTICE:'Bonesplitter'}
        if c in name:self.add('qualifier',name[c],p,HAND)
        self.add('ground','Grizzly Bears',q)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def qualify(self):
        c=KIND[self.id]
        if c==CORSAIR:return
        if c==OSPREY:
            self.start('qualifier','source');self.resolve();self.move('qualifier',FIELD);self.enchanted=True;self.on=True;self.state();return
        self.entry('qualifier');self.fund(self.owner,(1,0,0,0,0,0));self.emit('require_can_activate','qualifier',value=1);self.emit('choose_target','source',player=self.owner);self.emit('activate','qualifier',value=1)
        self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.equipped=True;self.on=True;self.state()

class MatrixBoard(Board):
    def build(self):
        self.kind=KIND[self.id];k,p,q=self.kind,self.owner,self.foe
        self.scene=('flying_blocker'if k==CORSAIR else'qualifier_removed')if self.mode=='replay'else self.mode;m=self.scene
        self.auras={};self.equipment={};self.counters={};self.attacking=set();self.returned_once=False
        self.attacker=q if m=='control_change'else p
        names={TINKER:'Darksteel Relic',BOGGART:'Scryb Sprites',STORMBLADE:'Watchwolf',OSPREY:'Holy Strength',GRIFFIN:'Wild Griffin',APPRENTICE:'Bonesplitter',LIGHTWALKER:'Hunger of the Howlpack'}
        qual=names.get(k)
        if m=='nonqualifier':qual='Grizzly Bears'
        if m=='artifact_creature':qual='Sliver Construct'
        if m=='faerie_noncreature':qual='Faerie Tauntings'
        if m=='multicolor_noncreature':qual='Sterling Grove'
        if m=='color_identity_only':qual='Selesnya Cluestone'
        if m=='upkeep_counter':qual='Forced Adaptation'
        if m=='aura_only':qual='Holy Strength'
        if m=='equipment_only':qual='Bonesplitter'
        if qual:self.add('qualifier',qual,q if m=='opposing_qualifier'else p,HAND)
        blocker='Scryb Sprites'if m in('flying_blocker','defend_flyer')or m=='unqualified'and k==CORSAIR else'Giant Spider'if m in('reach_blocker','after_block')else'Grizzly Bears'
        self.add('ground',blocker,1-self.attacker)
        if m=='multiple_qualifiers':self.add('qualifier2',{TINKER:'Bonesplitter',BOGGART:'Faerie Tauntings',STORMBLADE:'Sterling Grove',GRIFFIN:'Griffin Sentinel',OSPREY:'Unholy Strength',APPRENTICE:'Bone Saw'}[k],p,HAND)
        if m in('qualifier_on_other','other_counter','reattach'):self.add('host','Grizzly Bears',p,HAND)
        if m=='fresh_source':self.add('other','Grizzly Bears',p)
        if m=='two_counters':self.add('qualifier2','Hunger of the Howlpack',p,HAND)
        if m in('qualifier_removed','after_attack','after_block','counter_removed'):
            if k==LIGHTWALKER:self.add('remover','Vampire Hexmage',p,HAND)
            else:self.add('removal','Unsummon'if k in(BOGGART,STORMBLADE,GRIFFIN)else'Boomerang',p,HAND)
        if m in('reentry','returned_after_attack'):self.add('return','Unsummon',p,HAND)
        if m in('countered_source','countered_qualifier'):self.add('counter','Counterspell',q,HAND)
        if m=='control_change':self.add('control','Control Magic',q,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def condition(self):
        if self.cards['source'][2]!=FIELD:return False
        k=self.kind;controller=self.cards['source'][1]
        if k==CORSAIR:return 'source'in self.attacking
        if k==LIGHTWALKER:return self.counters.get('source',0)>0
        if k==OSPREY:return any(t=='source'and self.cards[r][2]==FIELD for r,t in self.auras.items())
        if k==APPRENTICE:return any(t=='source'and self.cards[r][2]==FIELD for r,t in self.equipment.items())
        for r,(n,p,z)in self.cards.items():
            if z!=FIELD or p!=controller:continue
            rec=self.oracle[n];types=rec['type_line'];subtypes=types.split('—')[-1].split()
            if k==TINKER and'Artifact'in types:return True
            if k==BOGGART and'Faerie'in subtypes:return True
            if k==GRIFFIN and'Creature'in types and'Griffin'in subtypes:return True
            if k==STORMBLADE and r!='source'and len(rec['colors'])>1:return True
        return False
    def stats(self,r):
        p,t=self.base[r]
        if r=='source'and self.condition():dp,dt=MODEL[self.id][1:];p+=dp;t+=dt
        p+=self.counters.get(r,0);t+=self.counters.get(r,0)
        for aura,target in self.auras.items():
            if target==r and self.cards[aura][2]==FIELD:
                if self.cards[aura][0]=='Holy Strength':p+=1;t+=2
                if self.cards[aura][0]=='Unholy Strength':p+=2;t+=1
        for eq,target in self.equipment.items():
            if target==r and self.cards[eq][2]==FIELD:p+=2 if self.cards[eq][0]=='Bonesplitter'else 1
        return p,t
    def state(self):
        Ledger.state(self)
        if self.cards['source'][2]==FIELD:
            rec=self.oracle[self.name];controller=self.cards['source'][1]
            self.emit('assert_matching_permanents',player=controller,index=self.id,prop='artifact',value=int('Artifact'in rec['type_line']))
            self.emit('assert_matching_permanents',player=controller,index=self.id,prop='color',value=sum(COLOR_BITS[c]for c in rec['colors']))
            if self.kind==LIGHTWALKER:self.emit('assert_counter','source',counter_kind='plus1',value=self.counters.get('source',0))
    def fee(self,r):
        if r=='source'and self.kind==STORMBLADE:return [0,0,1,0,0,1]if self.scene=='payment_UW'else[0,1,1,0,0,0]
        rec=self.oracle[self.cards[r][0]];return list(ZERO)if rec['mana_cost']=='{0}'else cost_from_oracle(rec)
    def start(self,r,target=None,*,response=False):
        n,p,z=self.cards[r];assert z==HAND
        if 'Instant'not in self.oracle[n]['type_line']:assert p==self.active
        self.fund(p,self.fee(r))
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast_response'if response else'cast',r,value=1);self.pools[p]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=2 if response else 1)
    def entry(self,r):
        self.start(r);self.resolve();self.move(r,FIELD)
        self.entities[r]['tapped']=0
        if 'Creature'in self.oracle[self.cards[r][0]]['type_line']:self.entities[r].update(sick=1,damage=0)
        self.state()
    def equip(self,r,target):
        self.fund(self.cards[r][1],(1,0,0,0,0,0));self.emit('require_can_activate',r,value=1);self.emit('choose_target',target,player=self.cards[r][1]);self.emit('activate',r,value=1)
        self.pools[self.cards[r][1]]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.equipment[r]=target;self.state()
    def qualify_ref(self,r,target='source',*,countered=False):
        name=self.cards[r][0];rec=self.oracle[name]
        if 'Aura'in rec['type_line']or name=='Hunger of the Howlpack':
            self.start(r,target)
            if countered:
                self.emit('announce_spell',r);self.start('counter',response=True);self.resolve(True);self.move(r,GRAVE);self.move('counter',GRAVE);self.state();return
            self.resolve();self.move(r,FIELD if'Aura'in rec['type_line']else GRAVE)
            if name=='Hunger of the Howlpack':self.counters[target]=self.counters.get(target,0)+1
            else:self.auras[r]=target
            self.state();return
        if countered:
            self.start(r);self.emit('announce_spell',r);self.start('counter',response=True);self.resolve(True);self.move(r,GRAVE);self.move('counter',GRAVE);self.state();return
        self.entry(r)
        if 'Equipment'in rec['type_line']and self.scene!='unattached':self.equip(r,target)
    def qualify(self):
        m=self.scene
        if self.kind==CORSAIR or m in('unqualified','countered_source','short_source'):return
        if m in('qualifier_on_other','other_counter','reattach'):self.entry('host')
        if self.cards['qualifier'][1]!=self.active:self.next_turn()
        if m=='short_equip':
            self.entry('qualifier');self.fund(self.owner,ZERO);self.emit('activate','qualifier',value=0);self.state();return
        self.qualify_ref('qualifier','host'if m in('qualifier_on_other','other_counter')else'source',countered=m=='countered_qualifier')
        if m in('multiple_qualifiers','two_counters'):self.qualify_ref('qualifier2')
        if 'remover'in self.cards:self.entry('remover')
    def next_turn(self):
        if self.scene!='upkeep_counter':return Ledger.next_turn(self)
        self.fund(0,ZERO);self.fund(1,ZERO);self.emit('advance_scheduled_turn',value=1-self.active);self.active=1-self.active
        for r,(n,p,z)in self.cards.items():
            if z==FIELD:
                if 'damage'in self.entities[r]:self.entities[r]['damage']=0
                if p==self.active:
                    self.entities[r]['tapped']=0
                    if 'sick'in self.entities[r]:self.entities[r]['sick']=0
        self.emit('untap_step',player=self.active);self.emit('upkeep_step',player=self.active);self.resolve()
        for r,target in self.auras.items():
            if self.cards[r][0]=='Forced Adaptation'and self.cards[r][2]==FIELD and self.cards[r][1]==self.active:self.counters[target]=self.counters.get(target,0)+1
        self.emit('turn',player=self.active,value=0);self.state()
    def mature(self):
        controller=self.cards['source'][1]
        if self.active!=controller:self.next_turn()
        if self.entities['source']['sick']:self.next_turn();self.next_turn()
    def bounce(self,r,spell):
        self.start(spell,r);self.resolve();self.move(spell,GRAVE);self.move(r,HAND)
        self.auras.pop(r,None);self.equipment.pop(r,None)
        if r=='source':
            self.counters['source']=0
            for aura,target in list(self.auras.items()):
                if target=='source':self.move(aura,GRAVE);del self.auras[aura]
            for eq,target in list(self.equipment.items()):
                if target=='source':self.equipment[eq]=None
        self.attacking.discard(r);self.emit('bind_hand',r,player=self.owners[r],value=self.rows[self.cards[r][0]]['csvid']);self.at(r,'in_hand',1);self.state()
    def remove_qualifier(self):
        if self.kind!=LIGHTWALKER:self.bounce('qualifier','removal');return
        self.fund(self.owner,ZERO);self.emit('require_can_activate','remover',value=1);self.emit('choose_target','source',player=self.owner);self.emit('activate','remover',value=1)
        self.move('remover',GRAVE);self.emit('assert_stack',value=1);self.resolve();self.counters['source']=0;self.state()
    def transfer(self):
        if self.active!=self.foe:self.next_turn()
        self.start('control','source');self.resolve();self.move('control',FIELD);self.auras['control']='source';self.cards['source'][1]=self.foe;self.entities['source']['sick']=1
        self.emit('bind_permanent_copy','source',player=self.foe,value=self.id,index=0);self.state()
    def combat(self,*,defense=False,fresh=False):
        source='other'if fresh else'ground'if defense else'source';blocker='source'if defense else'ground'
        controller=self.cards[source][1];assert controller==self.active
        self.emit('begin_attackers')
        if fresh:self.emit('attack','source',value=0)
        self.emit('attack',source,value=1);self.entities[source]['tapped']=1;self.attacking.add(source);self.emit('finish_attackers');self.resolve();self.at(source,'attacking',1)
        if self.scene=='returned_after_attack'and not self.returned_once:
            self.returned_once=True
            self.bounce('source','return');self.emit('begin_blockers');self.emit('advance_combat');self.resolve();self.emit('combat_damage');self.finish_damage();return
        if self.scene=='after_attack':self.remove_qualifier()
        self.emit('begin_blockers')
        source_flying=self.condition();opposing=self.oracle[self.cards['ground'][0]]
        allowed=(source_flying if'Flying'in opposing['keywords']else True)if defense else True if fresh else not source_flying or bool({'Flying','Reach'}&set(opposing['keywords']))
        self.emit('block',blocker,other=source,value=int(allowed));self.emit('advance_combat');self.resolve();self.at(source,'blocked',int(allowed));self.at(blocker,'blocking_count',int(allowed))
        if self.scene=='after_block':self.remove_qualifier();self.at(source,'blocked',1)
        self.emit('combat_damage');ap,at=self.stats(source)
        if not allowed:self.life[1-controller]-=ap
        else:
            bp,bt=self.stats(blocker)
            if ap>=bt:self.retire_creature(blocker)
            else:self.entities[blocker]['damage']=ap
            if bp>=at:self.retire_creature(source)
            else:self.entities[source]['damage']=bp
        self.finish_damage()
    def retire_creature(self,r):
        self.move(r,GRAVE)
        for aura,target in list(self.auras.items()):
            if target==r and self.cards[aura][2]==FIELD:self.move(aura,GRAVE);del self.auras[aura]
        for eq,target in list(self.equipment.items()):
            if target==r:self.equipment[eq]=None
    def finish_damage(self):
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.attacking.clear();self.state()
    def run(self):
        m=self.scene;self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        if m=='short_source':
            fee=self.fee('source');fee[next(i for i in range(1,6)if fee[i])]-=1;self.fund(self.owner,fee);self.emit('cast','source',value=0);self.state();self.emit('assert_unused_choices',value=0);return
        if m=='countered_source':
            self.start('source');self.emit('announce_spell','source');self.start('counter',response=True);self.resolve(True);self.move('source',GRAVE);self.move('counter',GRAVE);self.state()
        else:
            self.entry('source');self.qualify()
            if m=='reentry':self.bounce('source','return');self.entry('source')
            if m=='control_change':self.transfer()
            defense=m in('defend_flyer','defend_ground')or m=='unqualified'and self.kind==CORSAIR
            if defense:
                if self.active!=self.foe:self.next_turn()
                self.combat(defense=True)
            elif m=='fresh_source':self.combat(fresh=True)
            else:
                self.mature()
                if m in('qualifier_removed','counter_removed'):self.remove_qualifier()
                self.combat()
                if m=='reattach':self.equip('qualifier','host');self.next_turn();self.next_turn();self.combat()
                if m=='repeat_attacks':self.next_turn();self.next_turn();self.combat()
                if m=='returned_after_attack':self.entry('source');self.mature();self.combat()
        if self.mode=='replay':
            import copy
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1)
        if cid in PILOT_IDS and mode==CONTROL[PILOT_IDS.index(cid)][1]:out.extend(_positive_expand(name,cid,d,shape,[v],rows,oracle));continue
        positive=cid in FOLLOWERS and mode==next(m for c,m,p in FOLLOW_CONTROL if c==cid)
        b=(FollowerBoard if positive else MatrixBoard)(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=932,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid]if positive else MATRIX_GAPS)))
    return out
