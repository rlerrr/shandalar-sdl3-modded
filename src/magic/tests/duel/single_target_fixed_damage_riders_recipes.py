"""Eight real paid fixed-burn controls; complete printed source fee/rider pins."""
from pathlib import Path
from functools import lru_cache
import json
from library_search_recipes import wave6_exact as exact
from mass_owner_hand_return_recipes import Board as Ledger,price
FAMILY='single_target_fixed_damage_riders';PREFIX='SingleTargetFixedDamageRidersRecipe'
PROFILE=Path(__file__).parent/'data/single_target_fixed_damage_riders_wave9_profiles.json'
KINDS={12884:'combat_hybrid',1416:'twobrid_MV6',11613:'Phyrexian',9848:'wither',9636:'damage_counter',13799:'delayed_death_damage',14238:'delayed_grave_exile',7014:'source_shuffle'}
AMOUNTS={12884:4,1416:4,11613:1,9848:3,9636:1,13799:2,14238:6,7014:5}
WITNESSES={'Scaled Wurm','Armored Cancrix','Hill Giant','Grizzly Bears','Forest','Island','Mountain','Murder','Disdainful Stroke'}
STATIC={'Scaled Wurm','Armored Cancrix','Hill Giant','Grizzly Bears'}
GAPS=['Initial8 only; the7 other audited members need their own positive controls after root calibration. No future card homes, automatic aliases or inferred behavior from shared handlers.',
 'Arrows targets an actual declared attacker after scheduled real turn/untap, not seeded attacking state. Its blocker/other hybrid fee, cannot-target-stationary negative and full actor mirrors wait for calibrated matrix.',
 'Flame Javelin uses the exact single-affordable RRR payment. A second actual RRR-paid copy is countered by real Disdainful Stroke, independently observing printed MV6. Generic6/mixed twobrid branches await matrix; no overfunding or guessed hybrid menu.',
 'Gut Shot real one-symbol Phyrexian life payment is2 life with zero mana; the red option remains printed and will get its own actual control. Wrong-colored mana does not make life payment illegal. No terminal-life or synthetic set_life boundary is claimed.',
 'Wither is observed as three minus1 counters and no normal marked damage on a live Cancrix. Puncture Bolt separately has one damage plus one minus1 counter. Negative live power is valid, never a dead-counter sentinel; all counter observations require actual live permanents.',
 'Searing Blood positive survives initial2 then dies to a real later paid Murder this turn. Burn Away immediate lethal6 independently expects the current controller whole graveyard exiled, including the target. Correct Oracle expectations remain despite source detached-field risks; no prospective Known or callback workaround.',
 'Beacon correct owner-library membership and shuffle count do not assert shuffled order. Source countered/invalid target, prevention, borrowed identity, cleanup/expiry, new object and replay variations await actual root calibration.',
 'Only Oracle-legal selected targets are scripted. No forced illegal picker, arbitrary AI strategy or unconsumed-choice Known; no synthetic callback/history/counter setters, halfway damage-response hook, unsupported terminal exit or dead reference getter.']
@lru_cache(None)
def profiles():return json.loads(PROFILE.read_bytes())
def classify(o,cid=None):
 pin=profiles()['sources'].get((o or {}).get('name'))
 if not pin or not exact(pin['oracle'],o) or o.get('layout')!='normal' or o.get('type_line')!='Instant':raise ValueError('whole exact normal Instant source required')
 c=pin['registry']['csvid']
 if c not in KINDS or cid not in (None,c):raise ValueError('source is not initial pilot')
 fee=[2,0,0,0,1,0] if c==12884 else [0,0,0,0,3,0] if c==1416 else [0]*6 if c==11613 else price(o)
 options=[dict(mana=[2,0,0,0,1,0],life=0),dict(mana=[2,0,0,0,0,1],life=0)] if c==12884 else [dict(mana=[0,0,0,0,3,0],life=0),dict(mana=[2,0,0,0,2,0],life=0),dict(mana=[4,0,0,0,1,0],life=0),dict(mana=[6,0,0,0,0,0],life=0)] if c==1416 else [dict(mana=[0,0,0,0,1,0],life=0),dict(mana=[0]*6,life=2)] if c==11613 else [dict(mana=price(o),life=0)]
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],printed_type=o['type_line'],normal_mana=fee,control_life_payment=2 if c==11613 else 0,payment_options=options,printed_mana_value=o['cmc'],amount=AMOUNTS[c],target_type='attacking_or_blocking_creature' if c==12884 else 'any' if c in (1416,11613,9848,7014) else 'creature',clauses=[o['oracle_text']])
def variants(p):return ['effect_0']
def spec(d,o):
 p=classify(o)
 if d.get('family')!=FAMILY or type(d.get('version')) is not int or d['version']!=2 or not exact(d.get('params'),p) or d.get('oracle_text')!=o['oracle_text']:raise ValueError('complete exact burn/rider contract required')
 return dict(p,family=FAMILY)
def validate_witnesses(o,rows):
 data=profiles()
 if set(data)!={'sources','witnesses'} or set(data['witnesses'])!=WITNESSES:raise ValueError('complete source/witness pin set required')
 for group,pins in data.items():
  for n,pin in pins.items():
   r=rows.get(n,{})
   if not exact(pin['oracle'],o.get(n)) or not exact(pin['registry'],r) or r.get('kind')!='card' or r.get('handler') in (None,'NULL','0') or r.get('handler')=='card_dummy' and n not in STATIC or o[n].get('layout')!='normal':raise ValueError('source/witness changed: '+n)
   if group=='sources':classify(o[n])
class Board(Ledger):
 def add(self,*args,**kwargs):
  super().add(*args,**kwargs);self.cards[args[1]]['m1']=0
 def stats(self,c,prop):return super().stats(c,prop)-c.get('m1',0)
 def build(self):
  p,q,c=self.owner,self.foe,self.p['csvid'];self.add('Scaled Wurm' if c in (12884,1416,14238,7014) else 'Armored Cancrix','victim',q);self.add('Hill Giant','untargeted',p)
  for seat in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain')):self.add(n,'library'+str(seat)+'_'+str(i),seat,'library')
  if c==1416:self.add(self.name,'source_mv',p,'hand');self.add('Disdainful Stroke','mv_response',q,'hand')
  if c==13799:self.add('Murder','death_spell',p,'hand')
  if c==14238:self.add('Forest','grave_land',q,'graveyard');self.add('Grizzly Bears','grave_creature',q,'graveyard')
  self.seen={(self.zone_player(x),x['zone'],self.rows[x['name']]['csvid']) for x in self.cards.values()}
 def prepare(self):
  if self.p['csvid']==12884:
   q=self.foe;self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q);self.emit('turn',player=q,value=0);self.emit('begin_attackers');self.emit('attack',ref='victim',value=1);self.cards['victim']['tapped']=True;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('assert_card',ref='victim',property='attacking',value=1)
 def source_price(self):return list(self.p['normal_mana'])
 def cast_source(self):
  p=self.owner;self.fund(p,self.source_price())
  if self.p['csvid']==11613:self.emit('choose_number',player=p,value=1)
  self.emit('choose_target',player=p,ref='victim');self.emit('cast',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=0);self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6;self.life[p]-=self.p['control_life_payment'];self.emit('assert_stack',value=1);self.money();self.emit('assert_life',player=p,value=self.life[p])
 def hit(self,ref,n):
  c=self.cards[ref];c['damage']+=n
  if c['damage']>=self.stats(c,'toughness') or self.stats(c,'toughness')<=0:c.update(zone='graveyard',damage=0,tapped=False)
 def receipts(self):
  for ref,c in self.cards.items():
   if c['zone']=='battlefield' and self.typ(c,'Creature'):self.emit('require_card',ref=ref,property='in_play',value=1)
  super().receipts()
  for ref,c in self.cards.items():
   if c['zone']=='battlefield' and self.typ(c,'Creature'):self.emit('assert_card',ref=ref,property='minus1_counters',value=c['m1'])
 def apply(self):
  p,q,c=self.owner,self.foe,self.p['csvid'];self.emit('announce_spell',ref='source');self.settle()
  if c==9848:self.cards['victim']['m1']=3
  else:
   self.hit('victim',self.p['amount'])
   if c==9636:self.cards['victim']['m1']=1
  self.finish('source','library' if c==7014 else 'graveyard')
  if c==14238:
   for x in self.cards.values():
    if x['zone']=='graveyard' and x['owner']==q:x['zone']='exile'
  if c==7014:self.shuffled[p]+=1;self.unordered.add(p)
  self.receipts()
  if c==7014:
   for seat in (0,1):self.emit('assert_shuffle_count',player=seat,value=self.shuffled[seat])
   self.emit('assert_zone_multiplicity',player=p,zone='graveyard',index=c,value=0)
 def after(self):
  p,q,c=self.owner,self.foe,self.p['csvid']
  if c==12884:
   self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[p]-=7;self.receipts()
  if c==1416:
   self.cast('source_mv',target='victim',due=self.source_price());self.emit('require_card',ref='source_mv',property='in_hand',value=0);self.emit('announce_spell',ref='source_mv');self.cast('mv_response',response=True);self.settle(response=True);self.finish('source_mv');self.finish('mv_response');self.receipts()
  if c==13799:
   self.emit('require_card',ref='victim',property='in_play',value=1);self.play('death_spell',target='victim');self.cards['victim'].update(zone='graveyard',damage=0,tapped=False);self.life[q]-=3;self.receipts()
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or selected!=['effect_0']:raise ValueError('initial positive calibration controls only')
 validate_witnesses(o,rows);b=Board(name,p,'control',0,rows,o);b.emit('turn',player=0,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts();b.cast_source();b.apply();b.after()
 return [dict(name=f'{PREFIX}_{cid}_effect_0',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant='effect_0',params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS))]

# Additive seven independently captured controls; original eight stay literal.
initial_expand=expand
initial_classify=classify
ADDITIONAL={6936:'postdamage_return',319:'attacked_player_self_damage',15129:'spell_mastery',15003:'no_Dragon_self_damage',2145:'flying_loss_expiry',1290:'Arcane_player_walker',9282:'Kindred_Goblin_any'}
KINDS.update(ADDITIONAL)
WITNESSES|={'Counterspell','Giant Growth','Shivan Dragon','Tarmogoyf'}
COMPLETION_GAPS=['Fifteen independent whole-card controls only; no broad matrix is released until root calibrates these new7. Original8 BODY/FULL and their literal ordinary/crash reviews remain unchanged.',
 'Pulse life comparison is after real damage, with actual unblocked combat reducing caster to13. Printed4 damage leaves foe16 and returns source; actual rebind/recast then leaves foe12 and source grave. Other life/prevention/planeswalker and actor variations await matrix.',
 'Fire and Brimstone uses actual declared attack and its real native auto-selected current-turn player, so no unoffered player hint. Self-target8/other historical legal players/source-specific admission and protection boundaries remain future variants, not AI-policy Known.',
 'Spell mastery uses two physical own grave Instant cards. Sarkhan no-Dragon self-damage uses a public board with no own Dragon; positive own-Dragon and actual count-changing responses wait for matrix. No fake turn/cast/death history.',
 'Vertigo actual Shivan Dragon remains alive after damage2 and ground-blocked combat. Real normal cleanup/turns restore Flying, then a second ground creature cannot block. No raw ability getter, synthesized removal flag or preseeded attacker.',
 'Lava Spike retains full Sorcery—Arcane type and actual ARCANE source lifecycle with no externally Spliced cards. Tarfire retains Kindred Instant—Goblin: real paid Tarmogoyf independently expects2 grave types from that one card, not a Shock alias or a made-up Goblin permanent.',
 'No arbitrary AI optional choice, forced illegal picker, unconsumed-choice or sentinel Known. No synthetic callback/counter/state/history setter or unsupported terminal effect. Later broad matrix avoids redundant branches that all abort at the same already-qualified Burn Away boundary; crash suffixes remain unexecuted intentions.']
def classify(o,cid=None):
 pin=profiles()['sources'].get((o or {}).get('name'))
 if not pin or not exact(pin['oracle'],o):raise ValueError('whole exact source pin required')
 c=pin['registry']['csvid']
 if c not in ADDITIONAL:return initial_classify(o,cid)
 if cid not in (None,c) or o.get('layout')!='normal' or not any(t in o.get('type_line','') for t in ('Instant','Sorcery')):raise ValueError('whole additional source identity/type required')
 amount={6936:4,319:4,15129:2,15003:5,2145:2,1290:3,9282:2}[c]
 return dict(schema=1,csvid=c,kind=KINDS[c],printed_cost=o['mana_cost'],printed_type=o['type_line'],normal_mana=price(o),control_life_payment=0,payment_options=[dict(mana=price(o),life=0)],printed_mana_value=o['cmc'],amount=amount,control_damage=3 if c==15129 else amount,target_type='player_or_planeswalker' if c in (6936,1290) else 'attacked_player' if c==319 else 'flying_creature' if c==2145 else 'creature' if c==15129 else 'any',resolution_self_damage=4 if c==319 else 2 if c==15003 else 0,clauses=[o['oracle_text']])
class AdditionalBoard(Board):
 def stats(self,c,prop):
  if c['name']=='Tarmogoyf':return self.goyf_types+(prop=='toughness')
  return super().stats(c,prop)
 def build(self):
  p,q,c=self.owner,self.foe,self.p['csvid'];self.goyf_types=0
  if c not in (1290,):self.add('Shivan Dragon' if c==2145 else 'Armored Cancrix' if c in (15129,9282) else 'Scaled Wurm','victim',q)
  self.add('Hill Giant','untargeted',p)
  for seat in (0,1):
   for i,n in enumerate(('Forest','Island','Mountain')):self.add(n,'library'+str(seat)+'_'+str(i),seat,'library')
  if c==15129:self.add('Counterspell','mastery_first',p,'graveyard');self.add('Giant Growth','mastery_second',p,'graveyard')
  if c==2145:self.add('Grizzly Bears','blocker_first',p);self.add('Grizzly Bears','blocker_second',p)
  if c==9282:self.add('Tarmogoyf','type_observer',p,'hand')
  self.seen={(self.zone_player(x),x['zone'],self.rows[x['name']]['csvid']) for x in self.cards.values()}
 def attack_window(self):
  self.emit('begin_attackers');self.emit('attack',ref='victim',value=1);self.cards['victim']['tapped']=True;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('assert_card',ref='victim',property='attacking',value=1)
 def unblocked_combat(self,power):
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[self.owner]-=power
 def prepare(self):
  p,q,c=self.owner,self.foe,self.p['csvid']
  if c in (6936,319,2145):
   self.emit('advance_scheduled_turn',value=q);self.emit('untap_step',player=q);self.emit('turn',player=q,value=0);self.attack_window()
   if c==6936:self.unblocked_combat(7)
  if c==9282:
   self.play('type_observer',destination='battlefield');self.emit('require_card',ref='type_observer',property='in_play',value=1);self.emit('assert_card',ref='type_observer',property='power',value=0);self.emit('assert_card',ref='type_observer',property='toughness',value=1)
 def cast_source(self):
  p,c=self.owner,self.p['csvid'];self.fund(p,self.source_price())
  if c in (6936,1290):self.emit('choose_player',player=p,value=self.foe)
  elif c!=319:self.emit('choose_target',player=p,ref='victim')
  self.emit('cast',ref='source',value=1);self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=0);self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6;self.emit('assert_stack',value=1);self.money()
 def apply(self):
  p,q,c=self.owner,self.foe,self.p['csvid'];self.emit('announce_spell',ref='source');self.settle()
  if c in (6936,319,1290):self.life[q]-=self.p['amount']
  else:self.hit('victim',self.p['control_damage'])
  if c in (319,15003):self.life[p]-=self.p['resolution_self_damage']
  returned=c==6936 and self.life[q]>self.life[p]
  self.finish('source','hand' if returned else 'graveyard')
  if returned:self.emit('bind_hand_copy',ref='source',player=p,index=0,value=c);self.emit('require_card',ref='source',property='in_hand',value=1)
  if c==9282:self.goyf_types=2
  self.receipts()
 def after(self):
  p,q,c=self.owner,self.foe,self.p['csvid']
  if c==6936:self.cast_source();self.apply()
  if c==319:self.unblocked_combat(7);self.receipts()
  if c==2145:
   self.emit('block',ref='blocker_first',other='victim',value=1);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.hit('victim',2);self.hit('blocker_first',5);self.receipts()
   self.emit('cleanup');self.emit('refresh')
   for x in self.cards.values():
    if x['zone']=='battlefield':x['damage']=0
   for seat in (p,q):self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat)
   for x in self.cards.values():
    if x['zone']=='battlefield':x['tapped']=False
   self.emit('turn',player=q,value=0);self.attack_window();self.emit('block',ref='blocker_second',other='victim',value=0);self.unblocked_combat(5);self.receipts()
def additional_control(name,cid,d,p,rows,o):
 b=AdditionalBoard(name,p,'control',0,rows,o);b.emit('turn',player=0,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts();b.cast_source();b.apply();b.after()
 return dict(name=f'{PREFIX}_{cid}_effect_0',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant='effect_0',params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=COMPLETION_GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or selected!=['effect_0']:raise ValueError('independent controls only; full matrix not released')
 validate_witnesses(o,rows)
 return [additional_control(name,cid,d,p,rows,o)] if cid in ADDITIONAL else initial_expand(name,cid,d,p,selected,rows,o)

# All fifteen actual controls remain literal authorities.
controlled_expand=expand
WITNESSES|={'Boomerang','Heroic Intervention','Safe Passage','Gilded Light','Arbor Armament','Swords to Plowshares','Enormous Baloth','Elite Vanguard','Darksteel Myr','Darksteel Sentinel','Wind Drake'}
STATIC|={'Enormous Baloth','Elite Vanguard','Wind Drake'}
BASE_MATRIX=('unfunded_0','countered_0','target_illegal_0','prevention_0','replay_0')
EXTRA_MATRIX={
12884:('white_fee_0','blocker_0','own_attacker_0','no_combat_guard_0','cleanup_0','paid_1'),
1416:('paid_1','generic_six_0','mixed_one_0','mixed_two_0','player_0','walker_0','indestructible_0','cleanup_0','own_target_0','foreign_lethal_0'),
11613:('life_fee_1','red_fee_0','red_fee_1','player_0','walker_0','own_target_0','indestructible_0','cleanup_0','foreign_lethal_0'),
9848:('paid_1','player_0','walker_0','indestructible_0','zero_toughness_0','plus_cancel_0','cleanup_0','foreign_lethal_0','own_target_0'),
9636:('paid_1','indestructible_0','lethal_0','foreign_lethal_0','own_target_0','cleanup_0'),
13799:('later_death_1','immediate_lethal_0','foreign_lethal_0','death_bounce_0','death_exile_0','expiry_0'),
14238:('survive_0','survive_1','indestructible_0','expiry_0'),
7014:('paid_1','player_0','walker_0','own_target_0','foreign_lethal_0','indestructible_0','cleanup_0','empty_library_0'),
6936:('paid_1','own_player_0','equal_0','walker_0','nonreturn_0','cleanup_0'),
319:('paid_1','self_target_0','no_attack_guard_0','last_turn_guard_0','prevention_self_0'),
15129:('paid_1','zero_grave_0','one_grave_0','foe_grave_0','duplicate_instants_0','threshold_response_0','indestructible_0','cleanup_0','own_target_0','foreign_lethal_0'),
15003:('paid_1','own_Dragon_0','foe_Dragon_0','Dragon_removed_0','prevention_self_0','player_0','walker_0','indestructible_0','cleanup_0','own_target_0','foreign_lethal_0','self_player_0','last_Dragon_target_0'),
2145:('paid_1','ground_block_prevented_0','no_flying_guard_0','cleanup_0','own_target_0','foreign_lethal_0'),
1290:('paid_1','walker_0','own_player_0','empty_creature_board_0'),
9282:('paid_1','player_0','walker_0','own_target_0','foreign_lethal_0','indestructible_0','cleanup_0','additional_type_0')}
MATRIX_GAPS=['Exact15 calibrated BODY/FULL pairs, literal Searing Blood assertion review and portable Burn Away crash remain unchanged. All new assertions are independent Oracle expectations pending actual capture, never prospective Known.',
 'Burn Away has only its original qualified lethal-death abort. Novel survival/prevention/indestructible/illegal/countered/expiry/replay scenes avoid repeatedly executing the same known fatal prerequisite. Same-turn borrowed-controller death and other grave-exile post-abort branches remain original unexecuted intentions, not successful or dropped Oracle effects.',
 'Special payment budgets admit exactly one printed twobrid/hybrid choice, with real Gut Shot life or red modes. No extra funds or changed printed fees. Negative fee guards do not treat a zero-mana legal Phyrexian life payment as unaffordable.',
 'No-combat/no-Flying/no-this-turn-attacker probes use source-specific actual CAN_CAST target/state filters at Human0, not AI policy or generic basic_spell admission. If such a fatal guard fails, its effect suffix is not claimed executed; Oracle-illegal picker selections are never forced.',
 'Actual Boomerang, Heroic Intervention, Gilded Light, Safe Passage and Giant Growth responses preserve independent target validity and source costs; resolve_response drains both spells. No manufactured midpoint damage-object priority or parent-pending snapshot.',
 'Source shuffle asserts membership and count, not random order. Returned source final zones can be observed without stale ref rebinding; original Pulse control already demonstrates real rebind/recast. Divergent source-owner casting from another hand, external Splice and unsupported post-beginning timing remain held.',
 'Sarkhan checks its own Dragon before damage-based state actions remove a lethally marked creature; destruction-based immediate moves are different. Live paid Jace guards precede loyalty; expected dead walkers/counter victims use physical owner zones, never counter sentinels.',
 'No synthetic event/history/ability/counter setters, terminal default, optional AI strategy or unused-choice Known. Tarfire retains exact Kindred/Goblin type and actual Tarmogoyf grave-type receipts across both graves; no direct Shock alias enrollment.']
def variants(p):
 c=p['csvid'];base=list(BASE_MATRIX)
 if c==11613:base.remove('unfunded_0')
 if c not in (6936,319,1290):base.append('hexproof_0')
 return ['effect_0']+base+list(EXTRA_MATRIX[c])
class MatrixBoard(AdditionalBoard):
 def remove(self,ref):self.cards.pop(ref,None);self.setup=[s for s in self.setup if s['ref']!=ref]
 def replace(self,ref,n):
  c=self.cards[ref];c.update(name=n,power=int(self.o[n].get('power','0')) if str(self.o[n].get('power','0')).isdigit() else 0,toughness=int(self.o[n].get('toughness','0')) if str(self.o[n].get('toughness','0')).isdigit() else 0)
  next(s for s in self.setup if s['ref']==ref)['name']=n
 def transfer(self,ref,controller,owner=None):
  c=self.cards[ref];c.update(player=controller,owner=controller if owner is None else owner);s=next(s for s in self.setup if s['ref']==ref);s['player']=controller
  if c['owner']!=controller:s['state']=['opponent_owned']
  else:s.pop('state',None)
 def grave_types(self):
  valid={'Artifact','Battle','Creature','Enchantment','Instant','Kindred','Land','Planeswalker','Sorcery'}
  return len({t for c in self.cards.values() if c['zone']=='graveyard' for t in self.o[c['name']]['type_line'].partition(' — ')[0].split() if t in valid})
 def stats(self,c,prop):
  if c['name']=='Tarmogoyf':return self.grave_types()+(prop=='toughness')
  return Board.stats(self,c,prop)
 def build(self):
  c,p,q,m=self.p['csvid'],self.owner,self.foe,self.mode
  if c in ADDITIONAL:AdditionalBoard.build(self)
  else:Board.build(self)
  for ref in ('source_mv','mv_response','blocker_first','blocker_second'):self.remove(ref)
  if c==13799 and m not in ('later_death','expiry'):self.remove('death_spell')
  self.target=q if c in (6936,319,1290) else 'victim';self.shield=None;self.response_target=None;self.response_kind=None;self.attack_ref=None;self.attacker=None;self.attack_blocker=None
  if m in ('player','self_player','own_player'):self.target=p if m!='player' else q
  if m=='own_target':self.transfer('victim',p)
  if m in ('foreign_lethal','immediate_lethal','lethal','zero_toughness'):
   self.replace('victim','Wind Drake' if c==2145 else 'Elite Vanguard' if c in (11613,13799) else 'Grizzly Bears' if c in (9848,9636,15129,9282) else 'Hill Giant')
  if m=='foreign_lethal':self.transfer('victim',q,p)
  if m=='indestructible':self.replace('victim','Darksteel Myr')
  if c==14238 and m in ('survive','expiry','replay'):self.replace('victim','Enormous Baloth')
  if m=='empty_library':
   for ref in list(self.cards):
    if self.cards[ref]['zone']=='library' and self.cards[ref]['owner']==p:self.remove(ref)
  if m=='empty_creature_board':
   for ref in list(self.cards):
    if self.cards[ref]['zone']=='battlefield' and self.typ(self.cards[ref],'Creature'):self.remove(ref)
  if m=='walker':self.add('Jace Beleren','walker',q,'hand');self.cards['walker']['loyalty']=3;self.target='walker'
  if c==12884:
   if m=='no_combat_guard':self.attack_ref=None
   elif m=='blocker':
    self.transfer('victim',p);self.add('Hill Giant','combat_attacker',q);self.attack_ref='combat_attacker';self.attacker=q;self.attack_blocker='victim'
   else:
    if m=='own_attacker':self.transfer('victim',p)
    self.attack_ref='victim';self.attacker=self.cards['victim']['player']
  if c==319 and m!='no_attack_guard':
   if m=='self_target':self.transfer('victim',p)
   self.attack_ref='victim';self.attacker=self.cards['victim']['player'];self.target=self.attacker
  if c==6936 and m!='nonreturn':
   if m=='equal':self.replace('victim','Grizzly Bears')
   self.attack_ref='victim';self.attacker=q
  if c==2145 and m=='ground_block_prevented':self.add('Grizzly Bears','ground_blocker',p);self.attack_ref='victim';self.attacker=q
  if m=='no_flying_guard':self.replace('victim','Scaled Wurm')
  if c==15129:
   if m=='zero_grave':self.remove('mastery_first');self.remove('mastery_second')
   if m in ('one_grave','threshold_response'):self.remove('mastery_second')
   if m=='foe_grave':
    for ref in ('mastery_first','mastery_second'):self.transfer(ref,q)
   if m=='duplicate_instants':self.replace('mastery_first','Giant Growth')
  if c==9282 and m=='additional_type':self.add('Forest','extra_grave_type',q,'graveyard')
  if c==15003:
   if m in ('own_Dragon','Dragon_removed'):self.add('Shivan Dragon','qualifier',p)
   if m=='foe_Dragon':self.add('Shivan Dragon','qualifier',q)
   if m=='last_Dragon_target':self.replace('victim','Shivan Dragon');self.transfer('victim',p)
  if m=='countered':self.add('Counterspell','response',q,'hand');self.response_kind='counter'
  if m=='target_illegal':
   if isinstance(self.target,int):self.add('Gilded Light','response',self.target,'hand');self.response_kind='shroud'
   else:self.add('Boomerang','response',q,'hand');self.response_target=self.target;self.response_kind='bounce'
  if m=='hexproof':self.add('Heroic Intervention','response',self.cards[self.target]['player'],'hand');self.response_kind='hexproof'
  if m in ('prevention','prevention_self','ground_block_prevented'):
   who=p if m=='prevention_self' else q;self.add('Safe Passage','response',who,'hand');self.response_kind='prevent'
  if m=='Dragon_removed':self.add('Boomerang','response',q,'hand');self.response_target='qualifier';self.response_kind='bounce'
  if m=='threshold_response':self.add('Giant Growth','response',p,'hand');self.response_target='untargeted';self.response_kind='growth'
  if m=='plus_cancel':self.add('Arbor Armament','counter_prelude',p,'hand')
  if m=='death_bounce':self.add('Boomerang','later_spell',p,'hand')
  if m=='death_exile':self.add('Swords to Plowshares','later_spell',p,'hand')
  if c==14238 and m=='expiry':self.add('Murder','death_spell',p,'hand')
  self.seen={(self.zone_player(x),x['zone'],self.rows[x['name']]['csvid']) for x in self.cards.values()}
 def prepare(self):
  p,q,m,c=self.owner,self.foe,self.mode,self.p['csvid']
  if self.attack_ref:
   for seat in ((q,p) if self.attacker==p else (q,)):
    self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat)
   self.emit('turn',player=self.attacker,value=0)
  if 'walker' in self.cards:
   self.emit('turn',player=q,value=0);self.play('walker',destination='battlefield');self.emit('require_card',ref='walker',property='in_play',value=1);self.emit('assert_counter',ref='walker',counter_kind='loyalty',value=3);self.emit('turn',player=self.attacker if self.attack_ref else p,value=0)
  if self.attack_ref:
   self.begin_attack()
   if c==6936 or m=='last_turn_guard':
    self.finish_combat()
    if m=='equal':
     self.next_turn(p);self.next_turn(q);self.begin_attack();self.finish_combat()
    if m=='last_turn_guard':self.emit('cleanup');self.emit('refresh');self.next_turn(p)
  if 'type_observer' in self.cards:self.play('type_observer',destination='battlefield')
  if 'counter_prelude' in self.cards:self.play('counter_prelude',target='victim');self.cards['victim']['counters']+=1
 def next_turn(self,seat):
  self.emit('advance_scheduled_turn',value=seat);self.emit('untap_step',player=seat);self.emit('turn',player=seat,value=0)
  for x in self.cards.values():
   if x['zone']=='battlefield' and x['player']==seat:x['tapped']=False
 def begin_attack(self):
  self.emit('begin_attackers');self.emit('attack',ref=self.attack_ref,value=1);a=self.cards[self.attack_ref];a['tapped']='Vigilance' not in self.o[a['name']].get('keywords',[]);self.emit('finish_attackers');self.emit('begin_blockers')
  if self.attack_blocker:self.emit('block',ref=self.attack_blocker,other=self.attack_ref,value=1)
 def finish_combat(self,blocker=None):
  blocker=blocker or self.attack_blocker;self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');a=self.cards[self.attack_ref]
  if a['zone']!='battlefield':return
  if blocker and self.cards[blocker]['zone']=='battlefield':
   power_a,power_b=self.stats(a,'power'),self.stats(self.cards[blocker],'power');self.deal(blocker,power_a,spell=False);self.deal(self.attack_ref,power_b,spell=False)
  elif 1-a['player']!=self.shield:self.life[1-a['player']]-=max(0,self.stats(a,'power'))
 def source_price(self):
  c,m=self.p['csvid'],self.mode
  if m=='white_fee':return [2,0,0,0,0,1]
  if c==1416:return {'generic_six':[6,0,0,0,0,0],'mixed_one':[2,0,0,0,2,0],'mixed_two':[4,0,0,0,1,0]}.get(m,[0,0,0,0,3,0])
  if c==11613:return [0,0,0,0,1,0] if m=='red_fee' else [0]*6
  return list(self.p['normal_mana'])
 def cast_source(self):
  p,m,c=self.owner,self.mode,self.p['csvid'];due=self.source_price();denied=m=='unfunded';pool=[0]*6 if denied else due;self.fund(p,pool)
  if m in ('no_combat_guard','no_flying_guard','no_attack_guard','last_turn_guard'):
   self.emit('require_can_cast',ref='source',value=0);self.receipts();return False
  if not denied:
   if c==11613:self.emit('choose_number',player=p,value=0 if m=='red_fee' else 1)
   if c!=319:
    if isinstance(self.target,int):self.emit('choose_player',player=p,value=self.target)
    else:self.emit('choose_target',player=p,ref=self.target)
  self.emit('cast',ref='source',value=int(not denied));self.emit('assert_choices_consumed');self.emit('require_card',ref='source',property='in_hand',value=int(denied))
  if not denied:
   self.cards['source']['zone']='stack';self.stack=1;self.pools[p]=[0]*6
   if c==11613 and m!='red_fee':self.life[p]-=2
  self.emit('assert_stack',value=self.stack);self.money();self.emit('assert_life',player=p,value=self.life[p]);return not denied
 def receipts(self):
  Board.receipts(self)
  if 'walker' in self.cards and self.cards['walker']['zone']=='battlefield':self.emit('require_card',ref='walker',property='in_play',value=1);self.emit('assert_counter',ref='walker',counter_kind='loyalty',value=self.cards['walker']['loyalty'])
 def refresh_stats_death(self,c):
  if self.stats(c,'toughness')<=0 or c['damage']>=self.stats(c,'toughness') and 'Indestructible' not in self.o[c['name']].get('keywords',[]):c.update(zone='graveyard',damage=0,tapped=False)
 def deal(self,target,n,*,spell=True):
  if isinstance(target,int):
   if target!=self.shield:self.life[target]-=n
   return
  c=self.cards[target]
  if 'loyalty' in c:
   c['loyalty']-=n
   if c['loyalty']<=0:c.update(zone='graveyard',damage=0,tapped=False)
   return
  if c['player']==self.shield:return
  if spell and self.p['csvid']==9848:
   canceled=min(c['counters'],n);c['counters']-=canceled;c['m1']+=n-canceled
  else:c['damage']+=n
  self.refresh_stats_death(c)
 def draw_mastery(self):
  return sum(x['owner']==self.owner and x['zone']=='graveyard' and any(t in self.o[x['name']]['type_line'].partition(' — ')[0].split() for t in ('Instant','Sorcery')) for x in self.cards.values())
 def apply(self):
  p,q,m,c=self.owner,self.foe,self.mode,self.p['csvid'];self.emit('announce_spell',ref='source');illegal=False
  if 'response' in self.cards:
   self.cast('response',target=self.response_target,response=True);self.settle(response=True);self.finish('response')
   if self.response_kind=='bounce':
    self.cards[self.response_target].update(zone='hand',damage=0,tapped=False,counters=0,m1=0,boost=0);illegal=self.response_target==self.target
   if self.response_kind in ('hexproof','shroud'):illegal=True
   if self.response_kind=='prevent':self.shield=self.cards['response']['player']
   if self.response_kind=='growth':self.cards[self.response_target]['boost']+=3
  else:self.settle()
  if m!='countered' and not illegal:
   had_Dragon=any(x['zone']=='battlefield' and x['player']==p and 'Dragon' in self.o[x['name']]['type_line'].partition(' — ')[2].split() for x in self.cards.values())
   amount=3 if c==15129 and self.draw_mastery()>=2 else self.p['amount'];self.deal(self.target,amount)
   if c==9636:
    v=self.cards[self.target]
    if v['zone']=='battlefield':v['m1']+=1;self.refresh_stats_death(v)
   if c==319:self.deal(p,4)
   if c==15003 and not had_Dragon:self.deal(p,2)
   if c==13799 and self.cards[self.target]['zone']=='graveyard':self.deal(self.cards[self.target]['player'],3)
  z='library' if c==7014 and m!='countered' and not illegal else 'hand' if c==6936 and m!='countered' and not illegal and self.life[self.cards[self.target]['player'] if isinstance(self.target,str) else self.target]>self.life[p] else 'graveyard'
  self.finish('source',z)
  if z=='library':self.unordered.add(p);self.shuffled[p]+=1
  self.receipts()
  if c==7014:
   for seat in (0,1):self.emit('assert_shuffle_count',player=seat,value=self.shuffled[seat])
 def after(self):
  p,q,m,c=self.owner,self.foe,self.mode,self.p['csvid']
  if c in (12884,319) and self.attack_ref and m not in ('no_combat_guard','last_turn_guard'):self.finish_combat();self.receipts()
  if m=='ground_block_prevented':self.emit('block',ref='ground_blocker',other=self.attack_ref,value=1);self.finish_combat('ground_blocker');self.receipts()
  if c==13799 and m=='later_death':
   self.play('death_spell',target='victim');self.cards['victim'].update(zone='graveyard',damage=0,tapped=False);self.deal(self.cards['victim']['player'],3);self.receipts()
  if c==13799 and m=='death_bounce':self.play('later_spell',target='victim');self.cards['victim'].update(zone='hand',damage=0,tapped=False);self.receipts()
  if c==13799 and m=='death_exile':
   power=self.stats(self.cards['victim'],'power');self.play('later_spell',target='victim');self.cards['victim'].update(zone='exile',damage=0,tapped=False);self.life[self.cards['victim']['player']]+=power;self.receipts()
  if m in ('cleanup','expiry'):
   self.emit('cleanup');self.emit('refresh');self.shield=None
   for x in self.cards.values():
    if x['zone']=='battlefield':x.update(damage=0,boost=0)
   self.receipts()
  if m=='expiry' and c in (13799,14238):
   self.next_turn(q);self.play('death_spell',target='victim');self.cards['victim'].update(zone='graveyard',damage=0,tapped=False);self.receipts()
def matrix_case(name,cid,d,p,v,rows,o):
 mode,seat=v.rsplit('_',1);b=MatrixBoard(name,p,mode,int(seat),rows,o);b.emit('turn',player=b.owner,value=0);b.fund(0,[0]*6);b.fund(1,[0]*6);b.prepare();b.receipts()
 if b.cast_source():
  cut=len(b.steps);b.apply();b.after()
  if mode=='replay':suffix=b.steps[cut:];b.steps=b.steps[:cut]+[dict(op='capture')]+suffix+[dict(op='record_state'),dict(op='restore'),dict(op='ai_roundtrip')]+suffix+[dict(op='assert_recorded_state')]
 elif mode=='unfunded':b.receipts();b.after()
 return dict(name=f'{PREFIX}_{cid}_{v}',card=name,fixture='empty_main',seed=123,setup=b.setup,steps=b.steps,_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=p['clauses'],untested_components=GAPS+COMPLETION_GAPS+MATRIX_GAPS))
def expand(name,cid,d,p,selected,rows,o):
 if cid!=p['csvid'] or not selected or len(set(selected))!=len(selected) or set(selected)-set(variants(p)):raise ValueError('distinct declared matrix variants required')
 validate_witnesses(o,rows)
 return [controlled_expand(name,cid,d,p,[v],rows,o)[0] if v=='effect_0' else matrix_case(name,cid,d,p,v,rows,o) for v in selected]
