"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='derived_and_limited_mana_creature_rules';PREFIX='DerivedAndLimitedManaCreatureRulesRecipe';SEED=10369
PROFILE=Path(__file__).parent/'data/derived_and_limited_mana_creature_rules_wave9_profiles.json'
IDS={549:'artifact_mana_value_black',9366:'three_untapped_controlled_elves',9744:'own_permanent_colors',17400:'own_dinosaur_size_and_anycolor',9594:'hybrid_filter_three_perturn',1778:'white_filter_four_main_survives',1806:'black_filter_four_main_survives',2656:'defender_counter_cost_once_perturn'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole resource mana source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in ('condition','count_changed') for p in (0,1)]

def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole resource mana matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned resource mana source/witness '+n)

























class Board(Ledger):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.root_counters=0;self.add('own','Grizzly Bears',p,'battlefield');self.add('foe','Goblin Piker',q,'battlefield')
  if c==549:self.add('fuel','Mind Stone' if k=='condition' else 'Thran Dynamo',p,'battlefield');self.add('foreign_artifact','Spellbook',q,'battlefield')
  if c==9366:
   for i in range(2):self.add(f'elf{i}','Elvish Mystic',p,'hand' if k=='count_changed' else 'battlefield')
   self.add('foreign_elf','Elvish Mystic',q,'battlefield')
  if c==9744:
   for i,n in enumerate(('Seal of Doom','Seal of Fire','Seal of Removal','Seal of Cleansing')):self.add(f'color{i}',n,q if k=='count_changed' and i>1 else p,'battlefield')
   self.add('colorless','Spellbook',p,'battlefield')
  if c==17400:self.add('dino','Colossal Dreadmaw',p if k=='condition' else q,'battlefield')
  if c==2656 and k=='count_changed':self.add('spender','Elvish Mystic',p,'hand');self.add('spender2','Llanowar Elves',p,'hand')
  if c==9594 and k=='count_changed' and p==1:self.add('limit_probe','Dark Ritual',p,'hand')
  if c==9594 and k=='condition' and p==1:self.add('limit_spender','Festering Goblin',p,'hand');self.add('limit_positive','Dark Ritual',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def cost(self,r):
  if r=='source' and self.csvid==9594:fee=list(ZERO);fee[1 if self.mode=='condition' else 4]=1;return fee
  o=self.oracle[self.objects[r]['name']];return list(ZERO) if o.get('mana_cost') in ('','{0}') else cost_from_oracle(o)
 def stats(self,r):
  o=self.oracle[self.objects[r]['name']];a,b=int(o['power']),int(o['toughness'])
  if r=='source' and self.csvid==17400 and self.mode=='condition':a+=2;b+=2
  if r=='source' and self.csvid==2656:b-=self.root_counters
  return a,b
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   self.emit('require_card',r,prop='in_play',value=1);self.observe(r,'tapped',self.tapped[r]);d=self.oracle[o['name']]
   if 'Creature' in d['type_line']:self.observe(r,'power',self.stats(r)[0]);self.observe(r,'toughness',self.stats(r)[1]);self.observe(r,'damage',0)
  if self.csvid==9594 and self.objects['source']['zone']=='battlefield':self.observe('source','color',18)
 def enter(self,r):
  self.move(r,'battlefield');self.tapped[r]=0;n=self.objects[r]['name'];p=self.objects[r]['player'];count=sum(o['name']==n and o['player']==p and o['zone']=='battlefield' for o in self.objects.values());self.emit('bind_permanent_copy' if count>1 else 'bind_permanent',r,player=p,value=self.rows[n]['csvid'],index=count-1 if count>1 else -1);self.emit('require_card',r,prop='in_play',value=1)
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def spend_green(self,r):
  p=self.owner;self.emit('cast',r,value=1);self.move(r,'stack');self.wallet[p][3]-=1;self.emit('assert_stack',value=1);self.emit('assert_choices_consumed');self.settle();self.enter(r);self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.enter('source');self.done()
  if c in (549,9744,17400):self.next_turn();self.next_turn()
  if c==9366 and k=='count_changed':
   for r in ('elf0','elf1'):self.cast_paid(r);self.settle();self.enter(r);self.done()
  if c in (9594,1778,1806):
   count=(3 if c==9594 else 4) if k=='count_changed' else 1;self.fund(p,[count,0,0,0,0,0])
   for i in range(count):
    if c==9594:self.emit('choose_color',player=p,value=1 if k=='condition' else 4)
    self.emit('activate','source',value=1);self.wallet[p][0]-=1;self.wallet[p][(1 if k=='condition' else 4) if c==9594 else 5 if c==1778 else 1]+=1;self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done()
   if c==9594 and k=='count_changed' and p==1:self.emit('cast','limit_probe',value=0);self.observe('limit_probe','in_hand',1);self.done()
   if c==9594 and k=='condition' and p==1:
    self.emit('cast','limit_spender',value=1);self.move('limit_spender','stack');self.wallet[p][1]-=1;self.emit('assert_stack',value=1);self.settle();self.enter('limit_spender');self.done();self.fund(p,[1,0,0,0,0,0]);self.emit('cast','limit_positive',value=1);self.wallet[p]=list(ZERO);self.move('limit_positive','stack');self.emit('assert_stack',value=1);self.state();self.settle();self.move('limit_positive','graveyard');self.wallet[p][1]=3;self.done()
   return
  if c==549 and p==0:self.emit('choose_target','fuel',player=p)
  if c==9366:
   for r in ('source','elf0','elf1'):self.emit('choose_target',r,player=p)
  if c==17400:self.emit('choose_color',player=p,value=4 if k=='condition' else 2)
  self.emit('activate','source',value=1)
  if c==549:self.move('fuel','graveyard');self.wallet[p][1]=2 if k=='condition' else 4;self.tapped['source']=1
  elif c==9366:
   self.wallet[p][3]=3
   for r in ('source','elf0','elf1'):self.tapped[r]=1
  elif c==9744:
   for col in ((1,2,3,4,5) if k=='condition' else (1,3,4)):self.wallet[p][col]=1
   self.tapped['source']=1
  elif c==17400:self.wallet[p][4 if k=='condition' else 2]=1;self.tapped['source']=1
  else:self.wallet[p][3]=1;self.root_counters+=1
  self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done()
  if c==2656 and k=='count_changed':
   self.emit('activate','source',value=0);self.done();self.spend_green('spender');self.emit('cleanup');self.done();self.next_turn();self.next_turn();self.emit('activate','source',value=1);self.wallet[p][3]=1;self.root_counters+=1;self.emit('assert_stack',value=0);self.done();self.spend_green('spender2');self.emit('begin_attackers');self.emit('attack','source',value=0);self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.done()

def operations(raw):
 for s in raw:
  if s[0]=='choose_activation_mode':yield dict(op=s[0],ref=s[1],player=s[4],mode_label=s[3],fallback_color=s[8],allow_auto_nonmana=bool(s[5]))
  elif s[0]=='require_activation_mode':yield dict(op=s[0],value=s[5])
  elif s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Real source casting and physical P/T/life/library/mana/cost receipts. Multi-Elf fresh costs, owned color-derived output, Dinosaur conditional body, artifact mana value output, both hybrid payments, limited repeated conversions, once-perturn counter cost and actual Defender denial.'],untested_components=['Full batch069 expansion obligations before enrollment. Farrelite and Initiates four conversions retain the source during MAIN; actual next-end-step sacrifice remains required in full expansion. No synthetic counters, cost, types or history.'])))
 return out



_LimitExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_LimitExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if c==9594 and row['_recipe']['variant']=='count_changed_0':row['_recipe']['untested_components']=['Pilot three actual funded conversions; human fourth-denial transport remains a full-matrix obligation. No unscripted fee or color selection is accepted as a bug.']
  if c==9594 and row['_recipe']['variant']=='count_changed_1':row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['After three actual conversions the sole pool is RRR. A real Dark Ritual cast requiring B must fail: only a forbidden fourth conversion could supply its B. Exact printed limit preserves the spell in hand, RRR and zero stack. This actual cast is not a preliminary availability probe and prescribes no arbitrary AI palette.'];row['_recipe']['untested_components']=['All broader source, limit/reset, costs, colors, controller and lifecycle matrix obligations remain before enrollment. A direct fourth activation with an unoffered color picker is excluded.']
 return out

_PositiveLimitExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_PositiveLimitExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if c==9594 and row['_recipe']['variant']=='condition_1':row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Positive payment control: first real conversion produces B, spent on actual Festering Goblin. Then only prepared C1 remains. While still within the three-use limit, the actual mana ability must fund a real Dark Ritual B cast; its resolved output is BBB. This contrasts the same fixed-black spell denial after three conversions, without prescribing AI palette or using preliminary availability.'];row['_recipe']['untested_components']=['Full matrix obligations and exact current-turn limit remain before enrollment; no fake payment or generated mana erasure.']
 return out

_DerivedPilotBoard=Board
_DerivedPilotExpand=expand
from copy import deepcopy
from activated_mana_resource_cost_and_filter_rules_recipes import ResourceMatrix as ManaMatrixBase
COLORS={'B':1,'U':2,'G':3,'R':4,'W':5};TAP_SOURCES={549,9744,17400};FILTERS={1778,1806,9594};PRIESTS={1778,1806}
COMMON=('paid','source_countered','source_bounced','source_replayed','source_destroyed','source_exiled','counter_layer','pump_expiry','humility','humility_restore','lignify','lignify_restore','fresh','mature','offturn','tapped','spend','repeat_denied','ability_counter_denied','suppression','damping','heartstone','control','control_return','recolor','scoped_activation_control','attack','defend')
MATRIX_MODES={c:COMMON for c in IDS}
MATRIX_MODES[549]+=('zero_mana_value','one_mana_value','large_mana_value','artifact_creature_cost','indestructible_cost','discount_cost','empty_cost','foreign_cost','nonmatching_cost','type_added','protected_cost','repeat','repeat_spend','other_controlled_cost','cost_tapped')
MATRIX_MODES[9366]+=('empty_cost','two_elves','foreign_cost','nonmatching_cost','type_removed','type_added','other_three_cost','other_three_fresh','source_tapped_other','cost_tapped','protected_cost','repeat','repeat_spend','repeat_untap_cost')
MATRIX_MODES[9744]+=('single_color','all_five_colors','multiple_same_color','colorless_land','multicolor','foreign_only_colors','token_colors','color_added','color_expiry','colorless_lens','colorless_lens_restore','pending_add','pending_remove','colored_creature_removed','planeswalker_color','repeat','repeat_spend')
MATRIX_MODES[17400]+=('dino_absent','dino_foreign','dino_added','dino_removed','dino_multiple','changeling','type_removed','type_restore','pending_add','pending_remove','black','blue','green','red','white','unboosted_attack','unboosted_defend','repeat','repeat_spend')
MATRIX_MODES[9594]+=('payment_other','black','red','short_input','colored_generic','limit_third_scoped','limit_fourth_scoped','control_limit_scoped','turn_reset','own_and_opponent_reset','repeated_spend','limit_replayed')
for c in FILTERS:MATRIX_MODES[c]+=('same_color_input',)
for c in PRIESTS:MATRIX_MODES[c]+=('three_end_step','fourth_end_step','fifth_end_step','sixth_end_step','offturn_fourth','split_three_turns','fourth_humility','fourth_lignify','fourth_lignify_restore','fourth_blinked','source_gone_after_fourth','fourth_controlled','short_input','colored_generic','repeat_spend')
MATRIX_MODES[2656]+=('second_denied','offturn_reset','own_and_opponent_reset','fifth_counter_death','boosted_sixth_counter_death','indestructible_fifth','root_counters_bounced','counter_then_lignify','counter_then_humility','root_defender_lost','root_defender_restored','root_defender_pumped','protected_cost')
def seats(c,k):return (0,) if c==549 and k=='discount_cost' else (0,1)
def variants(s):
 c=s['csvid'];return [f'{k}_{p}' for k in ('condition','count_changed',*MATRIX_MODES[c]) for p in ((0,1) if k in ('condition','count_changed') else seats(c,k))]
GENERIC_SPENDERS={1:'Sol Ring',2:'Mind Stone',3:'Darksteel Ingot',4:'Thran Dynamo',5:'Gilded Lotus',6:'Obsianus Golem',7:'Myr Enforcer'}

class DerivedMatrix(ManaMatrixBase):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.matrix_init();self.uses=0;self.root_counters=0;self.scheduled=False;self.fresh_source=True;self.lignified=False;self.auras={};self.land_types={};self.removed_types=set();self.added_artifacts=set();self.temp_pumps={};self.colorless_world=False
  actor=q if k.startswith('control') and k!='control_limit_scoped' else p;self.add('own','Grizzly Bears',actor,'battlefield');self.add('foe','Horned Turtle',1-actor,'battlefield')
  if c==549:
   if k not in ('empty_cost','foreign_cost','nonmatching_cost'):
    name='Spellbook' if k=='zero_mana_value' else 'Sol Ring' if k=='one_mana_value' else 'Thran Dynamo' if k=='large_mana_value' else 'Myr Enforcer' if k in ('artifact_creature_cost','discount_cost','protected_cost') else 'Darksteel Myr' if k=='indestructible_cost' else 'Goblin Piker' if k=='type_added' else 'Mind Stone'
    self.add('fuel',name,q if k=='other_controlled_cost' else actor,'hand' if k=='discount_cost' else 'battlefield')
   self.add('foreign_artifact','Spellbook',1-actor,'battlefield')
   if k=='nonmatching_cost':self.add('fuel','Goblin Piker',actor,'battlefield')
   if k=='discount_cost':self.add('affinity0','Spellbook',actor,'battlefield');self.add('affinity1','Darksteel Relic',actor,'battlefield')
   if k in ('repeat','repeat_spend'):self.add('fuel2','Mind Stone',actor,'hand')
   if k=='other_controlled_cost':self.add('theft_cost','Confiscate',p,'hand')
  if c==9366:
   count=0 if k in ('empty_cost','foreign_cost','nonmatching_cost') else 1 if k in ('two_elves','type_added') else 2
   self.elves=['source']
   for i in range(count):r=f'elf{i}';self.add(r,'Elvish Mystic',actor,'hand' if k=='other_three_fresh' else 'battlefield');self.elves.append(r)
   if k in ('other_three_cost','other_three_fresh','source_tapped_other'):self.add('elf2','Elvish Warrior' if k=='other_three_fresh' else 'Llanowar Elves',actor,'hand' if k=='other_three_fresh' else 'battlefield');self.elves=['elf0','elf1','elf2']
   if k in ('repeat','repeat_spend'):
    for i,name in enumerate(('Llanowar Elves','Fyndhorn Elves','Boreal Druid'),2):self.add(f'elf{i}',name,actor,'battlefield')
   self.add('foreign_elf','Elvish Mystic',1-actor,'battlefield')
   if k=='foreign_cost':self.add('foreign_elf2','Llanowar Elves',1-actor,'battlefield')
   if k=='nonmatching_cost':self.add('nonelf','Goblin Piker',actor,'battlefield')
   if k=='type_added':self.elves=['source','elf0','own']
   if k=='repeat_untap_cost':self.add('arms','Vitalize',actor,'hand')
  if c==9744:
   self.add('colorless','Spellbook',actor,'battlefield')
   small=k in ('single_color','colorless_land','multicolor','foreign_only_colors','token_colors','color_added','color_expiry','pending_add','pending_remove','colored_creature_removed','planeswalker_color')
   if not small:
    for i,n in enumerate(('Seal of Doom','Seal of Removal','Seal of Fire','Seal of Cleansing')):self.add(f'color{i}',n,actor,'battlefield')
   if k=='multiple_same_color':self.add('duplicate','Seal of Doom',actor,'battlefield')
   if k=='colorless_land':self.add('colored_producer','Taiga',actor,'battlefield')
   if k in ('multicolor','pending_remove','colored_creature_removed'):self.add('multicolor','Woolly Thoctar',actor,'battlefield')
   if k=='foreign_only_colors':
    for i,n in enumerate(('Seal of Doom','Seal of Removal','Seal of Fire','Seal of Cleansing')):self.add(f'foreign_color{i}',n,1-actor,'battlefield')
   if k=='token_colors':self.add('tokens','Raise the Alarm',actor,'hand')
   if k in ('color_added','color_expiry'):self.add('lens','Distorting Lens',q,'battlefield')
   if k in ('colorless_lens','colorless_lens_restore'):self.add('thran_lens','Thran Lens',q,'hand')
   if k=='colorless_lens_restore':self.add('restore_lens','Disenchant',p,'hand')
   if k=='planeswalker_color':self.add('jace','Jace Beleren',p,'hand')
   if k=='recolor':self.drop('own')
   if k=='color_expiry':self.add('spend_green','Giant Growth',p,'hand');self.add('spend_blue','Twiddle',p,'hand')
  if c==17400:
   if k not in ('dino_absent','dino_added','pending_add'):self.add('dino','Amoeboid Changeling' if k=='changeling' else 'Colossal Dreadmaw',q if k in ('dino_foreign','unboosted_attack','unboosted_defend') else actor,'battlefield')
   if k in ('dino_added','pending_add'):self.add('dino','Colossal Dreadmaw',actor,'hand')
   if k=='dino_multiple':self.add('dino2','Colossal Dreadmaw',actor,'battlefield')
  if k in ('pending_add','pending_remove'):
   if k=='pending_add':
    self.add('piper','Elvish Piper',p,'battlefield')
    if c==9744:self.add('multicolor','Woolly Thoctar',p,'hand')
   else:self.add('count_remove','Murder',q,'hand')
  if k in ('dino_removed','colored_creature_removed'):self.add('count_remove','Murder',q,'hand')
  if k in ('type_removed','type_added','type_restore'):self.add('typechanger','Amoeboid Changeling',q,'battlefield') if k!='type_added' or c!=549 else self.add('coating','Liquimetal Coating',q,'battlefield')
  if k in ('tapped','cost_tapped','source_tapped_other'):self.add('tapper','Icy Manipulator',q,'battlefield')
  if k in ('repeat','repeat_spend') and c in (549,9744,17400) or k in ('color_expiry','colorless_lens_restore'):self.add('untapper','Seeker of Skybreak',q,'battlefield')
  if k=='source_countered':self.add('counter','Counterspell',q,'hand')
  if k in ('source_bounced','source_replayed','source_destroyed','source_exiled','root_counters_bounced','limit_replayed','source_gone_after_fourth'):self.add('answer','Murder' if k in ('source_destroyed','source_gone_after_fourth') else 'Swords to Plowshares' if k=='source_exiled' else 'Boomerang',q,'hand')
  if k in ('counter_layer','root_defender_pumped','boosted_sixth_counter_death'):self.add('layer','Burst of Strength',p,'hand')
  if k=='pump_expiry':self.add('layer','Giant Growth',p,'hand')
  if k in ('humility','humility_restore','lignify','lignify_restore','fourth_humility','fourth_lignify','fourth_lignify_restore','counter_then_humility','counter_then_lignify','root_defender_lost','root_defender_restored'):self.add('blank','Humility' if 'humility' in k else 'Lignify',p,'hand')
  if k in ('humility_restore','lignify_restore','fourth_lignify_restore','root_defender_restored'):self.add('restore','Disenchant',p,'hand')
  if k.startswith('control') and k!='control_limit_scoped':self.add('theft','Confiscate',q,'hand');self.add('restore','Disenchant',p,'hand')
  if k=='control_limit_scoped':self.add('ray','Ray of Command',q,'hand')
  if k=='fourth_controlled':self.add('beguiler','Beguiler of Wills',q,'battlefield')
  if k in ('suppression','damping','heartstone'):self.add('modifier',{'suppression':'Suppression Field','damping':'Damping Matrix','heartstone':'Heartstone'}[k],q,'hand')
  if k=='protected_cost':self.add('shield','Spiritual Asylum' if c==9366 else "Alexi's Cloak",p if c==9366 else q,'hand')
  if k=='indestructible_fifth':self.add('indestructible','Indestructibility',p,'hand')
  if k=='fourth_blinked':self.add('blink','Cloudshift',p,'hand')
  if k=='ability_counter_denied':self.add('counter_ability','Squelch',q,'hand')
  if k=='recolor':self.add('lens','Distorting Lens',q,'battlefield')
  if k in ('spend','repeat_spend','repeated_spend','turn_reset','own_and_opponent_reset'):
   self.add('spender',GENERIC_SPENDERS[5 if c==9744 else 6 if c==9366 and k=='repeat_spend' else 2 if c in PRIESTS and k=='repeat_spend' else 3 if c==9594 and k in ('turn_reset','own_and_opponent_reset','repeated_spend') else self.default_total()],actor,'hand')
   if k=='repeat_spend' and c in (9744,17400):self.add('spender2',GENERIC_SPENDERS[5 if c==9744 else 1],actor,'hand')
  if c in PRIESTS and k in ('three_end_step','fourth_end_step','fifth_end_step','sixth_end_step','offturn_fourth','split_three_turns','fourth_humility','fourth_lignify','fourth_lignify_restore','fourth_blinked','source_gone_after_fourth','fourth_controlled'):
   n=3 if k in ('three_end_step','split_three_turns') else 5 if k=='fifth_end_step' else 6 if k=='sixth_end_step' else 4
   if k not in ('fourth_humility','fourth_lignify','fourth_lignify_restore','fourth_blinked'):self.add('end_spender',GENERIC_SPENDERS[n],p,'hand')
   if k=='split_three_turns':self.add('end_spender2',GENERIC_SPENDERS[3],p,'hand')
   if k in ('fourth_lignify','fourth_lignify_restore'):self.add('end_spender',GENERIC_SPENDERS[(1 if c==1778 else 2) if k=='fourth_lignify_restore' else 3],p,'hand')
   if k=='fourth_blinked':self.add('end_spender',GENERIC_SPENDERS[3 if c==1778 else 4],p,'hand')
  if c==2656 and k in ('fifth_counter_death','boosted_sixth_counter_death','indestructible_fifth','offturn_reset','own_and_opponent_reset','root_counters_bounced','counter_then_lignify','counter_then_humility'):
   for i in range(6 if k=='boosted_sixth_counter_death' else 5 if k in ('fifth_counter_death','indestructible_fifth') else 3 if k=='own_and_opponent_reset' else 2 if k=='offturn_reset' else 1):self.add(f'growth{i}','Giant Growth',p,'hand')
  if k=='own_and_opponent_reset' and c==9594:self.add('burn','Lightning Bolt',p,'hand')
  if c in FILTERS and k=='repeat_denied':self.add('depletion_spender','Elite Vanguard' if c==1778 else 'Festering Goblin' if c==1806 else 'Raging Goblin',p,'hand')
  if c in PRIESTS and k=='offturn_fourth':
   self.drop('end_spender')
   for i in range(2):self.add(f'end_instant{i}','Disenchant' if c==1778 else 'Doom Blade',p,'hand')
   if c==1778:
    for i in range(2):self.add(f'offturn_target{i}','Spellbook',q,'battlefield')
   else:self.add('offturn_target1','Ornithopter',q,'battlefield')
  if c==1806 and k=='fourth_humility':self.add('end_spender','Mind Stone',p,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def default_total(self):return 2 if self.csvid==549 else 3 if self.csvid==9366 else 5 if self.csvid==9744 else 1
 def cost(self,r):
  if r=='source' and self.csvid==9594:v=list(ZERO);v[4 if self.mode in ('payment_other','limit_replayed') else 1]=1;return v
  if r=='fuel' and self.mode=='discount_cost':return [5,0,0,0,0,0]
  o=self.oracle[self.objects[r]['name']];return list(ZERO) if o.get('mana_cost') in ('','{0}') else cost_from_oracle(o)
 def current_colors(self,r):
  if self.colorless_world:return set()
  if r in self.color_overrides:return self.color_overrides[r]
  if r in self.token_meta:return {x for x,col in COLORS.items() if self.token_meta[r]['color']&(1<<col)}
  return set(self.oracle[self.objects[r]['name']]['colors'])
 def stats(self,r='source'):
  o=self.oracle[self.objects[r]['name']];a,b=(self.token_meta[r]['power'],self.token_meta[r]['toughness']) if r in self.token_meta else (int(o['power']),int(o['toughness']))
  if self.humility:a=b=1
  elif r=='source' and self.lignified:a,b=0,4
  if r=='source':
   if self.csvid==17400 and not self.humility and not self.lignified and self.has_dinosaur():a+=2;b+=2
   a+=self.counter_bonus+self.pump_bonus;b+=self.counter_bonus+self.pump_bonus-self.root_counters
  a+=self.temp_pumps.get(r,0);b+=self.temp_pumps.get(r,0);return a,b
 def has_dinosaur(self):return any(o['zone']=='battlefield' and o['player']==self.objects['source']['player'] and self.subtype(r,'Dinosaur') for r,o in self.objects.items())
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p);self.emit('assert_zone',player=p,zone=1,value=sum(o['zone']=='battlefield' and o['player']==p for o in self.objects.values()))
  for r,o in self.objects.items():
   if o['zone']!='battlefield':continue
   vals={'tapped':self.tapped[r],'color':sum(1<<COLORS[x] for x in self.current_colors(r))}
   if r in self.token_meta or 'Creature' in self.oracle[o['name']]['type_line']:vals.update(zip(('power','toughness'),self.stats(r)));vals['damage']=self.damage.get(r,0)
   if r=='source':vals['plus1_counters']=self.counter_bonus
   for prop,v in vals.items():
    if r=='source' and not self.valid_ref:self.emit('assert_matching_permanents',player=o['player'],index=self.csvid,prop=prop,value=v)
    else:self.emit('require_card',r,prop='in_play',value=1);self.observe(r,prop,v)
 def sba(self):
  if self.objects['source']['zone']=='battlefield' and self.stats()[1]<=0:self.move('source','graveyard')
 def phase_model(self):
  if self.scheduled and self.objects['source']['zone']=='battlefield' and self.objects['source']['player']==self.owner:self.move('source','graveyard')
  self.scheduled=False;self.uses=0;self.temp_pumps.clear();self.color_overrides.clear();self.type_overrides.clear();self.removed_types.clear();self.added_artifacts.clear();super().cleanup_model();self.sba()
 def end_real(self):self.emit('cleanup');self.emit('refresh');self.phase_model();self.done()
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)];self.emit('advance_turn');self.phase_model();self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  if self.objects['source']['zone']=='battlefield' and self.current==self.objects['source']['player']:self.fresh_source=False
  self.done()
 def base_fee(self):return [1,0,0,0,0,0] if self.csvid in FILTERS else list(ZERO)
 def activation_fee(self):return self.base_fee()
 def output(self,cost=None):
  c,k=self.csvid,self.mode;v=list(ZERO);p=self.objects['source']['player']
  if c==549:v[1]=int(self.oracle[self.objects[cost or 'fuel']['name']]['cmc'])
  elif c==9366:v[3]=3
  elif c==9744:
   for col in {col for r,o in self.objects.items() if o['zone']=='battlefield' and o['player']==p for col in self.current_colors(r)}:v[COLORS[col]]=1
  else:v[5 if c==1778 else 1 if c==1806 else {'black':1,'blue':2,'green':3,'red':4,'white':5}.get(k,4) if c in (9594,17400) else 3]=1
  return v
 def selected_cost(self):return 'fuel'
 def allowed(self,cost=None):
  c=self.csvid
  if self.objects['source']['zone']!='battlefield' or self.humility or self.lignified:return False
  if c in TAP_SOURCES and (self.fresh_source or self.tapped['source']):return False
  if c==549:
   r=cost or 'fuel'
   if r not in self.objects:return False
   o=self.objects[r];return o['zone']=='battlefield' and o['player']==self.objects['source']['player'] and ('Artifact' in self.oracle[o['name']]['type_line'] or r in self.added_artifacts)
  if c==9366:return all(r in self.objects and self.objects[r]['zone']=='battlefield' and self.objects[r]['player']==self.objects['source']['player'] and self.subtype(r,'Elf') and not self.tapped[r] for r in self.elves) and len(self.elves)==3
  if c==9594:return self.uses<3
  if c==2656:return self.uses<1
  return True
 def activation(self,*,existing=False,cost=None,produced=None,expected=None,force_choices=False):
  c,k,p=self.csvid,self.mode,self.objects['source']['player'];fee=self.base_fee();pool=fee.copy()
  if k=='suppression':pool[0]+=2
  if k=='colored_generic':pool[0]=0;pool[2]=1
  if k=='same_color_input':pool=self.output()
  if k=='short_input':pool=list(ZERO)
  if not existing:self.fund(p,pool)
  ok=self.allowed(cost) if expected is None else expected
  if k=='short_input':ok=False
  out=produced or (self.output(cost) if ok or force_choices else list(ZERO));after,clicks=self.pay_from_pool(p,fee) if ok or force_choices else (self.wallet[p].copy(),[])
  if ok or force_choices:
   for col in clicks:self.emit('choose_mana',player=p,color=col)
   if c==549 and p==0:self.emit('choose_target',cost or 'fuel',player=p)
   if c==9366:
    for r in self.elves:self.emit('choose_target',r,player=p)
   if c in (9594,17400):self.emit('choose_color',player=p,value=next(i for i,n in enumerate(out) if n))
  finish_bridge=ok and (c==549 and sum(out)==0 or c==1778 and k=='same_color_input')
  if finish_bridge:self.emit('assert_stack',value=0)
  self.emit('activate','source',value=int(ok))
  if ok:
   self.wallet[p]=[a+b for a,b in zip(after,out)];self.uses+=1
   if c in TAP_SOURCES:self.tapped['source']=1
   if c==549:self.move(cost or 'fuel','graveyard')
   if c==9366:
    for r in self.elves:self.tapped[r]=1
   if c==2656:self.root_counters+=1;self.sba()
   if c in PRIESTS and self.uses>=4:self.scheduled=True
  if finish_bridge:self.emit('resolve');self.emit('refresh')
  self.emit('assert_stack',value=0);return ok
 def produce(self,**kw):ok=self.activation(**kw);self.emit('assert_choices_consumed');self.done();return ok
 def scoped_activation(self,*,expected=True,produced=None,positive=False):
  # One fork only. Every action/cost/output expectation is checked BEFORE restore.
  # No subsequent game action uses rolled-back history; final receipts only.
  names=('objects','owners','wallet','tapped','damage','uses','root_counters','scheduled','auras','counter_bonus','pump_bonus','color_overrides','type_overrides','removed_types','added_artifacts','temp_pumps','library','ordered','shuffles','shuffle_known','valid_ref','fresh_source')
  saved={n:deepcopy(getattr(self,n)) for n in names};self.emit('capture');self.activation(existing=True,expected=expected,force_choices=True,produced=produced);self.state()
  if positive:self.emit('assert_choices_consumed')
  self.emit('restore')
  for n,v in saved.items():setattr(self,n,v)
  self.done()
 def cash_spell(self,r,*,targets=(),player_target=None,pump=None,dialog=None,topup_colors=False,kill=None,blink=None,tap=None,untap_all=False,player_damage=None):
  p=self.objects[r]['player'];fee=self.cost(r)
  if topup_colors:
   v=self.wallet[p].copy()
   for col in range(1,6):v[col]+=max(0,fee[col]-v[col])
   v[0]+=max(0,sum(fee)-sum(v));self.fund(p,v)
  after,clicks=self.pay_from_pool(p,fee)
  for col in clicks:self.emit('choose_mana',player=p,color=col)
  if player_target is not None:self.emit('choose_player',player=p,value=player_target)
  for t in targets:self.emit('choose_target',t,player=p)
  self.emit('cast',r,value=1);self.move(r,'stack');self.wallet[p]=after;self.emit('assert_stack',value=1)
  if dialog is not None:self.emit('choose_dialog',player=p,value=dialog)
  self.settle();self.move(r,'graveyard')
  if kill:
   self.move(kill,'graveyard')
   if kill=='blank':self.humility=False;self.lignified=False
  if blink:
   self.move(blink,'exile');self.move(blink,'battlefield');self.tapped[blink]=0;self.emit('bind_permanent',blink,player=self.objects[blink]['player'],value=self.rows[self.objects[blink]['name']]['csvid'],index=-1)
   if blink=='source':self.uses=0;self.scheduled=False;self.fresh_source=True;self.counter_bonus=0;self.root_counters=0
  if tap:self.tapped[tap]=1
  if untap_all:
   for ref,obj in self.objects.items():
    if obj['zone']=='battlefield' and obj['player']==p and (ref in self.token_meta or 'Creature' in self.oracle[obj['name']]['type_line']):self.tapped[ref]=0
  if player_damage:self.life[player_damage[0]]-=player_damage[1]
  if pump:self.temp_pumps[pump]=self.temp_pumps.get(pump,0)+3
  self.done()
 def spell_permanent(self,r,targets=()):self.cast_paid(r,targets=targets);self.settle();self.enter(r);self.done()
 def change_control(self,r='theft'):
  q=self.objects[r]['player'];self.cast_paid(r,targets=('source',));self.settle()
  if r=='theft':self.enter(r);self.auras[r]='source'
  else:self.move(r,'graveyard');self.tapped['source']=0
  self.objects['source']['player']=q;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=self.csvid,index=-1);self.valid_ref=True;self.fresh_source=True
 def blank(self):
  self.cast_paid('blank',targets=('source',) if self.objects['blank']['name']=='Lignify' else ());self.settle();self.enter('blank')
  if self.objects['blank']['name']=='Lignify':self.lignified=True;self.auras['blank']='source'
  else:self.humility=True
  self.sba();self.done()
 def restore_blank(self):self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.lignified=False;self.done()
 def source_entry(self):self.enter('source');self.fresh_source=True;self.done()
 def limit_branch(self):
  k,p=self.mode,self.owner;n=2 if k=='limit_third_scoped' else 3;self.fund(p,[n,0,0,0,0,0])
  for _ in range(n):self.produce(existing=True,produced=[0,0,0,0,1,0])
  if k=='control_limit_scoped':self.change_control('ray')
  actor=self.objects['source']['player'];v=self.wallet[actor].copy();v[0]+=1;self.fund(actor,v);self.scoped_activation(expected=n==2,produced=[0,1,0,0,0,0],positive=n==2)
 def priest_end(self):
  c,k,p=self.csvid,self.mode,self.owner;n=3 if k in ('three_end_step','split_three_turns') else 5 if k=='fifth_end_step' else 6 if k=='sixth_end_step' else 4
  if k=='offturn_fourth':self.next_turn()
  if k=='fourth_controlled':self.next_turn();self.next_turn()
  self.fund(p,[n,0,0,0,0,0])
  for _ in range(n):self.produce(existing=True)
  if k=='fourth_humility':
   self.cash_spell_permanent('blank',topup_colors=True);self.humility=True;self.done()
   if c==1806:self.cash_cast('end_spender')
  elif k in ('fourth_lignify','fourth_lignify_restore'):
   self.cash_spell_permanent('blank',targets=('source',),topup_colors=True);self.lignified=True;self.auras['blank']='source';self.done()
   if k=='fourth_lignify_restore':self.cash_spell('restore',targets=('blank',),topup_colors=True,kill='blank')
   self.cash_cast('end_spender')
  elif k=='fourth_blinked':
   self.cash_spell('blink',targets=('source',),topup_colors=True,blink='source');self.cash_cast('end_spender')
  elif k=='offturn_fourth':
   for i in range(2):
    target=f'offturn_target{i}' if c==1778 or i else 'foe';self.cash_spell(f'end_instant{i}',targets=(target,),kill=target)
  else:self.cash_cast('end_spender')
  if k=='source_gone_after_fourth':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.done()
  if k=='fourth_controlled':
   q=self.objects['beguiler']['player'];self.emit('choose_target','source',player=q);self.emit('activate','beguiler',value=1);self.tapped['beguiler']=1;self.emit('assert_stack',value=1);self.settle();self.objects['source']['player']=q;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=c,index=-1);self.valid_ref=True;self.fresh_source=True
  if k=='split_three_turns':
   self.next_turn();self.next_turn();self.fund(p,[3,0,0,0,0,0])
   for _ in range(3):self.produce(existing=True)
   self.cash_cast('end_spender2')
  self.end_real()
 def cash_spell_permanent(self,r,*,targets=(),topup_colors=False):
  p=self.objects[r]['player'];fee=self.cost(r)
  if topup_colors:
   v=self.wallet[p].copy()
   for col in range(1,6):v[col]+=max(0,fee[col]-v[col])
   v[0]+=max(0,sum(fee)-sum(v));self.fund(p,v)
  after,clicks=self.pay_from_pool(p,fee)
  for col in clicks:self.emit('choose_mana',player=p,color=col)
  for t in targets:self.emit('choose_target',t,player=p)
  self.emit('cast',r,value=1);self.move(r,'stack');self.wallet[p]=after;self.emit('assert_stack',value=1);self.settle();self.enter(r)
 def root_cycle(self):
  k,p=self.mode,self.owner;n=6 if k=='boosted_sixth_counter_death' else 5 if k in ('fifth_counter_death','indestructible_fifth') else 3 if k=='own_and_opponent_reset' else 2 if k=='offturn_reset' else 1
  if k=='indestructible_fifth':self.spell_permanent('indestructible',('source',));self.auras['indestructible']='source'
  for i in range(n):
   if i:self.next_turn()
   self.produce();self.cash_spell(f'growth{i}',targets=('own',),pump='own')
   if self.objects['source']['zone']=='battlefield':self.produce(existing=True,expected=False)
  if k=='root_counters_bounced':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.root_counters=0;self.emit('bind_hand','source',player=p,value=self.csvid,index=-1);self.cast_paid('source');self.settle();self.uses=0;self.source_entry();self.produce()
  if k in ('counter_then_lignify','counter_then_humility'):self.blank()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source')
  if k=='source_countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();return
  if k in ('pending_add','pending_remove'):
   r='dino' if c==17400 else 'multicolor'
   if k=='pending_remove':self.cast_paid('count_remove',response=True,targets=(r,));self.settle(response=True);self.move('count_remove','graveyard');self.move(r,'graveyard');self.source_entry()
   else:
    self.fund(p,[0,0,0,1,0,0]);self.emit('choose_zone_card',player=p,value=self.rows[self.objects[r]['name']]['csvid']);self.emit('activate_response','piper',value=1);self.wallet[p]=list(ZERO);self.tapped['piper']=1;self.emit('assert_stack',value=2);self.settle(response=True);self.enter(r);self.source_entry()
  else:self.settle();self.source_entry()
  if k in ('paid','payment_other'):return
  if k in ('source_bounced','source_replayed','source_destroyed','source_exiled'):
   power=max(0,self.stats()[0]);self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard')
   if k=='source_exiled':self.life[p]+=power
   self.move('source','graveyard' if k=='source_destroyed' else 'exile' if k=='source_exiled' else 'hand');self.done()
   if k=='source_replayed':self.emit('bind_hand','source',player=p,value=c,index=-1);self.cast_paid('source');self.settle();self.uses=0;self.source_entry()
   return
  if k in ('counter_layer','root_defender_pumped','boosted_sixth_counter_death','pump_expiry'):
   self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
   if k=='pump_expiry':self.pump_bonus=3
   else:self.counter_bonus=1
   self.done()
   if k=='pump_expiry':self.end_real();return
  if c in PRIESTS and k in ('three_end_step','fourth_end_step','fifth_end_step','sixth_end_step','offturn_fourth','split_three_turns','fourth_humility','fourth_lignify','fourth_lignify_restore','fourth_blinked','source_gone_after_fourth','fourth_controlled'):self.priest_end();return
  if c==9594 and k in ('limit_third_scoped','limit_fourth_scoped','control_limit_scoped'):self.limit_branch();return
  if k in ('humility','humility_restore','lignify','lignify_restore'):
   if c in TAP_SOURCES:self.next_turn();self.next_turn()
   self.blank();self.produce()
   if not k.endswith('restore'):return
   self.restore_blank()
  if k in ('root_defender_lost','root_defender_restored'):
   self.blank()
   if k=='root_defender_restored':self.restore_blank()
  if k.startswith('control') and k!='control_limit_scoped':
   self.next_turn();self.change_control()
   if k=='control_return':
    self.next_turn();self.cast_paid('restore',targets=('theft',));self.settle();self.move('restore','graveyard');self.move('theft','graveyard');self.objects['source']['player']=p;self.emit('bind_permanent','source',player=p,value=c,index=-1);self.done();return
  if k not in ('fresh','other_three_fresh'):self.next_turn();self.next_turn()
  if k=='offturn':self.next_turn()
  if c==2656 and k in ('fifth_counter_death','boosted_sixth_counter_death','indestructible_fifth','offturn_reset','own_and_opponent_reset','root_counters_bounced','counter_then_lignify','counter_then_humility'):self.root_cycle();return
  if k in ('attack','defend','unboosted_attack','unboosted_defend','root_defender_lost','root_defender_restored','root_defender_pumped'):
   defend=k in ('defend','unboosted_defend')
   if c==2656 and not defend and not self.lignified:
    self.emit('begin_attackers');self.emit('attack','source',value=0);self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.done()
   else:self.combat(defend=defend,mature=False)
   return
  if k in ('suppression','damping','heartstone'):
   if self.current!=q:self.next_turn()
   self.spell_permanent('modifier')
  if k in ('recolor','color_added','color_expiry'):
   r='colorless' if k!='recolor' else 'source';self.emit('choose_target',r,player=q);self.emit('activate','lens',value=1);self.tapped['lens']=1;self.emit('choose_color',player=q,value=2);self.settle();self.color_overrides[r]={'U'};self.done()
  if k in ('colorless_lens','colorless_lens_restore'):
   if self.current!=q:self.next_turn()
   self.cast_paid('thran_lens');self.settle();self.enter('thran_lens');self.colorless_world=True;self.done()
  if k=='planeswalker_color':self.spell_permanent('jace');self.emit('assert_counter','jace',prop='loyalty',value=3)
  if k=='token_colors':self.cast_paid('tokens');self.settle();self.move('tokens','graveyard');self.token('Soldier',2,1,1,32);self.done()
  if k=='other_three_fresh':
   for r in ('elf0','elf1','elf2'):self.cast_paid(r);self.settle();self.enter(r);self.done()
  if k=='discount_cost':self.cast_paid('fuel');self.settle();self.enter('fuel');self.done()
  if k in ('dino_added',):self.spell_permanent('dino')
  if k in ('dino_removed','colored_creature_removed'):
   r='dino' if c==17400 else 'multicolor';self.cast_paid('count_remove',targets=(r,));self.settle();self.move('count_remove','graveyard');self.move(r,'graveyard');self.done()
  if k in ('type_removed','type_added','type_restore'):
   if c==549:self.emit('choose_target','fuel',player=q);self.emit('activate','coating',value=1);self.tapped['coating']=1;self.settle();self.added_artifacts.add('fuel');self.done()
   else:
    r='dino' if c==17400 else 'own' if k=='type_added' else 'source';self.emit('choose_target',r,player=q);self.emit('choose_dialog',player=q,value=0 if k=='type_added' else 1);self.emit('activate','typechanger',value=1);self.tapped['typechanger']=1;self.settle();self.type_overrides[r]={'ALL'} if k=='type_added' else set();self.done()
    if k=='type_restore':self.next_turn()
  if k=='other_controlled_cost':self.cast_paid('theft_cost',targets=('fuel',));self.settle();self.enter('theft_cost');self.auras['theft_cost']='fuel';self.objects['fuel']['player']=p;self.emit('bind_permanent','fuel',player=p,value=self.rows[self.objects['fuel']['name']]['csvid'],index=-1);self.done()
  if k=='protected_cost':
   r='fuel' if c==549 else 'source'
   self.cast_paid('shield',targets=() if c==9366 else (r,));self.settle();self.enter('shield')
   if c!=9366:self.auras['shield']=r
   self.done()
  if 'tapper' in self.objects:self.tap_real('elf0' if c==9366 and k=='cost_tapped' else 'fuel' if c==549 and k=='cost_tapped' else 'source')
  if k in ('suppression','damping','scoped_activation_control'):
   fee=self.base_fee();fee[0]+=2 if k=='suppression' else 0;self.fund(self.objects['source']['player'],fee);self.scoped_activation(positive=k=='scoped_activation_control');return
  if k in ('repeated_spend','turn_reset','own_and_opponent_reset') and c==9594:
   self.fund(p,[3,0,0,0,0,0])
   for _ in range(3):self.produce(existing=True)
   self.cash_cast('spender')
   if k=='repeated_spend':return
   self.next_turn();self.produce()
   if k=='own_and_opponent_reset':self.cash_spell('burn',player_target=q,player_damage=(q,3));self.next_turn();self.produce(produced=[0,1,0,0,0,0])
   return
  if k=='limit_replayed':
   self.fund(p,[3,0,0,0,0,0])
   for _ in range(3):self.produce(existing=True)
   self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.emit('bind_hand','source',player=p,value=c,index=-1)
   # Use the existing red pool for the printed hybrid replay, with no ambiguous payment.
   self.emit('cast','source',value=1);self.wallet[p][4]-=1;self.move('source','stack');self.settle();self.uses=0;self.source_entry();self.produce(existing=True);return
  if c==9744 and k in ('colorless_lens','colorless_lens_restore') and p==1:
   # AI explicitly refuses zero-output activations. Keep zero-action rules on human0.
   self.done()
  elif not self.produce():return
  if k=='spend':self.cash_cast('spender')
  if k=='ability_counter_denied':self.fund(q,self.cost('counter_ability'));self.emit('cast','counter_ability',value=0);self.done()
  if k in ('repeat_denied','second_denied'):
   if c in FILTERS:self.cash_cast('depletion_spender')
   # Fixed receipts only: at these actual states no legal output choice is offered.
   self.produce(existing=True,expected=False);return
  if k in ('repeat','repeat_spend'):
   if c==549:self.cash_cast('fuel2');self.untap_real();self.produce(existing=True,cost='fuel2')
   elif c==9366:self.elves=['elf2','elf3','elf4'];self.produce(existing=True)
   elif c in (9744,17400):
    if k=='repeat_spend':self.cash_cast('spender')
    self.untap_real();self.produce(existing=True)
   else:
    v=self.wallet[p].copy();v[0]+=1;self.fund(p,v);self.produce(existing=True)
   if k=='repeat_spend':self.cash_cast('spender2' if c in (9744,17400) else 'spender')
  if k=='repeat_untap_cost':
   self.cash_spell('arms',untap_all=True);self.produce(existing=True)
  if k=='colorless_lens_restore':self.cast_paid('restore_lens',targets=('thran_lens',));self.settle();self.move('restore_lens','graveyard');self.move('thran_lens','graveyard');self.colorless_world=False;self.done();self.untap_real();self.produce(existing=True)
  if k=='color_expiry':self.cash_spell('spend_green',targets=('own',),pump='own');self.cash_spell('spend_blue',targets=('colorless',),dialog=0,tap='colorless');self.next_turn();self.untap_real();self.produce(existing=True)

def Board(c,name,mode,owner,rows,oracle):return DerivedMatrix(c,name,mode,owner,rows,oracle) if mode in MATRIX_MODES[c] else _DerivedPilotBoard(c,name,mode,owner,rows,oracle)
_DerivedOperations=operations
def operations(raw):
 for s in raw:
  if s[0]=='activate_response':yield dict(op=s[0],ref=s[1],value=s[5])
  else:yield from _DerivedOperations([s])
def expand(name,c,d,s,selected,rows,oracle):
 out=_DerivedPilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:row['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Whole source identity, real typed and colored inputs/output/resource costs, actual spending/repeat/controller/types/colors/tokens/lifecycle/layers/turn boundaries and modifiers. Priest end-step sacrifice remains scheduled after losing source abilities, but a blink creates a new object. Root counter costs are permanent and may kill the source while still producing mana. Bounded snapshot forks assert every action and effect BEFORE restore, use no later game action from restored history, and calibrate required choices with positive controls.'];row['_recipe']['untested_components']=['All32 qualified pilot003 BODY/FULL rows retained. Only card/interaction witnesses present in the pinned Oracle and implemented registry are used. Arbitrary multiplayer excluded; all concrete reproduced bugs must have exact paired original and isolated signatures.']
 return out
