"""Five whole keyword Archetypes: paid team grant and opposing keyword loss."""
from pathlib import Path
from functools import lru_cache
import json
from landwalk_suppression_combat_riders_recipes import Board as Ledger
from recipes import cost_from_oracle

FAMILY='team_keyword_exclusion_archetypes';PREFIX='TeamKeywordExclusionArchetypesRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
AGGRESSION,COURAGE,ENDURANCE,FINALITY,IMAGINATION=13662,13663,13664,13665,13666
IDS=(AGGRESSION,COURAGE,ENDURANCE,FINALITY,IMAGINATION)
KEYWORD={AGGRESSION:'trample',COURAGE:'first strike',ENDURANCE:'hexproof',FINALITY:'deathtouch',IMAGINATION:'flying'}
CONTROL=[(AGGRESSION,'trample_and_opposing_loss',0),(COURAGE,'first_strike_and_opposing_loss',1),(ENDURANCE,'hexproof_and_opposing_loss',0),(FINALITY,'deathtouch_and_opposing_loss',1),(IMAGINATION,'flying_and_opposing_loss',0)]
MODES={c:(v,)for c,v,p in CONTROL}
WITNESSES={'Grizzly Bears',"Garruk's Companion",'Youthful Knight','Sacred Wolf','Giant Scorpion','Scryb Sprites','Giant Growth','Unsummon'}
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
COLOR_BITS={'B':2,'U':4,'G':8,'R':16,'W':32}
GAPS={c:[
 'One substantive diagnostic control only, not complete matrix certification. Whole normal primary Oracle/registry and actual normal witnesses. Actual paid own source/team creatures plus actual opposing natural keyword creature distinguish team grant and opposing loss; all printed cannot-have/gain wording is preserved.',
 'Real legal own-main casts, exact payments, scheduled maturity, native completed combat or exact simple target-creature legality plus positive paid spell. No keyword/player_bits/state/counter setter or hidden keyword getter.',
 'Separate actual later grants while source remains, both seats/controller/source lifetime/ability loss/reentry, owner contrasts and replay remain original matrix intentions pending calibration. No prospective Known from the helper approximation comment.',
 'No arbitrary AI damage allocation, illegal selector, partial-blocker priority, pause inside first-strike damage or multiplayer conclusion. Unobserved temporal/timestamp intentions remain held, never weaker Oracle substitutions.'
 ]for c in IDS}
GAPS[AGGRESSION]+=['Two completed single blocks followed by actual paid blocker return retain blocked1 with no remaining blockers. Granted own Trample forces2 damage, opposing printed Trample is lost and forces0. No optional overassignment/spill policy is prescribed. Both returned creatures are physically rebound in their real owner hands.']
GAPS[COURAGE]+=['Actual own2/2 Bears gains First strike while opposing printed2/1 Youthful Knight loses it. Bears kills Knight in first-strike damage and survives with0 damage; keeping opposing First strike would instead kill Bears. No timing getter or mid-damage priority is inferred.']
GAPS[ENDURANCE]+=['Plain Giant Growth exact target-creature contract matches supported can_target_creature. Opposing probe cannot target own Bears, own probe can; opposing natural Sacred Wolf is targetable by own real paid Giant Growth. All independent temporary3/3 and actual cleanup expiry are observed. Never queue an illegal opposing target.']
GAPS[FINALITY]+=['Source2/3 gains Deathtouch and opposing printed1/3 Giant Scorpion loses it. Two actual source damage kills toughness3 Scorpion; its1 damage leaves source alive with1 damage. Neither arbitrary allocation nor a generic destroy proxy explains this result.']
GAPS[IMAGINATION]+=['Actual own Bears gains Flying and opposing printed Flying Scryb Sprites loses it. That now-ground Sprite cannot block the Flying Bears. If either own grant or opposing loss failed, this block would be legal. Reach and new-grant contrasts await full matrix.']

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,v,p):return f'{PREFIX}_{c}_{v}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if c not in IDS or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal Archetype required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],power=int(r['power']),toughness=int(r['toughness']),keyword=KEYWORD[c],scope='owned_creatures_gain_opposing_creatures_lose_and_cannot_gain')
def variants(s):return [f'{v}_{p}'for v in MODES[s['csvid']]for p in(0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole Archetype declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses'}or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid']for x in p['sources'].values()}!=set(IDS):raise ValueError('exact five-source/whole-witness scope required')
    for group in('sources','witnesses'):
        for n,x in p[group].items():
            if not exact(x['oracle'],oracle.get(n))or not exact(x['registry'],rows.get(n))or x['oracle']['layout']!='normal':raise ValueError('whole normal pin changed: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])

class Board(Ledger):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.temp={}
        if c!=FINALITY:self.add('ally','Grizzly Bears',p,HAND)
        if c==AGGRESSION:
            self.add('blocker','Grizzly Bears',q);self.add('enemy',"Garruk's Companion",q,HAND);self.add('return','Unsummon',p,HAND);self.add('return_other','Unsummon',q,HAND)
        else:
            enemy={COURAGE:'Youthful Knight',ENDURANCE:'Sacred Wolf',FINALITY:'Giant Scorpion',IMAGINATION:'Scryb Sprites'}[c];self.add('enemy',enemy,q,HAND)
        if c==ENDURANCE:
            self.add('probe_own','Giant Growth',p,HAND);self.add('probe_other','Giant Growth',q,HAND);self.add('probe_spare','Giant Growth',p,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        a,b=self.base[r];bonus=self.temp.get(r,0);return a+bonus,b+bonus
    def state(self):
        super().state()
        if self.cards['source'][2]==FIELD:
            rec=self.oracle[self.name];self.emit('assert_matching_permanents',player=self.owner,index=self.id,prop='artifact',value=0)
            self.emit('assert_matching_permanents',player=self.owner,index=self.id,prop='color',value=sum(COLOR_BITS[c]for c in rec['colors']))
    def entry(self,r):
        assert self.cards[r][1]==self.active
        self.cast_start(r);self.resolve();self.move(r,FIELD);self.entities[r].update(tapped=0,sick=1,damage=0);self.state()
    def finish_damage(self):
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def start_combat(self,attacker,blocker,*,allowed):
        assert self.cards[attacker][1]==self.active and not self.entities[attacker]['sick']
        self.emit('begin_attackers');self.emit('attack',attacker,value=1);self.entities[attacker]['tapped']=1;self.emit('finish_attackers');self.resolve();self.at(attacker,'attacking',1)
        self.emit('begin_blockers');self.emit('block',blocker,other=attacker,value=int(allowed));self.emit('advance_combat');self.resolve();self.at(attacker,'blocked',int(allowed));self.at(blocker,'blocking_count',int(allowed))
    def blocker_return_combat(self,attacker,blocker,spell,damage):
        self.start_combat(attacker,blocker,allowed=True)
        self.cast_start(spell,blocker);self.resolve();self.move(spell,GRAVE);self.move(blocker,HAND)
        self.emit('bind_hand',blocker,player=self.owners[blocker],value=self.rows[self.cards[blocker][0]]['csvid']);self.at(blocker,'in_hand',1);self.at(attacker,'blocked',1);self.state()
        self.emit('combat_damage');self.life[1-self.cards[attacker][1]]-=damage;self.finish_damage()
    def aggression(self):
        self.entry('ally');self.next_turn();self.next_turn();self.blocker_return_combat('ally','blocker','return',2)
        self.next_turn();self.entry('enemy');self.next_turn();self.next_turn();self.blocker_return_combat('enemy','ally','return_other',0)
    def ordinary_combat(self,attacker,blocker,*,allowed,first=False,deathtouch=False):
        self.start_combat(attacker,blocker,allowed=allowed);self.emit('combat_damage');ap,at=self.stats(attacker)
        if not allowed:self.life[1-self.cards[attacker][1]]-=ap
        else:
            bp,bt=self.stats(blocker);dead=ap>=bt or deathtouch and ap>0
            if dead:self.move(blocker,GRAVE)
            else:self.entities[blocker]['damage']=ap
            if not(first and dead):
                if bp>=at:self.move(attacker,GRAVE)
                else:self.entities[attacker]['damage']=bp
        self.finish_damage()
    def hexproof(self):
        self.emit('can_target_creature','probe_other',other='ally',value=0);self.emit('can_target_creature','probe_own',other='ally',value=1);self.emit('can_target_creature','probe_own',other='enemy',value=1)
        self.cast_start('probe_own','enemy');self.resolve();self.move('probe_own',GRAVE);self.temp['enemy']=3;self.state()
        self.emit('cleanup');self.emit('refresh');self.resolve();self.temp['enemy']=0;self.state()
        self.emit('can_target_creature','probe_other',other='ally',value=0);self.emit('can_target_creature','probe_spare',other='enemy',value=1)
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state();self.entry('source')
        if self.id==AGGRESSION:self.aggression()
        else:
            if self.id!=FINALITY:self.entry('ally')
            self.next_turn();self.entry('enemy');self.next_turn()
            if self.id==ENDURANCE:self.hexproof()
            elif self.id==COURAGE:self.ordinary_combat('ally','enemy',allowed=True,first=True)
            elif self.id==FINALITY:self.ordinary_combat('source','enemy',allowed=True,deathtouch=True)
            else:self.ordinary_combat('ally','enemy',allowed=False)
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=933,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out

# Keep original control expansion and its FULL annotation byte-semantically exact.
_controls_expand=expand
GRANT={AGGRESSION:"Predator's Strike",COURAGE:'Kindled Fury',ENDURANCE:"Ranger's Guile",FINALITY:'Touch of Moonglove',IMAGINATION:'Jump'}
COMMON=('without_source','source_removed','source_bounced','source_reentry','later_gain','grant_before_source','friendly_gain','source_blank','blank_expiry','late_recipient','recipient_reentry','source_tapped','countered_source','short_fee','replay')
for c in IDS:MODES[c]+=COMMON+(()if c==ENDURANCE else('source_control',))
WITNESSES.update(set(GRANT.values())|{'Disenchant','Humble','Twiddle','Counterspell','Control Magic','Armored Cancrix'})
FRESH_CONTROL=[(c,'later_gain',p)for c,_,p in CONTROL]
MATRIX_GAPS=[
 'Whole pinned normal Archetypes and all printed grant/loss/cannot-gain clauses. Actual paid legal source, spells, source/recipient entry and physical owner return; both seats, actual scheduled maturity and completed single-block combat. No keyword/state/player_bits/counter/history injection.',
 'Existing natural opposing keywords, actual later opposing and friendly keyword grants, paid grant before source entry, real source removal/return/reentry/blanking/expiry/tapping, real Counterspell and exact colored-fee shortage. Temporary spell P/T and Moonglove death-life rider retain independent Oracle receipts.',
 'Control Magic transfers four source Archetypes to their actual opposing controller and reverses team scope. Endurance enemy Control Magic is barred by its own Hexproof; a distinct voluntary transfer/multiple-target contract is an unexecuted original hold, not an illegal target or guessed chooser.',
 'No arbitrary AI multi-block assignment, exact keyword getters, multiplayer, inside-first-strike priority, ability-target trigger identity, or same-turn post-prevented-grant resurrection assertion. The latter temporal draft from the source approximation comment remains unexecuted and is never a prospective Known.',
 'Giant Growth has exactly the generic supported target-creature query contract. Ranger Guile targets an actual own creature; no illegal choice is queued. Source effects after cleanup, new source-object entry, actual mana/stack/physical zones and recipient controllers are checked independently.'
]

class Matrix(Board):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene='later_gain'if self.mode=='replay'else self.mode;m=self.scene
        self.temp={};self.granted=set();self.blanked=False;self.auras={}
        self.add('ally','Armored Cancrix'if c==FINALITY and m in('later_gain','grant_before_source')else'Grizzly Bears',p,HAND if m=='late_recipient'else FIELD)
        self.add('enemy',{AGGRESSION:"Garruk's Companion",COURAGE:'Youthful Knight',ENDURANCE:'Sacred Wolf',FINALITY:'Giant Scorpion',IMAGINATION:'Scryb Sprites'}[c],q,HAND if m=='late_recipient'else FIELD)
        if c==AGGRESSION:self.add('blocker_return','Unsummon',p,HAND)
        if m in('source_removed',):self.add('remove','Disenchant',p,HAND)
        if m in('source_bounced','source_reentry'):self.add('return_source','Unsummon',p,HAND)
        if m=='recipient_reentry':self.add('return_recipient','Unsummon',p,HAND)
        if m in('later_gain','grant_before_source','friendly_gain'):self.add('grant',GRANT[c],p if m=='friendly_gain'else q,HAND)
        if m in('source_blank','blank_expiry'):self.add('blank','Humble',p,HAND)
        if m=='source_tapped':self.add('tap','Twiddle',p,HAND)
        if m=='countered_source':self.add('counter','Counterspell',q,HAND)
        if m=='source_control':self.add('control','Control Magic',q,HAND)
        if c==ENDURANCE:
            self.add('probe_own','Giant Growth',p,HAND);self.add('probe_other','Giant Growth',q,HAND);self.add('probe_spare','Giant Growth',p,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        if r=='source'and self.blanked:return 0,1
        a,b=self.base[r];dp,dt=self.temp.get(r,(0,0));return a+dp,b+dt
    def state(self):
        Ledger.state(self)
        if self.cards['source'][2]==FIELD:
            controller=self.cards['source'][1]
            self.emit('assert_matching_permanents',player=controller,index=self.id,prop='artifact',value=0)
            self.emit('assert_matching_permanents',player=controller,index=self.id,prop='color',value=sum(COLOR_BITS[c]for c in self.oracle[self.name]['colors']))
    def has_keyword(self,r):
        if r=='source'and self.blanked:return False
        if self.cards['source'][2]==FIELD and not self.blanked:return self.cards[r][1]==self.cards['source'][1]
        return r in self.granted or KEYWORD[self.id].capitalize()in self.oracle[self.cards[r][0]]['keywords'] or KEYWORD[self.id]in [x.lower()for x in self.oracle[self.cards[r][0]]['keywords']]
    def paid_instant(self,r,target):
        self.cast_start(r,target);self.resolve();self.move(r,GRAVE)
    def grant(self):
        target='ally'if self.scene=='friendly_gain'else'enemy';self.paid_instant('grant',target)
        bonus={AGGRESSION:(3,3),COURAGE:(1,0),ENDURANCE:(1,1),FINALITY:(1,0),IMAGINATION:(0,0)}[self.id]
        self.temp[target]=bonus;self.granted.add(target);self.state()
    def bounce(self,r,spell):
        self.paid_instant(spell,r);self.move(r,HAND);self.temp.pop(r,None);self.granted.discard(r)
        self.emit('bind_hand',r,player=self.owners[r],value=self.rows[self.cards[r][0]]['csvid']);self.at(r,'in_hand',1);self.state()
    def settle_combat(self):
        c=self.id;a,b='ally','enemy';allowed=not(c==IMAGINATION and self.has_keyword(a)and not self.has_keyword(b))
        self.start_combat(a,b,allowed=allowed)
        if c==AGGRESSION:
            self.bounce(b,'blocker_return');self.at(a,'blocked',1);self.emit('combat_damage');self.life[self.foe]-=self.stats(a)[0]if self.has_keyword(a)else 0
        else:
            self.emit('combat_damage');ap,at=self.stats(a);bp,bt=self.stats(b)
            if not allowed:self.life[self.foe]-=ap
            else:
                af=c==COURAGE and self.has_keyword(a);bf=c==COURAGE and self.has_keyword(b)
                ak=ap>=bt or c==FINALITY and self.has_keyword(a)and ap>0
                bk=bp>=at or c==FINALITY and self.has_keyword(b)and bp>0
                ah=not(bf and not af and bk);bh=not(af and not bf and ak)
                if ah:
                    if ak:self.move(b,GRAVE)
                    else:self.entities[b]['damage']=ap
                if bh:
                    if bk:self.move(a,GRAVE)
                    else:self.entities[a]['damage']=bp
                if c==FINALITY and'grant'in self.cards:
                    t='ally'if self.scene=='friendly_gain'else'enemy';victim=b if t==a else a
                    if self.cards[victim][2]==GRAVE and(ah if t==a else bh):self.life[self.owners[victim]]-=2
        self.finish_damage()
        if self.temp or self.blanked:
            self.emit('cleanup');self.emit('refresh');self.resolve();self.temp.clear();self.granted.clear();self.blanked=False
            for r,e in self.entities.items():
                if self.cards[r][2]==FIELD and'damage'in e:e['damage']=0
            self.state()
    def targeting(self):
        own=self.has_keyword('ally');enemy=self.has_keyword('enemy')
        self.emit('can_target_creature','probe_other',other='ally',value=int(not own));self.emit('can_target_creature','probe_own',other='ally',value=1)
        self.emit('can_target_creature','probe_own',other='enemy',value=int(not enemy))
        target='ally'if enemy else'enemy';self.paid_instant('probe_own',target);dp,dt=self.temp.get(target,(0,0));self.temp[target]=(dp+3,dt+3);self.state()
        self.emit('cleanup');self.emit('refresh');self.resolve();self.temp.clear();self.granted.clear();self.blanked=False
        for r,e in self.entities.items():
            if self.cards[r][2]==FIELD and'damage'in e:e['damage']=0
        self.state();self.emit('can_target_creature','probe_other',other='ally',value=int(not self.has_keyword('ally')));self.emit('can_target_creature','probe_spare',other='enemy',value=int(not self.has_keyword('enemy')))
    def scenario(self):
        m=self.scene
        if m=='short_fee':
            fee=cost_from_oracle(self.oracle[self.name]);fee[next(i for i in range(1,6)if fee[i])]-=1;self.fund(self.owner,fee);self.emit('cast','source',value=0);self.state();return
        if m=='grant_before_source':self.grant()
        if m=='countered_source':
            self.cast_start('source');self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('source',GRAVE);self.move('counter',GRAVE);self.state()
        elif m!='without_source':self.entry('source')
        if m=='late_recipient':self.entry('ally');self.next_turn();self.entry('enemy');self.next_turn()
        if m=='source_removed':self.paid_instant('remove','source');self.move('source',GRAVE);self.state()
        if m in('source_bounced','source_reentry'):
            self.bounce('source','return_source')
            if m=='source_reentry':self.entry('source')
        if m=='recipient_reentry':self.bounce('ally','return_recipient');self.entry('ally');self.next_turn();self.next_turn()
        if m=='source_control':
            self.next_turn();self.cast_start('control','source');self.resolve();self.move('control',FIELD);self.auras['control']='source';self.cards['source'][1]=self.foe;self.entities['source']['sick']=1;self.emit('bind_permanent_copy','source',player=self.foe,value=self.id,index=0);self.state();self.next_turn()
        if m in('source_blank','blank_expiry'):
            self.paid_instant('blank','source');self.blanked=True;self.state()
            if m=='blank_expiry':
                self.emit('cleanup');self.emit('refresh');self.resolve();self.blanked=False;self.state()
                # Cleanup is a real terminal phase, not a legal combat entry.
                # Reach another own main phase through the actual scheduler.
                if self.id!=ENDURANCE:self.next_turn();self.next_turn()
        if m=='source_tapped':
            self.cast_start('tap','source');self.emit('choose_dialog',player=self.owner,value=0);self.resolve();self.move('tap',GRAVE);self.entities['source']['tapped']=1;self.state()
        if m in('later_gain','friendly_gain'):self.grant()
        if self.id==ENDURANCE:self.targeting()
        else:self.settle_combat()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        self.scenario()
        if self.mode=='replay':
            import copy
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1)
        if mode in {v for c,v,p in CONTROL if c==cid}:out.extend(_controls_expand(name,cid,d,shape,[v],rows,oracle));continue
        b=Matrix(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=933,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=MATRIX_GAPS)))
    return out
