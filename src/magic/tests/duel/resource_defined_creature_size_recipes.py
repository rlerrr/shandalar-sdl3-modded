"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='resource_defined_creature_size';PREFIX='ResourceDefinedCreatureSizeRecipe';SEED=9049
PROFILE=Path(__file__).parent/'data/resource_defined_creature_size_wave9_profiles.json'
IDS={6475:'other_own_creature_mv',11890:'own_creature_graves',5502:'all_enchantment_graves',5521:'all_instant_graves'}
MODES=('size_control',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole conditional mana source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in MODES for p in (0,1)]
def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole conditional mana matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned conditional mana source/witness '+n)





class Board(Ledger):
 def build(self):
  p,q,c=self.owner,self.foe,self.csvid
  if c==6475:
   for r,n,seat in (('small','Grizzly Bears',p),('large','Hill Giant',p),('noncreature','Spellbook',p),('foreign','Maelstrom Archangel',q)):self.add(r,n,seat,'battlefield')
  elif c==11890:
   for r,n,seat in (('grave0','Grizzly Bears',p),('grave1','Hill Giant',p),('foreign','Darksteel Myr',q),('wrong_type','Shock',p)):self.add(r,n,seat,'graveyard')
  elif c==5502:
   for r,n,seat in (('grave0','Fervor',p),('grave1','Suppression Field',q),('wrong_type0','Grizzly Bears',p),('wrong_type1','Shock',q)):self.add(r,n,seat,'graveyard')
  else:
   for r,n,seat in (('grave0','Shock',p),('grave1','Giant Growth',q),('wrong_type0','Divination',p),('wrong_type1','Hill Giant',q)):self.add(r,n,seat,'graveyard')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def expected_size(self):
  c=self.csvid
  if c==6475:return sum(int(self.oracle[o['name']]['cmc']) for r,o in self.objects.items() if r!='source' and o['player']==self.owner and o['zone']=='battlefield' and 'Creature' in self.oracle[o['name']]['type_line'])
  kind='Creature' if c==11890 else 'Enchantment' if c==5502 else 'Instant'
  return sum(o['zone']=='graveyard' and (c!=11890 or o['player']==self.owner) and kind in self.oracle[o['name']]['type_line'] for o in self.objects.values())
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   for stat in ('power','toughness'):self.observe('source',stat,self.expected_size())
 def run(self):
  p=self.owner;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle();self.move('source','battlefield');self.tapped['source']=0;self.emit('bind_permanent','source',player=p,value=self.csvid,index=-1);self.emit('require_card','source',prop='in_play',value=1);self.observe('source','tapped',0);self.observe('source','sick',1);self.done()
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
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=['Transport pilot only: actual paid source cast and real surviving entry, with exact printed mana spent. Ancient Ooze independently sums MV2+4 of OTHER own creatures, excluding its own7, foreign5 creature and own noncreature artifact. Wurm counts only two own creature cards in actual graveyard fixtures, excluding a foreign creature and own Instant. Cantivore counts two enchantments across both graveyards, excluding Creature/Instant cards. Cognivore counts two Instants across both graveyards, excluding Sorcery/Creature cards. Independent expected values come only from pinned Oracle card types/MVs and physical resource zones, never runtime P/T. Full life, pools, physical owner zones, ordered libraries, source sickness/tap state and both characteristic P/T are observed.'],untested_components=['Whole matrices required before enrollment: zero/one/many and changing resource counts/ownership/types, paid resource additions/removal/return/exile, source lifecycle, counters/pump layering and characteristic zero-toughness death. Cantivore vigilance and Cognivore flying require actual combat controls. No type/MV/history/output setter, fake action or arbitrary AI preference is Known.'])))
 return out


_SizePilotBoard=Board
EXTRA={6475:'resource_removed',11890:'grave_exiled',5502:'vigilance_attack',5521:'flying_attack'}
def variants(s):return [f'{k}_{p}' for k in MODES+(EXTRA[s['csvid']],) for p in (0,1)]
class CompoundBoard(_SizePilotBoard):
 def build(self):
  super().build();c=self.csvid
  if c==6475:self.add('answer','Murder',self.owner,'hand')
  if c==11890:self.add('crypt',"Tormod's Crypt",self.foe,'battlefield')
  if c==5521:self.add('blocker','Grizzly Bears',self.foe,'battlefield')
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.done()
 def run(self):
  super().run();p,q,c=self.owner,self.foe,self.csvid
  if c==6475:
   self.cast_paid('answer',targets=('small',));self.settle();self.move('answer','graveyard');self.move('small','graveyard');self.done();return
  if c==11890:
   self.emit('choose_player',player=q,value=p);self.emit('activate','crypt',value=1);self.move('crypt','graveyard');self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed');self.settle()
   for r,o in list(self.objects.items()):
    if o['zone']=='graveyard' and o['player']==p:self.move(r,'exile')
   # The Wurm dies AFTER the exile and becomes the new own grave creature.
   self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0);self.done();return
  self.next_turn();self.next_turn();self.observe('source','sick',0);self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=0 if c==5502 else 1;self.emit('finish_attackers');self.settle();self.observe('source','tapped',self.tapped['source']);self.emit('begin_blockers')
  if c==5521:self.emit('block','blocker',other='source',value=0)
  self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.life[q]-=2;self.observe('source','tapped',self.tapped['source']);self.done()

def Board(c,name,mode,owner,rows,oracle):return (_SizePilotBoard if mode=='size_control' else CompoundBoard)(c,name,mode,owner,rows,oracle)
_SizePilotExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_SizePilotExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if not row['_recipe']['variant'].startswith('size_control_'):
   row['_recipe']['covered_clauses']=['Transport compound pilot only, after the original real paid source cast. Ancient Ooze6 really loses its own MV2 Bear through an actual paid Murder and must become4; neither the removed creature nor answer spell in grave counts as an own BF creature. A real opposing Crypt targets Wurm controller and exiles that grave; Wurm becomes0/0, really dies AFTER the exile and itself becomes the new own grave creature. No dead-slot stat lookup follows its fatal in_play0 guard. Cantivore really matures via next-own untap, attacks untapped with vigilance and deals2 combat damage. Cognivore likewise really matures and attacks; a real opposing ground Bear cannot block its flying, and opponent takes2 while Cognivore stays tapped. Printed resource size, combat damage, tap state, life, exact fees/pools, physical owner zones and ordered libraries remain independent.']
   row['_recipe']['untested_components']=['Full four-card size matrices still required: zero/one/many, different owner/card-type/resource changes, source lifecycle, characteristic effects plus real counter/pump layering and broader combat blocks. All original8 pilot BODY/FULL rows remain literal. No manually assigned size/type/MV/death/history flags or arbitrary AI preferences are Known.']
 return out


_OriginalSizeBoard=Board
COMMON=('insufficient_cast','short_generic','countered','bounce_replay','removed','counter_cleanup','pump_expiry','counter_resource_change','pump_resource_change','pending_resource_added','blocked','fresh_attack_denied','control_changed','control_returned','recovery')
RESOURCES=('zero','one','many','foreign_only','wrong_type_only','count_not_mv','resource_added','foreign_added','foreign_removed')
def variants(s):
 c=s['csvid'];modes=MODES+(EXTRA[c],)+COMMON+RESOURCES+(('all_removed','noncreature_mv') if c==6475 else ('both_graves_exiled','own_removed') if c in (5502,5521) else ())
 return [f'{k}_{p}' for k in modes for p in (0,1)]
class MatrixBoard(_SizePilotBoard):
 def build(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;self.counter=0;self.pump=0;self.source_global=False
  if c==6475:
   if k not in ('zero','foreign_only','wrong_type_only'):self.add('small','Shivan Dragon' if k=='count_not_mv' else 'Grizzly Bears',p,'battlefield')
   if k not in ('zero','foreign_only','wrong_type_only','one','all_removed','noncreature_mv'):self.add('large','Ashcoat Bear' if k=='count_not_mv' else 'Hill Giant',p,'battlefield')
   if k=='many':self.add('third','Shivan Dragon',p,'battlefield')
   if k!='zero':self.add('noncreature','Darksteel Forge' if k in ('wrong_type_only','noncreature_mv') else 'Spellbook',p,'battlefield');self.add('foreign','Maelstrom Archangel',q,'battlefield')
  else:
   kind='Creature' if c==11890 else 'Enchantment' if c==5502 else 'Instant';pair=('Grizzly Bears','Hill Giant') if c==11890 else ('Fervor','Suppression Field') if c==5502 else ('Shock','Giant Growth')
   if k=='count_not_mv':pair=('Shivan Dragon','Darksteel Myr') if c==11890 else ('Omniscience','Suppression Field') if c==5502 else ('Inspiration','Counterspell')
   if k not in ('zero','wrong_type_only'):
    self.add('grave0',pair[0],q if k=='foreign_only' else p,'graveyard')
    if k!='one':self.add('grave1',pair[1],q if c!=11890 or k=='foreign_only' else p,'graveyard')
    if k=='many':self.add('third','Shivan Dragon' if c==11890 else 'Control Magic' if c==5502 else 'Inspiration',p,'graveyard')
   if k!='zero':
    if c==11890:self.add('foreign','Darksteel Myr',q,'graveyard');self.add('wrong_type','Shock',p,'graveyard')
    else:self.add('wrong_type0','Grizzly Bears' if c==5502 else 'Divination',p,'graveyard');self.add('wrong_type1','Shock' if c==5502 else 'Hill Giant',q,'graveyard')
  if k in ('resource_added','foreign_added'):
   caster=q if k=='foreign_added' else p;self.add('addition','Shivan Dragon' if c==6475 else 'Grizzly Bears' if c==11890 else 'Suppression Field' if c==5502 else 'Shock',caster,'hand')
   if c in (11890,5502):self.add('answer','Murder' if c==11890 else 'Disenchant',1-caster,'hand')
  if k=='pending_resource_added':self.add('addition','Ashcoat Bear' if c==6475 else 'Shock',p,'hand')
  if k in ('foreign_removed','all_removed','counter_resource_change','pump_resource_change') and c==6475:self.add('answer','Murder',q,'hand')
  if k in ('foreign_removed','own_removed','counter_resource_change','pump_resource_change') and c!=6475:self.add('crypt',"Tormod's Crypt",q,'battlefield')
  if k=='both_graves_exiled':self.add('crypt0',"Tormod's Crypt",p,'battlefield');self.add('crypt1',"Tormod's Crypt",q,'battlefield')
  if k in ('counter_cleanup','counter_resource_change'):self.add('layer','Burst of Strength',p,'hand')
  if k in ('pump_expiry','pump_resource_change'):self.add('layer','Giant Growth',p,'hand')
  if k=='bounce_replay':self.add('answer','Boomerang',q,'hand')
  if k=='removed':self.add('answer','Murder',q,'hand')
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k=='blocked':self.add('blocker','Furnace Whelp',q,'battlefield')
  if k in ('control_changed','control_returned'):self.add('answer','Control Magic',q,'hand')
  if k=='control_returned':self.add('restore','Disenchant',p,'hand')
  if k=='recovery':
   self.add('answer','Regrowth',p,'hand')
   if c==6475:self.add('recover','Hedron Crawler',p,'graveyard')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def expected_size(self):
  c=self.csvid;controller=self.objects['source']['player']
  if c==6475:return sum(int(self.oracle[o['name']]['cmc']) for r,o in self.objects.items() if r!='source' and o['player']==controller and o['zone']=='battlefield' and 'Creature' in self.oracle[o['name']]['type_line'])
  kind='Creature' if c==11890 else 'Enchantment' if c==5502 else 'Instant'
  return sum(o['zone']=='graveyard' and (c!=11890 or o['player']==controller) and kind in self.oracle[o['name']]['type_line'] for o in self.objects.values())
 def total(self):return self.expected_size()+self.counter+self.pump
 def state(self):
  self.receipts(self.wallet)
  for p in (0,1):self.assert_top(p)
  if self.objects['source']['zone']=='battlefield':
   for prop,value in (('power',self.total()),('toughness',self.total()),('tapped',self.tapped['source']),('plus1_counters',self.counter)):
    if self.source_global:self.emit('assert_matching_permanents',player=self.objects['source']['player'],prop=prop,index=self.csvid,value=value)
    else:self.observe('source',prop,value)
 def opening(self):
  self.current=self.owner;self.emit('turn',player=self.current);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
 def death_check(self):
  if self.objects['source']['zone']=='battlefield' and self.total()<=0:self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
  elif self.objects['source']['zone']=='battlefield' and not self.source_global:self.emit('require_card','source',prop='in_play',value=1)
 def enter_source(self):
  self.move('source','battlefield');self.tapped['source']=0;self.counter=0;self.pump=0;self.death_check()
  if self.objects['source']['zone']=='battlefield':self.emit('bind_permanent','source',player=self.objects['source']['player'],value=self.csvid,index=-1);self.observe('source','sick',1)
  self.done()
 def cast_source(self):self.cast_paid('source');self.settle();self.enter_source()
 def next_turn(self):
  assert self.wallet==[list(ZERO),list(ZERO)]
  self.emit('advance_turn');self.current=1-self.current;self.pump=0;self.emit('untap_step',player=self.current);self.emit('turn',player=self.current)
  for r,o in self.objects.items():
   if o['zone']=='battlefield' and o['player']==self.current:self.tapped[r]=0
  self.death_check();self.done()
 def crypt(self,r,target):
  caster=self.objects[r]['player'];self.emit('choose_player',player=caster,value=target);self.emit('activate',r,value=1);self.move(r,'graveyard');self.emit('assert_stack',value=1);self.state();self.emit('assert_choices_consumed');self.settle()
  for ref,o in list(self.objects.items()):
   if o['zone']=='graveyard' and o['player']==target:self.move(ref,'exile')
  self.death_check();self.done()
 def remove_resource(self,foreign=False):
  if self.csvid==6475:
   r='foreign' if foreign else 'small';self.cast_paid('answer',targets=(r,));self.settle();self.move('answer','graveyard');self.move(r,'graveyard');self.death_check();self.done()
  else:self.crypt('crypt',self.foe if foreign else self.owner)
 def add_resource(self):
  p,c=self.owner,self.csvid;caster=self.objects['addition']['player']
  if caster!=p:self.next_turn()
  self.cast_paid('addition',player_target=1-caster if c==5521 else None);self.settle()
  if c==5521:self.move('addition','graveyard');self.life[1-caster]-=2
  else:self.move('addition','battlefield');self.tapped['addition']=0;self.emit('bind_permanent','addition',player=caster,value=self.rows[self.objects['addition']['name']]['csvid'],index=-1)
  self.done()
  if c in (11890,5502):self.cast_paid('answer',targets=('addition',));self.settle();self.move('addition','graveyard');self.move('answer','graveyard');self.done()
 def layer(self):
  self.cast_paid('layer',targets=('source',));self.settle();self.move('layer','graveyard')
  if self.objects['layer']['name']=='Burst of Strength':self.counter+=1;self.tapped['source']=0
  else:self.pump+=3
  self.done()
 def combat(self):
  self.next_turn();self.next_turn();self.observe('source','sick',0);self.emit('begin_attackers');self.emit('attack','source',value=1);self.tapped['source']=0 if self.csvid==5502 else 1;self.emit('finish_attackers');self.settle();self.done();self.emit('begin_blockers');self.emit('block','blocker',other='source',value=1);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.move('blocker','graveyard')
  if self.total()<=2:self.move('source','graveyard');self.emit('require_card','source',prop='in_play',value=0)
  else:self.observe('source','damage',2)
  self.done()
 def control(self):
  self.next_turn();self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','battlefield');self.tapped['answer']=0;self.objects['source']['player']=self.foe;self.source_global=True;self.done()
  if self.mode=='control_returned':self.cast_paid('restore',targets=('answer',));self.settle();self.move('restore','graveyard');self.move('answer','graveyard');self.objects['source']['player']=self.owner;self.done()
 def recover(self):
  r='recover' if self.csvid==6475 else 'grave0';self.emit('choose_zone_card',player=self.owner,value=self.rows[self.objects[r]['name']]['csvid']);self.cast_paid('answer');self.settle();self.move('answer','graveyard');self.move(r,'hand');self.done()
 def run(self):
  p,q,c,k=self.owner,self.foe,self.csvid,self.mode;self.opening()
  if k in ('insufficient_cast','short_generic'):
   self.wallet[p]=self.cost('source');self.wallet[p][0 if k=='short_generic' else next(i for i in range(1,6) if self.wallet[p][i])]-=1;self.fund(p,self.wallet[p]);self.emit('cast','source',value=0);self.emit('require_card','source',prop='in_hand',value=1);self.done();return
  if k=='countered':self.cast_paid('source');self.cast_paid('counter',response=True);self.settle(response=True);self.move('source','graveyard');self.move('counter','graveyard');self.done();return
  if k=='pending_resource_added':
   self.cast_paid('source');self.cast_paid('addition',response=True,player_target=q if c!=6475 else None);self.settle(response=True)
   if c==6475:self.move('addition','battlefield');self.tapped['addition']=0
   else:self.move('addition','graveyard');self.life[q]-=2
   self.enter_source();return
  self.cast_source()
  if self.objects['source']['zone']!='battlefield':return
  if k in ('one','many','foreign_only','count_not_mv','noncreature_mv'):return
  if k in ('resource_added','foreign_added'):self.add_resource();return
  if k in ('foreign_removed','all_removed','own_removed'):self.remove_resource(foreign=k=='foreign_removed');return
  if k=='both_graves_exiled':self.crypt('crypt0',p);self.crypt('crypt1',q);return
  if k in ('counter_cleanup','pump_expiry','counter_resource_change','pump_resource_change'):
   self.layer()
   if k.endswith('resource_change'):self.remove_resource();return
   self.emit('cleanup');self.emit('refresh');self.pump=0;self.death_check();self.done();return
  if k=='removed':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.done();return
  if k=='bounce_replay':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand');self.emit('bind_hand','source',player=p,value=c,index=-1);self.done();self.cast_source();return
  if k=='fresh_attack_denied':self.emit('begin_attackers');self.emit('attack','source',value=0);self.emit('finish_attackers');self.done();return
  if k=='blocked':self.combat();return
  if k in ('control_changed','control_returned'):self.control();return
  if k=='recovery':self.recover();return

def Board(c,name,mode,owner,rows,oracle):return _OriginalSizeBoard(c,name,mode,owner,rows,oracle) if mode in MODES+(EXTRA[c],) else MatrixBoard(c,name,mode,owner,rows,oracle)
_SizeMatrixExpand=expand
def expand(name,c,d,s,selected,rows,oracle):
 out=_SizeMatrixExpand(name,c,d,s,selected,rows,oracle)
 for row in out:
  if row['_recipe']['variant'].rsplit('_',1)[0] not in MODES+(EXTRA[c],):
   row['_recipe']['covered_clauses']=['Whole pinned characteristic size and printed combat keywords. Actual paid source casts, missing generic/colored costs, countering, zero-resource state-based death, source removal/bounce/replay, fresh attack denial and mature flying blocks/vigilance. Zero/one/many and foreign/wrong-type/MV contrasts; Ooze excludes itself and other owners/noncreatures, Wurm only current-controller creature graves, Cantivore/Cognivore both graves with exact printed types. Real added creatures/enchantments/Instants, real removal/exile/recovery, changed controller and Aura destruction, actual Flash/Instant responses before source entry. Correct independent counter and temporary pump layers apply after the characteristic value; real resource changes while buffed, actual cleanup expiry/counter persistence, and zero-toughness death after both graveyards empty. All answer spells affect their proper graveyard types when they actually arrive. Exact fees, pools, life, source counters/P/T/tap state, physical owner zones and ordered libraries. No characteristic/type/MV/history setter or output-derived expectation.']
   row['_recipe']['untested_components']=['Two same-name nonlegendary sources, arbitrary type/owner exchanges, CDA values outside the bounded tested resources, replacement effects and multiplayer remain later work. Control changes use global matched-permanent observations plus exact physical zone counts, avoiding an invalid pre-transfer reference. No H, unoffered input or autonomous AI preference is Known. All16 original BODY/FULL rows remain literal.']
 return out
