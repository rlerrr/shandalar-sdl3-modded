"""Whole pinned Persist/Undying riders through real paid deaths and returns."""
from pathlib import Path
from functools import lru_cache
import json
from landwalk_suppression_combat_riders_recipes import Board as PaidLedger
from recipes import cost_from_oracle
FAMILY='persist_undying_rider_composition';PREFIX='PersistUndyingRiderCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZONES=('hand','battlefield','library','graveyard','exile');ZERO=(0,)*6
ANTLER,HAZE,SOULS,ARCHMAGE,KELPIE,FLAYER,MIKAEUS=9733,9750,9492,9793,9652,12183,12232
IDS=(ANTLER,HAZE,SOULS,ARCHMAGE,KELPIE,FLAYER,MIKAEUS)
CONTROL=[(ANTLER,'returned_white',0),(HAZE,'hybrid_white_return',1),(SOULS,'tap_return',1),(ARCHMAGE,'counter_and_persist',0),(KELPIE,'self_return_draw',1),(FLAYER,'undying_damage',0),(MIKAEUS,'nonhuman_return',0)]
MODES={c:(mode,)for c,mode,p in CONTROL}
WITNESSES={'Glory Seeker','Grizzly Bears','Murder','Shock','Forest'}
GAPS=[
 'One actual paid positive control per whole pinned source; complete matrix and opposing-seat/owner/eligibility/reentry/expiry boundaries wait actual calibration. No source-only knowns or coverage from an unexecuted tail.',
 'Real source/recipient casts, lawful source activation or actual paid Murder/sacrifice, genuine native death/return and live physical returned-object bind establish history. No injected counters, reanimated/death/Undying flags or callback/legacy fabrication.',
 'Counter getters apply only after a returned permanent is live. Original owner is retained independently from control; future transferred/duplicate-name grave identities require a measured physical selector and no stale-slot inference.',
 'ANY NUMBER includes zero for both Cauldrons. The control selects the sole eligible creature and queues no unoffered Done after exhaustion. Zero/two/early-stop/hybrid-B and expiry/source-removal remain whole-clause matrix intentions, not basic-only rewrites or protocol knowns.',
 'Archmage first control is an actual Human-owned noncreature spell parent with a still-valid PLAYER target, independently proving countering despite the sacrifice/return. Opposing spell/type, Flying, second-death/minus-clear and AI elective-counter policy are separate required matrix/hold paths.',
 'Kelpie first control witnesses self grave entry and one mandatory exact draw. Other-player/noncreature-permanent grave entry and actual Think Twice Flashback cast/draw remain required distinct matrix paths; no synthetic grave-cast flags.',
 'Flayer first control uses same-controller positive-power return and actual player target, then a lawful Shock at returned5/3 survives2 to settle damage. Foreign-controller chooser, zero/negative-power target offer and intervening callback priority remain original unsupported intentions unless actually offered.',
 'Mikaeus first control witnesses owned non-Human boost/Undying, owned Human exclusion and source exclusion. Actual Human combat/noncombat damage destruction and Intimidate, foreign/control/source-loss and simultaneous/duplicate death ordering remain explicit matrix/observer intentions. No AI policy, wrong-actor, unused-choice or pending-window known.'
]
def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if c not in MODES or not pin or pin['registry']['csvid']!=c or not exact(r,pin['oracle'])or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal Persist/Undying rider required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],mechanism={ANTLER:'2_white_target_persist',HAZE:'hybrid_any_number_persist',SOULS:'tap_any_number_persist',ARCHMAGE:'flying_sacrifice_noncreature_counter_persist',KELPIE:'persist_any_grave_entry_cast_draw',FLAYER:'undying_own_grave_entry_power_damage',MIKAEUS:'intimidate_human_damage_other_nonhuman_undying'}[c])
def variants(s):return[f'{mode}_{p}'for mode in MODES[s['csvid']]for p in(0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('whole exact Persist/Undying declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses'}or set(data['witnesses'])!=WITNESSES or{x['registry']['csvid']for x in data['sources'].values()}!=set(IDS):raise ValueError('exact seven-source/witness scope required')
    for group in('sources','witnesses'):
        for name,pin in data[group].items():
            if not exact(pin['oracle'],oracle.get(name))or not exact(pin['registry'],rows.get(name)):raise ValueError('whole pin changed: '+name)
            if group=='sources':classify(oracle[name],rows[name]['csvid'])

class Board(PaidLedger):
    def build(self):
        c,p=self.id,self.owner;self.plus={};self.minus={}
        if c in(ANTLER,HAZE,SOULS):self.add('receiver','Glory Seeker',p,HAND)
        if c==MIKAEUS:self.add('receiver','Grizzly Bears',p,HAND);self.add('human','Glory Seeker',p,HAND)
        if c==ARCHMAGE:self.add('parent','Shock',p,HAND)
        else:self.add('kill','Murder',p,HAND)
        if c==FLAYER:self.add('settle','Shock',p,HAND)
        if c==KELPIE:self.add('top','Forest',p,LIBRARY)
        for r,e in self.entities.items():
            if 'power'in e:e['damage']=0;self.plus[r]=self.minus[r]=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        a,b=self.base[r];n=self.plus.get(r,0)-self.minus.get(r,0)
        boost=int(self.id==MIKAEUS and r!='source'and self.cards['source'][2]==FIELD and self.cards[r][1]==self.cards['source'][1]and'Human'not in self.oracle[self.cards[r][0]]['type_line'].split(' — ')[-1].split())
        return a+n+boost,b+n+boost
    def state(self):
        saved={r:e.pop('sick')for r,e in self.entities.items()if'sick'in e};super().state()
        for r,value in saved.items():self.entities[r]['sick']=value
        for r in self.plus:
            if self.cards[r][2]==FIELD:
                self.emit('assert_counter',r,counter_kind='plus1',value=self.plus[r]);self.emit('assert_counter',r,counter_kind='minus1',value=self.minus[r])
        if self.id in(ANTLER,SOULS)and self.cards['source'][2]==FIELD:self.emit('assert_matching_permanents',player=self.owner,index=self.id,prop='artifact',value=1)
    def price(self,r):
        return[1,0,0,0,0,1]if r=='source'and self.id==HAZE else cost_from_oracle(self.oracle[self.cards[r][0]])
    def pending(self,r,target=None):
        n,p,z=self.cards[r];assert z==HAND
        if'Instant'not in self.oracle[n]['type_line']:assert p==self.active
        due=self.price(r);self.fund(p,due)
        if target is not None:
            if isinstance(target,int):self.emit('choose_player',player=p,value=target)
            else:self.emit('choose_target',target,player=p)
        self.emit('cast',r,value=1);self.pools[p]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1)
    def entry(self,r):
        self.pending(r);self.resolve();self.move(r,FIELD)
        if'power'in self.entities[r]:self.entities[r]['sick']=1
        self.state()
    def returned(self,r,kind):
        self.move(r,FIELD);self.plus[r]=int(kind=='plus1');self.minus[r]=int(kind=='minus1');self.entities[r].update(tapped=0,damage=0,sick=1)
        self.emit('bind_permanent_copy',r,player=self.owners[r],value=self.rows[self.cards[r][0]]['csvid'],index=0)
    def grant(self):
        c,p=self.id,self.owner
        if c==HAZE:
            # One actual W payment; no Black provider and no second offered
            # hybrid vector. Exactly one creature means no final Done request.
            self.pending('source','receiver');self.resolve();self.move('source',GRAVE)
        else:
            fee=(2,0,0,0,0,0)if c==ANTLER else ZERO;self.fund(p,fee);self.emit('require_can_activate','source',value=1);self.emit('choose_target','receiver',player=p);self.emit('activate','source',value=1);self.pools[p]=list(ZERO)
            if c==SOULS:self.entities['source']['tapped']=1
            self.observe_mana();self.emit('assert_stack',value=1);self.resolve()
        self.state()
    def kill_and_return(self,r,kind):
        self.pending('kill',r)
        if self.id==FLAYER:self.emit('choose_player',player=self.owner,value=self.foe)
        self.resolve();self.move('kill',GRAVE);self.returned(r,kind)
        if self.id==KELPIE:self.move('top',HAND)
        if self.id==FLAYER:
            # Settle the real damage window before any life/damage endpoint.
            # The returned5/3 survives the carrier's2, no stronger fake shield.
            self.pending('settle','source');self.resolve();self.move('settle',GRAVE);self.entities['source']['damage']=2;self.life[self.foe]-=5
        self.state()
    def archmage(self):
        self.pending('parent',self.foe);self.emit('announce_spell','parent');self.emit('assert_stack',value=1)
        self.fund(self.owner,(0,0,1,0,0,0));self.emit('activate_response','source',value=1);self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_unused_choices',value=0)
        self.resolve(True);self.move('parent',GRAVE);self.returned('source','minus1');self.state()
    def run(self):
        c=self.id;self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        if c!=HAZE:self.entry('source')
        if'receiver'in self.cards:self.entry('receiver')
        if'human'in self.cards:self.entry('human')
        if c in(ANTLER,HAZE,SOULS):self.grant();self.kill_and_return('receiver','minus1')
        elif c==ARCHMAGE:self.archmage()
        elif c==KELPIE:self.kill_and_return('source','minus1')
        elif c==FLAYER:self.kill_and_return('source','plus1')
        elif c==MIKAEUS:self.kill_and_return('receiver','plus1')
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for variant in selected:
        mode,p=variant.rsplit('_',1);b=Board(rows[name],mode,int(p),rows,oracle);b.run();assert all(flags==0 for r,who,z,i,flags in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=930,setup=[dict(ref=r,name=names[i],player=who,zone=ZONES[z])for r,who,z,i,flags in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS)))
    return out

# The seven measured controls keep the original Board and exact FULL metadata.
PILOT_MODES={c:tuple(MODES[c])for c in IDS}
_positive_expand=expand
COMMON=('second_death','counter_present','counter_cleared','bounce_no_death','exile_no_death','next_turn_death','reentry','replay','short_source_fee','countered_source','owner_return')
for c in IDS:MODES[c]+=COMMON
MODES[ANTLER]+= ('typed_probe','target_other_controller','source_left','tapped_non_tap')
MODES[HAZE]+= ('hybrid_black','multi_target','early_done','zero_targets','target_left_response','one_target_removed','target_other_controller')
MODES[SOULS]+= ('multi_target','early_done','zero_targets','tapped_source','source_left','target_other_controller')
MODES[ARCHMAGE]+= ('opposing_parent','creature_parent','flying_ground','flying_reach','flying_flyer')
MODES[KELPIE]+= ('other_creature','other_noncreature','grave_cast','grave_cast_foe','hand_cast','ordinary_entry')
MODES[FLAYER]+= ('other_creature','other_noncreature','ordinary_entry')
MODES[MIKAEUS]+= ('human_death','opposing_nonhuman','source_self_death','source_left','intimidate_color','intimidate_black','intimidate_artifact','human_noncombat','human_other_player','human_to_creature','nonhuman_damage','human_combat','prevented_human')
WITNESSES.update({'Vampire Hexmage','Fume Spitter','Burst of Strength','Unsummon','Swords to Plowshares','Control Magic','Twiddle','Counterspell','Armored Cancrix','Darksteel Relic','Argivian Restoration','Zombify','Think Twice','Island','Mountain','Swamp','Plains','Grizzly Bears','Giant Spider','Scryb Sprites','Walking Corpse','Phyrexian Walker','Prodigal Pyromancer','Goblin Fireslinger','Holy Day'})
WITNESSES.add('Boomerang')
FRESH_CONTROL=[(ANTLER,'typed_probe',0),(HAZE,'hybrid_black',0),(SOULS,'multi_target',1),(ARCHMAGE,'opposing_parent',1),(KELPIE,'grave_cast',0),(FLAYER,'other_creature',0),(MIKAEUS,'human_noncombat',0)]
MATRIX_GAPS=[
 'Whole pinned Oracle and actual paid sources, typed targets, native counter-qualified returns and owner/controller boundaries; no constructed counters, reanimated flags, history or callbacks. All old7 BODY/FULL remain measured controls, not regenerated substitutions.',
 'Temporary grants belong to the old object. A second-death counter test regrants Persist to the returned object; cleared-counter tests use an actual opposing Hexmage and then a new printed grant when needed. An opposing Hexmage avoids unrelated Mikaeus-granted Undying, with real legal payment/turns.',
 'Cauldron ANY NUMBER zero/two/subset and both hybrid colors remain correct Oracle. Zero-target actual actions have fatal physical cost/admission receipts before any unsupported tail; no raw CAN or unused-input known. Done is queued only with a remaining eligible candidate.',
 'Spell-parent Haze bounce responses use actual cast_response; unsupported activation-parent response/independent trigger-counter/category intentions stay held. No invented priority, and generic offturn Creature/Sorcery negatives are not enrolled.',
 'Archmage Human own-parent control is measured; AI own-spell voluntary counter and its replay remain explicit unsupported intentions. Opposing-parent actors use actual successful action/payment, not AI no-action inferred as a rule.',
 'Kelpie self/other creature/noncreature grave entry, ordinary entry, real own/foe Flashback versus normal cast use stocked exact libraries. Mandatory draws are physical hand/library identities; no SF_PLAYED_FROM_GRAVE or reanimation setter.',
 'Flayer same-controller positive-power creature return and actual independent Shock settlement are represented. Foreign-return chooser, zero/negative-power offer, inside-trigger power-change and arbitrary LKI identities remain original holds, not input-protocol knowns.',
 'Mikaeus actual typed grant/exclusion, control/source loss, Intimidate, Human/non-Human/noncombat/combat/prevented damage are independent paid histories. Duplicate simultaneous death/trigger ordering, multiplayer and unsupported direct legacy fields remain held.'
]
def variants(s):
    return[f'{mode}_{p}'for mode in MODES[s['csvid']]for p in(0,1)if not(s['csvid']==ARCHMAGE and p==1 and mode in('counter_and_persist','replay'))]

class MatrixBoard(Board):
    def reset_ref(self,ref,name,p,z):
        self.setup=[x for x in self.setup if x[0]!=ref]
        for table in(self.cards,self.owners,self.entities):table.pop(ref,None)
        self.add(ref,name,p,z)
    def build(self):
        super().build();c,p,q,m=self.id,self.owner,self.foe,self.mode;self.kill_ref='kill';self.settle_ref='settle';self.grant_ref='source';self.deck={p:[],q:[]}
        if'kill'not in self.cards and m not in('opposing_parent','creature_parent','flying_ground','flying_reach','flying_flyer','short_source_fee','countered_source','replay'):self.add('kill','Murder',p,HAND)
        if m in('second_death','counter_cleared','reentry','early_done','multi_target','typed_probe','one_target_removed'):self.add('kill2','Murder',p,HAND)
        if m=='counter_present':self.add('modify','Burst of Strength'if c in(FLAYER,MIKAEUS)else'Fume Spitter',p,HAND)
        if m=='counter_cleared':self.add('remover','Vampire Hexmage',q,HAND)
        if m in('counter_cleared','second_death')and c==HAZE:self.add('source2',self.name,p,HAND)
        if m in('counter_cleared','second_death')and c==SOULS:self.add('untap','Twiddle',p,HAND)
        if m in('bounce_no_death','reentry','source_left','target_left_response','one_target_removed'):self.add('bounce','Boomerang'if c==SOULS and m=='source_left'else'Unsummon',p,HAND)
        if m=='exile_no_death':self.add('exile','Swords to Plowshares',p,HAND)
        if m=='owner_return':
            self.add('control','Control Magic',p if c==MIKAEUS else q,HAND)
            if c==MIKAEUS:self.reset_ref('receiver','Grizzly Bears',q,HAND)
        if m=='target_other_controller':self.reset_ref('receiver','Glory Seeker',q,HAND)
        if m=='countered_source':self.add('counter','Counterspell',q,HAND)
        if m in('tapped_source','tapped_non_tap'):self.add('tap','Twiddle',p,HAND)
        if m=='typed_probe':self.add('extra','Grizzly Bears',p,HAND);self.add('noncreature','Darksteel Relic',p)
        if m in('multi_target','early_done','one_target_removed'):self.add('extra','Grizzly Bears',q if m=='multi_target'else p,HAND)
        if c==ARCHMAGE:
            if m=='opposing_parent':self.reset_ref('parent','Shock',q,HAND)
            if m=='creature_parent':self.reset_ref('parent','Grizzly Bears',p,HAND)
            if m.startswith('flying_'):self.add('blocker',dict(flying_ground='Grizzly Bears',flying_reach='Giant Spider',flying_flyer='Scryb Sprites')[m],q)
        if c==MIKAEUS:
            if m=='opposing_nonhuman':self.reset_ref('receiver','Grizzly Bears',q,HAND)
            if m.startswith('intimidate_'):self.add('blocker',dict(intimidate_color='Grizzly Bears',intimidate_black='Walking Corpse',intimidate_artifact='Phyrexian Walker')[m],q)
            if m in('human_noncombat','human_other_player','human_to_creature','nonhuman_damage','human_combat','prevented_human'):
                self.add('pinger','Goblin Fireslinger'if m=='nonhuman_damage'else'Glory Seeker'if m in('human_combat','prevented_human')else'Prodigal Pyromancer',q,HAND);self.add('settle','Shock',p,HAND)
                if m=='prevented_human':self.add('prevent','Holy Day',p,HAND)
        if c in(KELPIE,FLAYER)and m in('other_creature','other_noncreature','ordinary_entry'):
            self.add('visitor','Darksteel Relic'if m=='other_noncreature'else'Armored Cancrix',p,GRAVE if m!='ordinary_entry'else HAND)
            if m!='ordinary_entry':self.add('restore','Argivian Restoration'if m=='other_noncreature'else'Zombify',p,HAND)
        if c==FLAYER and m in('second_death','counter_cleared','reentry'):self.add('settle2','Shock',p,HAND)
        if c==KELPIE:
            for i,n in enumerate(('Forest','Island','Mountain','Swamp','Plains')):
                ref='top'if i==0 else f'top{i}'
                if ref not in self.cards:self.add(ref,n,p,LIBRARY)
                self.deck[p].append(ref)
            for i,n in enumerate(('Forest','Island','Mountain')):ref=f'foe_top{i}';self.add(ref,n,q,LIBRARY);self.deck[q].append(ref)
            if m in('grave_cast','grave_cast_foe','hand_cast'):self.add('flash','Think Twice',q if m=='grave_cast_foe'else p,HAND if m=='hand_cast'else GRAVE)
        for r,e in self.entities.items():
            if'power'in e:e['damage']=0;self.plus[r]=self.minus[r]=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def price(self,r):
        if self.id==HAZE and self.cards[r][0]==self.name:return[1,int(self.mode=='hybrid_black'),0,0,0,int(self.mode!='hybrid_black')]
        return super().price(r)
    def returned(self,r,kind):self.cards[r][1]=self.owners[r];super().returned(r,kind)
    def draw(self,p):
        assert self.deck[p];ref=self.deck[p].pop(0);assert self.cards[ref][2]==LIBRARY;self.move(ref,HAND)
    def bind(self,r,z=FIELD):
        p=self.cards[r][1]if z==FIELD else self.owners[r];self.emit('bind_permanent_copy'if z==FIELD else'bind_hand_copy',r,player=p,value=self.rows[self.cards[r][0]]['csvid'],index=0)
    def support(self,r,target=None,*,dialog=None):
        self.pending(r,target)
        if dialog is not None:self.emit('choose_dialog',player=self.cards[r][1],value=dialog)
        self.resolve();self.move(r,GRAVE)
    def bounced(self,r):
        self.support('bounce',r);self.move(r,HAND);self.plus[r]=self.minus[r]=0
        if'power'in self.entities[r]:self.entities[r].update(damage=0,tapped=0)
        self.bind(r,HAND);self.state()
    def prepare(self,*,receiver=True):
        if self.id!=HAZE:self.entry('source')
        if receiver and'receiver'in self.cards and self.cards['receiver'][1]==self.active:self.entry('receiver')
        if receiver and'human'in self.cards:self.entry('human')
    def target(self):return'receiver'if self.id in(ANTLER,HAZE,SOULS,MIKAEUS)else'source'
    def kind(self):return'plus1'if self.id in(FLAYER,MIKAEUS)else'minus1'
    def grant_many(self,targets,*,stop=False):
        p=self.owner
        if self.id==HAZE:
            self.fund(p,self.price(self.grant_ref))
            for r in targets:self.emit('choose_target',r,player=p)
            if stop:self.emit('choose_cancel_target',player=p)
            self.emit('cast',self.grant_ref,value=1);self.pools[p]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.move(self.grant_ref,GRAVE)
        else:
            self.fund(p,(2,0,0,0,0,0)if self.id==ANTLER else ZERO)
            for r in targets:self.emit('choose_target',r,player=p)
            if stop:self.emit('choose_cancel_target',player=p)
            self.emit('activate','source',value=1);self.pools[p]=list(ZERO)
            if self.id==SOULS:self.entities['source']['tapped']=1
            self.observe_mana();self.emit('assert_stack',value=1);self.resolve()
        self.state()
    def grant(self):self.grant_many(['receiver'])
    def regrant(self):
        if self.id==HAZE:self.grant_ref='source2';self.grant()
        elif self.id==SOULS:self.support('untap','source',dialog=1);self.entities['source']['tapped']=0;self.state();self.grant()
        elif self.id==ANTLER:self.grant()
    def kill(self,r,*,returns):
        self.pending(self.kill_ref,r)
        if returns and self.id==FLAYER and r=='source':self.emit('choose_player',player=self.owners[r],value=self.foe)
        # Keep the actual queued damage target and every Oracle success tail.
        # For the transferred Flayer, validate its physical owner-return before
        # checking unused target hints, so a missing return is the fatal rule
        # observation. This is only a move of the existing readonly guard.
        early_return_guard=returns and self.id==FLAYER and self.mode=='owner_return'
        if early_return_guard:self.emit('resolve');self.emit('refresh')
        else:self.resolve()
        self.move(self.kill_ref,GRAVE)
        if'control'in self.cards and self.cards['control'][2]==FIELD:self.move('control',GRAVE)
        if returns:
            self.returned(r,self.kind())
            if early_return_guard:self.emit('assert_unused_choices',value=0);self.emit('assert_stack',value=0)
            if self.id==KELPIE and r=='source':self.draw(self.owner)
            if self.id==FLAYER and r=='source':self.support(self.settle_ref,r);self.entities[r]['damage']=2;self.life[self.foe]-=5
        else:self.move(r,GRAVE)
        self.state()
    def clear(self,r):
        self.next_turn();self.entry('remover');who=self.cards['remover'][1];self.fund(who,ZERO);self.emit('choose_target',r,player=who);self.emit('activate','remover',value=1);self.emit('assert_stack',value=1);self.resolve();self.move('remover',GRAVE);self.plus[r]=self.minus[r]=0;self.state()
    def modify_counter(self,r):
        if self.kind()=='plus1':self.support('modify',r);self.plus[r]+=1;self.entities[r]['tapped']=0
        else:
            self.entry('modify');self.fund(self.owner,ZERO);self.emit('choose_target',r,player=self.owner);self.emit('activate','modify',value=1);self.emit('assert_stack',value=1);self.resolve();self.move('modify',GRAVE);self.minus[r]+=1
        self.state()
    def transfer(self,r):
        self.pending('control',r);self.resolve();self.move('control',FIELD);self.cards[r][1]=self.cards['control'][1];self.bind(r);self.state()
    def ownership(self):
        c=self.id;r=self.target();self.prepare(receiver=c!=MIKAEUS);self.next_turn()
        if c==MIKAEUS:self.entry('receiver');self.next_turn()
        self.transfer(r)
        if c in(ANTLER,HAZE,SOULS):self.grant()
        self.kill(r,returns=True)
    def response_bounce(self,*,partial=False):
        targets=['receiver','extra']if partial else['receiver'];self.fund(self.owner,self.price('source'))
        for r in targets:self.emit('choose_target',r,player=self.owner)
        self.emit('cast','source',value=1);self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.emit('announce_spell','source')
        self.fund(self.owner,self.price('bounce'));self.emit('choose_target','receiver',player=self.owner);self.emit('cast_response','bounce',value=1);self.pools[self.owner]=list(ZERO);self.observe_mana();self.resolve(True);self.move('bounce',GRAVE);self.move('receiver',HAND);self.bind('receiver',HAND);self.move('source',GRAVE);self.state();self.entry('receiver')
        if partial:self.kill('extra',returns=True);self.kill_ref='kill2'
        self.kill('receiver',returns=False)
    def grave_effect(self):
        c,m=self.id,self.mode;self.entry('source')
        if m=='ordinary_entry':self.entry('visitor');return
        if m in('other_creature','other_noncreature'):
            self.fund(self.owner,self.price('restore'));self.emit('choose_zone_card',player=self.owner,value=self.rows[self.cards['visitor'][0]]['csvid']);self.emit('cast','restore',value=1);self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1)
            if c==FLAYER and m=='other_creature':self.emit('choose_player',player=self.owner,value=self.foe)
            self.resolve();self.move('restore',GRAVE);self.move('visitor',FIELD);self.bind('visitor')
            if c==KELPIE:self.draw(self.owner)
            elif m=='other_creature':self.support('settle','visitor');self.entities['visitor']['damage']=2;self.life[self.foe]-=2
            self.state();return
        if m=='hand_cast':self.pending('flash');self.resolve();self.move('flash',GRAVE);self.draw(self.owner);self.state();return
        actor=self.foe if m=='grave_cast_foe'else self.owner
        if actor!=self.active:self.next_turn()
        self.emit('prepare_graveyard_abilities')
        self.fund(actor,(2,0,1,0,0,0));self.emit('cast_graveyard','flash',value=1);self.pools[actor]=list(ZERO);self.move('flash',EXILE);self.draw(actor);self.draw(self.owner);self.emit('refresh');self.resolve();self.state()
    def combat_source(self,allowed):
        self.next_turn();self.next_turn();self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=1;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block','blocker',other='source',value=int(allowed));self.emit('advance_combat');self.resolve();self.at('source','blocked',int(allowed));self.emit('combat_damage')
        ap,at=self.stats('source');bp,bt=self.stats('blocker');dies=False
        if allowed:
            if ap>=bt:self.move('blocker',GRAVE)
            else:self.entities['blocker']['damage']=ap
            if bp>=at:dies=True
            else:self.entities['source']['damage']=bp
        else:self.life[self.foe]-=ap
        self.emit('refresh');self.resolve()
        if dies:self.returned('source','minus1')
        self.state();self.emit('end_combat');self.resolve();self.state()
    def human_damage(self):
        m=self.mode;p,q=self.owner,self.foe;self.entry('source');self.next_turn();self.entry('pinger');self.next_turn();self.next_turn()
        for who in(p,q):self.fund(who,ZERO)
        human=m!='nonhuman_damage';self.emit('assert_matching_permanents',player=q,index=self.rows[self.cards['pinger'][0]]['csvid'],prop='subtype_Human',value=int(human))
        if m in('human_combat','prevented_human'):
            if m=='prevented_human':self.support('prevent')
            self.emit('begin_attackers');self.emit('attack','pinger',value=1);self.entities['pinger']['tapped']=1;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('advance_combat');self.resolve();self.emit('combat_damage');self.resolve();loss=0 if m=='prevented_human'else 2
            if loss:self.life[p]-=loss;self.move('pinger',GRAVE)
        else:
            target='source'if m=='human_to_creature'else q if m=='human_other_player'else p
            self.emit('choose_target',target,player=q)if isinstance(target,str)else self.emit('choose_player',player=q,value=target)
            self.emit('activate','pinger',value=1);self.entities['pinger']['tapped']=1;self.resolve()
            if isinstance(target,str):self.entities['source']['damage']=1
            else:self.life[target]-=1
            if human and target==p:self.move('pinger',GRAVE)
        self.emit('require_card','source',prop='in_play',value=1)
        self.support('settle','source');self.entities['source']['damage']+=2;self.state()
        if m in('human_combat','prevented_human'):self.emit('end_combat');self.resolve();self.state()
    def start(self):self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
    def run(self):
        m,c=self.mode,self.id
        if m=='replay':
            self.emit('capture');cut=len(self.steps);super().run();tail=__import__('copy').deepcopy(self.steps[cut:]);self.emit('record_state');self.emit('ai_roundtrip');self.emit('restore');self.steps.extend(tail);self.emit('assert_recorded_state');return
        self.start()
        if m=='owner_return':self.ownership()
        elif m in('other_creature','other_noncreature','ordinary_entry','grave_cast','grave_cast_foe','hand_cast'):self.grave_effect()
        elif m in('human_noncombat','human_other_player','human_to_creature','nonhuman_damage','human_combat','prevented_human'):self.human_damage()
        elif m in('opposing_parent','creature_parent'):
            self.entry('source')
            if m=='opposing_parent':
                self.next_turn();self.pending('parent',self.owner);self.emit('announce_spell','parent');self.emit('assert_stack',value=1);self.fund(self.owner,(0,0,1,0,0,0));self.emit('activate_response','source',value=1);self.pools[self.owner]=list(ZERO);self.observe_mana();self.resolve(True);self.move('parent',GRAVE);self.returned('source','minus1');self.state()
            else:
                self.pending('parent');self.emit('announce_spell','parent');self.fund(self.owner,(0,0,1,0,0,0));self.emit('activate_response','source',value=0);self.resolve();self.move('parent',FIELD);self.entities['parent']['sick']=1;self.state()
        elif m.startswith('flying_')or m.startswith('intimidate_'):self.entry('source');self.combat_source(m not in('flying_ground','intimidate_color'))
        elif m=='countered_source':
            if c==HAZE:self.entry('receiver')
            self.pending('source','receiver'if c==HAZE else None);self.emit('announce_spell','source');self.fund(self.foe,(0,0,2,0,0,0));self.emit('cast_response','counter',value=1);self.pools[self.foe]=list(ZERO);self.observe_mana();self.resolve(True);self.move('counter',GRAVE);self.move('source',GRAVE);self.state()
        elif m=='short_source_fee':
            if c==HAZE:self.entry('receiver')
            fee=list(self.price('source'));i=next(i for i,n in enumerate(fee)if n);fee[i]-=1;self.fund(self.owner,fee);self.emit('cast','source',value=0);self.state()
        elif m=='zero_targets':
            if c==HAZE:
                self.pending('source');self.emit('require_card','source',prop='in_hand',value=0);self.resolve();self.move('source',GRAVE)
            else:
                self.entry('source');self.emit('activate','source',value=1);self.emit('require_card','source',prop='tapped',value=1);self.entities['source']['tapped']=1;self.resolve()
            self.state()
        else:
            self.prepare();r=self.target()
            if m=='opposing_nonhuman':self.next_turn();self.entry('receiver');self.kill('receiver',returns=False)
            elif m=='source_self_death':self.kill('source',returns=False)
            elif m=='human_death':self.kill('human',returns=False)
            elif m in('multi_target','early_done','one_target_removed'):
                if m=='multi_target':self.next_turn()
                self.entry('extra')
                if m=='one_target_removed':self.response_bounce(partial=True)
                elif m=='early_done':self.grant_many(['receiver'],stop=True);self.kill('extra',returns=False);self.kill_ref='kill2';self.kill('receiver',returns=True)
                else:self.grant_many(['receiver','extra']);self.kill('receiver',returns=True);self.kill_ref='kill2';self.kill('extra',returns=True)
            elif m=='target_left_response':self.response_bounce()
            elif m=='target_other_controller':self.next_turn();self.entry('receiver');self.grant();self.kill(r,returns=True)
            elif m=='tapped_source':self.support('tap','source',dialog=0);self.entities['source']['tapped']=1;self.emit('activate','source',value=0);self.state()
            elif m=='typed_probe':
                self.entry('extra');self.fund(self.owner,(2,0,0,0,0,0))
                for ref,ok in(('receiver',1),('extra',0),('noncreature',0)):self.emit('probe_activation_target','source',other=ref,index=-1,value=ok)
                self.grant();self.kill('extra',returns=False);self.kill_ref='kill2';self.kill('receiver',returns=True)
            else:
                if m=='tapped_non_tap':self.support('tap','source',dialog=0);self.entities['source']['tapped']=1
                if c in(ANTLER,HAZE,SOULS):self.grant()
                if m=='hybrid_black'or m=='tapped_non_tap':self.kill(r,returns=True)
                elif m=='counter_present':self.modify_counter(r);self.kill(r,returns=False)
                elif m=='bounce_no_death':self.bounced(r)
                elif m=='exile_no_death':
                    power=self.stats(r)[0];controller=self.cards[r][1];self.support('exile',r);self.move(r,EXILE);self.life[controller]+=max(0,power);self.state()
                elif m=='next_turn_death':self.next_turn();self.kill(r,returns=c not in(ANTLER,HAZE,SOULS))
                elif m=='source_left':self.bounced('source');self.kill(r,returns=c!=MIKAEUS)
                elif m in('second_death','counter_cleared','reentry'):
                    self.kill(r,returns=True);self.kill_ref='kill2';self.settle_ref='settle2'
                    if m=='counter_cleared':self.clear(r);self.regrant()
                    elif m=='second_death':self.regrant()
                    else:
                        self.bounced(r);self.entry(r)
                    self.kill(r,returns=m=='counter_cleared'or m=='reentry'and c not in(ANTLER,HAZE,SOULS))
        self.emit('assert_unused_choices',value=0)

def expand(name,cid,d,shape,selected,rows,oracle):
    spec(d,oracle[name]);validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};out=[]
    for variant in selected:
        mode,p=variant.rsplit('_',1)
        if mode in PILOT_MODES[cid]:out.extend(_positive_expand(name,cid,d,shape,[variant],rows,oracle));continue
        b=MatrixBoard(rows[name],mode,int(p),rows,oracle);b.run();assert all(flags==0 for r,who,z,i,flags in b.setup)
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=930,setup=[dict(ref=r,name=names[i],player=who,zone=ZONES[z])for r,who,z,i,flags in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=variant,params=d['params'],oracle_text=d['oracle_text'],untested_components=MATRIX_GAPS)))
    return out
