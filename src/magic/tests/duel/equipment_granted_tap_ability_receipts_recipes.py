"""Paid Enchant-player continuous rules through actual gameplay actions."""
from pathlib import Path
from functools import lru_cache
import json
from recipes import COLORS
from counter_condition_recurrence_recipes import exact
from aura_damage_and_lifecycle_riders_recipes import Board as AuraBoard
from activated_pump_discard_counter_costs_recipes import ZERO
FAMILY='equipment_granted_tap_ability_receipts'
PROFILE=Path(__file__).with_name('data')/'equipment_granted_tap_ability_receipts_wave9_profiles.json'
HEART,BOLA,MANRIKI,MANTLE,LYRE,THRONE,HEALER,KNIFE=6901,6909,7688,7098,13807,14258,7067,8271
SCENES={HEART:'unattach_destroy',BOLA:'unattach_tap',MANRIKI:'destroy_equipment',MANTLE:'green_mana_spend',LYRE:'paid_recipient_tap',THRONE:'defender_team_pump',HEALER:'real_damage_window',KNIFE:'sacrifice_blood'}
CONTROL_VARIANTS={cid:tuple(f'{scene}_{p}'for p in(0,1))for cid,scene in SCENES.items()}
MODES={cid:(scene,)for cid,scene in SCENES.items()}
EQUIP={HEART:5,BOLA:1,MANRIKI:1,MANTLE:1,LYRE:2,THRONE:3,HEALER:1,KNIFE:2}
MODELS={HEART:'recipient_tap_unattach_destroy_plus2_plus1',BOLA:'recipient_tap_unattach_target_tap',MANRIKI:'recipient_tap_destroy_Equipment_plus1_plus2',MANTLE:'recipient_tap_any_color_real_mana',LYRE:'recipient_pay2_tap_target_tap',THRONE:'defender_recipient_pay2_tap_other_team_power_trample',HEALER:'plus0_plus2_actual_damage_window_prevent1_WW_attach',KNIFE:'recipient_tap_sacrifice_blood_power_BR_selfsacrifice'}
WITNESSES=frozenset(('Assault Suit', 'Bonesplitter', 'Boomerang', 'Counterspell', 'Dragon Throne of Tarkir', 'Elvish Mystic', 'Forest', 'Giant Growth', 'Grizzly Bears', 'Island', 'Mountain', 'Naturalize', 'Plains', 'Shock', 'Spined Wurm', 'Squire', 'Swamp', 'Twiddle', 'Unsummon'))
GAPS=(
 'Diagnostic positive controls only, mirrored for both real actors. Full Oracle is pinned; separate normal/alternative equip, resource/target/turn/removal/replay and every printed additional mode remain original full-matrix intentions before acceptance. No protocol or prospective known is inferred.',
 'Source cast is actually untargeted and paid, including a reviewed real zero-cost Paradise Mantle cast. Each normal equip has its exact payment and actual offered mode. Both initial wallets clear. Actual scheduled turns establish recipient age; no attachment, history, counter, ability or sick setter is emitted.',
 'Provider and recipient are independently observed. Granted nonmana costs tap the real aged equipped creature, keep the Equipment untapped, spend real recipient mana and commit before stack resolution; Heartseeker/Bola unattach as cost. The later actual untap and native admission contrasts qualify lost or retained grants.',
 'Healer resolves an actual Shock damage-prevention window through choose_priority(provider), its real Prevent damage dialog and a real damage-object selector. Recipient tap is observed after nested resolution; no independent pause inside that wrapper or fictional proactive shield event is claimed. Printed WW/proactive shield modes remain preserved for source/UI calibration.',
 'Foreign-controller Equipment execution is explicitly held: the existing granted-mana actor bridge accepts only Aura providers. Same-controller direct provider activation invokes the actual native recipient helper. No foreign actor, query-only execution/spend or generic predicate claim is fabricated.',
 'AI Riteknife has an actual paid Assault Suit protecting its only equipped recipient, leaving one legal creature to sacrifice; no AI sacrifice identity input is queued. All costs/counter/PT expectations stay printed-correct even if the substantive source handler is wrong.',
 'Paradise produces one real chosen green mana and immediately completes as a mana ability; an actual one-green creature cast spends it without a wallet refill. No artificial finalization, delayed resolution or mana setter stands in for production.',
 'Throne control proves real Defender attack rejection, recipient2/tap and power-scaled other-team stats/expiry; independent Trample combat, response power/LKI and source legend boundaries wait for the full matrix. Riteknife control proves real sacrifice/tap/blood/continuous power; its correct BR/self-sacrifice/count effect remains an original full-matrix mode, not an omitted clause.')
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_text(encoding='utf8'))
def classify(record,csvid):
    if type(csvid)is not int or csvid not in MODES or record.get('layout')!='normal':raise ValueError('reviewed whole normal player Aura required')
    return dict(csvid=csvid,printed_cost=record['mana_cost'],model=MODELS[csvid])
def variants(shape):return list(CONTROL_VARIANTS[shape['csvid']])
def validate_variants(shape,chosen):
    if type(chosen)is not list or not chosen or any(type(v)is not str for v in chosen)or len(set(chosen))!=len(chosen)or set(chosen)-set(variants(shape)):raise ValueError('distinct reviewed variants required')
def spec(d,record):
    pin=profiles()['sources'].get(record.get('name'))
    if not pin or not exact(pin['oracle'],record):raise ValueError('whole pinned Oracle required')
    shape=classify(record,pin['registry']['csvid'])
    if d.get('family')!=FAMILY or type(d.get('version'))is not int or d['version']!=2 or not exact(d.get('params'),shape)or d.get('oracle_text')!=record['oracle_text']:raise ValueError('exact typed declaration required')
    validate_variants(shape,d.get('variants'));return dict(shape,family=FAMILY)
def validate_witnesses(oracle,rows):
    data=profiles()
    if set(data)!={'sources','witnesses'}or set(data['witnesses'])!=WITNESSES or{v['registry']['csvid']for v in data['sources'].values()}!=set(MODES):raise ValueError('exact profile population required')
    for group,pins in data.items():
        for n,v in pins.items():
            if not exact(oracle.get(n),v['oracle'])or not exact(rows.get(n),v['registry']):raise ValueError('Oracle/registry changed:'+n)
            if oracle[n]['layout']!='normal'or rows[n]['kind']!='card'or rows[n]['handler']in(None,'NULL','0'):raise ValueError('normal implemented card required')
            if group=='sources'and rows[n]['handler']in('card_dummy','manalinkeh_card_dummy'):raise ValueError('substantive primary required')
def expand(name,csvid,declaration,shape,chosen,rows,oracle):
    validate_witnesses(oracle,rows);validate_variants(shape,chosen)
    if type(csvid)is not int or csvid!=shape['csvid']or profiles()['sources'][name]['registry']['csvid']!=csvid:raise ValueError('exact source identity required')
    out=[]
    for v in chosen:
        mode,p=v.rsplit('_',1);b=Board(rows[name],int(p),mode,rows,oracle);b.run()
        out.append(dict(name=f'EquipmentGrantedTapAbilityReceiptsRecipe_{csvid}_{v}',card=name,fixture='empty_main',seed=9023,setup=b.setup,steps=b.steps,
          _recipe=dict(family=FAMILY,version=2,variant=v,params=declaration['params'],oracle_text=declaration['oracle_text'],untested_components=list(GAPS)if mode==SCENES[csvid]else list(MATRIX_GAPS))))
    return out

class Board(AuraBoard):
    def __init__(self,*a):
        self.equipped=None;self.suit_on=False;self.blood=0
        super().__init__(*a)
    def witnesses(self):
        p,q=self.owner,self.foe
        self.add('host','Spined Wurm'if self.id==THRONE else'Grizzly Bears',p)
        self.add('foreign_creature','Spined Wurm'if self.id!=THRONE else'Squire',q)
        if self.id in(HEART,BOLA,MANRIKI):self.add('untap','Twiddle',p,'hand')
        if self.id==MANRIKI:self.add('foreign_equipment','Bonesplitter',q)
        if self.id==MANTLE:self.add('spend','Elvish Mystic',p,'hand')
        if self.id==THRONE:self.add('other','Grizzly Bears',p)
        if self.id==HEALER:self.add('hit','Shock',q,'hand')
        if self.id==KNIFE:
            self.add('fodder','Squire',p)
            if p==1:self.add('suit','Assault Suit',p,'hand')
        for seat in(0,1):
            for i,n in enumerate(('Forest','Island','Mountain','Plains','Swamp','Forest','Island','Mountain')):self.add(f'library{seat}_{i}',n,seat,'library')
    def price(self,r):
        if self.oracle[self.objects[r]['name']]['mana_cost']=='{0}':return ZERO.copy()
        return super().price(r)
    def pending(self,ref,*,response=False,target=None):
        p=self.objects[ref]['player'];self.pool(p,self.price(ref),fund=True)
        if target:self.emit('choose_target',target,player=p)
        self.emit('cast_response'if response else'cast',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=2 if response else 1);self.pool(p)
    def stat(self,r,prop):
        n=int(self.oracle[self.objects[r]['name']][prop])+self.plus.get(r,0)-self.minus.get(r,0)+self.temp.get(r,[0,0])[int(prop=='toughness')]
        if self.suit_on and r=='host'and self.live('suit'):n+=2
        if self.live('source')and self.equipped==r:
            if self.id==HEART:n+=2 if prop=='power'else 1
            if self.id==MANRIKI:n+=1 if prop=='power'else 2
            if self.id==HEALER and prop=='toughness':n+=2
            if self.id==KNIFE and prop=='power':n+=self.blood
        return n
    def state(self):
        for r,o in self.objects.items():
            if self.live(r):self.emit('require_card',r,prop='in_play',value=1);self.emit('require_card',r,prop='csvid',value=self.rows[o['name']]['csvid'])
        super().state()
        if self.id==KNIFE and self.live('source'):self.count('source',self.blood,'blood')
    def go(self,p,**kw):
        assert p==1-self.active and all(m==ZERO for m in self.mana)
        self.emit('advance_scheduled_turn',value=p);self.emit('untap_step',player=p);self.emit('upkeep_step',player=p);self.choices();self.emit('assert_stack',value=0);self.emit('turn',player=p,value=0);self.active=p;self.temp.clear();self.marks.clear()
        for r,o in self.objects.items():
            if self.live(r)and o['player']==p:self.tapped[r]=False
    def cost_receipts(self):
        from collections import Counter
        from activated_pump_discard_counter_costs_recipes import ZONES
        self.emit('assert_stack',value=1)
        for p in(0,1):
            self.emit('assert_life',player=p,value=self.life[p]);self.pool(p)
            for z,num in ZONES.items():
                c=Counter(o['name']for o in self.objects.values()if o['player']==p and o['zone']==z)
                self.emit('assert_zone',player=p,zone=num,value=c.total())
                for n,k in sorted(c.items()):self.emit('assert_zone_multiplicity',player=p,zone=num,index=self.rows[n]['csvid'],value=k)
        for r in('host','other'):
            if r in self.objects and self.live(r):
                self.observe(r,'tapped',int(self.tapped[r]))
                for prop in('power','toughness'):self.observe(r,prop,self.stat(r,prop))
        self.observe('source','tapped',0)
        if self.id==KNIFE and self.live('source'):self.count('source',self.blood,'blood')
    def equip_source(self):
        p=self.owner;self.pool(p,[EQUIP[self.id],0,0,0,0,0],fund=True);self.emit('require_can_activate','source',value=1)
        if self.id in(HEART,BOLA,MANRIKI,THRONE,HEALER,KNIFE):self.emit('choose_dialog',player=p,value=0)
        self.emit('choose_target','host',player=p);self.emit('activate','source',value=1);self.mana[p]=ZERO.copy();self.choices();self.cost_receipts();self.settle();self.equipped='host';self.state()
    def untap_host(self):
        self.pending('untap',target='host');self.emit('choose_dialog',player=self.owner,value=1);self.settle();self.move('untap','graveyard');self.tapped['host']=False;self.state();self.emit('can_activate','source',value=int(self.id==MANRIKI))
    def granted(self):
        p=self.owner;fee=ZERO.copy()
        if self.id in(LYRE,THRONE):fee[0]=2
        self.pool(p,fee,fund=True);self.emit('require_can_activate','source',value=1)
        self.emit('choose_dialog',player=p,value=0 if self.id==LYRE else 1)
        if self.id in(HEART,BOLA,LYRE):self.emit('choose_target','foreign_creature',player=p)
        if self.id==MANRIKI:self.emit('choose_target','foreign_equipment',player=p)
        if self.id==KNIFE and p==0:self.emit('choose_target','fodder',player=p)
        self.emit('activate','source',value=1);self.mana[p]=ZERO.copy();self.tapped['host']=True
        if self.id in(HEART,BOLA):self.equipped=None
        if self.id==KNIFE:self.move('fodder','graveyard')
        self.choices();self.cost_receipts();self.settle()
        if self.id==HEART:self.move('foreign_creature','graveyard')
        if self.id in(BOLA,LYRE):self.tapped['foreign_creature']=True
        if self.id==MANRIKI:self.move('foreign_equipment','graveyard')
        if self.id==THRONE:self.temp['other']=[5,5]
        if self.id==KNIFE:self.blood=1
        self.state()
        if self.id in(HEART,BOLA,MANRIKI):self.untap_host()
        if self.id==THRONE:self.go(self.foe);self.state()
    def mana_spend(self):
        p=self.owner;self.pool(p,ZERO,fund=True);self.emit('require_can_activate','source',value=1);self.emit('choose_dialog',player=p,value=0);self.emit('choose_color',player=p,value=COLORS['G']);self.emit('activate','source',value=1);self.tapped['host']=True;self.mana[p]=[0,0,0,1,0,0];self.choices();self.emit('assert_stack',value=0);self.state()
        # Spend the actual generated unit: no set_mana after production.
        self.emit('cast','spend',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.move('spend','battlefield');self.state()
    def prevent(self):
        p,q=self.owner,self.foe;self.pool(q,self.price('hit'),fund=True);self.emit('choose_player',player=q,value=p);self.emit('cast','hit',value=1);self.mana[q]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(q)
        # Zero provider wallet disables both equip modes before actual damage.
        # The real Damage Prevention callback supplies the damage-card target.
        self.emit('choose_priority','source');self.emit('choose_dialog',player=p,value=2);self.emit('choose_damage_player',player=p,value=p)
        self.settle();self.move('hit','graveyard');self.tapped['host']=True;self.packet(p,1,'hit');self.state()
    def run(self):
        p=self.owner;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for seat in(0,1):self.pool(seat,ZERO,fund=True)
        self.state();self.go(self.foe);self.go(p)
        if'suit'in self.objects:
            self.cast('suit','battlefield');self.pool(p,[3,0,0,0,0,0],fund=True);self.emit('require_can_activate','suit',value=1);self.emit('choose_target','host',player=p);self.emit('activate','suit',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.suit_on=True;self.state()
        self.cast('source','battlefield');self.state();self.equip_source()
        if self.id==MANTLE:self.mana_spend();return
        if self.id==HEALER:self.prevent();return
        if self.id==THRONE:
            self.emit('begin_attackers');self.emit('attack','host',value=0);self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.emit('resolve');self.choices();self.emit('end_combat');self.state()
        self.granted()

MATRIX_GAPS=(
 "Foreign Equipment recipient execution remains held: the actual actor bridge admits Aura providers only. No execution/spend is inferred from a query or a fabricated provider actor.",
 "Healer prevention is an actual damage window. Proactive next-damage shield creation before any pending damage object is unexpressed by this source path; no fake damage object or callback event is constructed. WW-only is an actual source availability query, not execution; separate paid instant-mode controls reserve an independent generic1 and require that it remain untouched after the printed WW payment.",
 "Capture/replay is real. Turn transitions use actual scheduled untap/upkeep and zero wallets; no artificial grant, attachment, tap, sickness, blood counter or power setter is emitted. No post-declaration fictional priority is claimed.",
 "Riteknife blood is obtained only by the real recipient tap and sacrifice. The printed BR source sacrifice targets actual AI player1; legal automatic sacrifice choices are checked through the real resulting zones, without forcing AI selectors. The blood-scaled amount is as many legal permanents as possible. All correct printed power/cost/count expectations remain strict.",
 "Trample uses one legal Squire blocker and ordinary lethal assignment, with real creature/player damage and true end-turn expiry. Other legal per-point allocation preferences are not inferred as rule failures. Multiplayers and independent post-damage priority are outside this bounded matrix."
)

# Additive matrix; qualified controls take their byte-identical original path.
from copy import deepcopy
ControlBoard=Board
COMMON_MATRIX=('normal_equip','unattached','short_equip','tapped_recipient','sick_recipient','remove_equipment','leave_recipient','countered','replay')
EXTRA_MATRIX={
 HEART:('own_target','offturn_grant','target_lost'),
 BOLA:('own_target','offturn_grant','target_lost'),
 MANRIKI:('own_equipment','offturn_grant','target_lost'),
 MANTLE:('white_mana','blue_mana','black_mana','red_mana','offturn_mana'),
 LYRE:('own_target','offturn_grant','short_grant','target_lost'),
 THRONE:('short_grant','power_growth','trample_combat','source_removed_pending','legend_uniqueness'),
 HEALER:('instant_WW','offturn_WW','WW_only','wrong_color_WW','creature_packet','second_packet'),
 KNIFE:('BR_zero','BR_one','BR_two','wrong_color_BR','counter_persists')}
MODES={cid:(SCENES[cid],*COMMON_MATRIX,*EXTRA_MATRIX[cid])for cid in SCENES}
def variants(shape):
    cid=shape['csvid'];return list(CONTROL_VARIANTS[cid])+[f'{m}_{p}'for m in MODES[cid][1:]for p in(0,1)]

class Board(ControlBoard):
    def witnesses(self):
        super().witnesses()
        if self.mode==SCENES[self.id]:return
        p,q,m=self.owner,self.foe,self.mode
        if m in('tapped_recipient','BR_two')or m=='replay'and self.id==KNIFE:self.add('tap_helper','Twiddle',p,'hand')
        if m=='sick_recipient':
            self.objects['host']['zone']='hand'
            self.setup= [dict(x,zone='hand')if x.get('ref')=='host'else x for x in self.setup]
        if m in('remove_equipment','source_removed_pending'):self.add('removal','Naturalize',p,'hand')
        if m in('leave_recipient','target_lost','counter_persists'):self.add('bounce','Boomerang'if m=='target_lost'else'Unsummon',p,'hand')
        if m in('instant_WW','offturn_WW','WW_only','wrong_color_WW'):self.add('other','Squire',p)
        if m=='own_equipment':self.add('own_equipment','Bonesplitter',p)
        if m=='power_growth':self.add('growth','Giant Growth',p,'hand')
        if m=='legend_uniqueness':self.add('second_source',self.name,p,'hand')
        if m=='BR_two':self.add('fodder2','Squire',p)
        if m=='second_packet':self.add('hit2','Shock',q,'hand')
    def setup_matrix(self):
        p=self.owner;self.emit('turn',player=p,value=0);self.emit('present_ai_dialogs',value=1)
        for seat in(0,1):self.pool(seat,ZERO,fund=True)
        self.state();self.go(self.foe);self.go(p)
        if self.mode=='sick_recipient':self.cast('host','battlefield');self.tapped['host']=False;self.state()
        if self.id==KNIFE and p==1 and self.mode in('replay','BR_one','BR_two','counter_persists'):
            self.cast('suit','battlefield');self.pool(p,[3,0,0,0,0,0],fund=True);self.emit('require_can_activate','suit',value=1);self.emit('choose_target','host',player=p);self.emit('activate','suit',value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(p);self.settle();self.suit_on=True;self.state()
    def replay_matrix(self,action):
        self.emit('capture');self.emit('record_state')
        saved=deepcopy({k:v for k,v in self.__dict__.items()if k not in('setup','steps','rows','oracle')})
        action();self.emit('restore');self.emit('assert_recorded_state')
        self.__dict__.update(deepcopy(saved));action()
    def tap_actual(self,ref='host',*,untap=False):
        self.pending('tap_helper',target=ref);self.emit('choose_dialog',player=self.owner,value=int(untap));self.settle();self.move('tap_helper','graveyard');self.tapped[ref]=not untap;self.state()
    def special_pending(self,target=None):
        p=self.owner;fee=ZERO.copy()
        if self.id in(LYRE,THRONE):fee[0]=2
        self.pool(p,fee,fund=True);self.emit('require_can_activate','source',value=1)
        self.emit('choose_dialog',player=p,value=0 if self.id==LYRE else 1)
        if target:self.emit('choose_target',target,player=p)
        self.emit('activate','source',value=1);self.mana[p]=ZERO.copy();self.tapped['host']=True
        if self.id in(HEART,BOLA):self.equipped=None
        self.choices();self.cost_receipts()
    def finish_special(self,target):
        self.settle()
        if self.id in(HEART,MANRIKI):self.move(target,'graveyard')
        elif self.id in(BOLA,LYRE):self.tapped[target]=True
        self.state()
    def interrupt(self,ref,target):
        p=self.owner;self.pool(p,self.price(ref),fund=True);self.emit('choose_target',target,player=p);self.emit('cast',ref,value=1);self.mana[p]=ZERO.copy();self.choices();self.emit('assert_stack',value=2);self.pool(p);self.settle();self.move(ref,'graveyard')
    def WW(self):
        p=self.owner;m=self.mode
        if m in('offturn_WW','wrong_color_WW'):self.go(self.foe)
        fee=[1,0,0,0,0,2]if m in('instant_WW','offturn_WW')else[0,0,0,0,0,2]if m=='WW_only'else[0,0,0,2,0,0]
        self.pool(p,fee,fund=True)
        if m=='wrong_color_WW':self.emit('can_activate','source',value=0);self.state();return
        if m=='WW_only':self.emit('can_activate','source',value=1);self.state();return
        self.emit('require_can_activate','source',value=1)
        # Actual printed instant attachment is WW; the optional generic reserve
        # is independent and must remain untouched after paying the real cost.
        self.emit('choose_dialog',player=p,value=1);self.emit('choose_target','other',player=p);self.emit('activate','source',value=1)
        self.mana[p]=[fee[0],0,0,0,0,0];self.choices();self.cost_receipts();self.settle();self.equipped='other';self.state()
    def BR(self):
        p=self.owner;m=self.mode
        if m=='wrong_color_BR':self.go(self.foe)
        if m in('BR_one','BR_two'):
            self.granted()
            if m=='BR_two':
                self.tap_actual(untap=True);self.pool(p,ZERO,fund=True);self.emit('choose_dialog',player=p,value=1)
                if p==0:self.emit('choose_target','fodder2',player=p)
                self.emit('activate','source',value=1);self.tapped['host']=True;self.move('fodder2','graveyard');self.choices();self.cost_receipts();self.settle();self.blood=2;self.state()
        fee=[0,1,0,0,1,0]if m!='wrong_color_BR'else[0,0,0,0,2,0]
        self.pool(p,fee,fund=True)
        if m=='wrong_color_BR':self.emit('can_activate','source',value=0);self.state();return
        self.emit('require_can_activate','source',value=1);self.emit('choose_dialog',player=p,value=2)
        # Always target real AI player1. Zero/one/two permanent sacrifices use
        # legal automatic choices, not a fabricated human selector or identity.
        self.emit('choose_player',player=p,value=1);self.emit('activate','source',value=1);self.mana[p]=ZERO.copy();self.move('source','graveyard');self.equipped=None;self.choices();self.cost_receipts();self.settle()
        if self.blood:
            if p==0:self.move('foreign_creature','graveyard')
            else:self.move('suit','graveyard');self.suit_on=False
        self.state()
    def mana_color(self):
        p=self.owner;m=self.mode
        if m=='offturn_mana':self.go(self.foe)
        color={'white_mana':'W','blue_mana':'U','black_mana':'B','red_mana':'R','offturn_mana':'G'}[m]
        self.pool(p,ZERO,fund=True);self.emit('require_can_activate','source',value=1)
        if self.active==p:self.emit('choose_dialog',player=p,value=0)
        self.emit('choose_color',player=p,value=COLORS[color]);self.emit('activate','source',value=1);self.tapped['host']=True;self.mana[p][COLORS[color]]=1;self.choices();self.emit('assert_stack',value=0);self.state()
    def healer_packet(self):
        p,q=self.owner,self.foe;target='host'if self.mode=='creature_packet'else p
        self.pool(q,self.price('hit'),fund=True)
        self.emit('choose_target','host',player=q)if isinstance(target,str)else self.emit('choose_player',player=q,value=p)
        self.emit('cast','hit',value=1);self.mana[q]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.pool(q)
        self.emit('choose_priority','source');self.emit('choose_dialog',player=p,value=2)
        self.emit('choose_damage_target','host',player=p)if isinstance(target,str)else self.emit('choose_damage_player',player=p,value=p)
        self.settle();self.move('hit','graveyard');self.tapped['host']=True;self.packet(target,1,'hit');self.observe('host','damage',self.marks.get('host',0));self.state()
        if self.mode=='second_packet':
            self.pool(q,self.price('hit2'),fund=True);self.emit('choose_player',player=q,value=p);self.emit('cast','hit2',value=1);self.mana[q]=ZERO.copy();self.choices();self.emit('assert_stack',value=1);self.settle();self.move('hit2','graveyard');self.packet(p,2,'hit2');self.state()
    def run(self):
        p,m=self.owner,self.mode
        if m==SCENES[self.id]:return super().run()
        self.setup_matrix()
        if m=='countered':self.countered();self.state();return
        self.cast('source','battlefield');self.state()
        if m=='unattached':self.emit('can_activate','source',value=0);self.state();return
        if m=='short_equip':self.pool(p,[EQUIP[self.id]-1,0,0,0,0,0],fund=True);self.emit('can_activate','source',value=0);self.state();return
        if self.id==HEALER and m in('instant_WW','offturn_WW','WW_only','wrong_color_WW'):self.WW();return
        if self.id==KNIFE and m in('BR_zero','wrong_color_BR'):self.BR();return
        self.equip_source()
        if m=='normal_equip':return
        if m=='legend_uniqueness':
            self.pending('second_source');self.emit('choose_target','source',player=p);self.settle();self.move('source','graveyard');self.move('second_source','battlefield');self.equipped=None;self.state();return
        if m=='sick_recipient':self.emit('can_activate','source',value=0);self.state();return
        if m=='tapped_recipient':self.tap_actual();self.emit('can_activate','source',value=0);self.state();return
        if m=='remove_equipment':self.cast('removal','graveyard',target='source');self.move('source','graveyard');self.equipped=None;self.state();self.emit('can_activate','host',value=0);return
        if m=='leave_recipient':self.cast('bounce','graveyard',target='host');self.move('host','hand');self.equipped=None;self.state();self.emit('can_activate','source',value=0);return
        if m=='replay':
            self.replay_matrix(self.mana_spend if self.id==MANTLE else self.prevent if self.id==HEALER else self.granted);return
        if self.id==MANTLE:self.mana_color();return
        if self.id==HEALER:self.healer_packet();return
        if self.id==KNIFE:
            if m=='counter_persists':self.granted();self.cast('bounce','graveyard',target='host');self.move('host','hand');self.equipped=None;self.state();return
            self.BR();return
        if m=='short_grant':self.pool(p,[1,0,0,0,0,0],fund=True);self.emit('can_activate','source',value=0);self.state();return
        if m=='offturn_grant':self.go(self.foe)
        if self.id in(HEART,BOLA,MANRIKI,LYRE):
            target='own_equipment'if m=='own_equipment'else'host'if m=='own_target'else'foreign_equipment'if self.id==MANRIKI else'foreign_creature'
            self.special_pending(target)
            if m=='target_lost':
                self.interrupt('bounce',target);self.move(target,'hand');self.state();return
            self.finish_special(target);return
        if m=='power_growth':self.cast('growth','graveyard',target='host');self.temp['host']=[3,3];self.state()
        self.special_pending()
        if m=='source_removed_pending':
            self.interrupt('removal','source');self.move('source','graveyard');self.equipped=None
        else:self.settle()
        self.temp['other']=[self.stat('host','power')]*2;self.state()
        if m=='trample_combat':
            self.emit('begin_attackers');self.emit('attack','other',value=1);self.tapped['other']=True;self.emit('finish_attackers');self.choices();self.emit('begin_blockers');self.emit('block','foreign_creature',other='other',value=1);self.emit('advance_combat');self.choices();self.emit('combat_damage');self.emit('resolve');self.choices()
            self.packet('other',1,'foreign_creature',combat=True);self.packet(self.foe,5,'other',combat=True);self.move('foreign_creature','graveyard');self.observe('other','damage',1);self.emit('end_combat');self.state()
        self.go(self.foe);self.state()
