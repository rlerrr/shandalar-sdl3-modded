"""Whole pinned conditional attack/block creatures, actual paid controls."""
from pathlib import Path
from functools import lru_cache
import json
from recipes import cost_from_oracle
from landwalk_suppression_combat_riders_recipes import Board as Ledger

FAMILY='conditional_attack_block_composition';PREFIX='ConditionalAttackBlockCompositionRecipe'
PROFILE=Path(__file__).with_name('data')/(FAMILY+'_wave9_profiles.json')
GIANT,LUMBER,DRONE,LUPINE,RHONAS=9075,12371,11544,16150,17006
HAND,FIELD,LIBRARY,GRAVE,EXILE=range(5);ZERO=(0,)*6;ZONES=('hand','battlefield','library','graveyard','exile')
MODES={GIANT:('other_giant',),LUMBER:('paired',),DRONE:('equipped',),LUPINE:('own_empty',),RHONAS:('pump_keyword_combat',)}
CONTROL=[(GIANT,'other_giant',0),(LUMBER,'paired',0),(LUMBER,'paired',1),(DRONE,'equipped',0),(DRONE,'equipped',1),(LUPINE,'own_empty',1),(RHONAS,'pump_keyword_combat',0),(RHONAS,'pump_keyword_combat',1)]
WITNESSES={'Hill Giant','Wingcrafter','Bonesplitter','Forest','Grizzly Bears','Scaled Wurm'}
GAPS={c:[
 'Sparse positive controls only, not full matrix certification. Whole pinned source Oracle/registry, real legal own-main source/qualifier casts and actual printed fees, scheduled aging and completed combat. No type/pair/Equipment/permission/history/counter setter.',
 'Other-controller/absent/wrong-type, actual qualifier removal/reentry, source transition, negative admission, fees/counter/replay and declaration-time boundaries remain full-matrix intentions. No broader scopes are inferred from a positive control.',
 'Pair and Equipment attachment identities have no independent exposed getter. Actual accepted source-owned Soulbond and Equip selectors plus distinct native P/T/Flying/combat outcomes witness them; internal flags are not Oracle observations.',
 'Optional AI no-action, inaccessible priority, unoffered selectors, generic creature-target queries for special predicates and arbitrary combat allocation are not rules-known signatures. Direct subtype/keyword masks are not fabricated.'
 ]for c in MODES}
GAPS[LUMBER]+=['Wingcrafter entry uses the existing measured Soulbond human choose_trigger and real source picker. This control accepts; decline, paired-with-current-Soulbond after ability loss and cleanup remain held original matrix intents, with no guessed second choice.']
GAPS[LUPINE]+=['Only own empty hand is qualified here: all future source refs are predeclared, opponent retains real Forest, actual paid source resolves out of hand before empty-state observations. No pending-stack raw-zone0 assumption or fake hand count.']
GAPS[RHONAS]+=['Actual2G makes Bears2/2 into4/2 and enables source combat. Source5 damage kills real Scaled Wurm7/6 via Deathtouch, while its received7 is survived via Indestructible. Cleanup restores Bears and clears damage. Granted Trample exact allocation, opponent-target and expiry combat remain full-matrix intents, not a claimed direct keyword getter or AI spill preference.']

def exact(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False)==json.dumps(b,sort_keys=True,ensure_ascii=False)
def label(c,m,p):return f'{PREFIX}_{c}_{m}_{p}'
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(r,c):
    pin=profiles()['sources'].get(r.get('name'))
    if c not in MODES or not pin or pin['registry']['csvid']!=c or not exact(pin['oracle'],r)or r.get('layout')!='normal'or r.get('card_faces'):raise ValueError('whole pinned normal conditional attack/block source required')
    return dict(csvid=c,mana_cost=r['mana_cost'],printed_type=r['type_line'],power=int(r['power']),toughness=int(r['toughness']),condition={GIANT:'another_owned_giant',LUMBER:'paired_with_soulbond_creature',DRONE:'actually_equipped',LUPINE:'either_player_empty_hand',RHONAS:'another_owned_creature_power_at_least_four'}[c],paid_pump_and_keywords=c==RHONAS)
def variants(s):return [f'{m}_{p}'for m in MODES[s['csvid']]for p in(0,1)]
def spec(d,r):
    pin=profiles()['sources'].get(r.get('name'));s=classify(r,pin['registry']['csvid'])if pin else None
    if not s or d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),s)or d.get('oracle_text')!=r['oracle_text']:raise ValueError('whole exact conditional attack/block declaration required')
    v=d.get('variants')
    if type(v)is not list or not v or len(v)!=len(set(v))or set(v)-set(variants(s)):raise ValueError('distinct supported variants required')
    return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
    pin=profiles()
    if set(pin)!={'sources','witnesses'}or set(pin['witnesses'])!=WITNESSES or {x['registry']['csvid']for x in pin['sources'].values()}!=set(MODES):raise ValueError('whole exact source/witness scope required')
    for group in('sources','witnesses'):
        for n,x in pin[group].items():
            if not exact(x['oracle'],oracle.get(n))or not exact(x['registry'],rows.get(n)):raise ValueError('whole pin changed: '+n)
            if group=='sources':classify(oracle[n],rows[n]['csvid'])

class Board(Ledger):
    def build(self):
        self.shape=classify(self.oracle[self.name],self.id);self.equipped=False;self.pumped=False
        if self.id==GIANT:self.add('qualifier','Hill Giant',self.owner,HAND)
        if self.id==LUMBER:self.add('partner','Wingcrafter',self.owner,HAND);self.add('ground','Hill Giant',self.foe)
        if self.id==DRONE:self.add('equipment','Bonesplitter',self.owner,HAND)
        if self.id==LUPINE:self.add('opposing_hand','Forest',self.foe,HAND)
        if self.id==RHONAS:self.add('ally','Grizzly Bears',self.owner,HAND);self.add('enemy','Scaled Wurm',self.foe)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def stats(self,r):
        p,t=self.base[r]
        if r=='source'and self.equipped:p+=2
        if r=='ally'and self.pumped:p+=2
        return p,t
    def state(self):
        super().state()
        if self.cards['source'][2]==FIELD:self.emit('assert_counter','source',counter_kind='plus1',value=0)
    def paid_entry(self,r):
        self.cast_start(r)
        if r=='partner':
            if self.owner==0:self.emit('choose_trigger','partner',player=0)
            self.emit('choose_target','source',player=self.owner)
        self.resolve();self.move(r,FIELD)
        if 'Creature'in self.oracle[self.cards[r][0]]['type_line']:self.entities[r]['sick']=1
        self.state()
    def qualify(self):
        if self.id==GIANT:self.paid_entry('qualifier')
        elif self.id==LUMBER:self.paid_entry('partner')
        elif self.id==DRONE:self.paid_entry('equipment')
        elif self.id==RHONAS:self.paid_entry('ally')
        elif self.id==LUPINE:
            assert [r for r,(n,p,z)in self.cards.items()if p==self.owner and z==HAND]==[]
            assert self.cards['opposing_hand'][2]==HAND
    def equip(self):
        self.fund(self.owner,(1,0,0,0,0,0));self.emit('can_activate','equipment',value=1);self.emit('choose_target','source',player=self.owner);self.emit('activate','equipment',value=1)
        self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.equipped=True;self.state()
    def pump(self):
        assert self.id==RHONAS and self.stats('ally')==(2,2)
        self.fund(self.owner,(2,0,0,1,0,0));self.emit('can_activate','source',value=1);self.emit('choose_target','ally',player=self.owner);self.emit('activate','source',value=1)
        self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.pumped=True;self.state();assert self.stats('ally')==(4,2)
    def combat(self):
        self.emit('begin_attackers');self.emit('attack','source',value=1);self.entities['source']['tapped']=1
        self.emit('finish_attackers');self.resolve();self.at('source','attacking',1);self.emit('begin_blockers')
        if self.id==LUMBER:self.emit('block','ground',other='source',value=0)
        if self.id==RHONAS:self.emit('block','enemy',other='source',value=1)
        self.emit('advance_combat');self.resolve();self.at('source','blocked',int(self.id==RHONAS));self.emit('combat_damage')
        if self.id==RHONAS:
            # Actual5 damage is below printed toughness6; Deathtouch kills.
            # Actual7 damage is lethal to toughness5; Indestructible survives.
            self.move('enemy',GRAVE);self.entities['source']['damage']=7
        else:self.life[self.foe]-=self.stats('source')[0]
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def cleanup(self):
        self.emit('cleanup');self.pumped=False
        for e in self.entities.values():
            if 'damage'in e:e['damage']=0
        self.emit('refresh');self.resolve();self.state()
    def run(self):
        self.emit('turn',player=self.owner,value=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.state()
        self.paid_entry('source');self.qualify();self.next_turn();self.next_turn()
        if self.id==DRONE:self.equip()
        if self.id==RHONAS:self.pump()
        self.combat()
        if self.id==RHONAS:self.cleanup()
        self.emit('assert_unused_choices',value=0)

POSITIVE={c:MODES[c][0]for c in MODES}
COMMON=('baseline','block_unqualified','block_qualified','source_fresh','source_tapped','condition_removed','block_after_loss','removed_after_attack','removed_after_block','source_reentry','next_turn','short_fee','countered','replay')
EXTRA={GIANT:('foe_giant','wrong_type','giant_reentry'),LUMBER:('foreign_pair','pair_other','partner_blanked','blank_expiry','partner_reentry','partner_control'),DRONE:('other_equipped','foreign_equipment','reequip_away','equipment_reentry'),LUPINE:('foe_empty','both_empty','ordinary_draw','last_land','last_spell'),RHONAS:('other_power_three','other_power_four','foe_pump','short_activation','wrong_activation_color','self_only','trample','trample_expiry','repeat_pump','target_left','source_left','pump_expiry')}
for c in MODES:MODES[c]+=COMMON+EXTRA[c]
WITNESSES.update({'Kraken Hatchling','Unsummon','Boomerang','Disenchant','Counterspell','Twiddle','Control Magic','Geist Trappers','Turn to Frog','Magnetic Theft','Giant Growth','Ancestral Recall','Rumbling Baloth','Eager Cadet'})
MATRIX_GAPS=[
 'Whole pinned physical sources/witnesses; actual owned/foreign typed Giant, accepted Soulbond, actual Equipment, complete settled hands, current owned-other power4. Paid legal main casts, actual GAA fees/targets and scheduled source aging, both actual attack and block declarations. No injected trackers/flags/history/counters/attachments/pairs.',
 'Negative attacks are completed by an intrinsic0/4 nonartifact Kraken Hatchling, which changes none of these gates. Live condition loss before declaration forbids a new attacker/blocker; loss after completed declaration does not undo that declaration. Ordinary damage/deaths use actual current stats.',
 'Soulbond accepts only the measured named Human trigger and actually offered picker. Losing current Soulbond is observed through a real paid Turn to Frog on3/5 green Geist Trappers becoming1/1 blue Frog, then cleanup without a new entry. Direct pair identity/category is not claimed. No guessed optional decline, extra picker, internal paired flag or AI no-action baseline.',
 'Equipment other-controller scope uses actualR Magnetic Theft, never illegal foreign Equip. Every real source/equipment/partner return uses actual original-owner hand rebind before recasting. Control Magic uses controller rebind with separate original ownership.',
 'Lupine hand gates count every initial/future ref and observe only after stack settlement. Actual land/spell consumption, opponent last-card plays, real Ancestral Recall3 and ordinary untap/upkeep/draw1 change hands; no count setter or raw pending-zone shortcut.',
 'Rhonas includes real2G friend/opponent targets, only-self admission rejection, repeat positive pumps, temporary expiry and actual Deathtouch/Indestructible7/6 combat. Single-blocker Trample combat uses the native unconditional whole-damage tagged-packet path, not arbitrary AI allocation; that explicit transport contract is separate from a unique Oracle assignment. No unsupported direct Trample getter or queued unoffered per-point input.',
 'Rhonas pending activation target/source loss uses the already measured Woe transport: ordinary paid cast for owner0, actual Human0 priority response for owner1, then ordinary resolve. No cast_response over an activation or manufactured callback. Unknown inside-callback priority, optional decline, multiplayer and arbitrary multi-block allocation remain held.'
]

class MatrixBoard(Board):
    def build(self):
        super().build();self.scene=POSITIVE[self.id]if self.mode=='replay'else self.mode
        self.link=False;self.frogged=False;self.equip_target=None;self.temp={};self.trample=set();self.pair_target='source'
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        if m!='self_only':self.add('standby','Kraken Hatchling',p)
        if c==GIANT and m=='wrong_type':self.replace('qualifier','Grizzly Bears')
        if c==GIANT and m=='foe_giant':self.rehome('qualifier',q)
        if c==LUMBER:
            if m in('partner_blanked','blank_expiry'):self.replace('partner','Geist Trappers');self.add('frog','Turn to Frog',p,HAND)
            if m in('pair_other','foreign_pair'):
                who=q if m=='foreign_pair'else p;self.add('other','Grizzly Bears',who);self.pair_target='other'
                if m=='foreign_pair':self.rehome('partner',q)
            if m=='partner_control':self.add('control','Control Magic',q,HAND)
        if c==DRONE:
            if m in('other_equipped','reequip_away'):self.add('other','Grizzly Bears',p)
            if m=='foreign_equipment':self.rehome('equipment',q);self.add('attach','Magnetic Theft',p,HAND)
        if c==LUPINE:
            if m in('baseline','block_unqualified','foe_empty','last_land'):self.add('held','Forest',p,HAND)
            if m in('condition_removed','block_after_loss','removed_after_attack','removed_after_block'):
                self.add('draw_spell','Ancestral Recall',q,HAND)
                for i in range(3):self.add('drawn'+str(i),'Forest',p,LIBRARY)
            if m=='ordinary_draw':self.add('drawn0','Forest',p,LIBRARY)
            if m=='last_spell':self.add('last','Giant Growth',p,HAND)
        if c==RHONAS:
            if m not in('foe_pump','short_activation','wrong_activation_color','self_only','trample','trample_expiry','repeat_pump','target_left','source_left','pump_expiry'):self.replace('ally','Rumbling Baloth')
            if m=='other_power_three':self.replace('ally','Hill Giant')
            if m in('foe_pump','trample','trample_expiry','repeat_pump'):
                self.remove_setup('enemy')
                if m!='foe_pump':self.add('blocker0','Eager Cadet',1 if m in('trample','trample_expiry')else q)
                if m=='trample_expiry':self.add('blocker1','Eager Cadet',1)
            if m=='foe_pump':self.rehome('ally',q)
            if m in('trample','trample_expiry'):self.rehome('ally',0)
            if m=='self_only':self.remove_setup('enemy')
            if m in('target_left','source_left'):self.add('answer','Unsummon',q,HAND)
        block_modes=('block_unqualified','block_qualified','block_after_loss','removed_after_block')
        if m in block_modes and c not in(LUMBER,RHONAS):self.add('enemy','Grizzly Bears',q)
        if m=='source_tapped':self.add('tap','Twiddle',p,HAND)
        if m=='countered':self.add('counter','Counterspell',q,HAND)
        if m=='source_reentry':self.add('return_source','Unsummon',p,HAND)
        if m in('condition_removed','block_after_loss','removed_after_attack','removed_after_block','giant_reentry','partner_reentry','equipment_reentry')and c!=LUPINE:
            self.add('remove_condition','Disenchant'if c==DRONE and m!='equipment_reentry'else'Boomerang'if c==DRONE else'Unsummon',p,HAND)
        for e in self.entities.values():
            if 'power'in e:e['damage']=0
        self.base={r:(e.get('power'),e.get('toughness'))for r,e in self.entities.items()}
    def remove_setup(self,r):
        self.setup=[s for s in self.setup if s[0]!=r];del self.cards[r];del self.entities[r];del self.owners[r]
    def replace(self,r,n):
        p,z=self.cards[r][1:];self.remove_setup(r);self.add(r,n,p,z)
    def rehome(self,r,p):
        self.cards[r][1]=p;self.owners[r]=p;self.setup=[(ref,p if ref==r else who,z,c,f)for ref,who,z,c,f in self.setup]
    def stats(self,r):
        a,b=self.base[r]
        if r=='partner'and self.frogged:a,b=1,1
        if self.equip_target==r and self.cards['equipment'][2]==FIELD:a+=2
        p,t=self.temp.get(r,(0,0));return a+p,b+t
    def state(self):
        super().state()
        if self.frogged and self.cards['partner'][2]==FIELD:
            self.emit('assert_matching_permanents',player=self.cards['partner'][1],index=self.rows[self.cards['partner'][0]]['csvid'],property='color',value=4)
            self.emit('assert_matching_permanents',player=self.cards['partner'][1],index=self.rows[self.cards['partner'][0]]['csvid'],property='subtype_Frog',value=1)
    def permission(self):
        c,p=self.id,self.owner
        if c==GIANT:return any(r!='source'and who==p and z==FIELD and 'Giant'in self.oracle[n]['type_line']for r,(n,who,z)in self.cards.items())
        if c==LUMBER:return self.link and not self.frogged and self.cards['partner'][2]==FIELD and self.cards['partner'][1]==p
        if c==DRONE:return self.equip_target=='source'and self.cards['equipment'][2]==FIELD
        if c==LUPINE:return any(not any(who==a and z==HAND for n,who,z in self.cards.values())for a in(0,1))
        return any(r!='source'and who==p and z==FIELD and 'power'in self.entities[r]and self.stats(r)[0]>=4 for r,(n,who,z)in self.cards.items())
    def paid_entry(self,r):
        self.cast_start(r);form_pair=False
        if self.id==LUMBER:
            if r=='partner':
                actor=self.cards[r][1]
                if actor==0:self.emit('choose_trigger','partner',player=0)
                self.emit('choose_target',self.pair_target,player=actor);form_pair=self.pair_target=='source'
            elif r=='source'and self.cards['partner'][2]==FIELD and self.cards['partner'][1]==self.owner and not self.link:
                if self.owner==0:self.emit('choose_trigger','partner',player=0)
                form_pair=True
        self.resolve();self.move(r,FIELD)
        if 'Creature'in self.oracle[self.cards[r][0]]['type_line']:self.entities[r]['sick']=1;self.entities[r]['tapped']=0;self.entities[r]['damage']=0
        if form_pair:self.link=True
        self.state()
    def qualify(self):
        if self.scene in('baseline','block_unqualified','self_only'):return
        if self.id==GIANT:self.paid_entry('qualifier')
        elif self.id==LUMBER:self.paid_entry('partner')
        elif self.id==DRONE:self.paid_entry('equipment')
        elif self.id==RHONAS:self.paid_entry('ally')
    def equip(self,target='source'):
        self.fund(self.owner,(1,0,0,0,0,0));self.emit('can_activate','equipment',value=1);self.emit('choose_target',target,player=self.owner);self.emit('activate','equipment',value=1)
        self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.equip_target=target;self.state()
    def pump(self,target='ally',*,pending=False):
        self.fund(self.owner,(2,0,0,1,0,0));self.emit('can_activate','source',value=1);self.emit('choose_target',target,player=self.owner);self.emit('activate','source',value=1)
        self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1)
        if pending:return
        self.resolve();a,b=self.temp.get(target,(0,0));self.temp[target]=(a+2,b);self.trample.add(target);self.state()
    def instant(self,r,target):
        n,p,z=self.cards[r];self.cast_start(r,target);self.resolve();self.move(r,FIELD if n=='Control Magic'else GRAVE)
        if n in('Unsummon','Boomerang'):
            self.move(target,HAND)
            if target in('source','partner'):self.link=False
            if target in('source','equipment'):self.equip_target=None
        elif n=='Disenchant':self.move(target,GRAVE);self.equip_target=None
        elif n=='Turn to Frog':self.frogged=True
        elif n=='Giant Growth':self.temp[target]=(3,3)
        elif n=='Ancestral Recall':
            for i in range(3):self.move('drawn'+str(i),HAND)
        elif n=='Control Magic':
            self.cards[target][1]=p;self.entities[target]['sick']=1;self.link=False;self.emit('bind_permanent',target,player=p,value=self.rows[self.cards[target][0]]['csvid'])
        self.state()
    def drop_condition(self):
        if self.id==LUPINE:self.instant('draw_spell',self.owner)
        else:self.instant('remove_condition',{GIANT:'qualifier',LUMBER:'partner',DRONE:'equipment',RHONAS:'ally'}[self.id])
    def tap_source(self):
        self.cast_start('tap','source');self.emit('choose_dialog',player=self.owner,value=0);self.resolve();self.move('tap',GRAVE);self.entities['source']['tapped']=1;self.state()
    def hit(self,a,b):
        ap,at=self.stats(a);bp,bt=self.stats(b);dt_a=self.id==RHONAS and a=='source';dt_b=self.id==RHONAS and b=='source'
        if ap and(dt_a or self.entities[b]['damage']+ap>=bt)and not dt_b:self.move(b,GRAVE)
        else:self.entities[b]['damage']+=ap
        if bp and(dt_b or self.entities[a]['damage']+bp>=at)and not dt_a:self.move(a,GRAVE)
        else:self.entities[a]['damage']+=bp
    def combat(self,*,after_loss=False):
        allowed=self.permission()and not self.entities['source']['sick']and not self.entities['source']['tapped'];self.emit('begin_attackers');self.emit('attack','source',value=int(allowed))
        attacker='source'if allowed else'standby';self.emit('attack','standby',value=1)if not allowed else None;self.entities[attacker]['tapped']=1
        self.emit('finish_attackers');self.resolve();self.at('source','attacking',int(allowed))
        if after_loss:self.drop_condition();self.at('source','attacking',1)
        self.emit('begin_blockers');blocked=False
        if allowed and self.id==LUMBER and self.link and not self.frogged and self.cards['partner'][0]=='Wingcrafter':self.emit('block','ground',other='source',value=0)
        if allowed and self.id==RHONAS and 'enemy'in self.cards and self.cards['enemy'][2]==FIELD:self.emit('block','enemy',other='source',value=1);blocked=True
        self.emit('advance_combat');self.resolve();self.at(attacker,'blocked',int(blocked));self.emit('combat_damage')
        if blocked:self.hit('source','enemy')
        else:self.life[self.foe]-=self.stats(attacker)[0]
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def defend(self,*,after_loss=False):
        self.next_turn();enemy='ground'if self.id==LUMBER else'enemy';self.emit('begin_attackers');self.emit('attack',enemy,value=1);self.entities[enemy]['tapped']=1;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers')
        allowed=self.permission()and not self.entities['source']['tapped'];self.emit('block','source',other=enemy,value=int(allowed));self.emit('advance_combat');self.resolve();self.at(enemy,'blocked',int(allowed))
        if after_loss:self.drop_condition();self.at('source','blocking_count',1)
        self.emit('combat_damage')
        if allowed:self.hit(enemy,'source')
        else:self.life[self.owner]-=self.stats(enemy)[0]
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def cleanup(self):
        self.emit('cleanup');self.temp.clear();self.trample.clear();self.frogged=False
        for e in self.entities.values():
            if 'damage'in e:e['damage']=0
        self.emit('refresh');self.resolve();self.state()
    def ordinary_draw(self):
        self.fund(0,ZERO);self.fund(1,ZERO);self.emit('advance_scheduled_turn',value=self.owner);self.active=self.owner
        for r,(n,p,z)in self.cards.items():
            if z==FIELD and p==self.owner:self.entities[r]['tapped']=0;self.entities[r]['sick']=0
        self.emit('untap_step',player=self.owner);self.emit('upkeep_step',player=self.owner);self.emit('draw_step',player=self.owner);self.move('drawn0',HAND);self.emit('turn',player=self.owner,value=0);self.resolve();self.state()
    def attach_foreign(self):
        self.fund(self.owner,(0,0,0,0,1,0));self.emit('choose_target','equipment',player=self.owner);self.emit('choose_target','source',player=self.owner);self.emit('cast','attach',value=1)
        self.pools[self.owner]=list(ZERO);self.observe_mana();self.emit('assert_stack',value=1);self.resolve();self.move('attach',GRAVE);self.equip_target='source';self.state()
    def pending_response(self,source_leaves):
        self.pump(pending=True);q=self.foe;target='source'if source_leaves else'ally';self.fund(q,(0,0,1,0,0,0))
        if self.owner==1:self.emit('choose_priority','answer',player=q)
        self.emit('choose_target',target,player=q)
        if self.owner==0:self.emit('cast','answer',value=1);self.emit('assert_stack',value=2)
        self.resolve();self.pools[q]=list(ZERO);self.move('answer',GRAVE);self.move(target,HAND);self.emit('bind_hand',target,player=self.owner,value=self.rows[self.cards[target][0]]['csvid'])
        if source_leaves:self.temp['ally']=(2,0);self.trample.add('ally')
        self.state();self.cleanup()
    def trample_combat(self,blocker='blocker0'):
        assert self.active==self.cards['ally'][1]and(self.cards['ally'][1]==0 or self.scene=='repeat_pump')
        actor=self.cards['ally'][1];defender=1-actor;self.emit('begin_attackers');self.emit('attack','ally',value=1);self.entities['ally']['tapped']=1;self.emit('finish_attackers');self.resolve();self.emit('begin_blockers');self.emit('block',blocker,other='ally',value=1);self.emit('advance_combat');self.resolve();self.at('ally','blocked',1);self.emit('combat_damage')
        damage=self.stats('ally')[0];lethal=self.stats(blocker)[1];self.entities['ally']['damage']+=1;self.move(blocker,GRAVE)
        if 'ally'in self.trample:self.life[defender]-=max(0,damage-lethal)
        self.emit('refresh');self.resolve();self.state();self.emit('end_combat');self.resolve();self.state()
    def scenario(self):
        c,m,p,q=self.id,self.scene,self.owner,self.foe
        if m=='short_fee':
            fee=cost_from_oracle(self.oracle[self.name]);fee[0]-=1;self.fund(p,fee);self.emit('cast','source',value=0);self.state();return
        if m=='countered':
            self.cast_start('source');self.emit('announce_spell','source');self.cast_start('counter',response=True);self.resolve(True);self.move('source',GRAVE);self.move('counter',GRAVE);self.state();return
        self.paid_entry('source')
        foreign=m in('foe_giant','foreign_pair','foreign_equipment','foe_pump','foe_empty','both_empty')or m in('trample','trample_expiry')and p==1
        if foreign:self.next_turn()
        self.qualify()
        if c==LUPINE and m in('foe_empty','both_empty'):self.emit('play_land','opposing_hand',value=1);self.move('opposing_hand',FIELD);self.state()
        if m=='last_land':self.emit('play_land','held',value=1);self.move('held',FIELD);self.state()
        if m=='source_fresh':
            if c==DRONE:self.equip()
            if c==RHONAS and self.stats('ally')[0]<4:self.pump()
            self.combat();return
        if m=='block_qualified':
            if c==DRONE:self.equip()
            self.defend();return
        if m=='ordinary_draw':self.next_turn();self.ordinary_draw()
        elif foreign:self.next_turn()
        else:self.next_turn();self.next_turn()
        if c==DRONE:
            if m=='foreign_equipment':self.attach_foreign()
            elif m not in('baseline','block_unqualified'):self.equip('other'if m=='other_equipped'else'source')
        if c==RHONAS:
            if m in('short_activation','wrong_activation_color','self_only'):
                self.fund(p,(1,0,0,1,0,0)if m=='short_activation'else(2,0,1,0,0,0)if m=='wrong_activation_color'else(2,0,0,1,0,0));self.emit('can_activate','source',value=0);self.emit('activate','source',value=0);self.resolve();self.state();return
            if m in('target_left','source_left'):self.pending_response(m=='source_left');return
            if m in('foe_pump','repeat_pump','pump_expiry')or m in('trample','trample_expiry')and p==0:self.pump()
            if m=='repeat_pump':self.pump()
        if m=='source_tapped':self.tap_source()
        if m=='last_spell':self.instant('last','source')
        if m in('condition_removed','block_after_loss'):self.drop_condition()
        if m in('giant_reentry','partner_reentry','equipment_reentry'):
            self.drop_condition();r={GIANT:'qualifier',LUMBER:'partner',DRONE:'equipment'}[c];self.emit('bind_hand',r,player=p,value=self.rows[self.cards[r][0]]['csvid']);self.paid_entry(r)
            if c==DRONE:self.equip()
        if m=='reequip_away':self.equip('other')
        if m in('partner_blanked','blank_expiry'):self.instant('frog','partner')
        if m=='partner_control':self.next_turn();self.instant('control','partner');self.next_turn()
        if m=='source_reentry':
            self.instant('return_source','source');self.emit('bind_hand','source',player=p,value=c);self.paid_entry('source');self.next_turn();self.next_turn()
        if m in('trample','trample_expiry'):
            if p==1:self.next_turn()
            # The target must be aged before the actual pump; pumping in the
            # previous turn would expire before Human0's attack.
            if p==1:self.pump()
            self.trample_combat()
            if m=='trample_expiry':self.cleanup();self.next_turn();self.next_turn();self.trample_combat('blocker1')
            self.cleanup();return
        if m=='repeat_pump':self.trample_combat();self.cleanup();return
        if m in('block_unqualified','block_qualified','block_after_loss','removed_after_block'):self.defend(after_loss=m=='removed_after_block')
        else:self.combat(after_loss=m=='removed_after_attack')
        if m in('next_turn','blank_expiry','pump_expiry'):
            self.cleanup();self.next_turn();self.next_turn();self.combat()
        if m in('last_spell','foe_pump'):self.cleanup()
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
        out.append(dict(name=label(cid,mode,p),card=name,fixture='empty_main',seed=926,setup=[dict(ref=r,name=names[i],player=p,zone=ZONES[z])for r,p,z,i,f in b.setup],steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],untested_components=GAPS[cid]if mode==POSITIVE[cid]else MATRIX_GAPS)))
    return out
