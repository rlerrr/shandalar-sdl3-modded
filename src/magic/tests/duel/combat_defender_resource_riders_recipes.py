"""Paid combat-recipient resource, control and permanent-state riders."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import copy,json
from combat_trigger_rider_composition_recipes import PilotBoard as Ledger
from recipes import cost_from_oracle
FAMILY,PREFIX,SEED='combat_defender_resource_riders','CombatDefenderResourceRidersRecipe',910
PROFILE=Path(__file__).with_name('data')/'combat_defender_resource_riders_wave9_profiles.json'
MEGLONOTH,LORTHOS,WOODS,ISPERIA,GUARDIAN,ANAFENZA,CROWN,THANTIS=10173,10596,12226,12751,13298,14216,14450,19123
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZONES=('hand','battlefield','library','graveyard','exile');ZERO=(0,)*6
MODES={MEGLONOTH:('blocking','power_changed','other_block','unblocked','source_attack','trample','source_removed','replay','short_mana'),
 LORTHOS:('one','mixed','eight','zero','no_fee','other_attack','source_removed','replay','short_mana'),
 WOODS:('one','two','nonforest','nonbasic','empty','own_attack','replay','short_mana'),
 ISPERIA:('one','two','decline','own_attack','flying_ground','flying_block','replay','short_mana'),
 GUARDIAN:('unlock','defender','other_attack','source_return','block_after_unlock','replay','short_mana'),
 ANAFENZA:('attack_tapped','no_other_tapped','opposing_death','own_death','borrowed_death','mill_creature','mill_noncreature','source_removed','replay','short_mana'),
 CROWN:('one','two','own_attack','transfer','owner_forbidden','offturn','short_fee','replay','short_mana'),
 THANTIS:('required_own','opponent_one','opponent_two','reach','own_vigilance','required_exclusions','replay','short_mana')}
DEFAULT={MEGLONOTH:'blocking',LORTHOS:'mixed',WOODS:'two',ISPERIA:'two',GUARDIAN:'unlock',ANAFENZA:'borrowed_death',CROWN:'transfer',THANTIS:'opponent_two'}
WITNESSES={'Grizzly Bears','Phyrexian Walker','Armored Cancrix','Hill Giant','Suntail Hawk','Wall of Stone',"Accorder's Shield",'Forest','Island','Mountain','Swamp','Taiga',
 'Unsummon','Boomerang','Giant Growth','Twiddle','Doom Blade','Control Magic','Millstone'}
GAPS={c:['Only actual two-player attacks directed at the opposing player. Planeswalker defenders and multiplayer recipients cannot be selected by the current declaration API and are not inferred from player attacks. No counter/history/token setters or fabricated priority callbacks.'] for c in MODES}
GAPS[LORTHOS]+=['Optional payment/target selection uses the real trigger/charge/Done interface; forced AI strategic refusal is not tested. Target locks are observed through real next and following controller untaps, including source departure.']
GAPS[ISPERIA]+=['Human whole-action decline only; no forced AI strategic decline. Visibility is not inferred from hand movement, and empty-library loss is outside this initial pilot.']
GAPS[WOODS]+=['Two-attacker fixture has two Forest cards, so either legal trigger order removes both attackers; no expectation depends on AI trigger ordering.']
GAPS[ANAFENZA]+=['Creature replacement is tested through actual death, owner-preserving paid control and library-to-graveyard movement. Token last-zone/dies distinction is not claimed without an independent death-witness calibration; no fabricated token Oracle or token setup. Trigger-only illegal tapped-target selection is not forced.']
GAPS[CROWN]+=['Crown is an Artifact, not Equipment. After transfer, its current nonowner controller is a legal self-recipient, so global activation availability remains true. That query does not test original-owner target exclusion. The native sole-opponent callback has no explicit self-recipient selector; actual self-recipient execution and target-specific owner exclusion remain unobserved. No illegal target is forced. Real paid owner-return clears any transient control legacy before final observations.']
GAPS[MEGLONOTH]+=['Printed queued damage is observed after a real damage boundary. No Oracle timing claim is made about the native synchronous declaration/pending window or an inaccessible response inside it.']
GAPS[THANTIS]+=['Use actual begin_required_attackers and completion checks rather than assuming BEGIN_COMBAT and MUST_ATTACK are distinct native events. Every crossed actual combat includes all required eligible attackers.']
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    x=profiles()['sources'].get(r.get('name'))
    if not x or c not in MODES or x['registry']['csvid']!=c or not exact(x['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):raise ValueError('whole pinned normal defender-resource primary required')
    return dict(csvid=c,mana_cost=r['mana_cost'],mechanism={MEGLONOTH:'blocking_controller_power_damage_vigilance_trample',LORTHOS:'paid_eight_bounded_target_next_untap',WOODS:'attacked_reveal_forest_remove_bottom',ISPERIA:'flying_per_attacker_optional_draw',GUARDIAN:'attacked_permanent_defender_loss_trample',ANAFENZA:'tapped_ally_counter_owner_creature_exile_replacement',CROWN:'attacked_pump_paid_owner_restricted_transfer',THANTIS:'required_all_attacks_reach_vigilance_defensive_counters'}[c])
def variants(s):return [f'{m}_{p}' for m in MODES[s['csvid']] for p in (0,1) if not(s['csvid']==ISPERIA and m=='decline' and p==1)]
def spec(d,r):
    x=profiles()['sources'].get(r.get('name'));s=classify(r,x['registry']['csvid']) if x else None
    if not s or d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=r['oracle_text']:raise ValueError('whole pinned defender-resource declaration required')
    v=d.get('variants')
    if type(v) is not list or not v or len(v)!=len(set(v)) or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    p=profiles()
    if set(p)!={'sources','witnesses'} or set(p['witnesses'])!=WITNESSES or {x['registry']['csvid'] for x in p['sources'].values()}!=set(MODES):raise ValueError('exact primary/witness scope required')
    for group in p:
        for n,x in p[group].items():
            if not exact(x['oracle'],oracle.get(n)) or not exact(x['registry'],rows.get(n)):raise ValueError('changed pin: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])

class Board(Ledger):
    def build(self):
        c,p,q=self.id,self.owner,self.foe;self.scene=DEFAULT[c] if self.mode=='replay' else self.mode;m=self.scene
        self.temp={};self.counter={};self.protection=set();self.deathtouch=set();self.trample=set();self.host=None;self.ice=0;self.pending=[];self.tokens={};self.loyalty={}
        self.attackers=[];self.blocks={};self.locks={};self.unlocked=False;self.deck=[];self.attachments={}
        self.add('ally','Grizzly Bears',p);self.add('guard','Phyrexian Walker',p);self.add('enemy','Suntail Hawk' if c==ISPERIA and m=='flying_block' or c==THANTIS and m=='reach' else 'Armored Cancrix',q)
        if c==MEGLONOTH:
            if m=='power_changed':self.add('grow','Giant Growth',p,HAND)
            if m=='source_removed':self.add('bounce','Unsummon',p,HAND)
        if c==LORTHOS:
            self.add('own_artifact',"Accorder's Shield",p);self.add('foe_artifact',"Accorder's Shield",q);self.add('second','Hill Giant',q)
            if m!='short_mana':self.add('own_land','Forest',p);self.add('foe_land','Island',q)
            if m=='source_removed':self.add('bounce','Unsummon',p,HAND)
        if c in (WOODS,ISPERIA):
            if m=='two':self.add('second','Armored Cancrix',q)
            if c==ISPERIA:names=('Forest','Island','Mountain','Swamp')
            elif m=='empty':names=()
            elif m=='two':names=('Forest','Taiga','Island','Mountain')
            elif m=='nonforest':names=('Island','Forest','Mountain')
            elif m=='nonbasic':names=('Taiga','Island','Mountain')
            else:names=('Forest','Island','Mountain')
            for i,n in enumerate(names):r=f'deck{i}';self.add(r,n,p,LIBRARY);self.deck.append(r)
        if c==GUARDIAN and m=='source_return':self.add('bounce','Unsummon',p,HAND)
        if c==GUARDIAN and m=='unlock':self.add('untap_spell','Twiddle',q,HAND)
        if c==ANAFENZA:
            if m=='attack_tapped':self.add('tap','Twiddle',p,HAND)
            if m in ('opposing_death','own_death','borrowed_death','source_removed'):self.add('kill','Doom Blade',p,HAND)
            if m=='borrowed_death':self.add('borrow','Control Magic',p,HAND)
            if m=='source_removed':self.add('bounce','Unsummon',p,HAND)
            if m.startswith('mill'):
                self.add('miller','Millstone',p);self.add('top','Armored Cancrix' if m=='mill_creature' else 'Island',q,LIBRARY);self.add('next','Forest',q,LIBRARY)
        if c==CROWN:
            if m=='two':self.add('second','Hill Giant',q)
            if m in ('transfer','owner_forbidden'):self.add('bounce','Boomerang',p,HAND)
        if c==THANTIS:
            if m=='opponent_two':self.add('second','Hill Giant',q)
            if m=='required_exclusions':self.add('wall','Wall of Stone',p);self.add('tap','Twiddle',p,HAND)
        for e in self.entities.values():
            if 'power' in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def stats(self,r):
        a,b=self.base[r];x,y=self.temp.get(r,(0,0));n=self.counter.get(r,0);return a+x+n,b+y+n
    def state(self):
        super().state()
        for r,n in self.counter.items():
            if self.cards[r][2]==FIELD:self.emit('assert_counter',r,counter_kind='plus1',value=n)
        if self.id in (WOODS,ISPERIA):
            for i,r in enumerate(self.deck):self.emit('assert_zone_card',player=self.owner,zone=LIBRARY,index=i,value=self.rows[self.cards[r][0]]['csvid'])
    def cast(self,r,target=None,*,choices=None):
        n,p,z=self.cards[r];assert z==HAND;fee=cost_from_oracle(self.oracle[n]);self.fund(p,fee)
        if isinstance(target,int):self.emit('choose_player',player=p,value=target)
        elif target:self.emit('choose_target',target,player=p)
        self.emit('cast',r,value=1);self.pools[p]=list(ZERO);self.observe_mana()
        if choices:choices()
        self.resolve();self.move(r,FIELD if any(k in self.oracle[n]['type_line'] for k in ('Creature','Artifact','Enchantment','Planeswalker')) else GRAVE)
        if 'Creature' in self.oracle[n]['type_line']:self.entities[r]['sick']=int('Haste' not in self.oracle[n].get('keywords',[]))
    def start(self):
        self.emit('turn',player=self.owner);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO)
        if self.mode=='short_mana':
            pool=list(cost_from_oracle(self.oracle[self.name]));i=next(i for i,n in enumerate(pool) if n);pool[i]-=1;self.fund(self.owner,pool);self.emit('cast','source',value=0);self.state();return False
        self.cast('source');self.state();return True
    def visit(self,p):
        assert p!=self.active and not self.pending;self.advance();self.clean_model();self.emit('untap_step',player=p)
        for r,(_,s,z) in self.cards.items():
            if s==p and z==FIELD:
                self.entities[r]['tapped']=int(self.locks.get(r,0)>0)
                if self.locks.get(r,0):self.locks[r]-=1
        self.emit('turn',player=p,value=0);self.state()
    def clean_model(self):
        super().clean_model()
        if self.id==MEGLONOTH or self.id==GUARDIAN and self.unlocked:self.trample.add('source')
    def draw(self):
        assert self.deck;r=self.deck.pop(0);self.move(r,HAND)
    def attack(self,refs,rejected=(),*,omission=False):
        c,p,q,m=self.id,self.owner,self.foe,self.scene;self.attackers=list(refs);self.blocks={};removed=set();self.emit('begin_required_attackers' if c==THANTIS else 'begin_attackers')
        if omission:self.emit('can_finish_attackers',value=0)
        for r in rejected:self.emit('attack',r,value=0)
        for r in refs:
            self.emit('attack',r,value=1);self.entities[r]['tapped']=int(not(r=='source' and c in (MEGLONOTH,THANTIS)))
        if c==THANTIS:self.emit('can_finish_attackers',value=1)
        source='source' in refs;opposing=self.cards['source'][2]==FIELD and self.active!=self.cards['source'][1]
        if c==ISPERIA and opposing and m!='decline' and p==0:
            for _ in refs:self.emit('choose_trigger_source','source',player=p)
        if c==WOODS and opposing and p==0:
            for _ in range(min(len(refs),len(self.deck))):self.emit('choose_dialog',player=p,value=0)
        paying=c==LORTHOS and source and m!='no_fee'
        if paying:
            self.fund(p,(8,0,0,0,0,0))
            if p==0:self.emit('choose_trigger_source','source',player=p)
            self.targets=['enemy'] if m=='one' else [] if m=='zero' else ['ally','foe_land'] if m in ('mixed','source_removed') else ['ally','guard','own_artifact','own_land','enemy','second','foe_artifact','foe_land']
            for r in self.targets:self.emit('choose_target',r,player=p)
            if len(self.targets)<8:self.emit('choose_done_target',player=p)
        if c==ANAFENZA and source and m=='attack_tapped':self.emit('choose_target','ally',player=p)
        self.emit('finish_attackers');self.resolve()
        if c==CROWN and opposing:
            for r in refs:self.pump(r,2,0)
        if c==GUARDIAN and opposing and refs:self.unlocked=True;self.trample.add('source')
        if c==THANTIS and opposing and refs:self.counter['source']=self.counter.get('source',0)+len(refs)
        if c==ANAFENZA and source and m=='attack_tapped':self.counter['ally']=self.counter.get('ally',0)+1
        if c==ISPERIA and opposing and m!='decline':
            for _ in refs:self.draw()
        if c==WOODS and opposing:
            # Both targets in the only multi-attack fixture see Forest cards;
            # either legal trigger order has exactly the same rule outcome.
            for r in reversed(refs):
                if not self.deck:break
                top=self.deck.pop(0);self.deck.append(top)
                if 'Forest' in self.oracle[self.cards[top][0]]['type_line']:removed.add(r)
            self.attackers=[r for r in refs if r not in removed]
        if paying:
            self.pools[p]=list(ZERO);self.observe_mana()
            for r in self.targets:self.entities[r]['tapped']=1;self.locks[r]=1
        for r in refs:self.at(r,'attacking',int(r not in removed))
        self.state()
    def block(self,assignments=(),rejected=()):
        self.emit('begin_blockers')
        for b,a in rejected:self.emit('block',b,other=a,value=0)
        for b,a in assignments:self.emit('block',b,other=a,value=1);self.blocks.setdefault(a,[]).append(b)
        self.emit('advance_combat');self.resolve()
        if self.id==MEGLONOTH:
            for a,bs in self.blocks.items():
                if 'source' in bs:self.pending.append((self.cards[a][1],self.stats('source')[0]))
        for a in self.attackers:self.at(a,'blocked',int(a in self.blocks))
        self.state()
    def destroy_with_spell(self,r):
        self.cast('kill',r);z=EXILE if self.id==ANAFENZA and self.cards['source'][2]==FIELD and self.owners[r]==self.foe else GRAVE
        self.move(r,z)
        for aura,target in self.attachments.items():
            if target==r and self.cards[aura][2]==FIELD:self.move(aura,GRAVE)
        self.state()
    def plain(self,refs,blocks=(),rejected=()):self.attack(refs);self.block(blocks,rejected);self.finish();self.clean()
    def return_source(self):
        self.cast('bounce','source');self.move('source',HAND);self.state()
    def meglonoth(self):
        m=self.scene;self.trample.add('source')
        if m in ('source_attack','trample'):
            self.mature();self.plain(['source'],[('enemy','source')] if m=='trample' else []);return
        self.visit(self.foe)
        if m=='power_changed':self.cast('grow','source');self.pump('source',3,3);self.state()
        self.attack(['enemy']);self.block([] if m=='unblocked' else [('guard' if m=='other_block' else 'source','enemy')])
        if m=='source_removed':self.return_source()
        self.finish();self.clean()
    def lorthos(self):
        m=self.scene;self.mature();self.plain(['ally'] if m=='other_attack' else ['source'])
        if m=='other_attack':return
        if m=='source_removed':self.return_source()
        self.visit(self.foe);self.visit(self.owner);self.visit(self.foe);self.visit(self.owner)
    def woods_or_isperia(self):
        m=self.scene
        if m in ('own_attack','flying_ground'):
            if m=='flying_ground':self.mature()
            self.plain(['source'] if m=='flying_ground' else ['ally'],rejected=[('enemy','source')] if m=='flying_ground' else []);return
        self.visit(self.foe);self.plain(['enemy']+(['second'] if m=='two' else []),[('source','enemy')] if m=='flying_block' else [])
    def guardian(self):
        m=self.scene
        if m in ('defender','other_attack'):
            if m=='other_attack':self.plain(['ally'])
            self.mature();self.attack([],rejected=['source']);self.block();self.finish();self.clean();return
        self.visit(self.foe);self.plain(['enemy'],[('source','enemy')] if m=='block_after_unlock' else [])
        if m=='source_return':
            self.return_source();self.visit(self.owner);self.emit('bind_hand','source',player=self.owner,value=self.id);self.cast('source');self.unlocked=False;self.trample.discard('source');self.mature();self.attack([],rejected=['source']);self.block();self.finish();self.clean();return
        self.visit(self.owner)
        if m=='unlock':
            self.cast('untap_spell','enemy',choices=lambda:self.emit('choose_dialog',player=self.foe,value=1));self.entities['enemy']['tapped']=0;self.state()
        self.plain(['source'],[('enemy','source')] if self.cards['enemy'][2]==FIELD else [])
    def anafenza(self):
        m,p,q=self.scene,self.owner,self.foe
        if m in ('attack_tapped','no_other_tapped'):
            self.mature()
            if m=='attack_tapped':self.cast('tap','ally',choices=lambda:self.emit('choose_dialog',player=p,value=0));self.entities['ally']['tapped']=1
            self.plain(['source']);return
        if m=='source_removed':self.return_source()
        if m.startswith('mill'):
            self.fund(p,(2,0,0,0,0,0));self.emit('require_can_activate','miller',value=1);self.emit('choose_player',player=p,value=q);self.emit('activate','miller',value=1);self.entities['miller']['tapped']=1;self.pools[p]=list(ZERO);self.emit('assert_stack',value=1);self.observe_mana();self.resolve()
            for r in ('top','next'):self.move(r,EXILE if 'Creature' in self.oracle[self.cards[r][0]]['type_line'] else GRAVE)
            self.state();return
        if m=='borrowed_death':
            self.cast('borrow','enemy');self.cards['enemy'][1]=p;self.entities['enemy']['sick']=1;self.attachments['borrow']='enemy';self.emit('bind_permanent','enemy',player=p,value=self.rows['Armored Cancrix']['csvid']);self.state()
        self.destroy_with_spell('ally' if m=='own_death' else 'enemy')
    def transfer(self):
        p,q=self.owner,self.foe;self.fund(p,(2,0,0,0,0,0));self.emit('require_can_activate','source',value=1);self.emit('activate','source',value=1);self.pools[p]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.cards['source'][1]=q;self.emit('bind_permanent','source',player=q,value=self.id);self.state()
    def crown(self):
        m,p,q=self.scene,self.owner,self.foe
        if m=='short_fee':self.fund(p,(1,0,0,0,0,0));self.emit('can_activate','source',value=0);self.emit('activate','source',value=0);self.state();return
        if m=='offturn':self.visit(q);self.fund(p,(2,0,0,0,0,0));self.emit('can_activate','source',value=0);self.fund(p,ZERO);self.plain(['enemy']);return
        if m in ('transfer','owner_forbidden'):
            self.transfer()
            if m=='transfer':self.plain(['ally'])
            else:self.visit(q);self.fund(q,(2,0,0,0,0,0));self.emit('can_activate','source',value=1);self.fund(q,ZERO)
            self.return_source()
            if self.active==p:self.visit(q)
            self.plain(['enemy']);return
        if m=='own_attack':self.plain(['ally']);return
        self.visit(q);self.plain(['enemy']+(['second'] if m=='two' else []))
    def than(self):
        m,p,q=self.scene,self.owner,self.foe
        if m=='required_exclusions':
            self.cast('tap','ally',choices=lambda:self.emit('choose_dialog',player=p,value=0));self.entities['ally']['tapped']=1
            self.attack(['guard'],rejected=['source','ally','wall'],omission=True);self.block();self.finish();self.clean();return
        self.attack(['ally','guard'],rejected=['source'],omission=True);self.block();self.finish();self.clean()
        if m=='required_own':return
        self.visit(q);self.attack(['enemy']+(['second'] if m=='opponent_two' else []),omission=True);self.block([('source','enemy')] if m=='reach' else []);self.finish();self.clean()
        if m=='own_vigilance':self.visit(p);self.attack(['source','ally','guard'],omission=True);self.block();self.finish();self.clean()
    def run(self):
        if not self.start():return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        {MEGLONOTH:self.meglonoth,LORTHOS:self.lorthos,WOODS:self.woods_or_isperia,ISPERIA:self.woods_or_isperia,GUARDIAN:self.guardian,ANAFENZA:self.anafenza,CROWN:self.crown,THANTIS:self.than}[self.id]()
        self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};result=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run()
        setup=[dict(ref=r,name=names[i],player=who,zone=ZONES[z]) for r,who,z,i,f in b.setup];assert all(f==0 for r,who,z,i,f in b.setup)
        result.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=SEED,setup=setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return result

# Append-only calibrated followers; the eight-pilot renderer stays immutable.
PilotBoard,pilot_classify=Board,classify
PILOT_MODES=copy.deepcopy(MODES)
BLOOD,DRAGON,RUST,GAHIJI,WATCH=12544,12619,13042,13620,19092
FOLLOW_MODES={BLOOD:('one','two','own_attack','zero','creature_removed','fogged','replay','short_mana'),
 DRAGON:('one','four_then_five','two_then_five','own_attack','flying','counter_removed','replay','short_mana'),
 RUST:('artifact','enchantment','decline','no_target','unblocked','other_attacker','replay','short_mana'),
 GAHIJI:('source_attack','ally_attack','group','opposing_attack','source_removed','expiry','replay','short_mana'),
 WATCH:('one','two','zero','own_attack','repeat','source_removed','replay','short_mana')}
MODES.update(FOLLOW_MODES);DEFAULT.update({BLOOD:'two',DRAGON:'four_then_five',RUST:'enchantment',GAHIJI:'group',WATCH:'two'})
WITNESSES |= {'Fog','Vampire Hexmage','Seal of Cleansing'}
for c in FOLLOW_MODES:GAPS[c]=['Two actual player seats, paid primary and real combat declarations. Planeswalker defenders and multiplayer attack recipients are unobservable in this declaration API; no substituted target/history/counter fixture.']
GAPS[BLOOD]+=['Printed life loss is observed directly and contrasted with real Fog combat prevention; it is never modeled as a damage packet.']
GAPS[DRAGON]+=['Permanent counters come only from actual declared opposing creatures. Zero-power vanilla creatures still legally attack and independently calibrate counts; no seeded or setter counters. Real Hexmage sacrifice removes the earned counters.']
GAPS[RUST]+=['Only actual offered target choices/cancellation are queued. A trigger-only illegal-target probe is unavailable; own-only/no-target contrasts do not force illegal choices or infer policy from can_activate.']
GAPS[GAHIJI]+=['In a two-player duel its own creatures attack an opponent and opposing creatures attack its controller. Third-player attack choices remain unobserved.']
GAPS[WATCH]+=['Once per opposing declaration is contrasted with multiple attackers and repeated real turns. Same-turn extra-combat scheduling is not manufactured by a turn/phase override.']
def classify(r,c):
    if c in PILOT_MODES:return pilot_classify(r,c)
    x=profiles()['sources'].get(r.get('name'))
    if not x or c not in FOLLOW_MODES or x['registry']['csvid']!=c or not exact(x['oracle'],r) or r.get('layout')!='normal' or r.get('card_faces'):raise ValueError('whole pinned normal defender-resource follower required')
    return dict(csvid=c,mana_cost=r['mana_cost'],mechanism={BLOOD:'per_attacker_controller_life_loss',DRAGON:'flying_five_earned_counters_attack_block_gate',RUST:'blocked_optional_defender_artifact_enchantment_destroy',GAHIJI:'opponent_recipient_attacking_power',WATCH:'once_per_opponent_attack_draw'}[c])

class FollowBoard(PilotBoard):
    def build(self):
        super().build();c,m,p,q=self.id,self.scene,self.owner,self.foe;self.prevent_combat=False
        if c in (BLOOD,WATCH) and m=='two':self.add('second','Hill Giant',q)
        if c==BLOOD and m=='fogged':self.add('fog','Fog',p,HAND)
        if c==BLOOD and m=='creature_removed':self.add('bounce','Unsummon',p,HAND)
        if c==WATCH:
            for i,n in enumerate(('Forest','Island','Mountain')):r=f'deck{i}';self.add(r,n,p,LIBRARY);self.deck.append(r)
            if m=='source_removed':self.add('bounce','Boomerang',p,HAND)
        if c==DRAGON:
            if m=='flying':self.rename('enemy','Suntail Hawk');self.add('ground_wall','Wall of Stone',q)
            if m not in ('one','own_attack','short_mana'):
                for i in range(1,5):self.add(f'counter_attacker{i}','Phyrexian Walker',q)
            if m=='counter_removed':self.add('hexmage','Vampire Hexmage',p)
        if c==RUST:self.add('victim','Seal of Cleansing' if m=='enchantment' else "Accorder's Shield",p if m=='no_target' else q)
        if c==GAHIJI and m in ('source_removed','expiry'):self.add('bounce','Unsummon',p,HAND)
        for r,e in self.entities.items():
            if 'power' in e:e.setdefault('damage',0)
        self.base={r:(e.get('power'),e.get('toughness')) for r,e in self.entities.items()}
    def rename(self,r,n):
        p,z=self.cards[r][1:];self.setup=[s for s in self.setup if s[0]!=r];del self.cards[r];del self.owners[r];del self.entities[r];self.add(r,n,p,z)
    def state(self):
        super().state()
        if self.id==WATCH:
            for i,r in enumerate(self.deck):self.emit('assert_zone_card',player=self.owner,zone=LIBRARY,index=i,value=self.rows[self.cards[r][0]]['csvid'])
    def clean_model(self):super().clean_model();self.prevent_combat=False
    def attack(self,refs,rejected=()):
        self.attackers=list(refs);self.blocks={};self.emit('begin_attackers')
        for r in rejected:self.emit('attack',r,value=0)
        for r in refs:self.emit('attack',r,value=1);self.entities[r]['tapped']=1
        self.emit('finish_attackers');self.resolve()
        if self.cards['source'][2]==FIELD:
            if self.active==self.foe:
                if self.id==BLOOD:self.life[self.foe]-=len(refs)
                if self.id==DRAGON and refs:self.counter['source']=self.counter.get('source',0)+len(refs)
                if self.id==WATCH and refs:self.draw()
            if self.id==GAHIJI and self.active==self.owner:
                for r in refs:self.pump(r,2,0)
        self.state()
    def block(self,assignments=(),rejected=()):
        self.emit('begin_blockers')
        for b,a in rejected:self.emit('block',b,other=a,value=0)
        for b,a in assignments:self.emit('block',b,other=a,value=1);self.blocks.setdefault(a,[]).append(b)
        trigger=self.id==RUST and bool(self.blocks.get('source')) and self.cards['source'][2]==FIELD
        if trigger and self.scene!='no_target':
            if self.scene=='decline':self.emit('choose_optional_target','victim',player=self.owner)
            else:self.emit('choose_target','victim',player=self.owner)
        self.emit('advance_combat');self.resolve()
        if trigger and self.scene not in ('no_target','decline'):self.move('victim',GRAVE)
        if trigger and self.scene=='decline':self.emit('assert_forced_target_choices',value=0)
        for a in self.attackers:self.at(a,'blocked',int(a in self.blocks))
        self.state()
    def finish(self):
        if not self.prevent_combat:return super().finish()
        self.emit('combat_damage');self.settle();self.emit('refresh');self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0);self.state();self.emit('end_combat');self.resolve();self.state()
    def blood_or_watch(self):
        m,p,q=self.scene,self.owner,self.foe
        if m=='own_attack':self.plain(['ally']);return
        self.visit(q);self.attack([] if m=='zero' else ['enemy']+(['second'] if m=='two' else []));self.block()
        if m=='fogged':self.cast('fog');self.prevent_combat=True;self.state()
        if m in ('creature_removed','source_removed'):
            r='enemy' if m=='creature_removed' else 'source';self.cast('bounce',r);self.move(r,HAND);self.state()
        self.finish();self.clean()
        if m in ('repeat','source_removed'):
            self.visit(p);self.visit(q);self.plain(['enemy'])
    def dragon(self):
        m,p,q=self.scene,self.owner,self.foe
        if m=='own_attack':
            self.plain(['ally']);self.mature();self.attack([],rejected=['source']);self.block();self.finish();self.clean();return
        self.visit(q)
        if m=='one':self.attack(['enemy']);self.block(rejected=[('source','enemy')]);self.finish();self.clean();self.visit(p);self.attack([],rejected=['source']);self.block();self.finish();self.clean();return
        refs=['enemy']+[f'counter_attacker{i}' for i in range(1,5)]
        first=4 if m=='four_then_five' else 2 if m=='two_then_five' else 5
        self.attack(refs[:first]);self.block([('source','enemy')] if m=='flying' else []);self.finish()
        if m!='counter_removed':self.clean()
        if first<5:
            self.visit(p);self.attack([],rejected=['source']);self.block();self.finish();self.clean();self.visit(q);self.attack(refs[first:]);self.block();self.finish();self.clean()
        if m=='counter_removed':
            self.emit('require_can_activate','hexmage',value=1);self.emit('choose_target','source',player=p);self.emit('activate','hexmage',value=1);self.move('hexmage',GRAVE);self.emit('assert_stack',value=1);self.resolve();self.counter['source']=0;self.state();self.clean()
        self.visit(p);self.attack([] if m=='counter_removed' else ['source'],rejected=['source'] if m=='counter_removed' else []);self.block(rejected=[('ground_wall','source')] if m=='flying' else []);self.finish();self.clean()
    def rust(self):
        m=self.scene;self.mature();self.attack(['ally'] if m=='other_attacker' else ['source']);self.block([] if m=='unblocked' else [('enemy','ally' if m=='other_attacker' else 'source')]);self.finish();self.clean()
    def gahiji(self):
        m=self.scene
        if m=='opposing_attack':self.visit(self.foe);self.plain(['enemy']);return
        self.mature();refs=['source'] if m=='source_attack' else ['source','ally'] if m=='group' else ['ally'];self.attack(refs);self.block()
        if m=='source_removed':self.return_source()
        self.finish()
        if m=='expiry':self.return_source()
        self.clean()
        if m=='expiry':self.mature();self.plain(['ally'])
    def run(self):
        if not self.start():return
        if self.mode=='replay':self.emit('capture');cut=len(self.steps)
        {BLOOD:self.blood_or_watch,WATCH:self.blood_or_watch,DRAGON:self.dragon,RUST:self.rust,GAHIJI:self.gahiji}[self.id]()
        self.state()
        if self.mode=='replay':
            tail=copy.deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state')

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};result=[]
    for v in selected:
        mode,p=v.rsplit('_',1);b=(PilotBoard if cid in PILOT_MODES else FollowBoard)(rows[name],mode,int(p),rows,oracle);b.run()
        setup=[dict(ref=r,name=names[i],player=who,zone=ZONES[z]) for r,who,z,i,f in b.setup];assert all(f==0 for r,who,z,i,f in b.setup)
        result.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=SEED,setup=setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid])))
    return result
