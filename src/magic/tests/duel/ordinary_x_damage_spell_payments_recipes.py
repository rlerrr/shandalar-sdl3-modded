"""Independent paid controls for eight distinct X-damage spell payment paths."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations
from recipes import cost_from_oracle
FAMILY='ordinary_x_damage_spell_payments';PREFIX='OrdinaryXDamageSpellPaymentsRecipe';SEED=9034
PROFILE=Path(__file__).parent/'data'/f'{FAMILY}_wave9_profiles.json'
FURY,BRIGHT,GALE,CLAWS,DRAIN,GHITU,METEOR,TREMORS=12887,7786,11584,14246,68,5004,2032,16538
CONTROLS={c:'paid_x_0' for c in (FURY,BRIGHT,GALE,CLAWS,DRAIN,GHITU,METEOR,TREMORS)}
GAPS={c:[
 'Independent actual paid Human0 own-main control; complete pinned Oracle remains independent of engine behavior. Logical X and each printed payment restriction are modeled separately from native callback shape; no inferred follower or prospective Known.',
 'Clear both default pools; exact source cost, remaining mana, source owner grave, real legal target/point allocation, damage/life/physical collateral receipts and consumed input plan. No fabricated damage, counters, history, source-created legacy or token.',
 'X0/short/color restrictions, caps, ordinary/offturn timing, target movement, partial division, prevention, counter and replay wait positive-control calibration. Fourteen other source-qualified members each still require their own independent positive control.',
 'Threshold artifacts/Lizard atX4/X8, Phyrexian life branch, Ghitu offturn surcharge, damage-cap limits and complete legal any-target types remain explicit matrix obligations. Fireball84 stays held for its unsupported bespoke native chooser.'
 ] for c in CONTROLS}
GAPS[GALE]=GAPS[GALE]+['Corrosive Gale X2 supplies a separately tracked2-generic buffer, answers actual base-X then green/zero-life then callback-X with the same declaredX2, and retains correct printed2G fee/residual2 expectation. A duplicate native charge is not accepted as Oracle.']
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):
 x=3 if c==FURY else 2
 mana=o['mana_cost'].replace('{X}','{'+str(x)+'}').replace('{G/P}','{G}')
 fee=cost_from_oracle(dict(o,mana_cost=mana))
 if c==DRAIN:fee[0]-=x;fee[1]+=x
 return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),logical_x=x,paid_mana=fee,control_model='actual_paid_variable_damage')
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in CONTROLS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact normal whole X-damage source required')
 return parameters(o,c)
def variants(s):return [CONTROLS[s['csvid']]]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact explicit X-damage control required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for role in ('sources','witnesses'):
  for n,p in profiles()[role].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned '+n)
class Board(Ledger):
 def build(self):
  c=self.csvid
  if c==FURY:
   self.add('target','Hill Giant',1,'battlefield');self.add('before','Reach Through Mists',1,'hand');self.add('silenced','Reach Through Mists',1,'hand')
  elif c==BRIGHT:
   self.add('target','Hill Giant',1,'battlefield');self.add('red_foil','Goblin Piker',0,'battlefield');self.add('blue_foil','Wind Drake',1,'battlefield')
  elif c in (GALE,TREMORS):
   self.add('ground','Hill Giant',0,'battlefield');self.add('flying','Wind Drake',1,'battlefield')
  elif c==CLAWS:self.add('ferocious','Rumbling Baloth',0,'battlefield')
  for p,ns in ((0,('Island','Plains')),(1,('Forest','Mountain'))):
   for i,n in enumerate(ns):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):return list(parameters(self.oracle[self.name],self.csvid)['paid_mana']) if r=='source' else super().cost(r)
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
 def pending_source(self):
  c=self.csvid;p=parameters(self.oracle[self.name],c);pool=list(p['paid_mana'])
  if c==GALE:pool[0]+=2
  self.fund(0,pool)
  self.emit('choose_x',player=0,value=p['logical_x'])
  if c==GALE:
   self.emit('choose_number',player=0,value=0)
   self.emit('choose_x',player=0,value=p['logical_x'])
  if c==FURY:
   self.emit('choose_target',ref='target',player=0)
   for _ in range(2):self.emit('choose_player',player=0,value=1)
  elif c==METEOR:
   for _ in range(3):self.emit('choose_player',player=0,value=1)
  elif c==BRIGHT:self.emit('choose_target',ref='target',player=0)
  elif c not in (GALE,TREMORS):self.emit('choose_player',player=0,value=1)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.wallet[0]=[2,0,0,0,0,0] if c==GALE else list(ZERO);self.stack=1
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',0,self.wallet[0]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def run(self):
  c=self.csvid;self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==FURY:
   # Positive offturn Instant transport under the very same priority context,
   # before Fury's printed restriction; no turn/cleanup setter between casts.
   self.cast_paid('before');self.settle();self.move('before','graveyard');self.draw(1,1);self.done()
  self.pending_source();self.settle();self.move('source','graveyard')
  if c==FURY:
   self.life[1]-=2;self.tapped['target']=1;self.observe('target','damage',1);self.observe('target','tapped',1)
  elif c==BRIGHT:
   self.life[0]+=4;self.move('red_foil','graveyard');self.observe('target','damage',2);self.observe('blue_foil','damage',0)
  elif c==GALE:self.move('flying','graveyard');self.observe('ground','damage',0)
  elif c==TREMORS:self.observe('ground','damage',2);self.observe('flying','damage',0)
  else:
   self.life[1]-=4 if c==CLAWS else 3 if c==METEOR else 2
   if c==DRAIN:self.life[0]+=2
   if c==CLAWS:self.observe('ferocious','power',4)
  self.done()
  if c==GALE:
   self.fund(0,ZERO);self.wallet[0]=list(ZERO);self.done()
  if c==FURY:
   fee=self.cost('silenced');self.fund(1,fee);self.wallet[1]=list(fee)
   self.emit('cast',ref='silenced',value=0);self.emit('require_card',ref='silenced',prop='in_hand',value=1);self.done()
   self.fund(1,ZERO);self.wallet[1]=list(ZERO);self.done()
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines(),untested_components=GAPS[c])))
 return out


_CalibratedBoard=Board
_old_parameters=parameters
EAST,DISINTEGRATE,CATAPULT,LAVALANCHE,MAGMA,ZENITH,ROCK,EARTH,THUNDER,DEMISE,RAVAGING,BURN,INFERNO,ELECTRO=4329,65,1764,10301,12589,11515,2771,4319,3248,13640,15204,15759,18433,19611
ADDITIONAL=(EAST,DISINTEGRATE,CATAPULT,LAVALANCHE,MAGMA,ZENITH,ROCK,EARTH,THUNDER,DEMISE,RAVAGING,BURN,INFERNO,ELECTRO)
CONTROLS.update({c:'paid_x_0' for c in ADDITIONAL})
GAPS.update({c:[
 'Independent actual paid Human0 positive control for this exact primary, complete pinned Oracle and real printed X fee. These fourteen cards are not inferred parametric followers. Preserve every calibrated case and qualify the broad per-card matrix separately.',
 'Logical X remains independent of native payment/menu shape. Dwarven Catapult uses logicalX5 and actual callback X; Rolling Thunder uses two paid point selections with no invented X dialog. All other new controls use declaredX2.',
 'Printed independent riders are retained. Regeneration-denial contrast, nonlethal/prevented/X0 expiry branches, alternate owners, legendary permission negatives, optional free-cast choices, actual counters/target invalidation and replay remain explicit matrix obligations.',
 'No prospective Known, arbitrary AI preference, unused selector, controller/keyword/history/damage setter or unsupported raw getter. Physical zones, exact life/mana, native damage, real combat, graveyard mastery and paid enabler actions supply the expectations.'
 ] for c in ADDITIONAL})
def parameters(o,c):
 p=_old_parameters(o,c)
 if c==CATAPULT:p['logical_x']=5;p['paid_mana']=cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{5}')))
 return p
class AdditionalBoard(_CalibratedBoard):
 def build(self):
  c=self.csvid
  if c in (EAST,EARTH):
   self.add('horse0','Shu Cavalry',0,'battlefield');self.add('horse1','Shu Cavalry',1,'battlefield');self.add('ground','Hill Giant',0,'battlefield');self.add('flying','Wind Drake',1,'battlefield')
  elif c in (DISINTEGRATE,ZENITH):self.add('target','Hill Giant',1,'battlefield');self.add('kill','Murder',0,'hand')
  elif c==CATAPULT:self.add('first','Hill Giant',1,'battlefield');self.add('second','Armored Cancrix',1,'battlefield');self.add('foil','Hill Giant',0,'battlefield')
  elif c==LAVALANCHE:self.add('ground','Hill Giant',1,'battlefield');self.add('flying','Wind Drake',1,'battlefield');self.add('foil','Hill Giant',0,'battlefield')
  elif c==MAGMA:
   self.add('walker','Jace Beleren',0,'hand');self.add('ground0','Hill Giant',0,'battlefield');self.add('ground1','Hill Giant',1,'battlefield');self.add('flying','Wind Drake',1,'battlefield')
  elif c==ROCK:self.add('attacker','Hill Giant',1,'battlefield');self.add('blocker','Wall of Stone',0,'battlefield');self.add('flying','Wind Drake',1,'battlefield')
  elif c==DEMISE:self.add('wall','Wall of Stone',0,'battlefield');self.add('target','Hill Giant',1,'battlefield');self.add('blue','Armored Cancrix',1,'battlefield')
  elif c==RAVAGING:
   self.add('target','Hill Giant',1,'battlefield');self.add('mastery_instant','Reach Through Mists',0,'graveyard');self.add('mastery_sorcery','Lava Spike',0,'graveyard')
  elif c==BURN:self.add('target','Darksteel Myr',1,'battlefield');self.add('kill','Murder',0,'hand')
  elif c==INFERNO:self.add('legend','Isamaru, Hound of Konda',0,'hand');self.add('first','Hill Giant',1,'battlefield');self.add('second','Armored Cancrix',1,'battlefield')
  elif c==ELECTRO:self.add('child','Grizzly Bears',0,'hand')
  for p,ns in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(ns):self.add('deck'+str(p)+'_'+str(i),n,p,'library')
 def start_source(self):
  c=self.csvid;p=parameters(self.oracle[self.name],c);self.fund(0,p['paid_mana'])
  if c!=THUNDER:self.emit('choose_x',player=0,value=p['logical_x'])
  if c in (DISINTEGRATE,ZENITH,RAVAGING,BURN):self.emit('choose_target',ref='target',player=0)
  elif c in (LAVALANCHE,ELECTRO):self.emit('choose_player',player=0,value=1)
  elif c==ROCK:
   for r in ('attacker','blocker'):self.emit('choose_target',ref=r,player=0)
  elif c==THUNDER:
   for _ in range(2):self.emit('choose_player',player=0,value=1)
  elif c==INFERNO:
   self.emit('choose_player',player=0,value=1)
   for r in ('first','second'):self.emit('choose_target',ref=r,player=0)
  self.emit('cast',ref='source',value=1);self.move('source','stack');self.stack=1;self.wallet[0]=list(ZERO)
  self.emit('require_card',ref='source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def run(self):
  c=self.csvid;self.emit('turn',player=1 if c==ROCK else 0);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c in (MAGMA,INFERNO):
   r='walker' if c==MAGMA else 'legend';self.cast_paid(r);self.settle();self.move(r,'battlefield');self.tapped[r]=0;self.emit('bind_permanent',ref=r,player=0,value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.observe(r,'in_play',1)
   if c==MAGMA:self.emit('assert_counter',ref='walker',prop='loyalty',value=int(self.oracle['Jace Beleren']['loyalty']))
   self.done()
  if c==BURN:
   self.cast_paid('kill',targets=('target',));self.settle();self.move('kill','graveyard');self.emit('require_card',ref='target',prop='in_play',value=1);self.observe('target','damage',0);self.done()
  if c==ROCK:
   self.emit('begin_attackers');self.emit('attack',ref='attacker',value=1);self.tapped['attacker']=1;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block',ref='blocker',other='attacker',value=1);self.emit('advance_combat');self.emit('require_card',ref='attacker',prop='attacking',value=1);self.observe('blocker','blocking_count',1)
  self.start_source()
  if c==DEMISE:self.emit('choose_color',player=0,value=4)
  if c==ELECTRO:self.emit('choose_zone_card',player=0,value=self.rows['Grizzly Bears']['csvid'])
  self.settle()
  if c==ZENITH:self.move('source','library');self.library[0].append('source');self.ordered[0]=False;self.shuffles[0]+=1
  else:self.move('source','graveyard')
  if c in (EAST,EARTH):
   self.life=[18,18]
   for r in ('horse0','horse1'):
    if c==EAST:self.move(r,'graveyard')
    else:self.observe(r,'damage',0)
   if c==EARTH:self.observe('ground','damage',2);self.move('flying','graveyard')
   else:self.observe('ground','damage',0);self.observe('flying','damage',0)
  elif c in (DISINTEGRATE,ZENITH):
   self.observe('target','damage',2);self.done();self.cast_paid('kill',targets=('target',));self.settle();self.move('kill','graveyard');self.move('target','exile')
  elif c==CATAPULT:
   for r in ('first','second'):self.observe(r,'damage',2)
   self.observe('foil','damage',0)
  elif c==LAVALANCHE:self.life[1]-=2;self.observe('ground','damage',2);self.move('flying','graveyard');self.observe('foil','damage',0)
  elif c==MAGMA:
   for r in ('ground0','ground1'):self.observe(r,'damage',2)
   self.observe('flying','damage',0);self.emit('assert_counter',ref='walker',prop='loyalty',value=int(self.oracle['Jace Beleren']['loyalty'])-2)
  elif c==ROCK:
   self.observe('attacker','damage',1);self.observe('blocker','damage',1);self.observe('flying','damage',0);self.done();self.emit('combat_damage');self.emit('resolve');self.emit('refresh');self.observe('blocker','damage',4);self.observe('attacker','damage',1);self.emit('end_combat')
  elif c==THUNDER:self.life[1]-=2
  elif c==DEMISE:
   self.observe('wall','damage',2);self.emit('require_card',ref='target',prop='in_play',value=1);self.observe('target','damage',2);self.observe('blue','damage',0)
  elif c==RAVAGING:self.observe('target','damage',2);self.life[1]-=2
  elif c==BURN:self.move('target','exile')
  elif c==INFERNO:
   self.life[1]-=2
   for r in ('first','second'):self.observe(r,'damage',2)
   self.observe('legend','damage',0)
  elif c==ELECTRO:
   self.life[1]-=2;self.move('child','battlefield');self.tapped['child']=0;self.emit('bind_permanent',ref='child',player=0,value=self.rows['Grizzly Bears']['csvid'],index=-1);self.emit('require_card',ref='child',prop='in_play',value=1);self.observe('child','power',2);self.observe('child','toughness',2)
  self.done()
def Board(c,name,mode,owner,rows,oracle):return (AdditionalBoard if c in ADDITIONAL else _CalibratedBoard)(c,name,mode,owner,rows,oracle)
_prior_operations=operations
def operations(raw):
 for x in raw:
  if x[0]=='assert_counter':yield dict(op=x[0],ref=x[1],counter_kind=x[3],value=x[5])
  else:yield from _prior_operations([x])

_PositiveBoard=Board
_positive_variants=variants
ZERO_MODES={CLAWS:'zero_ferocious',CATAPULT:'zero_damage',MAGMA:'zero_damage',THUNDER:'zero_targets',ELECTRO:'zero_free_spell'}
def variants(s):return _positive_variants(s)+([ZERO_MODES[s['csvid']]+'_0'] if s['csvid'] in ZERO_MODES else [])
ANY_PROMPT='Select target creature, player, or planeswalker.'
class ZeroBoard(AdditionalBoard):
 def cost(self,r):return cost_from_oracle(dict(self.oracle[self.name],mana_cost=self.oracle[self.name]['mana_cost'].replace('{X}','{0}'))) if r=='source' else super().cost(r)
 def build(self):
  c=self.csvid
  if c==CLAWS:self.add('ferocious','Rumbling Baloth',0,'battlefield');self.add('target','Hill Giant',1,'battlefield')
  elif c==CATAPULT:self.add('first','Hill Giant',1,'battlefield');self.add('second','Armored Cancrix',1,'battlefield')
  elif c==MAGMA:self.add('walker','Jace Beleren',0,'hand');self.add('target','Hill Giant',1,'battlefield')
  elif c==INFERNO:
   self.add('target','Hill Giant',1,'battlefield');self.add('second','Armored Cancrix',1,'battlefield');self.add('third','Squire',1,'battlefield')
  elif c==ELECTRO:self.add('target','Hill Giant',1,'battlefield');self.add('child','Spellbook',0,'hand')
  for p,ns in ((0,('Island','Plains')),(1,('Forest','Mountain'))):
   for i,n in enumerate(ns):self.add('deck'+str(p)+'_'+str(i),n,p,'library')
 def run(self):
  c=self.csvid;denied=c==INFERNO;self.emit('turn',player=0);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==MAGMA:
   self.cast_paid('walker');self.settle();self.move('walker','battlefield');self.tapped['walker']=0;self.emit('bind_permanent',ref='walker',player=0,value=self.rows['Jace Beleren']['csvid'],index=-1);self.emit('assert_counter',ref='walker',prop='loyalty',value=int(self.oracle['Jace Beleren']['loyalty']));self.done()
  fee=self.cost('source');self.fund(0,fee);self.wallet[0]=list(fee)
  if c!=THUNDER:self.emit('choose_x',player=0,value=0)
  conditional=c in (CLAWS,INFERNO,ELECTRO)
  if conditional:
   self.emit('choose_target_if_offered',ref='target',player=0,prop=ANY_PROMPT,value=self.rows['Hill Giant']['csvid'])
   if c==INFERNO:
    for r in ('second','third'):self.emit('choose_target',ref=r,player=0)
   self.emit('seal_conditional_choice')
  self.emit('cast',ref='source',value=int(not denied))
  if conditional:self.emit('finish_conditional_choice',value=-1)
  self.emit('require_card',ref='source',prop='in_hand',value=int(denied))
  if denied:self.done();return
  self.move('source','stack');self.wallet[0]=list(ZERO);self.stack=1;self.emit('assert_stack',value=1);self.mana('assert_mana',0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if c==ELECTRO:self.emit('choose_zone_card',player=0,value=self.rows['Spellbook']['csvid'])
  self.settle();self.move('source','graveyard')
  if c==CLAWS:self.observe('target','damage',2);self.observe('ferocious','power',4)
  if c==CATAPULT:
   for r in ('first','second'):self.observe(r,'damage',0)
  if c==MAGMA:self.observe('target','damage',0);self.emit('assert_counter',ref='walker',prop='loyalty',value=int(self.oracle['Jace Beleren']['loyalty']))
  if c==ELECTRO:self.move('child','battlefield');self.tapped['child']=0;self.emit('bind_permanent',ref='child',player=0,value=self.rows['Spellbook']['csvid'],index=-1);self.emit('require_card',ref='child',prop='in_play',value=1)
  self.done()
def Board(c,name,mode,owner,rows,oracle):return (ZeroBoard if mode==ZERO_MODES.get(c) else _PositiveBoard)(c,name,mode,owner,rows,oracle)
_positive_operations=operations
def operations(raw):
 for x in raw:
  if x[0]=='choose_target_if_offered':yield dict(op=x[0],ref=x[1],player=x[4],value=x[5],prompt=x[3])
  elif x[0]=='seal_conditional_choice':yield dict(op=x[0])
  elif x[0]=='finish_conditional_choice':yield dict(op=x[0],value=x[5])
  else:yield from _positive_operations([x])
_positive_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_positive_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant']==ZERO_MODES.get(c,'')+'_0':row['_recipe']['untested_components']=[
   'This named boundary declares logical X0. Recipe params retain the original positive-control X/fee for immutable calibrated provenance; actual emitted zero-case budgets and expectations use pinned printed X0 cost.',
   'No generic mana or mana-producing permanent is available after the printed colored fee, so the ordinary production payment engine has maximum X0. No unoffered explicit-X intent or direct X setter is queued.',
   'Conditional target selection uses the exact offered TARGET_ANY prompt captured from actual Inferno positive control. It supplies only legal choices if offered; correct cast admission remains an independent Oracle receipt. No unconsumed choice is known.',
   'Whole per-card matrices and the earlier explicit remaining rider/owner/target lifecycle obligations remain required before enrollment.']
 return out

_zero_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_zero_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if c!=THUNDER and row["_recipe"]["variant"]==ZERO_MODES.get(c,"")+"_0":row["_recipe"]["untested_components"][1]="Qualified typed X0 input uses the production charge_mana hook. No generic mana or mana-producing permanent is available after the printed colored fee; actual payment and X0 rules expectations remain independent."
 return out

# New rider controls are disjoint from all27 calibrated cases. Their logical
# X, printed fee and Oracle results remain independent of native outcomes.
_BoundaryBoard=Board
_boundary_variants=variants
RIDER_MODES={GALE:'life_payment',DRAIN:'creature_gain_cap',GHITU:'offturn_surcharge',TREMORS:'eight_threshold',DISINTEGRATE:'zero_regeneration_denial',BURN:'prevented_indestructible',ELECTRO:'decline_free_cast',FURY:'prevented_no_restriction'}

class RiderBoard(_CalibratedBoard):
 def build(self):
  c=self.csvid
  if c==GALE:self.add('flying','Wind Drake',1,'battlefield');self.add('ground','Hill Giant',0,'battlefield')
  elif c==DRAIN:self.add('target','Hill Giant',1,'battlefield')
  elif c==TREMORS:
   self.add('ground0','Grizzly Bears',0,'battlefield');self.add('ground1','Grizzly Bears',1,'battlefield');self.add('flying','Wind Drake',1,'battlefield')
   self.add('artifact0','Bonesplitter',0,'battlefield');self.add('artifact1','Bonesplitter',1,'battlefield');self.add('indestructible','Darksteel Relic',1,'battlefield')
  elif c==DISINTEGRATE:
   self.add('target','Drudge Skeletons',1,'battlefield');self.add('kill_control','Murder',0,'hand');self.add('kill','Murder',0,'hand')
  elif c==BURN:
   self.add('target','Darksteel Myr',1,'battlefield');self.add('shield','Safe Passage',1,'hand');self.add('kill','Murder',0,'hand')
  elif c==ELECTRO:self.add('child','Grizzly Bears',0,'hand')
  elif c==FURY:self.add('shield','Safe Passage',1,'hand');self.add('probe','Reach Through Mists',1,'hand')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def source(self):
  c=self.csvid;x=8 if c==TREMORS else 7 if c==DRAIN else 0 if c==DISINTEGRATE else 2
  o=self.oracle[self.name];cost=o['mana_cost'].replace('{X}','{'+str(x)+'}').replace('{G/P}','{0}')
  fee=cost_from_oracle(dict(o,mana_cost=cost))
  if c==DRAIN:fee[0]-=x;fee[1]+=x
  if c==GHITU:fee[0]+=2
  pool=list(fee)
  if c==GALE:pool[0]+=2
  self.fund(0,pool);self.emit('choose_x',player=0,value=x)
  if c==GHITU:self.emit('choose_dialog',player=0,value=1)
  if c==GALE:self.emit('choose_number',player=0,value=1);self.emit('choose_x',player=0,value=x)
  if c in (DRAIN,DISINTEGRATE,BURN):self.emit('choose_target','target',player=0)
  elif c in (GHITU,ELECTRO):self.emit('choose_player',player=0,value=1)
  elif c==FURY:
   for _ in range(x):self.emit('choose_player',player=0,value=1)
  self.emit('cast','source',value=1);self.move('source','stack');self.stack=1;self.wallet[0]=[2,0,0,0,0,0] if c==GALE else list(ZERO)
  if c==GALE:self.life[0]-=2
  self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',0,self.wallet[0]);self.emit('assert_life',player=0,value=self.life[0]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if c==ELECTRO:self.emit('choose_optional_zone',player=0,value=self.rows['Grizzly Bears']['csvid'])
  self.settle();self.move('source','graveyard')
  if c==ELECTRO:self.emit('assert_forced_zone_choices',value=0)
 def spell(self,r,*,target=None):
  self.cast_paid(r,targets=(target,) if target else ());self.settle();self.move(r,'graveyard')
 def regeneration_probe(self,first):
  r='kill_control' if first else 'kill';attempt=first or getattr(self,'second_regen_attempt',False)
  pool=[0,1,0,0,0,0] if attempt else list(ZERO);self.fund(1,pool);self.wallet[1]=list(pool)
  self.cast_paid(r,targets=('target',))
  if attempt:self.emit('choose_regeneration','target')
  self.emit('resolve');self.emit('refresh');self.move(r,'graveyard');self.stack=0;self.wallet[1]=list(ZERO)
  self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if first:self.wallet[1]=list(ZERO);self.tapped['target']=1;self.emit('require_card','target',prop='in_play',value=1);self.observe('target','tapped',1);self.observe('target','damage',0)
  else:self.move('target','exile')
  self.done()
 def run(self):
  c=self.csvid;self.emit('turn',player=1 if c==GHITU else 0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c in (BURN,FURY):self.spell('shield');self.done()
  if c==DISINTEGRATE:self.regeneration_probe(True)
  self.source()
  if c==GALE:self.move('flying','graveyard');self.observe('ground','damage',0);self.done();self.wallet[0]=list(ZERO);self.fund(0,ZERO)
  elif c==DRAIN:self.move('target','graveyard');self.life[0]+=3
  elif c==GHITU:self.life[1]-=2
  elif c==TREMORS:
   for r in ('ground0','ground1','artifact0','artifact1'):self.move(r,'graveyard')
   self.observe('flying','damage',0);self.emit('require_card','indestructible',prop='in_play',value=1)
   lid=self.rows['Lizard']['csvid'];self.emit('assert_zone_multiplicity',player=0,zone=1,index=lid,value=1)
   for prop,value in (('token',1),('power',8),('toughness',8),('color',16),('artifact',0),('subtype_Lizard',1)):
    self.emit('assert_matching_permanents',player=0,index=lid,prop=prop,value=value)
  elif c==DISINTEGRATE:self.done();self.regeneration_probe(False)
  elif c==BURN:
   self.observe('target','damage',0);self.done();self.spell('kill',target='target');self.emit('require_card','target',prop='in_play',value=1)
  elif c==ELECTRO:self.life[1]-=2;self.emit('require_card','child',prop='in_hand',value=1)
  elif c==FURY:self.done();self.spell('probe');self.draw(1,1)
  self.done()

def Board(c,name,mode,owner,rows,oracle):return (RiderBoard if mode==RIDER_MODES.get(c) else _BoundaryBoard)(c,name,mode,owner,rows,oracle)
def variants(s):return _boundary_variants(s)+([RIDER_MODES[s['csvid']]+'_0'] if s['csvid'] in RIDER_MODES else [])

_rider_base_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_rider_base_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant']==RIDER_MODES.get(c,'')+'_0':
   x=8 if c==TREMORS else 7 if c==DRAIN else 0 if c==DISINTEGRATE else 2
   row['_recipe']['covered_clauses']=[f'Independent rider pilot at actual logical X{x}; frozen source-level params retain original positive-control values. See actual paid choices, exact mana/life and physical receipts.']
   row['_recipe']['untested_components']=['Partial calibrated rider probe only; complete whole-card matrices, both controllers and remaining printed clauses remain required before enrollment.','No fabricated damage, mana payment, source-created legacy, history, counter or token. Explicit optional decline or regeneration-plan absence has a named real fallback and an independent physical result; no input failure may be Known.']
 return out

from copy import deepcopy
_SeatZeroBoard=Board
_seat_zero_variants=variants
SEAT_OPS=frozenset(('turn','set_mana','assert_life','assert_mana','assert_zone_multiplicity','assert_zone','assert_zone_card','assert_shuffle_count','choose_x','choose_target','choose_player','choose_number','choose_target_if_offered','choose_dialog','assert_matching_permanents','bind_permanent','choose_color','choose_zone_card','choose_optional_zone'))
def mirror_step(s):
 op,r,o,prop,p,v,z,i,col=s
 if op in SEAT_OPS:p=1-p
 if op=='choose_player':v=1-v
 return op,r,o,prop,p,v,z,i,col
class SeatOneBoard:
 def __init__(self,c,name,mode,owner,rows,oracle):
  assert owner==1;self.original=_SeatZeroBoard(c,name,mode,0,rows,oracle)
  if c==DISINTEGRATE and mode=='zero_regeneration_denial':self.original.second_regen_attempt=True
 def run(self):
  original=self.original;original.run();self.__dict__.update(deepcopy({k:v for k,v in original.__dict__.items() if k not in ('rows','oracle')}));self.rows,self.oracle=original.rows,original.oracle
  self.owner,self.foe=1,0
  self.setup=[(r,1-p,z,c,f) for r,p,z,c,f in original.setup]
  source_steps=original.steps
  # The production surcharge helper explicitly omits its human-only dialog
  # for AI seat1. Payment/declared X and Oracle damage stay unchanged.
  if original.csvid==GHITU and original.mode=='offturn_surcharge':source_steps=[s for s in source_steps if s[0]!='choose_dialog']
  self.steps=[('present_ai_dialogs','','','',0,1,0,0,0)]+[mirror_step(s) for s in source_steps]
  for o in self.objects.values():o['player']=1-o['player']
  self.owners={r:1-p for r,p in self.owners.items()}
  self.wallet=list(reversed(self.wallet));self.life=list(reversed(self.life));self.library=list(reversed(self.library));self.ordered=list(reversed(self.ordered));self.shuffles=list(reversed(self.shuffles));self.shuffle_known=list(reversed(self.shuffle_known))
def Board(c,name,mode,owner,rows,oracle):return (SeatOneBoard if owner==1 else _SeatZeroBoard)(c,name,mode,owner,rows,oracle)
def variants(s):
 zero=_seat_zero_variants(s);return zero+([] if s['csvid']==CATAPULT else [v.rsplit('_',1)[0]+'_1' for v in zero])
_seat_base_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_seat_base_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].endswith('_1'):
   row['_recipe']['untested_components']=['Actual seat1 control with independently mirrored physical setup, paid mana, real turn/combat, choices, life and zones. The real production human-only Ghitu dialog is not invented for AI seat1.','Whole-card matrices, all untested printed clauses and supported transport boundaries remain explicit; no unoffered input branch or arbitrary AI choice is inferred.']
 return out

_PriorBoundaryBoard=Board
_prior_boundary_variants=variants
EARLY_MODES={INFERNO:'no_legend_zero',CATAPULT:'shrouded_opponent',CLAWS:'no_legal_targets',RAVAGING:'no_creature_targets'}
class EarlyBoundaryBoard(_CalibratedBoard):
 def build(self):
  c=self.csvid
  if c==INFERNO:
   self.add('first','Hill Giant',1,'battlefield');self.add('second','Armored Cancrix',1,'battlefield')
  elif c==CATAPULT:
   self.add('mask1','Ivory Mask',1,'hand');self.add('first','Hill Giant',1,'battlefield')
  elif c==CLAWS:
   self.add('mask0','Ivory Mask',0,'hand');self.add('mask1','Ivory Mask',1,'hand')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def next_turn(self,p):self.emit('advance_turn');self.emit('untap_step',player=p);self.emit('turn',player=p)
 def run(self):
  c=self.csvid;self.emit('turn',player=1 if c==CATAPULT else 0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  for r in ('mask0','mask1'):
   if r not in self.objects:continue
   if r=='mask1' and c==CLAWS:self.next_turn(1)
   self.cast_paid(r);self.settle();self.enter(r);self.done()
  if c in (CATAPULT,CLAWS):self.next_turn(0)
  x=0 if c==INFERNO else 2;o=self.oracle[self.name]
  fee=cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{'+str(x)+'}')))
  self.wallet[0]=list(fee);self.fund(0,fee)
  self.emit('choose_x_if_offered','source',player=0,prop='Choose X',value=x,index=c)
  if c==INFERNO:
   self.emit('choose_player',player=0,value=1)
   for r in ('first','second'):self.emit('choose_target',r,player=0)
  self.emit('seal_conditional_choice');self.emit('cast','source',value=0);self.emit('finish_conditional_choice',value=-1)
  self.emit('require_card','source',prop='in_hand',value=1);self.done()
def Board(c,name,mode,owner,rows,oracle):return (EarlyBoundaryBoard if mode==EARLY_MODES.get(c) else _PriorBoundaryBoard)(c,name,mode,owner,rows,oracle)
def variants(s):return _prior_boundary_variants(s)+([EARLY_MODES[s['csvid']]+'_0'] if s['csvid'] in EARLY_MODES else [])
_early_operations=operations
def operations(raw):
 for s in raw:
  if s[0]=='choose_x_if_offered':yield dict(op=s[0],ref=s[1],player=s[4],prompt=s[3],value=s[5],source_csvid=s[7])
  else:yield from _early_operations([s])
_early_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_early_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant']==EARLY_MODES.get(c,'')+'_0':
   row['_recipe']['covered_clauses']=['Actual fully funded ordinary cast denial: missing legendary enabler, shrouded mandatory opponent, or no legal targets. Conditional X belongs to this exact source; only its declared branch may retire if no input is requested.']
   row['_recipe']['untested_components']=['Partial early-denial pilot; remaining whole-card clauses are tracked outside this case. No raw UI error may become Known. Only real paid Ivory Masks produce player shroud; no direct player-flag or type/legendary setter.']
 return out


_BeforeCounterBoard=Board
_before_counter_variants=variants
class _CounterComplete(Exception):pass
class CounterBoard:
 def __init__(self,c,name,mode,owner,rows,oracle):
  self.original=_BeforeCounterBoard(c,name,'paid_x',0,rows,oracle);self.requested_owner=owner
  b=self.original;b.add('counter','Counterspell',1,'hand');b.owners['counter']=1
 def run(self):
  b=self.original;settle=b.settle;emit=b.emit
  def cast_only_input(op,*args,**kwargs):
   # These two intents belong solely to source resolution, which the real counter prevents.
   if b.objects['source']['zone']=='stack' and ((b.csvid==ELECTRO and op=='choose_zone_card') or (b.csvid==DEMISE and op=='choose_color')):return
   return emit(op,*args,**kwargs)
  b.emit=cast_only_input
  def stop_at_source(*,response=False):
   if b.objects['source']['zone']!='stack':return settle(response=response)
   b.cast_paid('counter',response=True);settle(response=True)
   b.move('counter','graveyard');b.move('source','graveyard');b.done()
   raise _CounterComplete()
  b.settle=stop_at_source
  try:b.run()
  except _CounterComplete:pass
  else:raise AssertionError('Source was never pending')
  self.__dict__.update(deepcopy({k:v for k,v in b.__dict__.items() if k not in ('rows','oracle','settle','emit')}));self.rows,self.oracle=b.rows,b.oracle
  if self.requested_owner:
   self.owner,self.foe=1,0
   self.setup=[(r,1-p,z,c,f) for r,p,z,c,f in b.setup];self.steps=[mirror_step(s) for s in b.steps]
   for o in self.objects.values():o['player']=1-o['player']
   self.owners={r:1-p for r,p in self.owners.items()}
   self.wallet=list(reversed(self.wallet));self.life=list(reversed(self.life));self.library=list(reversed(self.library));self.ordered=list(reversed(self.ordered));self.shuffles=list(reversed(self.shuffles));self.shuffle_known=list(reversed(self.shuffle_known))
def Board(c,name,mode,owner,rows,oracle):return (CounterBoard if mode=='countered' else _BeforeCounterBoard)(c,name,mode,owner,rows,oracle)
def variants(s):return _before_counter_variants(s)+['countered_0']+([] if s['csvid']==CATAPULT else ['countered_1'])
_before_counter_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_before_counter_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].startswith('countered_'):
   row['_recipe']['covered_clauses']=['Real fully paid source announcement followed by opposing paid Counterspell via the existing response adapter. Countered source and counter both physically reach their owners graves, no source damage/lifegain/tap/permission/free child/threshold token or Zenith shuffle occurs; exact mana, libraries, life and complete physical ledger observed.']
   row['_recipe']['untested_components']=['This case covers countering a pending spell only; remaining named riders and common boundaries are tracked separately. Catapult AI autonomous-X preference is not classified.']
 return out


_BeforeZeroMatrixBoard=Board
_before_zero_matrix_variants=variants
ZERO_MATRIX=set(CONTROLS)-set(ZERO_MODES)-{DISINTEGRATE}
class ZeroMatrixBoard(_CalibratedBoard):
 def build(self):
  c=self.csvid
  self.add('target','Darksteel Myr' if c==BURN else 'Hill Giant',1,'battlefield')
  self.add('second','Armored Cancrix',1,'battlefield')
  if c in (BRIGHT,DEMISE):self.add('red_foil','Goblin Piker',0,'battlefield')
  if c in (BRIGHT,GALE,TREMORS):self.add('flying','Wind Drake',1,'battlefield')
  if c in (EAST,EARTH):self.add('horse','Shu Cavalry',0,'battlefield')
  if c==TREMORS:
   self.add('artifact0','Bonesplitter',0,'battlefield');self.add('artifact1','Bonesplitter',1,'battlefield')
  if c==ROCK:self.add('blocker','Wall of Stone',0,'battlefield')
  if c==INFERNO:self.add('legend','Isamaru, Hound of Konda',0,'hand')
  if c==LAVALANCHE:self.add('walker','Jace Beleren',1,'hand')
  if c==RAVAGING:
   self.add('old_instant','Reach Through Mists',0,'graveyard');self.add('old_sorcery','Lava Spike',0,'graveyard')
  if c in (BURN,ZENITH):self.add('kill','Murder',0,'hand')
  if c==FURY:self.add('probe','Reach Through Mists',1,'hand')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0
  self.emit('bind_permanent',r,player=self.objects[r]['player'],value=self.rows[self.objects[r]['name']]['csvid'],index=-1);self.emit('require_card',r,prop='in_play',value=1)
 def run(self):
  c=self.csvid;self.emit('turn',player=1 if c in (ROCK,LAVALANCHE) else 0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c in (INFERNO,LAVALANCHE):
   r='legend' if c==INFERNO else 'walker';self.cast_paid(r);self.settle();self.enter(r)
   if c==LAVALANCHE:
    self.emit('assert_counter','walker',prop='loyalty',value=3);self.done();self.emit('advance_turn');self.emit('untap_step',player=0);self.emit('turn',player=0)
   self.done()
  if c==ROCK:
   self.emit('begin_attackers');self.emit('attack','target',value=1);self.tapped['target']=1;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','blocker','target',value=1);self.emit('advance_combat');self.emit('require_card','target',prop='attacking',value=1)
  o=self.oracle[self.name];fee=cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{0}').replace('{G/P}','{G}')))
  self.fund(0,fee);self.emit('choose_x',player=0,value=0)
  if c==GALE:self.emit('choose_number',player=0,value=0);self.emit('choose_x',player=0,value=0)
  conditional=c in (BRIGHT,DRAIN,GHITU,LAVALANCHE,ZENITH,RAVAGING,BURN,INFERNO)
  if conditional:
   ref='walker' if c==LAVALANCHE else 'target'
   prompt='Select target creature.' if c in (BRIGHT,RAVAGING) else 'Select target player or planeswalker.' if c==LAVALANCHE else ANY_PROMPT
   self.emit('choose_target_if_offered',ref,player=0,prop=prompt,value=self.rows[self.objects[ref]['name']]['csvid'])
   if c==INFERNO:
    self.emit('choose_player',player=0,value=1);self.emit('choose_target','second',player=0)
   self.emit('seal_conditional_choice')
  if c==METEOR:self.emit('choose_player',player=0,value=1)
  self.emit('cast','source',value=1)
  if conditional:self.emit('finish_conditional_choice',value=-1)
  self.emit('require_card','source',prop='in_hand',value=0);self.move('source','stack');self.stack=1;self.wallet[0]=list(ZERO)
  self.emit('assert_stack',value=1);self.mana('assert_mana',0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if c in (ZENITH,BURN):self.emit('require_spell_target_count','source',value=1)
  if c==DEMISE:self.emit('choose_color',player=0,value=4)
  self.settle()
  if c==ZENITH:
   self.move('source','library');self.library[0].append('source');self.ordered[0]=False;self.shuffles[0]+=1
  else:self.move('source','graveyard')
  if c==METEOR:self.life[1]-=1
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['name'] not in ('Bonesplitter','Jace Beleren'):self.observe(r,'damage',0)
  if c==LAVALANCHE:self.emit('assert_counter','walker',prop='loyalty',value=3)
  self.done()
  if c in (BURN,ZENITH):
   self.cast_paid('kill',targets=('target',));self.settle();self.move('kill','graveyard')
   if c==BURN:self.emit('require_card','target',prop='in_play',value=1)
   else:self.move('target','graveyard')
   self.done()
  if c==FURY:
   self.cast_paid('probe');self.settle();self.move('probe','graveyard');self.draw(1,1);self.done()
  if c==ROCK:
   self.emit('combat_damage');self.emit('resolve');self.emit('refresh');self.observe('blocker','damage',3);self.observe('target','damage',0);self.emit('end_combat');self.done()
class ZeroMatrixMirror:
 def __init__(self,c,name,mode,owner,rows,oracle):self.original=ZeroMatrixBoard(c,name,mode,0,rows,oracle)
 def run(self):
  b=self.original;b.run();self.__dict__.update(deepcopy({k:v for k,v in b.__dict__.items() if k not in ('rows','oracle')}));self.rows,self.oracle=b.rows,b.oracle;self.owner,self.foe=1,0
  self.setup=[(r,1-p,z,c,f) for r,p,z,c,f in b.setup];self.steps=[(s[:4]+(1-s[4],)+s[5:]) if s[0]=='untap_step' else mirror_step(s) for s in b.steps]
  for o in self.objects.values():o['player']=1-o['player']
  self.owners={r:1-p for r,p in self.owners.items()}
  self.wallet=list(reversed(self.wallet));self.life=list(reversed(self.life));self.library=list(reversed(self.library));self.ordered=list(reversed(self.ordered));self.shuffles=list(reversed(self.shuffles));self.shuffle_known=list(reversed(self.shuffle_known))
def Board(c,name,mode,owner,rows,oracle):return ((ZeroMatrixMirror if owner else ZeroMatrixBoard) if mode=='zero_value' else _BeforeZeroMatrixBoard)(c,name,mode,owner,rows,oracle)
def variants(s):return _before_zero_matrix_variants(s)+(['zero_value_0','zero_value_1'] if s['csvid'] in ZERO_MATRIX else [])
_zero_matrix_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_zero_matrix_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].startswith('zero_value_'):
   row['_recipe']['covered_clauses']=['Actual logical X0 with precisely the pinned printed base fee, no generic X budget and no mana-producing permanents. All creature damage and player life remain unchanged except Meteor Shower must deal X+1=1. Real permission permanents, targets, combat and zero-threshold artifacts remain independently observed. Zenith still shuffles; subsequent real Murder proves zero damage did not establish its exile replacement. Burn X0 cannot remove indestructibility; Fury X0 cannot silence a later real paid Instant.']
   row['_recipe']['untested_components']=['Zero-value boundary only; remaining printed rider and lifecycle matrices tracked separately. Exact native offered target intent may retire when no such UI is requested. Input errors remain holds, never Known.']
 return out

_zero_count_operations=operations
def operations(raw):
 for s in raw:
  if s[0]=='require_spell_target_count':yield dict(op=s[0],ref=s[1],value=s[5])
  else:yield from _zero_count_operations([s])


_BeforeCommonBoard=Board
_before_common_variants=variants
class ShortColorBoard(_CalibratedBoard):
 def build(self):
  self.add('target','Hill Giant',1,'battlefield');self.add('foil','Hill Giant',0,'battlefield')
  if self.csvid==INFERNO:self.add('legend','Isamaru, Hound of Konda',0,'hand')
  if self.csvid==ROCK:self.add('blocker','Wall of Stone',0,'battlefield')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def run(self):
  c=self.csvid;self.emit('turn',player=1 if c==ROCK else 0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==INFERNO:
   self.cast_paid('legend');self.settle();ZeroMatrixBoard.enter(self,'legend');self.done()
  if c==ROCK:
   self.emit('begin_attackers');self.emit('attack','target',value=1);self.tapped['target']=1;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','blocker','target',value=1);self.emit('advance_combat');self.emit('require_card','target',prop='attacking',value=1)
  o=self.oracle[self.name];fee=cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{0}')))
  colored=next(i for i in range(1,6) if fee[i]);fee[colored]-=1
  self.fund(0,fee);self.wallet[0]=list(fee)
  self.emit('choose_x_if_offered','source',player=0,prop='Choose X',value=0,index=c);self.emit('seal_conditional_choice')
  self.emit('cast','source',value=0);self.emit('finish_conditional_choice',value=-1);self.emit('require_card','source',prop='in_hand',value=1);self.done()
class ShortColorMirror:
 def __init__(self,c,name,mode,owner,rows,oracle):self.original=ShortColorBoard(c,name,mode,0,rows,oracle)
 def run(self):
  b=self.original;b.run();self.__dict__.update(deepcopy({k:v for k,v in b.__dict__.items() if k not in ('rows','oracle')}));self.rows,self.oracle=b.rows,b.oracle;self.owner,self.foe=1,0
  self.setup=[(r,1-p,z,c,f) for r,p,z,c,f in b.setup]
  self.steps=[(s[:4]+(1-s[4],)+s[5:]) if s[0] in ('choose_x_if_offered','untap_step') else mirror_step(s) for s in b.steps]
  for o in self.objects.values():o['player']=1-o['player']
  self.owners={r:1-p for r,p in self.owners.items()}
  self.wallet=list(reversed(self.wallet));self.life=list(reversed(self.life));self.library=list(reversed(self.library));self.ordered=list(reversed(self.ordered));self.shuffles=list(reversed(self.shuffles));self.shuffle_known=list(reversed(self.shuffle_known))
class ReplayBoard:
 def __init__(self,c,name,mode,owner,rows,oracle):
  assert c!=CATAPULT or owner==0
  self.original=_BeforeCommonBoard(c,name,'prevented_no_restriction' if c==FURY else 'paid_x',owner,rows,oracle)
 def run(self):
  b=self.original;b.run();self.__dict__.update(deepcopy({k:v for k,v in b.__dict__.items() if k not in ('rows','oracle')}));self.rows,self.oracle=b.rows,b.oracle
  run=deepcopy(b.steps);blank=('','','',0,0,0,0,0)
  self.steps=[('capture',*blank),*run,('record_state',*blank),('ai_roundtrip',*blank),('restore',*blank),*deepcopy(run),('assert_recorded_state',*blank)]
def Board(c,name,mode,owner,rows,oracle):
 builder=(ShortColorMirror if owner else ShortColorBoard) if mode=='short_color' else ReplayBoard if mode=='replay' else _BeforeCommonBoard
 return builder(c,name,mode,owner,rows,oracle)
def variants(s):
 c=s['csvid'];return _before_common_variants(s)+([] if c==GALE else ['short_color_0','short_color_1'])+['replay_0']+([] if c==CATAPULT else ['replay_1'])
_common_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_common_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  v=row['_recipe']['variant']
  if v.startswith('short_color_'):
   row['_recipe']['covered_clauses']=['Mandatory printed base color cannot be paid even at X0: exactly one required colored unit is absent, there are no mana-producing permanents, all targets are legal and Inferno has a real paid legendary enabler. Rock Slide has actual legal attacking/blocking nonflying targets. Ordinary cast must deny, source stays in hand and the exact unspent pool/life/physical ledger remain. No prospective UI failure is Known.']
   row['_recipe']['untested_components']=['This is a mandatory-base-color boundary, not an attempted impossible choice above the native finite-X maximum. Corrosive Gale is explicitly excluded because paying2life can substitute for green; its life-availability boundary remains separate.']
  elif v.startswith('replay_'):
   row['_recipe']['covered_clauses']=['Real snapshot of the complete fixture, ordinary paid source and physical results, record state, AI export/import, restore and identical paid actions again. Final complete physical observation must equal the first run. Correct printed costs and all source-specific positive-control expectations are retained. Fury uses its existing fully prevented-player contrast, which avoids ending at the separate genuine noncreature-lock bug.']
   row['_recipe']['untested_components']=['Replay tests determinism of the named complete ordinary paid control only; other printed rider branches remain tracked separately. Catapult AI autonomous X is not inferred. Gale still retains independently correct residual-mana expectations on both executions.']
 return out


_BeforePreventionBoard=Board
_before_prevention_variants=variants
PREVENTION_MATRIX=set(CONTROLS)-{FURY,BURN}
class PreventionMatrixBoard(_CalibratedBoard):
 def build(self):
  c=self.csvid
  self.add('shield','Safe Passage',1,'hand');self.add('target','Hill Giant',1,'battlefield');self.add('own','Hill Giant',0,'battlefield')
  if c in (BRIGHT,DEMISE):self.add('red_foil','Goblin Piker',0,'battlefield')
  if c in (BRIGHT,GALE,MAGMA,TREMORS,DEMISE):self.add('flying','Wind Drake',1,'battlefield')
  if c==GALE:self.add('own_flying','Wind Drake',0,'battlefield')
  if c in (EAST,EARTH):self.add('horse0','Shu Cavalry',0,'battlefield');self.add('horse1','Shu Cavalry',1,'battlefield')
  if c in (CATAPULT,INFERNO):self.add('second','Armored Cancrix',1,'battlefield')
  if c in (MAGMA,LAVALANCHE):self.add('foreign_walker','Jace Beleren',1,'hand')
  if c==MAGMA:self.add('own_walker','Jace Beleren',0,'hand')
  if c==ROCK:self.add('blocker','Wall of Stone',0,'battlefield')
  if c==INFERNO:self.add('legend','Isamaru, Hound of Konda',0,'hand')
  if c in (DISINTEGRATE,ZENITH):self.add('kill','Murder',0,'hand')
  if c==RAVAGING:self.add('old_instant','Reach Through Mists',0,'graveyard');self.add('old_sorcery','Lava Spike',0,'graveyard')
  if c==ELECTRO:self.add('child','Grizzly Bears',0,'hand')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def spell(self,r):self.cast_paid(r);self.settle();self.move(r,'graveyard');self.done()
 def run(self):
  c=self.csvid;self.emit('turn',player=1 if c in (MAGMA,LAVALANCHE,ROCK) else 0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c in (MAGMA,LAVALANCHE):
   self.cast_paid('foreign_walker');self.settle();ZeroMatrixBoard.enter(self,'foreign_walker');self.emit('assert_counter','foreign_walker',prop='loyalty',value=3);self.done()
   self.emit('advance_turn');self.emit('untap_step',player=0);self.emit('turn',player=0)
   if c==MAGMA:
    self.cast_paid('own_walker');self.settle();ZeroMatrixBoard.enter(self,'own_walker');self.emit('assert_counter','own_walker',prop='loyalty',value=3);self.done()
  if c==INFERNO:
   self.cast_paid('legend');self.settle();ZeroMatrixBoard.enter(self,'legend');self.done()
  self.spell('shield')
  if c==ROCK:
   self.emit('begin_attackers');self.emit('attack','target',value=1);self.tapped['target']=1;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','blocker','target',value=1);self.emit('advance_combat');self.emit('require_card','target',prop='attacking',value=1)
  x=5 if c==CATAPULT else 2;o=self.oracle[self.name]
  fee=cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{'+str(x)+'}').replace('{G/P}','{G}')))
  if c==DRAIN:fee[0]-=x;fee[1]+=x
  pool=list(fee)
  if c==GALE:pool[0]+=2
  self.fund(0,pool)
  if c!=THUNDER:self.emit('choose_x',player=0,value=x)
  if c==GALE:self.emit('choose_number',player=0,value=0);self.emit('choose_x',player=0,value=x)
  if c in (BRIGHT,CLAWS,DRAIN,DISINTEGRATE,GHITU,ZENITH,RAVAGING):self.emit('choose_target','target',player=0)
  elif c==LAVALANCHE:self.emit('choose_target','foreign_walker',player=0)
  elif c in (THUNDER,METEOR):
   for _ in range(2):self.emit('choose_player',player=0,value=1)
   if c==METEOR:self.emit('choose_target','own',player=0)
  elif c==ELECTRO:self.emit('choose_player',player=0,value=1)
  elif c==INFERNO:
   self.emit('choose_player',player=0,value=1);self.emit('choose_target','target',player=0);self.emit('choose_target','own',player=0)
  elif c==ROCK:
   self.emit('choose_target','target',player=0);self.emit('choose_target','blocker',player=0)
  self.emit('cast','source',value=1);self.move('source','stack');self.wallet[0]=[2,0,0,0,0,0] if c==GALE else list(ZERO);self.stack=1
  self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',0,self.wallet[0]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if c==DEMISE:self.emit('choose_color',player=0,value=4)
  if c==ELECTRO:self.emit('choose_zone_card',player=0,value=self.rows['Grizzly Bears']['csvid'])
  self.settle()
  if c==ZENITH:self.move('source','library');self.library[0].append('source');self.ordered[0]=False;self.shuffles[0]+=1
  else:self.move('source','graveyard')
  if c in (EAST,EARTH):
   self.life[0]-=2
   if c==EAST:self.move('horse0','graveyard')
   else:self.observe('own','damage',2)
  elif c==BRIGHT:self.move('red_foil','graveyard');self.observe('own','damage',2);self.life[0]+=4
  elif c==GALE:self.move('own_flying','graveyard')
  elif c in (MAGMA,TREMORS,DEMISE):
   self.observe('own','damage',2)
   if c==DEMISE:self.move('red_foil','graveyard')
   if c==MAGMA:
    for r in ('own_walker','foreign_walker'):self.emit('assert_counter',r,prop='loyalty',value=1)
  elif c==LAVALANCHE:self.emit('assert_counter','foreign_walker',prop='loyalty',value=1);self.observe('own','damage',0)
  elif c==ROCK:self.observe('blocker','damage',1)
  elif c==METEOR:self.observe('own','damage',1)
  elif c==INFERNO:self.observe('own','damage',2)
  elif c==ELECTRO:
   ZeroMatrixBoard.enter(self,'child');self.observe('child','power',2);self.observe('child','toughness',2)
  self.observe('target','damage',0)
  if 'flying' in self.objects:self.observe('flying','damage',0)
  if 'horse1' in self.objects:self.observe('horse1','damage',0)
  self.done()
  if c==GALE:self.wallet[0]=list(ZERO);self.fund(0,ZERO);self.done()
  if c in (DISINTEGRATE,ZENITH):
   self.cast_paid('kill',targets=('target',));self.settle();self.move('kill','graveyard');self.move('target','exile' if c==DISINTEGRATE else 'graveyard');self.done()
  if c==ROCK:
   self.emit('combat_damage');self.emit('resolve');self.emit('refresh');self.observe('blocker','damage',4);self.observe('target','damage',0);self.emit('end_combat');self.done()
class PreventionMatrixMirror:
 def __init__(self,c,name,mode,owner,rows,oracle):self.original=PreventionMatrixBoard(c,name,mode,0,rows,oracle)
 def run(self):
  b=self.original;b.run();self.__dict__.update(deepcopy({k:v for k,v in b.__dict__.items() if k not in ('rows','oracle')}));self.rows,self.oracle=b.rows,b.oracle;self.owner,self.foe=1,0
  self.setup=[(r,1-p,z,c,f) for r,p,z,c,f in b.setup];self.steps=[(s[:4]+(1-s[4],)+s[5:]) if s[0]=='untap_step' else mirror_step(s) for s in b.steps]
  for o in self.objects.values():o['player']=1-o['player']
  self.owners={r:1-p for r,p in self.owners.items()}
  self.wallet=list(reversed(self.wallet));self.life=list(reversed(self.life));self.library=list(reversed(self.library));self.ordered=list(reversed(self.ordered));self.shuffles=list(reversed(self.shuffles));self.shuffle_known=list(reversed(self.shuffle_known))
def Board(c,name,mode,owner,rows,oracle):
 if mode=='prevented_rider' and c==CATAPULT and owner==1:raise ValueError('Autonomous AI X selection remains unqualified')
 return ((PreventionMatrixMirror if owner else PreventionMatrixBoard) if mode=='prevented_rider' else _BeforePreventionBoard)(c,name,mode,owner,rows,oracle)
def variants(s):return _before_prevention_variants(s)+((['prevented_rider_0'] if s['csvid']==CATAPULT else ['prevented_rider_0','prevented_rider_1']) if s['csvid'] in PREVENTION_MATRIX else [])
_prevention_matrix_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_prevention_matrix_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].startswith('prevented_rider_'):
   row['_recipe']['covered_clauses']=['A real opposing paid Safe Passage prevents source damage to its controller and creatures, while source-specific own collateral remains independent. Brightflame gains actual unprevented damage only; Drain Life gains0. Disintegrate still exiles its target on later real Murder, whereas prevented Zenith must not. Lavalanche really targets a planeswalker and reaches its controller creatures; Safe Passage does not prevent planeswalker damage. Electrodominance may still actually cast a free Bear even when its damage is prevented. Exact costs, targets, life, physical zones and complete choices are observed.']
   row['_recipe']['untested_components']=['Prevention boundary and the explicit card-specific expectations only; remaining target lifecycle/threshold/choice clauses are tracked separately. Already preserved Fury and Burn prevention controls are reused rather than duplicated.']
 return out


_BeforeTargetLossBoard=Board
_before_target_loss_variants=variants
TARGET_LOSS_MATRIX={FURY,BRIGHT,CLAWS,DISINTEGRATE,DRAIN,LAVALANCHE,GHITU,METEOR,ZENITH,ROCK,THUNDER,RAVAGING,BURN,INFERNO,ELECTRO}
class TargetLossBoard(_CalibratedBoard):
 def build(self):
  c=self.csvid
  self.add('target','Jace Beleren' if c==LAVALANCHE else 'Hill Giant',1,'hand' if c==LAVALANCHE else 'battlefield')
  self.add('kill',"Hero's Downfall" if c==LAVALANCHE else 'Murder',1,'hand');self.add('own','Hill Giant',0,'battlefield');self.add('second','Armored Cancrix',1,'battlefield')
  if c==CLAWS:self.add('ferocious','Rumbling Baloth',0,'battlefield')
  if c==ROCK:self.add('blocker','Wall of Stone',0,'battlefield')
  if c==INFERNO:self.add('legend','Isamaru, Hound of Konda',0,'hand')
  if c==RAVAGING:self.add('old_instant','Reach Through Mists',0,'graveyard');self.add('old_sorcery','Lava Spike',0,'graveyard')
  if c==ELECTRO:self.add('child','Grizzly Bears',0,'hand')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def run(self):
  c=self.csvid;self.emit('turn',player=1 if c in (LAVALANCHE,ROCK) else 0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==LAVALANCHE:
   self.cast_paid('target');self.settle();ZeroMatrixBoard.enter(self,'target');self.emit('assert_counter','target',prop='loyalty',value=3);self.done()
   self.emit('advance_turn');self.emit('untap_step',player=0);self.emit('turn',player=0)
  if c==INFERNO:self.cast_paid('legend');self.settle();ZeroMatrixBoard.enter(self,'legend');self.done()
  if c==ROCK:
   self.emit('begin_attackers');self.emit('attack','target',value=1);self.tapped['target']=1;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','blocker','target',value=1);self.emit('advance_combat');self.emit('require_card','target',prop='attacking',value=1)
  x=3 if c==FURY else 2;o=self.oracle[self.name];fee=cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{'+str(x)+'}')))
  if c==DRAIN:fee[0]-=x;fee[1]+=x
  self.fund(0,fee)
  if c!=THUNDER:self.emit('choose_x',player=0,value=x)
  if c in (FURY,INFERNO):
   self.emit('choose_target','target',player=0);self.emit('choose_player',player=0,value=1)
   self.emit('choose_player',player=0,value=1) if c==FURY else self.emit('choose_target','second',player=0)
  elif c in (METEOR,THUNDER):
   for _ in range(3 if c==METEOR else 2):self.emit('choose_target','target',player=0)
  elif c==ROCK:
   self.emit('choose_target','target',player=0);self.emit('choose_target','blocker',player=0)
  else:self.emit('choose_target','target',player=0)
  self.emit('cast','source',value=1);self.move('source','stack');self.wallet[0]=list(ZERO);self.stack=1
  self.emit('require_card','source',prop='in_hand',value=0);self.emit('assert_stack',value=1);self.mana('assert_mana',0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  self.cast_paid('kill',response=True,targets=('target',));self.settle(response=True)
  self.move('kill','graveyard');self.move('target','graveyard');self.move('source','graveyard')
  if c in (FURY,INFERNO):self.life[1]-=2
  if c==INFERNO:self.observe('second','damage',2)
  else:self.observe('second','damage',0)
  if c==ROCK:self.observe('blocker','damage',1)
  self.observe('own','damage',0)
  if c==ELECTRO:self.emit('require_card','child',prop='in_hand',value=1)
  self.done()
class TargetLossMirror:
 def __init__(self,c,name,mode,owner,rows,oracle):self.original=TargetLossBoard(c,name,mode,0,rows,oracle)
 def run(self):
  b=self.original;b.run();self.__dict__.update(deepcopy({k:v for k,v in b.__dict__.items() if k not in ('rows','oracle')}));self.rows,self.oracle=b.rows,b.oracle;self.owner,self.foe=1,0
  self.setup=[(r,1-p,z,c,f) for r,p,z,c,f in b.setup];self.steps=[(s[:4]+(1-s[4],)+s[5:]) if s[0]=='untap_step' else mirror_step(s) for s in b.steps]
  for o in self.objects.values():o['player']=1-o['player']
  self.owners={r:1-p for r,p in self.owners.items()}
  self.wallet=list(reversed(self.wallet));self.life=list(reversed(self.life));self.library=list(reversed(self.library));self.ordered=list(reversed(self.ordered));self.shuffles=list(reversed(self.shuffles));self.shuffle_known=list(reversed(self.shuffle_known))
def Board(c,name,mode,owner,rows,oracle):return ((TargetLossMirror if owner else TargetLossBoard) if mode=='lost_target' else _BeforeTargetLossBoard)(c,name,mode,owner,rows,oracle)
def variants(s):return _before_target_loss_variants(s)+(['lost_target_0','lost_target_1'] if s['csvid'] in TARGET_LOSS_MATRIX else [])
_target_loss_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_target_loss_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].startswith('lost_target_'):
   row['_recipe']['covered_clauses']=['An actual opposing paid Murder (or Hero\'s Downfall for an actually cast planeswalker) removes the chosen target in response to the fully paid source. Sole-target spells must have no effects: Zenith goes to grave without shuffling, Ravaging Blaze cannot damage the controller, Electrodominance cannot offer/cast the free child, and Brightflame/Drain Life gain nothing. Fury/Inferno/Rock Slide retain only their other legal target assignments with no redistribution. Exact libraries, pools, source/helper/target owner graves, life and unaffected collateral are observed.']
   row['_recipe']['untested_components']=['Actual target death and all/partial legality on resolution only; target shroud/protection after announcement, other target types and remaining printed riders stay separately tracked. No invented removal/target mutation/history or arbitrary AI selection.']
 return out


_BeforeNamedBoard=Board
_before_named_variants=variants
NAMED_MODES={GALE:('life_unavailable',),CLAWS:('below_ferocious','ferocious_lost'),TREMORS:('threshold_three','threshold_four','threshold_seven','threshold_nine'),RAVAGING:('no_mastery','one_own_spell','wrong_grave_types','foreign_spells','mastery_added'),CATAPULT:('empty_opponent','one_creature','three_creatures')}
class NamedRiderBoard(_CalibratedBoard):
 def build(self):
  c,k=self.csvid,self.mode
  if c==GALE:
   self.add('own_flying','Wind Drake',0,'battlefield');self.add('flying','Wind Drake',1,'battlefield')
   for i in range(7):self.add(f'hit{i}','Lightning Bolt' if i<5 else 'Shock',1,'hand')
  elif c==CLAWS:
   self.add('below','Hill Giant',0,'battlefield')
   if k=='ferocious_lost':self.add('ferocious','Rumbling Baloth',0,'battlefield');self.add('kill','Murder',1,'hand')
  elif c==TREMORS:
   self.add('ground0','Hill Giant',0,'battlefield');self.add('ground1','Hill Giant',1,'battlefield');self.add('flying','Wind Drake',1,'battlefield')
   self.add('artifact0','Bonesplitter',0,'battlefield');self.add('artifact1','Bonesplitter',1,'battlefield');self.add('relic','Darksteel Relic',1,'battlefield');self.add('myr','Darksteel Myr',1,'battlefield')
  elif c==RAVAGING:
   self.add('target','Hill Giant',1,'battlefield')
   if k in ('one_own_spell','mastery_added'):self.add('old','Reach Through Mists',0,'graveyard')
   if k=='mastery_added':self.add('enable','Reach Through Mists',0,'hand')
   if k=='wrong_grave_types':self.add('old_artifact','Spellbook',0,'graveyard');self.add('old_creature','Grizzly Bears',0,'graveyard')
   if k=='foreign_spells':self.add('foreign_instant','Reach Through Mists',1,'graveyard');self.add('foreign_sorcery','Lava Spike',1,'graveyard')
  elif c==CATAPULT:
   self.add('own','Hill Giant',0,'battlefield')
   if k!='empty_opponent':self.add('target','Armored Cancrix',1,'battlefield')
   if k=='three_creatures':self.add('second','Hill Giant',1,'battlefield');self.add('third','Goblin Piker',1,'battlefield')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def run(self):
  c,k=self.csvid,self.mode;self.emit('turn',player=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==GALE:
   for i in range(7):
    r=f'hit{i}';self.cast_paid(r,player_target=0);self.settle();self.move(r,'graveyard');self.life[0]-=3 if i<5 else 2;self.done()
   assert self.life[0]==1
   self.emit('choose_x_if_offered','source',player=0,prop='Choose X',value=0,index=c);self.emit('seal_conditional_choice');self.emit('cast','source',value=0);self.emit('finish_conditional_choice',value=-1);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  x={'threshold_three':3,'threshold_four':4,'threshold_seven':7,'threshold_nine':9}.get(k,0 if k=='empty_opponent' else 5 if c==CATAPULT else 2)
  o=self.oracle[self.name];fee=cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{'+str(x)+'}')));self.fund(0,fee)
  if c==CATAPULT:
   self.emit('choose_x_if_offered','source',player=0,prop='Choose X',value=x,index=c);self.emit('seal_conditional_choice')
  else:self.emit('choose_x',player=0,value=x)
  if c==CLAWS:self.emit('choose_player',player=0,value=1)
  if c==RAVAGING:self.emit('choose_target','target',player=0)
  self.emit('cast','source',value=1)
  if c==CATAPULT:self.emit('finish_conditional_choice',value=-1)
  self.emit('require_card','source',prop='in_hand',value=0);self.move('source','stack');self.stack=1;self.wallet[0]=list(ZERO)
  self.emit('assert_stack',value=1);self.mana('assert_mana',0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if k=='ferocious_lost':
   self.cast_paid('kill',response=True,targets=('ferocious',));self.settle(response=True);self.move('kill','graveyard');self.move('ferocious','graveyard')
  elif k=='mastery_added':
   self.cast_paid('enable',response=True);self.settle(response=True);self.move('enable','graveyard');self.draw(0,1)
  else:self.settle()
  self.move('source','graveyard')
  if c==CLAWS:self.life[1]-=2;self.observe('below','power',3)
  elif c==TREMORS:
   self.move('ground0','graveyard');self.move('ground1','graveyard');self.observe('flying','damage',0);self.observe('myr','damage',x);self.emit('require_card','myr',prop='in_play',value=1);self.emit('require_card','relic',prop='in_play',value=1)
   if x>=4:self.move('artifact0','graveyard');self.move('artifact1','graveyard')
   lid=self.rows['Lizard']['csvid']
   for p in (0,1):self.emit('assert_zone_multiplicity',player=p,zone=1,index=lid,value=int(x>=8 and p==0))
   if x>=8:
    for prop,value in (('token',1),('power',8),('toughness',8),('color',16),('artifact',0),('subtype_Lizard',1)):self.emit('assert_matching_permanents',player=0,index=lid,prop=prop,value=value)
  elif c==RAVAGING:
   self.observe('target','damage',2)
   if k=='mastery_added':self.life[1]-=2
  elif c==CATAPULT:
   self.observe('own','damage',0)
   if k=='one_creature':self.move('target','graveyard')
   if k=='three_creatures':
    self.observe('target','damage',1);self.observe('second','damage',1);self.move('third','graveyard')
  self.done()
class NamedRiderMirror:
 def __init__(self,c,name,mode,owner,rows,oracle):self.original=NamedRiderBoard(c,name,mode,0,rows,oracle)
 def run(self):
  b=self.original;b.run();self.__dict__.update(deepcopy({k:v for k,v in b.__dict__.items() if k not in ('rows','oracle')}));self.rows,self.oracle=b.rows,b.oracle;self.owner,self.foe=1,0
  self.setup=[(r,1-p,z,c,f) for r,p,z,c,f in b.setup];self.steps=[(s[:4]+(1-s[4],)+s[5:]) if s[0] in ('choose_x_if_offered','untap_step') else mirror_step(s) for s in b.steps]
  for o in self.objects.values():o['player']=1-o['player']
  self.owners={r:1-p for r,p in self.owners.items()}
  self.wallet=list(reversed(self.wallet));self.life=list(reversed(self.life));self.library=list(reversed(self.library));self.ordered=list(reversed(self.ordered));self.shuffles=list(reversed(self.shuffles));self.shuffle_known=list(reversed(self.shuffle_known))
def Board(c,name,mode,owner,rows,oracle):
 if mode in NAMED_MODES.get(c,()):
  if c==CATAPULT and owner==1:raise ValueError('Autonomous Catapult AI X remains unqualified')
  return (NamedRiderMirror if owner else NamedRiderBoard)(c,name,mode,owner,rows,oracle)
 return _BeforeNamedBoard(c,name,mode,owner,rows,oracle)
def variants(s):
 c=s['csvid'];return _before_named_variants(s)+[f'{k}_{p}' for k in NAMED_MODES.get(c,()) for p in ((0,) if c==CATAPULT else (0,1))]
_named_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_named_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] in NAMED_MODES.get(c,()):
   row['_recipe']['covered_clauses']=['Printed boundaries retain independent Oracle expectations: Gale at actual life1/no green cannot pay its Phyrexian symbol; five real paid Bolts plus two Shocks establish that life without a setter. Claws uses current below4 power or real removal of the power4 creature before resolution. Tremors atX3/4/7 preserves indestructible artifacts, destroys ordinary artifacts only at4+, and creates no Lizard below8. Ravaging Blaze requires two own instant/sorcery grave cards, including a real paid second Instant resolving before it. Human Catapult accepts an empty legal opponent and divides X5 by1/3 with correct rounding. Exact paid mana, damage, native choices, source/helper ownership, life, libraries and physical multiplicities are observed.']
   row['_recipe']['untested_components']=['Uncalibrated named rider until actual native/Wasm captures; no prospective Known. Catapult autonomous AI X is excluded. Original301 BODY/FULL remain unchanged; no inherited capture input or live source modified.']
 return out


_BeforePlaneswalkerBoard=Board
_before_planeswalker_variants=variants
PLANESWALKER_PILOTS={DISINTEGRATE,DRAIN,ZENITH,BURN}
class PlaneswalkerBoard(_CalibratedBoard):
 def build(self):
  self.add('target','Jace Beleren',1,'hand')
  if self.csvid==DRAIN:self.add('lower','Shock',0,'hand')
  else:self.add('kill',"Hero's Downfall",0,'hand')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def run(self):
  c=self.csvid;self.emit('turn',player=1);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  self.cast_paid('target');self.settle();ZeroMatrixBoard.enter(self,'target');self.emit('assert_counter','target',prop='loyalty',value=3);self.done()
  self.emit('advance_turn');self.emit('untap_step',player=0);self.emit('turn',player=0)
  if c==DRAIN:
   self.cast_paid('lower',targets=('target',));self.settle();self.move('lower','graveyard');self.emit('assert_counter','target',prop='loyalty',value=1);self.done()
  x=3 if c==DRAIN else 2;o=self.oracle[self.name];fee=cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{'+str(x)+'}')))
  if c==DRAIN:fee[0]-=x;fee[1]+=x
  self.fund(0,fee);self.emit('choose_x',player=0,value=x);self.emit('choose_target','target',player=0);self.emit('cast','source',value=1)
  self.emit('require_card','source',prop='in_hand',value=0);self.move('source','stack');self.stack=1;self.wallet[0]=list(ZERO)
  self.emit('require_spell_target_count','source',value=1);self.emit('assert_stack',value=1);self.mana('assert_mana',0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.settle()
  if c==ZENITH:self.move('source','library');self.library[0].append('source');self.ordered[0]=False;self.shuffles[0]+=1
  else:self.move('source','graveyard')
  if c==DRAIN:self.move('target','graveyard');self.life[0]+=1;self.done()
  else:
   self.emit('assert_counter','target',prop='loyalty',value=1);self.done()
   self.cast_paid('kill',targets=('target',));self.settle();self.move('kill','graveyard');self.move('target','graveyard');self.done()
class PlaneswalkerMirror:
 def __init__(self,c,name,mode,owner,rows,oracle):self.original=PlaneswalkerBoard(c,name,mode,0,rows,oracle)
 def run(self):
  b=self.original;b.run();self.__dict__.update(deepcopy({k:v for k,v in b.__dict__.items() if k not in ('rows','oracle')}));self.rows,self.oracle=b.rows,b.oracle;self.owner,self.foe=1,0
  self.setup=[(r,1-p,z,c,f) for r,p,z,c,f in b.setup];self.steps=[(s[:4]+(1-s[4],)+s[5:]) if s[0]=='untap_step' else mirror_step(s) for s in b.steps]
  for o in self.objects.values():o['player']=1-o['player']
  self.owners={r:1-p for r,p in self.owners.items()}
  self.wallet=list(reversed(self.wallet));self.life=list(reversed(self.life));self.library=list(reversed(self.library));self.ordered=list(reversed(self.ordered));self.shuffles=list(reversed(self.shuffles));self.shuffle_known=list(reversed(self.shuffle_known))
def Board(c,name,mode,owner,rows,oracle):return ((PlaneswalkerMirror if owner else PlaneswalkerBoard) if mode=='planeswalker' else _BeforePlaneswalkerBoard)(c,name,mode,owner,rows,oracle)
def variants(s):return _before_planeswalker_variants(s)+(['planeswalker_0','planeswalker_1'] if s['csvid'] in PLANESWALKER_PILOTS else [])
_planeswalker_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_planeswalker_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].startswith('planeswalker_'):
   row['_recipe']['covered_clauses']=['An opposing Jace Beleren is actually paid/cast/entered on its controller turn. After real turn advance, the source is fully paid and has exactly one actual pending planeswalker target. Drain Life uses real Shock to lower loyalty3 to1, then logical X3 must gain only1 life and put Jace in grave. Disintegrate/Burn/Zenith atX2 leave loyalty1; subsequent paid Hero\'s Downfall must put this noncreature planeswalker in grave, not exile. Zenith still really shuffles into its owner library. Exact mana, life, loyalty and owner-zone receipts remain independent of native target implementation.']
   row['_recipe']['untested_components']=['Uncalibrated four-card planeswalker pilot; other any-target source expansion waits actual runtime. No raw illegal selection, unoffered input or unexecuted post-guard tail may become Known.']
 return out

_above_threshold_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_above_threshold_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].startswith('threshold_nine_'):
   row['_recipe']['covered_clauses']=['Logical X9 really pays9R and deals9 to nonflying creatures. Ordinary artifacts are destroyed; indestructible artifacts/creatures remain. Exactly one actual red Lizard token is created for the source caster, with printed power/toughness8/8, not9/9. Independent creature damage, artifact owner graves, token subtype/color/size/count, life, pools and complete physical receipts are observed.']
   row['_recipe']['untested_components']=['Above-threshold pilot awaiting actual native/Wasm validation; original334 BODY/FULL preserved and no prospective Known.']
 return out


# Add two any-target types through the already qualified real-Jace transport.
PLANESWALKER_PILOTS.update((CLAWS,GHITU))
_BeforeTemporalBoard=Board
_before_temporal_variants=variants
TEMPORAL_CARDS={DISINTEGRATE,ZENITH,BURN}
class TemporalBoard(_CalibratedBoard):
 def build(self):
  if self.mode=='ferocious_gained':
   self.add('below','Hill Giant',0,'battlefield');self.add('growth','Giant Growth',0,'hand')
  else:
   self.add('target','Cudgel Troll',1,'battlefield');self.add('kill_control','Murder',0,'hand');self.add('kill','Murder',0,'hand')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def source(self):
  o=self.oracle[self.name];fee=cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{2}')))
  self.fund(0,fee);self.emit('choose_x',player=0,value=2)
  if self.mode=='ferocious_gained':self.emit('choose_player',player=0,value=1)
  else:self.emit('choose_target','target',player=0)
  self.emit('cast','source',value=1);self.emit('require_card','source',prop='in_hand',value=0)
  self.move('source','stack');self.stack=1;self.wallet[0]=list(ZERO)
  self.emit('require_spell_target_count','source',value=1);self.emit('assert_stack',value=1);self.mana('assert_mana',0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def source_destination(self):
  if self.csvid==ZENITH:
   self.move('source','library');self.library[0].append('source');self.ordered[0]=False;self.shuffles[0]+=1
  else:self.move('source','graveyard')
 def run(self):
  self.emit('turn',player=0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.source()
  if self.mode=='ferocious_gained':
   self.cast_paid('growth',response=True,targets=('below',));self.settle(response=True);self.move('growth','graveyard');self.source_destination();self.life[1]-=4
   self.observe('below','power',6);self.observe('below','toughness',6);self.done();return
  self.settle();self.source_destination();self.observe('target','damage',2);self.emit('require_card','target',prop='in_play',value=1);self.done()
  # Advance through an actual cleanup before either later destruction attempt.
  self.emit('advance_turn');self.emit('untap_step',player=1);self.emit('turn',player=1);self.observe('target','damage',0);self.done()
  # The real Troll pays G and regenerates after the printed restriction expires.
  self.fund(1,[0,0,0,1,0,0]);self.wallet[1]=[0,0,0,1,0,0]
  self.cast_paid('kill_control',targets=('target',));self.emit('choose_regeneration','target');self.emit('resolve');self.emit('refresh')
  self.move('kill_control','graveyard');self.stack=0;self.wallet[1]=list(ZERO);self.tapped['target']=1
  self.emit('assert_stack',value=0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.emit('require_card','target',prop='in_play',value=1);self.observe('target','tapped',1);self.observe('target','damage',0);self.done()
  # No second regeneration is affordable: death must now go to the owner grave.
  self.cast_paid('kill',targets=('target',));self.settle();self.move('kill','graveyard');self.move('target','graveyard');self.done()
class TemporalMirror(NamedRiderMirror):
 def __init__(self,c,name,mode,owner,rows,oracle):self.original=TemporalBoard(c,name,mode,0,rows,oracle)

def Board(c,name,mode,owner,rows,oracle):
 if mode=='rider_expired' or (c==CLAWS and mode=='ferocious_gained'):
  return (TemporalMirror if owner else TemporalBoard)(c,name,mode,owner,rows,oracle)
 return _BeforeTemporalBoard(c,name,mode,owner,rows,oracle)

def variants(s):
 c=s['csvid'];return _before_temporal_variants(s)+(['rider_expired_0','rider_expired_1'] if c in TEMPORAL_CARDS else ['ferocious_gained_0','ferocious_gained_1'] if c==CLAWS else [])
_temporal_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_temporal_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  mode=row['_recipe']['variant'].rsplit('_',1)[0]
  if mode=='rider_expired':
   row['_recipe']['covered_clauses']=['Ordinary paid X2 damages a real Cudgel Troll without killing it. Actual turn advance clears damage and ends the printed regeneration/exile rider. A real paid Murder then permits the Troll to pay G and regenerate; a second real Murder with no mana available must put it in its owner grave, not exile. Zenith actually shuffles normally. Exact pools, source/helper/target physical zones, life, libraries, choices and regeneration receipts are independent of native implementation.']
   row['_recipe']['untested_components']=['New temporal pilot awaiting actual paired runtime. No synthetic damage, cleanup, target removal, history or regeneration. Initial damage/entry guards stop unexecuted tails on any actual setup error.']
  elif mode=='ferocious_gained':
   row['_recipe']['covered_clauses']=['Paid X2 Claws is announced while only a power3 own creature exists. A real paid Giant Growth resolves in response, making that creature6/6 before Claws resolves. Ferocious is therefore present at resolution and player damage must be4. Exact costs, pending target count, response, current power and life receipts are preserved.']
   row['_recipe']['untested_components']=['New gained-ferocious pilot awaiting actual paired runtime. Existing below4/lost-ferocious cases remain exact.']
  elif mode=='planeswalker' and c in (CLAWS,GHITU):
   row['_recipe']['covered_clauses']=['The opponent actually pays for and enters Jace Beleren at loyalty3 on its turn. After actual turn advance, fully paid own-main X2 source has exactly one pending planeswalker target and must leave loyalty1. Claws has no power4 creature; Ghitu own-main requires no flash surcharge. Later real paid removal puts Jace in its owner grave.']
   row['_recipe']['untested_components']=['Two new any-target source pilots awaiting actual paired runtime; original336 BODY/FULL preserved.']
 return out


_BeforeScopeEdgesBoard=Board
_before_scope_edges_variants=variants
SCOPE_EDGE_CARDS={BRIGHT,DEMISE,FURY,INFERNO}
class ScopeEdgesBoard(_CalibratedBoard):
 def build(self):
  c=self.csvid
  if c in (BRIGHT,DEMISE):
   self.add('target','Watchwolf',1,'battlefield');self.add('green','Grizzly Bears',0,'battlefield');self.add('white','White Knight',0,'battlefield')
   self.add('bridge','Rhox War Monk',1,'battlefield');self.add('blue','Armored Cancrix',1,'battlefield');self.add('red','Hill Giant',0,'battlefield');self.add('colorless','Darksteel Myr',1,'battlefield')
  elif c==FURY:
   self.add('before','Reach Through Mists',1,'hand');self.add('probe','Reach Through Mists',1,'hand');self.add('creature','Grizzly Bears',1,'hand')
  else:self.add('legend','Jace Beleren',0,'hand');self.add('target','Hill Giant',1,'battlefield')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def run(self):
  c=self.csvid;self.emit('turn',player=1 if c==FURY else 0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==FURY:
   self.cast_paid('before');self.settle();self.move('before','graveyard');self.draw(1,1);self.done()
  elif c==INFERNO:
   self.cast_paid('legend');self.settle();ZeroMatrixBoard.enter(self,'legend');self.emit('assert_counter','legend',prop='loyalty',value=3);self.done()
  o=self.oracle[self.name];self.fund(0,cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{2}'))));self.emit('choose_x',player=0,value=2)
  if c==BRIGHT:self.emit('choose_target','target',player=0)
  elif c==FURY:
   for _ in range(2):self.emit('choose_player',player=0,value=1)
  elif c==INFERNO:
   self.emit('choose_player',player=0,value=1);self.emit('choose_target','target',player=0);self.emit('choose_target','legend',player=0)
  self.emit('cast','source',value=1);self.emit('require_card','source',prop='in_hand',value=0);self.move('source','stack');self.stack=1;self.wallet[0]=list(ZERO)
  if c in (BRIGHT,DEMISE,INFERNO):self.emit('require_spell_target_count','source',value=0 if c==DEMISE else 3 if c==INFERNO else 1)
  self.emit('assert_stack',value=1);self.mana('assert_mana',0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if c==DEMISE:self.emit('choose_color',player=0,value=3)
  self.settle();self.move('source','graveyard')
  if c in (BRIGHT,DEMISE):
   self.observe('target','damage',2);self.move('green','graveyard');self.observe('bridge','damage',2)
   if c==BRIGHT:self.move('white','graveyard');self.life[0]+=8
   else:self.observe('white','damage',0)
   for r in ('blue','red','colorless'):self.observe(r,'damage',0)
   self.done();return
  self.life[1]-=2
  if c==INFERNO:
   self.observe('target','damage',2);self.emit('assert_counter','legend',prop='loyalty',value=1);self.done();return
  self.done()
  # Still in the damaged player's legal main phase: creature spells remain legal.
  self.cast_paid('creature');self.settle();ZeroMatrixBoard.enter(self,'creature');self.done()
  if self.mode=='scope_edge':
   self.fund(1,self.cost('probe'));self.wallet[1]=self.cost('probe');self.emit('cast','probe',value=0);self.emit('require_card','probe',prop='in_hand',value=1);self.done()
  self.fund(1,ZERO);self.wallet[1]=list(ZERO);self.done()
  # The same real Instant becomes legal again after the actual turn boundary.
  self.emit('advance_turn');self.emit('untap_step',player=0);self.emit('turn',player=0)
  self.cast_paid('probe');self.settle();self.move('probe','graveyard');self.draw(1,1);self.done()
class ScopeEdgesMirror(NamedRiderMirror):
 def __init__(self,c,name,mode,owner,rows,oracle):self.original=ScopeEdgesBoard(c,name,mode,0,rows,oracle)

def Board(c,name,mode,owner,rows,oracle):
 return ((ScopeEdgesMirror if owner else ScopeEdgesBoard)(c,name,mode,owner,rows,oracle) if (mode=='scope_edge' or (c==FURY and mode=='restriction_expired')) else _BeforeScopeEdgesBoard(c,name,mode,owner,rows,oracle))
def variants(s):return _before_scope_edges_variants(s)+(['scope_edge_0','scope_edge_1'] if s['csvid'] in SCOPE_EDGE_CARDS else [])
_scope_edges_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_scope_edges_expand(name,c,d,s,selected,rows,oracle)
 clauses={BRIGHT:'Target GW Watchwolf and mono-green/mono-white creatures plus a GWU bridge take2, across both controllers. Blue-only Cancrix does not share a color with the original target, even though it shares blue with the bridge: radiance is not transitive. Red-only and colorless foils are untouched. Actual total damage8 gives caster8 life.',DEMISE:'Actual color choice green after announcement damages green and multicolor-green creatures of both controllers. White-only, blue-only, red-only and colorless creatures remain undamaged. The spell has0 object targets; no fabricated targeting input.',FURY:'A real opposing Instant succeeds before Fury. X2 deals2 to that player on its own main phase; a real paid creature spell remains legal, while a fully funded untargeted noncreature Instant must be denied. Actual turn advance then lets that same Instant be paid/cast/resolved again. Exact draw/library and all permission/payment receipts are observed.',INFERNO:'A real paid own legendary planeswalker, Jace Beleren, supplies the legendary-sorcery permission. X2 targets exactly3 distinct recipients: opposing player, opposing creature and own planeswalker. It deals2 to each rather than dividing2, leaving Jace loyalty1 and opposing creature damage2.'}
 for row in out:
  if row['_recipe']['variant'].startswith('scope_edge_'):
   row['_recipe']['covered_clauses']=[clauses[c]];row['_recipe']['untested_components']=['Four-source scope/permission pilot awaiting actual paired runtime. All348 original BODY/FULL rows are preserved; no synthetic damage, color, history, source legacy, token or permission state is injected.']
 return out

_before_fury_expiry_variants=variants
def variants(s):return _before_fury_expiry_variants(s)+(['restriction_expired_0','restriction_expired_1'] if s['csvid']==FURY else [])
_fury_expiry_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_fury_expiry_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].startswith('restriction_expired_'):
   row['_recipe']['covered_clauses']=['Real opposing Instant positive control, real X2 player damage and real paid creature spell are followed by actual turn advance. The same damaged player must then be able to pay/cast/resolve its untargeted Instant and draw exactly1. This independent expiry case reaches the turn boundary even when the separate denial case stops on an actual native admission bug. Exact source/helper ownership, pools, life, libraries and choices are observed.']
   row['_recipe']['untested_components']=['Two new expiry cases await actual paired runtime. All356 prior BODY/FULL rows and their correct denial expectations are unchanged.']
 return out


_BeforeCombatFreeBoard=Board
_before_combat_free_variants=variants
COMBAT_FREE_MODES={ROCK:('flying_response',),METEOR:('partial_allocation',),THUNDER:('partial_allocation',),ELECTRO:('ineligible_only','free_sorcery_offturn','free_child_x')}
class CombatFreeBoard(_CalibratedBoard):
 def build(self):
  c,k=self.csvid,self.mode
  if c==ROCK:
   self.add('target','Hill Giant',1,'battlefield');self.add('blocker','Wall of Stone',0,'battlefield');self.add('response','Jump',1,'hand')
  elif c in (METEOR,THUNDER):
   self.add('target','Hill Giant',1,'battlefield');self.add('second','Armored Cancrix',1,'battlefield');self.add('foil','Hill Giant',0,'battlefield');self.add('response','Murder',1,'hand')
  else:
   self.add('child','Hill Giant' if k=='ineligible_only' else 'Divination' if k=='free_sorcery_offturn' else 'Endless One',0,'hand')
   if k=='ineligible_only':self.add('land','Forest',0,'hand')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def run(self):
  c,k=self.csvid,self.mode;self.emit('turn',player=1 if c==ROCK or k=='free_sorcery_offturn' else 0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==ROCK:
   self.emit('begin_attackers');self.emit('attack','target',value=1);self.tapped['target']=1;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','blocker','target',value=1);self.emit('advance_combat');self.emit('require_card','target',prop='attacking',value=1);self.observe('blocker','blocking_count',1)
  x=3 if c==THUNDER or k=='free_sorcery_offturn' else 2
  o=self.oracle[self.name];self.fund(0,cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{'+str(x)+'}'))))
  if c!=THUNDER:self.emit('choose_x',player=0,value=x)
  if c==ROCK:
   self.emit('choose_target','target',player=0);self.emit('choose_target','blocker',player=0)
  elif c in (METEOR,THUNDER):
   self.emit('choose_target','target',player=0);self.emit('choose_target','second',player=0);self.emit('choose_player',player=0,value=1)
  else:self.emit('choose_player',player=0,value=1)
  self.emit('cast','source',value=1);self.emit('require_card','source',prop='in_hand',value=0);self.move('source','stack');self.stack=1;self.wallet[0]=list(ZERO)
  self.emit('require_spell_target_count','source',value=2 if c==ROCK else 3 if c in (METEOR,THUNDER) else 1);self.emit('assert_stack',value=1);self.mana('assert_mana',0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
  if c!=ELECTRO:
   self.cast_paid('response',response=True,targets=('target',));self.settle(response=True);self.move('response','graveyard');self.move('source','graveyard')
   if c==ROCK:
    self.observe('target','damage',0);self.observe('blocker','damage',1);self.emit('require_card','target',prop='attacking',value=1);self.done()
    self.emit('combat_damage');self.emit('resolve');self.emit('refresh');self.observe('blocker','damage',4);self.observe('target','damage',0);self.emit('end_combat');self.done()
   else:
    self.move('target','graveyard');self.observe('second','damage',1);self.observe('foil','damage',0);self.life[1]-=1;self.done()
   return
  if k!='ineligible_only':self.emit('choose_zone_card',player=0,value=self.rows[self.objects['child']['name']]['csvid'])
  self.settle();self.move('source','graveyard');self.life[1]-=x
  if k=='ineligible_only':
   self.emit('require_card','child',prop='in_hand',value=1);self.emit('require_card','land',prop='in_hand',value=1)
  else:
   self.emit('require_card','child',prop='in_hand',value=0);self.move('child','graveyard')
   if k=='free_sorcery_offturn':self.draw(0,2)
   else:
    cid=self.rows['Endless One']['csvid'];self.emit('assert_zone_multiplicity',player=0,zone=1,index=cid,value=0);self.emit('assert_zone_multiplicity',player=0,zone=3,index=cid,value=1)
  self.done()
class CombatFreeMirror(NamedRiderMirror):
 def __init__(self,c,name,mode,owner,rows,oracle):self.original=CombatFreeBoard(c,name,mode,0,rows,oracle)

def Board(c,name,mode,owner,rows,oracle):
 return ((CombatFreeMirror if owner else CombatFreeBoard)(c,name,mode,owner,rows,oracle) if mode in COMBAT_FREE_MODES.get(c,()) else _BeforeCombatFreeBoard(c,name,mode,owner,rows,oracle))
def variants(s):return _before_combat_free_variants(s)+[f'{k}_{p}' for k in COMBAT_FREE_MODES.get(s['csvid'],()) for p in (0,1)]
_combat_free_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_combat_free_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  k=row['_recipe']['variant'].rsplit('_',1)[0]
  if k not in COMBAT_FREE_MODES.get(c,()):continue
  if c==ROCK:clause='Real ground attacker and ground blocker receive one assigned point each at logical X2. A real paid opposing Jump grants the attacker flying in response. That target becomes illegal for Rock Slide, so its assigned point is not dealt or redistributed; the still-legal blocker takes1. Actual later combat damage and complete physical/payment receipts are observed.'
  elif c in (METEOR,THUNDER):clause='Exactly3 real distinct recipients receive one assigned point each: two opposing creatures and the opposing player. Meteor logical X2 pays both X symbols for3 total damage; Thunder logical X3 pays3RR. Real paid opposing Murder removes one creature in response. Only the surviving creature and player take1 each, with no redistribution. Source/response/target owner graves, exact mana, life and unaffected own foil are observed.'
  elif k=='ineligible_only':clause='Fully paid Electrodominance X2 has only a mana-value4 Hill Giant and a land of mana value0 in hand. Neither is an eligible spell to cast through this instruction; both must remain in hand while the parent actually deals2. No optional input or extra mana is supplied and every input/stack/physical receipt is checked.'
  elif k=='free_sorcery_offturn':clause='Parent X3 is paid/cast on the opponent turn. Its optional resolution instruction selects Divination of mana value3; it must really cast despite ordinary Sorcery timing, without any blue or generic child payment, draw2 and reach the owner grave. Parent player damage3, exact zero pools and ordered library/hand receipts are observed.'
  else:clause='Parent X2 pays normally and selects actual Endless One of mana value0 from hand. Casting without paying its X mana cost requires X0; the real creature must enter with0 counters and die as0/0, ending in its owner grave with no surviving copy. No child X choice, child payment, fabricated counters or direct death is supplied. Parent still deals2 with exact mana/life/physical receipts.'
  row['_recipe']['covered_clauses']=[clause];row['_recipe']['untested_components']=['New four-source combat/free-child pilot awaiting actual paired validation. All358 prior BODY/FULL rows are retained. No arbitrary illegal UI choice or stateful predicate probe is used.']
 return out


_BeforePaymentExpiryBoard=Board
_before_payment_expiry_variants=variants
PAYMENT_EXPIRY_MODES={DRAIN:('player_life_cap','black_x_budget'),GHITU:('short_flash','own_combat'),BURN:('indestructible_expired','player_damage'),DISINTEGRATE:('player_damage',)}
class PaymentExpiryBoard(_CalibratedBoard):
 def build(self):
  c,k=self.csvid,self.mode
  if k=='player_life_cap':
   self.add('angel','Platinum Angel',1,'hand');self.add('recovery','Sacred Nectar',1,'hand')
   for i in range(7):self.add(f'burn{i}','Lightning Bolt' if i<5 else 'Shock',0,'hand')
  elif k=='own_combat':self.add('attacker','Hill Giant',0,'battlefield');self.add('blocker','Wall of Stone',1,'battlefield')
  elif k=='indestructible_expired':
   self.add('target','Darksteel Sentinel',1,'battlefield');self.add('before','Murder',0,'hand');self.add('after','Murder',0,'hand');self.add('last','Grasp of Darkness',0,'hand')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def run(self):
  c,k=self.csvid,self.mode;self.emit('turn',player=1 if k in ('player_life_cap','short_flash') else 0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if k=='short_flash':
   self.wallet[0]=[1,0,0,0,1,0];self.fund(0,self.wallet[0])
   self.emit('choose_x_if_offered','source',player=0,prop='Choose X',value=0,index=c);self.emit('seal_conditional_choice');self.emit('cast','source',value=0);self.emit('finish_conditional_choice',value=-1);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='player_life_cap':
   self.cast_paid('angel');self.settle();ZeroMatrixBoard.enter(self,'angel');self.done()
   self.emit('advance_turn');self.emit('untap_step',player=0);self.emit('turn',player=0)
   for i in range(7):
    r=f'burn{i}';self.cast_paid(r,player_target=1);self.settle();self.move(r,'graveyard');self.life[1]-=3 if i<5 else 2;self.done()
   assert self.life[1]==1
  elif k=='own_combat':
   self.emit('begin_attackers');self.emit('attack','attacker',value=1);self.tapped['attacker']=1;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','blocker','attacker',value=1);self.emit('advance_combat');self.emit('require_card','attacker',prop='attacking',value=1);self.observe('blocker','blocking_count',1)
  elif k=='indestructible_expired':
   self.cast_paid('before',targets=('target',));self.settle();self.move('before','graveyard');self.emit('require_card','target',prop='in_play',value=1);self.observe('target','damage',0);self.done()
  x=3 if c==DRAIN else 2;o=self.oracle[self.name];fee=cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{'+str(x)+'}')))
  if c==DRAIN:fee[0]-=x;fee[1]+=x
  if k=='own_combat':fee[0]+=2
  remain=list(ZERO)
  if k=='black_x_budget':
   remain=[3,0,3,3,3,3];fee=[a+b for a,b in zip(fee,remain)]
  self.fund(0,fee);self.emit('choose_x',player=0,value=x)
  if k=='own_combat':self.emit('choose_dialog',player=0,value=1)
  if k=='indestructible_expired':self.emit('choose_target','target',player=0)
  else:self.emit('choose_player',player=0,value=1)
  self.emit('cast','source',value=1);self.emit('require_card','source',prop='in_hand',value=0);self.move('source','stack');self.stack=1;self.wallet[0]=list(remain)
  self.emit('require_spell_target_count','source',value=1);self.emit('assert_stack',value=1);self.mana('assert_mana',0,self.wallet[0]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.settle();self.move('source','graveyard')
  if k=='indestructible_expired':
   self.observe('target','damage',2);self.emit('require_card','target',prop='in_play',value=1);self.done()
   self.emit('advance_turn');self.emit('untap_step',player=1);self.emit('turn',player=1);self.observe('target','damage',0);self.done()
   self.cast_paid('after',targets=('target',));self.settle();self.move('after','graveyard');self.emit('require_card','target',prop='in_play',value=1);self.done()
   self.cast_paid('last',targets=('target',));self.settle();self.move('last','graveyard');self.move('target','graveyard');self.done();return
  self.life[1]-=x
  if c==DRAIN:self.life[0]+=1 if k=='player_life_cap' else x
  if k=='player_life_cap':
   # The production Angel represents negative life as raw1 minus hidden loss.
   # Keep Oracle logical life at-2; recover4 through a real card before observing.
   self.emit('assert_life',player=0,value=21);self.emit('require_card','angel',prop='in_play',value=1);self.observe('angel','damage',0)
   self.emit('advance_turn');self.emit('untap_step',player=1);self.emit('turn',player=1)
   self.cast_paid('recovery');self.settle();self.move('recovery','graveyard');self.life[1]+=4
  self.done()
  if k=='own_combat':
   self.emit('combat_damage');self.emit('resolve');self.emit('refresh');self.observe('blocker','damage',3);self.observe('attacker','damage',0);self.emit('end_combat');self.done()
class PaymentExpiryMirror(NamedRiderMirror):
 def __init__(self,c,name,mode,owner,rows,oracle):self.original=PaymentExpiryBoard(c,name,mode,0,rows,oracle)
 def run(self):
  super().run()
  if self.original.csvid==GHITU and self.original.mode=='own_combat':self.steps=[s for s in self.steps if s[0]!='choose_dialog']

def Board(c,name,mode,owner,rows,oracle):
 return ((PaymentExpiryMirror if owner else PaymentExpiryBoard)(c,name,mode,owner,rows,oracle) if mode in PAYMENT_EXPIRY_MODES.get(c,()) else _BeforePaymentExpiryBoard(c,name,mode,owner,rows,oracle))
def variants(s):return _before_payment_expiry_variants(s)+[f'{k}_{p}' for k in PAYMENT_EXPIRY_MODES.get(s['csvid'],()) for p in (0,1)]
_payment_expiry_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_payment_expiry_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  k=row['_recipe']['variant'].rsplit('_',1)[0]
  if k not in PAYMENT_EXPIRY_MODES.get(c,()):continue
  clauses={'player_life_cap':'The opponent really pays7 for Platinum Angel. Five real paid Bolts and two Shocks lower20 to1. Black-only Drain Life X3 must gain the caster only1, the pre-damage life cap, while dealing3. The engine Angel stores negative life as hidden loss, so no raw negative-life assertion is made: after actual turn advance a real paid Sacred Nectar gains4, and the opponent must end at2, proving the earlier logical-2 damage state through recovery. Exact caster life21, final positive target life2, all payments and physical receipts are observed.', 'black_x_budget':'Drain Life X3 has exact1 generic and4 black payment plus three spare of each nonblack mana type. It must consume only the1 generic base and4 total black, leaving every spare nonblack pool unchanged. The actual player target takes3 and the caster gains3, with exact pending target, payment and complete state receipts.', 'short_flash':'On the opponent turn, only1 generic and1 red are available: even X0 cannot pay the mandatory2 extra generic flash cost. A source-bound conditional typed X0 intent retires if no prompt is offered; ordinary cast must be denied and the source and all supplied mana retained.', 'own_combat':'Real own attacker/blocker declaration establishes combat on the source controller turn. Ghitu Fire therefore needs the printed2 extra flash fee even though it is the own turn. Actual X2 plus2 surcharge is paid, the opposing player takes2, and later real combat damage is independent. No phase setter creates flash permission.', 'indestructible_expired':'A real paid Murder first proves Darksteel Sentinel indestructible. Burn X2 then damages it without killing it. After actual turn advance, a second real Murder must again fail to destroy the Sentinel, proving indestructibility returned. Real paid Grasp of Darkness then kills it by negative toughness; it must go to its owner grave, not exile, proving the exile mark also expired.', 'player_damage':'An actual paid X2 targets the opposing player, deals2, and reaches the caster grave. It has exactly one pending target, spends exactly2R, leaves all libraries/collateral unchanged and never applies creature-only regeneration/exile/indestructibility effects to a player.'}
  row['_recipe']['covered_clauses']=[clauses[k]];row['_recipe']['untested_components']=['New four-source payment/expiry pilot awaiting actual paired runtime. All370 old BODY/FULL rows are preserved. Helpers, life changes, combat, state-based death and payments are real; no direct damage/life/history/keyword/counter mutation is emitted.']
 return out


_BeforeTargetAuditBoard=Board
_before_target_audit_variants=variants
TARGET_TYPE_CARDS={CLAWS,GHITU,ZENITH,ELECTRO,FURY,METEOR,THUNDER}
class TargetAuditBoard(_CalibratedBoard):
 def build(self):
  c=self.csvid
  if c==CLAWS:self.add('target','Armored Cancrix',1,'battlefield');self.add('ferocious','Rumbling Baloth',0,'battlefield')
  elif c==GHITU:self.add('target','Hill Giant',1,'battlefield')
  elif c in (ELECTRO,FURY,METEOR,THUNDER):self.add('target','Jace Beleren',1,'hand')
  elif c==ROCK:
   self.add('target','Cudgel Troll',1,'battlefield');self.add('blocker','Wall of Stone',0,'battlefield');self.add('response','Murder',1,'hand')
  elif c==INFERNO:self.add('legend','Jace Beleren',0,'hand')
  if c==FURY:self.add('probe','Reach Through Mists',1,'hand')
  for p,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{p}_{i}',n,p,'library')
 def cost(self,r):return cost_from_oracle(self.oracle[self.objects[r]['name']])
 def announce(self,x,choices,expected_targets=None):
  o=self.oracle[self.name];self.fund(0,cost_from_oracle(dict(o,mana_cost=o['mana_cost'].replace('{X}','{'+str(x)+'}'))))
  if self.csvid!=THUNDER:self.emit('choose_x',player=0,value=x)
  for choice in choices:
   if choice=='player':self.emit('choose_player',player=0,value=1)
   elif choice=='done':self.emit('choose_done_target',player=0)
   else:self.emit('choose_target',choice,player=0)
  self.emit('cast','source',value=1);self.emit('require_card','source',prop='in_hand',value=0);self.move('source','stack');self.stack=1;self.wallet[0]=list(ZERO)
  if expected_targets is not None:self.emit('require_spell_target_count','source',value=expected_targets)
  self.emit('assert_stack',value=1);self.mana('assert_mana',0);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed')
 def left_combat(self):
  self.emit('begin_attackers');self.emit('attack','target',value=1);self.tapped['target']=1;self.emit('finish_attackers');self.emit('begin_blockers');self.emit('block','blocker','target',value=1);self.emit('advance_combat');self.emit('require_card','target',prop='attacking',value=1)
  self.announce(2,('target','blocker'),2)
  # Murder and the real Troll regeneration are paid separately in one response.
  self.fund(1,[1,2,0,1,0,0]);self.emit('choose_target','target',player=1);self.emit('cast_response','response',value=1);self.move('response','stack');self.stack=2;self.wallet[1]=[0,0,0,1,0,0]
  self.emit('require_card','response',prop='in_hand',value=0);self.emit('assert_stack',value=2);self.mana('assert_mana',1,self.wallet[1]);self.emit('assert_unused_choices',value=0);self.emit('assert_choices_consumed');self.emit('choose_regeneration','target');self.settle(response=True)
  self.move('response','graveyard');self.move('source','graveyard');self.wallet[1]=list(ZERO);self.tapped['target']=1
  self.emit('require_card','target',prop='in_play',value=1);self.observe('target','attacking',0);self.observe('target','damage',0);self.observe('blocker','damage',1);self.done();self.emit('combat_damage');self.emit('resolve');self.emit('refresh');self.observe('blocker','damage',1);self.observe('target','damage',0);self.emit('end_combat');self.done()
 def run(self):
  c=self.csvid;plane=c in (ELECTRO,FURY,METEOR,THUNDER)
  self.emit('turn',player=1 if plane or c==ROCK else 0);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==ROCK:self.left_combat();return
  if plane or c==INFERNO:
   r='target' if plane else 'legend';self.cast_paid(r);self.settle();ZeroMatrixBoard.enter(self,r);self.emit('assert_counter',r,prop='loyalty',value=3);self.done()
   if plane:self.emit('advance_turn');self.emit('untap_step',player=0);self.emit('turn',player=0)
  if c==INFERNO:
   self.announce(2,('done',),0);self.settle();self.move('source','graveyard');self.emit('assert_counter','legend',prop='loyalty',value=3);self.done();return
  x=1 if c in (METEOR,THUNDER) else 2
  choices=('player',) if c==ZENITH else ('target','target') if c in (FURY,METEOR) else ('target',)
  self.announce(x,choices,None if c in (FURY,METEOR) else 1);self.settle()
  if c==ZENITH:
   self.move('source','library');self.library[0].append('source');self.ordered[0]=False;self.shuffles[0]+=1;self.life[1]-=2
  else:self.move('source','graveyard')
  if c==CLAWS:self.observe('target','damage',4);self.emit('require_card','target',prop='in_play',value=1);self.observe('ferocious','power',4)
  elif c==GHITU:self.observe('target','damage',2)
  elif plane:
   damage=1 if c==THUNDER else 2;self.emit('assert_counter','target',prop='loyalty',value=3-damage);self.observe('target','tapped',0)
  self.done()
  if c==FURY:
   self.cast_paid('probe');self.settle();self.move('probe','graveyard');self.draw(1,1);self.done()
class TargetAuditMirror(NamedRiderMirror):
 def __init__(self,c,name,mode,owner,rows,oracle):self.original=TargetAuditBoard(c,name,mode,0,rows,oracle)

def Board(c,name,mode,owner,rows,oracle):
 if (mode=='target_type' and c in TARGET_TYPE_CARDS) or (mode=='left_combat' and c==ROCK) or (mode=='zero_targets' and c==INFERNO):return (TargetAuditMirror if owner else TargetAuditBoard)(c,name,mode,owner,rows,oracle)
 return _BeforeTargetAuditBoard(c,name,mode,owner,rows,oracle)
def variants(s):
 c=s['csvid'];return _before_target_audit_variants(s)+([f'target_type_{p}' for p in (0,1)] if c in TARGET_TYPE_CARDS else [f'left_combat_{p}' for p in (0,1)] if c==ROCK else [])
_target_audit_expand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_target_audit_expand(name,c,d,s,selected,rows,oracle)
 for row in out:
  k=row['_recipe']['variant'].rsplit('_',1)[0]
  if k=='target_type' and c in TARGET_TYPE_CARDS:
   row['_recipe']['covered_clauses']=['An independent positive for the printed target type: ferocious Claws deals4 to a surviving Cancrix; own-main Ghitu deals2 to a creature; Zenith deals2 to a player and actually shuffles; Electro/Fury/Meteor/Thunder damage a real paid opposing Jace. Meteor logicalX1 pays both X symbols and deals2; Thunder logicalX1 deals1. Fury must neither tap the noncreature planeswalker nor silence its controller; a real paid Instant/draw probe follows. Exact costs, loyalty, life, physical zones and complete choices are observed.']
  elif k=='left_combat' and c==ROCK:
   row['_recipe']['covered_clauses']=['Real attacker/blocker declaration precedes X2 Rock Slide assigning one point each. Actual opposing Murder plus real paid G regeneration keeps the Troll alive but removes it from combat. It is no longer a legal Rock Slide target, so it receives0 damage; the still-legal blocker receives only its assigned1. No direct combat-state mutation, death, damage, synthetic shield or stateful target probe is emitted.']
  elif k=='zero_targets' and c==INFERNO:
   row['_recipe']['covered_clauses']=['A real paid legendary planeswalker enables the legendary sorcery. Fully paid logical X2 Inferno chooses zero recipients through the ordinary done-target transport: up to three includes zero. The pending spell must have0 targets and resolve with no damage, unchanged loyalty3/life20 and the source in its owner grave. Any unoffered-input error is held for transport review and can never become Known.']
  else:continue
  row['_recipe']['untested_components']=['New target/combat/count audit awaiting actual runtime. All384 original BODY/FULL rows are preserved. Fatal admission guards stop unexecuted tails; no native internal result is substituted for Oracle expectations.']
 return out

ACTIVE_CSVIDS=frozenset({11584, 18433, 65, 68, 13640, 5004, 15759, 2771, 12887, 16538, 19611, 1764, 15204, 14246, 7786, 3248, 2032, 11515, 10301})
CONTROLS={c:v for c,v in CONTROLS.items() if c in ACTIVE_CSVIDS}
