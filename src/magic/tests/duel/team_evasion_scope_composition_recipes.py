"""Whole pinned team-evasion scopes, measured by real paid combat controls."""
from pathlib import Path
from functools import lru_cache
import json
from landwalk_suppression_combat_riders_recipes import Board as Ledger

FAMILY='team_evasion_scope_composition';PREFIX='TeamEvasionScopeCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
TANGLE,BOGGART,BELLIGERENT,SHIFTING,SUN,VELA=11208,9092,14073,6435,4258,12536
IDS=(TANGLE,BOGGART,BELLIGERENT,SHIFTING,SUN,VELA)
CONTROL=[(TANGLE,'green_intimidate',0),(BOGGART,'goblin_menace',1),(BELLIGERENT,'own_sliver_menace',0),(SHIFTING,'opposing_sliver',1),(SUN,'own_horsemanship',0),(VELA,'intimidate_bounce',1)]
MODES={c:(m,)for c,m,p in CONTROL}
MECHANISM={TANGLE:'own_other_green_intimidate',BOGGART:'own_goblin_or_elemental_menace',BELLIGERENT:'own_sliver_menace',SHIFTING:'all_slivers_blocked_only_by_slivers',SUN:'own_all_horsemanship',VELA:'own_other_intimidate_and_creature_leave_life'}
WITNESSES={'Grizzly Bears','Glory Seeker','Goblin Piker','Sliver Construct','Unsummon'}
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
GAPS={c:[
 'One paid positive diagnostic control only; not whole-matrix certification. Whole primary Oracle and registry remain pinned. Other printed source clauses and bilateral/negative/removal/replay contrasts remain original matrix intentions pending root calibration.',
 'Real legal main casts, exact fees, scheduled maturity, actual native attack/block and completed declaration, independent physical P/T, tapped, zone and life receipts. No keyword/type/history setters or direct callback injection.',
 'Menace is a completed-group rule. With only one available blocker native can reject the initial selection immediately; a provisional block result alone never certifies a completed legal block. No unsupported interruption between partial blocker selections.',
 'The source-only Metallic Sliver paid-witness draft is held because the pinned name is layout token with no mana cost. Actual paid Sliver Construct is an independent normal-card witness; no fabricated Metallic Oracle. Zero-power attacker menace-group edge, arbitrary AI multi-block assignment, unsupported trigger-priority/category probes and multiplayer remain held; never infer an Oracle failure from AI no-action or an unoffered input.'
 ]for c in IDS}
GAPS[TANGLE]+=['Actual GREEN Grizzly Bears has the grant; source intrinsic intimidate, other-color and shared-color/artifact blocker exceptions are separate full-matrix intentions. No internal keyword bit is a rules observer.']
GAPS[BOGGART]+=['Actual Goblin Piker has positive power and no intrinsic evasion. Elemental OR-branch, enemy tribes and source self remain original supported matrix intentions. No Goblin Raider cannot-block witness is substituted for a vanilla blocker.']
GAPS[BELLIGERENT]+=['Actual registered Sliver Construct is a normal printed artifact Sliver. Menace does not depend on artifact status; enemy Sliver versus owned nonsliver scopes await the full matrix.']
GAPS[SHIFTING]+=['Source is paid by owner1; an actual paid opposing Sliver Construct attacks on player0 own main after scheduled maturity. The global restriction benefits that opposing Sliver, while the source-owner vanilla blocker is rejected. A Sliver defender exception remains a separate matrix intent.']
GAPS[SUN]+=['Actual Bears has no printed horsemanship. Native physical ground-block rejection observes the grant; intrinsic horsemanship blocker, Flying-only contrast, source inclusion and opponent exclusion await the full matrix.']
GAPS[VELA]+=['After actual granted-intimidate combat, paid Unsummon returns the own Bears and mandatory Vela departure causes opponent life loss1. Rebind its real new hand object before ref assertions. Source own departure, death/exile and other-player/noncreature negatives remain original whole-rule intentions; each-opponent beyond two players is held.']

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if c not in IDS or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal team-evasion primary required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],power=int(r['power']),toughness=int(r['toughness']),mechanism=MECHANISM[c])
def variants(s):return [f'{m}_{p}'for m in MODES[s['csvid']]for p in(0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('exact whole team-evasion declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses'}or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid']for x in p['sources'].values()}!=set(IDS):raise ValueError('exact six-source/whole-witness scope required')
    for group in('sources','witnesses'):
        for n,x in p[group].items():
            if not exact(x['oracle'],oracle.get(n))or not exact(x['registry'],rows.get(n)):raise ValueError('whole pin changed: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])

class Board(Ledger):
    def build(self):
        c,p,q=self.id,self.owner,self.foe
        self.attacker=q if c==SHIFTING else p
        ally='Goblin Piker'if c==BOGGART else'Sliver Construct'if c in(BELLIGERENT,SHIFTING)else'Grizzly Bears'
        self.add('ally',ally,self.attacker,HAND)
        self.add('blocker','Glory Seeker',1-self.attacker)
        if c==VELA:self.add('return','Unsummon',p,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):return self.base[r]
    def paid_entry(self,r):
        assert self.cards[r][1]==self.active
        self.cast_start(r);self.resolve();self.move(r,FIELD);self.entities[r]['sick']=1;self.state()
    def combat(self):
        assert self.active==self.attacker and not self.entities['ally']['sick']
        self.emit('begin_attackers');self.emit('attack','ally',value=1);self.entities['ally']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.at('ally','attacking',1)
        self.emit('begin_blockers');self.emit('block','blocker',other='ally',value=0)
        self.emit('advance_combat');self.resolve();self.at('ally','blocked',0);self.at('blocker','blocking_count',0)
        self.emit('combat_damage');self.life[1-self.attacker]-=self.stats('ally')[0]
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def bounce(self):
        self.cast_start('return','ally');self.resolve();self.move('return',GRAVE);self.move('ally',HAND);self.life[self.foe]-=1
        self.emit('bind_hand','ally',player=self.owner,value=self.rows['Grizzly Bears']['csvid']);self.at('ally','in_hand',1);self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        self.paid_entry('source')
        if self.id==SHIFTING:self.next_turn()
        self.paid_entry('ally');self.next_turn();self.next_turn();self.combat()
        if self.id==VELA:self.bounce()
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=931,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return out

# Calibrated controls retain their original builder and exact BODY/FULL metadata.
_positive_expand=expand
COMMON=('source_self','baseline_no_source','source_bounced','source_destroyed','source_exiled','source_blanked','source_tapped','after_attack','reentry','late_entry','countered','short_fee','control_transfer','control_return','replay')
for c in IDS:MODES[c]+=COMMON+(()if c==SHIFTING else('opponent_recipient',))
for c in(TANGLE,VELA):MODES[c]+=('same_color_block','artifact_block','multicolor_shared','multicolor_different','colorless_ally','removed_after_block')
for c in(BOGGART,BELLIGERENT):MODES[c]+=('wrong_tribe','two_blockers','one_of_two')
MODES[BOGGART]+=('elemental_menace',)
MODES[SHIFTING]+=('non_sliver','sliver_blocker','artifact_blocker','removed_after_block')
MODES[SUN]+=('horse_blocker','flying_only','removed_after_block')
MODES[TANGLE]+=('wrong_color_recipient',)
MODES[VELA]+=('source_blue_block','source_black_block','own_creature_death','own_creature_exile','other_player_creature','own_noncreature','simultaneous_two','prevented_loss')
WITNESSES.update({'Earth Elemental','Watchwolf','Horned Turtle','Scathe Zombies','Wei Scout','Ornithopter','Phyrexian Walker','Darksteel Relic','Forest','Murder','Boomerang','Counterspell','Twiddle','Swords to Plowshares','Wrath of God','Safe Passage','Song of the Dryads','Control Magic'})
FRESH_CONTROL=[(TANGLE,'same_color_block',1),(BOGGART,'elemental_menace',0),(BELLIGERENT,'two_blockers',1),(SHIFTING,'sliver_blocker',0),(SUN,'horse_blocker',1),(VELA,'own_creature_death',0)]
MATRIX_GAPS=[
 'Whole exact six primary Oracle/registry records and all actual printed witnesses. Real paid legal main source/recipient casts, scheduled turns, actual native declaration and exact physical life/P/T/zone/tap receipts. No keyword/type/counter/history setters, manufactured tokens or fake callbacks.',
 'Bilateral controller/tribal/color/global scopes, actual same-color and artifact Intimidate exceptions, Horsemanship versus Flying, real source bounce/death/exile/blanking/tap/control/reentry, actual before-block and completed-block lifetime boundaries, independent costs/counters/replay.',
 'Menace one available blocker is rejected immediately. With two available, one provisional assignment is accepted but removed at completed declaration. A full two-block group is observed blocked1 before a real paid Unsummon returns its attacker; no arbitrary human/AI multi-block damage distribution is assumed.',
 'Do not infer Oracle simultaneity from the order of native provisional block calls. Priority between partial block selections and zero-power attacker Menace groups remain original unexecuted holds. Actual positive-power attackers and full-group finalization are covered.',
 'Song of the Dryads changes the native internal CSVID. Preserve the physical original object/ref, exact aggregate zones and source-not-creature probe; omit only transformed internal-CSVID multiplicity assumptions, never change its physical original name.',
 'Metallic Sliver name resolves to a pinned token record without mana cost. Original paid-Metallic intent remains held byte-exact in the calibrated authority; actual normal Sliver Construct is the distinct printed paid witness. No manufactured token or fabricated Oracle.',
 'Vela life loss is separate from damage. Real death/bounce/exile, source leave, simultaneous own creature deaths and foreign/noncreature negatives, actual Safe Passage prevention and real control/owner return are observed. Each-opponent beyond two players, inside-callback ordering and automatic trigger category remain unobserved.',
 'No arbitrary AI legend survivor identity or three-player choice is claimed. A later full legend-rule selector probe remains an explicit intention; full printed legendary types and all six source clauses stay pinned.'
]

class MatrixBoard(Board):
    def build(self):
        c,p,q=self.id,self.owner,self.foe
        self.scene=({TANGLE:'artifact_block',BOGGART:'two_blockers',BELLIGERENT:'two_blockers',SHIFTING:'sliver_blocker',SUN:'horse_blocker',VELA:'own_creature_death'}[c]if self.mode=='replay'else self.mode);m=self.scene
        self.attacker=q if m in('opponent_recipient','control_transfer','control_return')else p
        self.ref='source'if m in('source_self','source_blue_block','source_black_block')else'ally'
        self.source_is_forest=False
        ally='Goblin Piker'if c==BOGGART else'Sliver Construct'if c in(BELLIGERENT,SHIFTING)else'Grizzly Bears'
        if m in('wrong_tribe','non_sliver'):ally='Grizzly Bears'
        if m=='wrong_color_recipient':ally='Glory Seeker'
        if m.startswith('multicolor_'):ally='Watchwolf'
        if m=='colorless_ally':ally='Sliver Construct'
        if m=='elemental_menace':ally='Earth Elemental'
        blocker='Glory Seeker'
        if m=='same_color_block':blocker='Grizzly Bears'
        if m in('artifact_block','artifact_blocker'):blocker='Sliver Construct'if c!=SHIFTING else'Phyrexian Walker'
        if m=='multicolor_different':blocker='Horned Turtle'
        if m in('horse_blocker','removed_after_block')and c==SUN:blocker='Wei Scout'
        if m=='flying_only':blocker='Ornithopter'
        if m in('sliver_blocker','removed_after_block')and c==SHIFTING:blocker='Sliver Construct'
        if m=='removed_after_block'and c in(TANGLE,VELA):blocker='Grizzly Bears'
        if m=='source_blue_block':blocker='Horned Turtle'
        if m=='source_black_block':blocker='Scathe Zombies'
        self.add('ally',ally,self.attacker,HAND);self.add('blocker',blocker,1-self.attacker)
        if m in('two_blockers','one_of_two'):self.add('second','Phyrexian Walker',1-self.attacker)
        if m in('source_bounced','after_attack','reentry','removed_after_block','control_return','two_blockers','prevented_loss'):
            self.add('return','Unsummon',q if m=='control_return'else p,HAND)
        if m in('source_destroyed','own_creature_death','other_player_creature'):self.add('kill','Murder',p,HAND)
        if m in('source_exiled','own_creature_exile'):self.add('exile','Swords to Plowshares',p,HAND)
        if m=='source_blanked':self.add('blank','Song of the Dryads',p,HAND);self.add('probe','Murder',p,HAND)
        if m=='source_tapped':self.add('tap','Twiddle',p,HAND)
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        if m in('control_transfer','control_return'):self.add('control','Control Magic',q,HAND)
        if m=='other_player_creature':self.add('foreign','Grizzly Bears',q)
        if m=='own_noncreature':self.add('artifact','Darksteel Relic',p,HAND);self.add('return','Boomerang',p,HAND)
        if m=='simultaneous_two':self.add('sweep','Wrath of God',p,HAND)
        if m=='prevented_loss':self.add('prevention','Safe Passage',q,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def observes_printed_id(self,p,z,n):return not(self.source_is_forest and p==self.cards['source'][1]and z==FIELD and n==self.name)
    def paid_entry(self,r):
        assert self.cards[r][1]==self.active
        if self.oracle[self.cards[r][0]]['mana_cost']=='{0}':
            self.fund(self.active,ZERO);self.emit('cast',r,value=1);self.observe_mana();self.emit('assert_stack',value=1)
        else:self.cast_start(r)
        self.resolve();self.move(r,FIELD)
        if 'Creature'in self.oracle[self.cards[r][0]]['type_line']:self.entities[r]['sick']=1
        self.state()
    def leaves(self,changes):
        live=self.id==VELA and self.cards['source'][2]==FIELD and not self.source_is_forest
        controller=self.cards['source'][1]
        if live:self.life[1-controller]-=sum(self.cards[r][2]==FIELD and self.cards[r][1]==controller and 'Creature'in self.oracle[self.cards[r][0]]['type_line']for r,z in changes)
        for r,z in changes:self.move(r,z)
    def bounce_ref(self,r):
        self.cast_start('return',r);self.resolve();self.move('return',GRAVE);self.leaves([(r,HAND)])
        if r=='source'and self.scene=='control_return':self.move('control',GRAVE)
        self.emit('bind_hand',r,player=self.owners[r],value=self.rows[self.cards[r][0]]['csvid']);self.at(r,'in_hand',1);self.state()
    def remove_source(self):
        m=self.scene
        if m in('source_bounced','after_attack','removed_after_block','control_return'):self.bounce_ref('source');return
        spell='kill'if m=='source_destroyed'else'exile';self.cast_start(spell,'source');self.resolve();self.move(spell,GRAVE)
        if spell=='exile':self.life[self.cards['source'][1]]+=self.stats('source')[0]
        self.leaves([('source',GRAVE if spell=='kill'else EXILE)]);self.state()
    def transfer_source(self):
        self.cast_start('control','source');self.resolve();self.move('control',FIELD);self.cards['source'][1]=self.foe;self.entities['source']['sick']=1
        self.emit('bind_permanent_copy','source',player=self.foe,value=self.id,index=0);self.state()
    def qualified(self):
        c=self.id;r=self.ref;name,player,z=self.cards[r];record=self.oracle[name]
        live=self.cards['source'][2]==FIELD and not self.source_is_forest;src=self.cards['source'][1]
        # The independent predicates are pinned Oracle color/type text, never native flags.
        if c==TANGLE:return live and(r=='source'or player==src and'G'in record['colors'])
        if c==VELA:return live and player==src
        if c==SUN:return live and player==src
        sliver='Sliver'in record['type_line'].split('—')[-1].split()
        if c==SHIFTING:return live and sliver
        if c==BELLIGERENT:return live and player==src and sliver
        return live and player==src and any(t in record['type_line'].split('—')[-1].split()for t in('Goblin','Elemental'))
    def block_allowed(self):
        if not self.qualified():return True
        c=self.id;record=self.oracle[self.cards[self.ref][0]];block=self.oracle[self.cards['blocker'][0]]
        if c in(BOGGART,BELLIGERENT):return False
        if c==SHIFTING:return 'Sliver'in block['type_line'].split('—')[-1].split()
        if c==SUN:return 'Horsemanship'in block['keywords']
        return 'Artifact'in block['type_line']or bool(set(record['colors'])&set(block['colors']))
    def finish_damage(self):
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def fight(self):
        r,m=self.ref,self.scene;self.emit('begin_attackers');self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.at(r,'attacking',1)
        if m=='after_attack':self.remove_source()
        self.emit('begin_blockers');allowed=self.block_allowed()
        if m in('two_blockers','one_of_two'):
            self.emit('block','blocker',other=r,value=1)
            if m=='two_blockers':self.emit('block','second',other=r,value=1)
            self.emit('advance_combat');self.resolve();self.at(r,'blocked',int(m=='two_blockers'));self.at('blocker','blocking_count',int(m=='two_blockers'));self.at('second','blocking_count',int(m=='two_blockers'))
            if m=='two_blockers':
                self.bounce_ref(r);self.emit('combat_damage');self.finish_damage();return
            allowed=False
        else:
            self.emit('block','blocker',other=r,value=int(allowed));self.emit('advance_combat');self.resolve();self.at(r,'blocked',int(allowed));self.at('blocker','blocking_count',int(allowed))
        if m=='removed_after_block':self.remove_source();self.at(r,'blocked',1)
        self.emit('combat_damage');ap,at=self.stats(r)
        if not allowed:self.life[1-self.attacker]-=ap
        else:
            bp,bt=self.stats('blocker');changes=[]
            if ap>=bt:changes.append(('blocker',GRAVE))
            else:self.entities['blocker']['damage']=ap
            if bp>=at:changes.append((r,GRAVE))
            else:self.entities[r]['damage']=bp
            self.leaves(changes)
        self.finish_damage()
    def departure_scene(self):
        m=self.scene
        if m in('own_creature_death','own_creature_exile','other_player_creature'):
            ref='foreign'if m=='other_player_creature'else'ally';spell='exile'if m=='own_creature_exile'else'kill'
            self.cast_start(spell,ref);self.resolve();self.move(spell,GRAVE)
            if spell=='exile':self.life[self.cards[ref][1]]+=self.stats(ref)[0]
            self.leaves([(ref,EXILE if spell=='exile'else GRAVE)]);self.state();return
        if m=='own_noncreature':self.paid_entry('artifact');self.bounce_ref('artifact');return
        if m=='simultaneous_two':
            self.cast_start('sweep');self.resolve();self.move('sweep',GRAVE);self.leaves([(r,GRAVE)for r in('source','ally','blocker')]);self.state();return
        self.cast_start('prevention');self.resolve();self.move('prevention',GRAVE);self.state();self.bounce_ref('ally')
    def run(self):
        c,p,m=self.id,self.owner,self.scene;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        if m=='short_fee':
            from recipes import cost_from_oracle
            fee=cost_from_oracle(self.oracle[self.name]);fee[next(i for i in range(1,6)if fee[i])]-=1;self.fund(p,fee);self.emit('cast','source',value=0);self.state();self.emit('assert_unused_choices',value=0);return
        if m=='countered':
            self.cast_start('source');self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('source',GRAVE);self.move('counter',GRAVE);self.state()
        elif m!='baseline_no_source':self.paid_entry('source')
        if m=='reentry':self.bounce_ref('source');self.paid_entry('source')
        if m=='late_entry':self.next_turn();self.next_turn()
        if self.attacker!=self.active:self.next_turn()
        if m in('control_transfer','control_return'):self.transfer_source()
        if self.ref=='ally':self.paid_entry('ally')
        self.next_turn();self.next_turn()
        if m in('source_bounced','source_destroyed','source_exiled','control_return'):self.remove_source()
        if m=='source_blanked':
            self.cast_start('blank','source');self.resolve();self.move('blank',FIELD);self.source_is_forest=True
            for prop in('power','toughness','sick','damage'):self.entities['source'].pop(prop,None)
            self.emit('can_target_creature','probe',other='source',value=0);self.state()
        if m=='source_tapped':self.cast_start('tap','source');self.emit('choose_dialog',player=p,value=0);self.resolve();self.move('tap',GRAVE);self.entities['source']['tapped']=1;self.state()
        if c==VELA and m in('own_creature_death','own_creature_exile','other_player_creature','own_noncreature','simultaneous_two','prevented_loss'):self.departure_scene()
        else:self.fight()
        if self.mode=='replay':
            import copy
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for v in selected:
        mode,p=v.rsplit('_',1)
        if mode==CONTROL[IDS.index(cid)][1]:out.extend(_positive_expand(name,cid,d,shape,[v],rows,oracle));continue
        b=MatrixBoard(rows[name],mode,int(p),rows,oracle);b.run();assert all(f==0 for r,p,z,i,f in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=931,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=MATRIX_GAPS)))
    return out
