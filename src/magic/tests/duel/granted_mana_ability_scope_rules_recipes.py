"""Whole pinned characteristic creature size rules."""
from pathlib import Path
from functools import lru_cache
import json
from death_counter_trigger_recipes import exact
from instant_sorcery_copy_effects_recipes import _EarlyBoard as Ledger
from upkeep_mandatory_payments_recipes import ZERO,ZONES
from modal_selected_effect_sets_recipes import operations as inherited_operations
from recipes import cost_from_oracle
FAMILY='granted_mana_ability_scope_rules';PREFIX='GrantedManaAbilityScopeRulesRecipe';SEED=10370
PROFILE=Path(__file__).parent/'data/granted_mana_ability_scope_rules_wave9_profiles.json'
IDS={8484:'all_slivers_sacrifice_bb',8559:'all_slivers_tap_any',13311:'own_sliver_creatures_tap_any',3725:'own_creatures_tap_g',7076:'own_lands_tap_any',7364:'other_own_snakes_and_own_shamans',4727:'entry_sacrifice_all_own_lands_and_tap_two',3862:'own_current_lands_sacrifice_b_until_eot'}
MODES=('condition',)
@lru_cache(maxsize=1)
def profiles():return json.loads(PROFILE.read_bytes())
def parameters(o,c):return dict(csvid=c,printed_cost=o['mana_cost'],whole_clauses=o['oracle_text'].splitlines(),effect=IDS[c],printed_keywords=o['keywords'])
def classify(o,c):
 p=profiles()['sources'].get((o or {}).get('name'))
 if c not in IDS or not p or p['registry']['csvid']!=c or not exact(p['oracle'],o) or o.get('layout')!='normal':raise ValueError('Exact whole resource mana source required')
 return parameters(o,c)
def variants(s):return [f'{k}_{p}' for k in ('own','foreign') for p in (0,1)]

def spec(d,o):
 p=profiles()['sources'].get((o or {}).get('name'));s=classify(o,p['registry']['csvid']) if p else None
 if not s or d.get('family')!=FAMILY or d.get('version')!=2 or not exact(d.get('params'),s) or d.get('oracle_text')!=o['oracle_text'] or d.get('variants')!=variants(s):raise ValueError('Exact whole resource mana matrix required')
 return dict(s,family=FAMILY)
def validate_witnesses(oracle,rows):
 for group in ('sources','witnesses'):
  for n,p in profiles()[group].items():
   if not exact(p,dict(oracle=oracle.get(n),registry=rows.get(n))):raise ValueError('Changed pinned resource mana source/witness '+n)

























from derived_and_limited_mana_creature_rules_recipes import DerivedMatrix as GrantBase

class Board(GrantBase):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.matrix_init();self.uses=0;self.root_counters=0;self.scheduled=False;self.fresh_source=True;self.lignified=False;self.auras={};self.land_types={};self.removed_types=set();self.added_artifacts=set();self.temp_pumps={};self.colorless_world=False;self.native_carrier=False
  actor=p if k=='own' else q;self.actor=actor
  if c in (8484,8559,13311):
   if c!=8484 or k=='foreign':self.add('subject','Sliver Construct',actor,'battlefield')
  elif c in (7076,4727,3862):self.add('subject','Plains',actor,'hand' if c==4727 and k=='own' else 'battlefield')
  else:self.add('subject','Elvish Piper' if c==7364 else 'Grizzly Bears',actor,'battlefield')
  if c==7364:self.add('own_snake','River Boa',p,'battlefield');self.add('foreign_snake','River Boa',q,'battlefield')
  if c==4727:self.add('entry_land','Island',p,'battlefield')
  if k=='foreign' or c in (3862,8484,8559):self.add('payment','Mind Stone' if c==8484 else 'Elvish Warrior' if c==7364 else 'Grizzly Bears' if c==3725 else 'Dark Ritual' if c==3862 else 'Raging Goblin',actor,'hand')
  for seat,names in ((0,('Island','Plains','Swamp')),(1,('Forest','Mountain','Island'))):
   for i,n in enumerate(names):self.add(f'deck{seat}_{i}',n,seat,'library')
 def stats(self,r='source'):
  o=self.oracle[self.objects[r]['name']];a,b=int(o['power']),int(o['toughness'])
  if self.csvid==7364 and self.objects['source']['zone']=='battlefield' and r=='own_snake':b+=1
  return a,b
 def state(self):
  start=len(self.steps);super().state()
  if self.native_carrier:
   for i in range(start,len(self.steps)):
    s=list(self.steps[i])
    if s[0]=='assert_zone' and s[4]==self.owner and s[6]==1:s[5]+=1;self.steps[i]=tuple(s)
   self.emit('assert_zone_multiplicity',player=self.owner,zone=1,index=3863,value=1)
 def phase_model(self):
  self.scheduled=False;self.uses=0;self.temp_pumps.clear();self.color_overrides.clear();self.type_overrides.clear();self.removed_types.clear();self.added_artifacts.clear();self.cleanup_model()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done();self.cast_paid('source');self.settle()
  if c==3862:self.move('source','graveyard');self.native_carrier=True;self.emit('bind_permanent','native_carrier',player=p,value=3863,index=-1)
  else:
   if c==4727:self.move('entry_land','graveyard')
   self.enter('source')
  self.done()
  if c!=3862:self.next_turn();self.next_turn()
  if c==4727 and k=='own':self.emit('play_land','subject',value=1);self.enter('subject');self.done()
  if k=='foreign' or c==3862:
   allowed=c in (8484,8559) or c==3862 and k=='own';actor=self.actor
   # Both actor turns are legal MAIN phases for the actual creature/artifact casts.
   self.emit('turn',player=actor);self.current=actor
   if c==3725:self.fund(actor,[1,0,0,0,0,0])
   if c in (8484,8559) and actor==0:self.emit('choose_mana_source','subject')
   if c==3862 and k=='own' and actor==0:self.emit('choose_mana_source','native_carrier');self.emit('choose_target','subject',player=actor)
   self.emit('cast','payment',value=int(allowed))
   if allowed:
    self.wallet[actor]=list(ZERO);self.move('payment','stack')
    if c in (8484,3862):self.move('subject','graveyard')
    else:self.tapped['subject']=1
    self.emit('assert_stack',value=1);self.state();self.settle()
    if c==3862:self.move('payment','graveyard');self.wallet[actor][1]=3
    else:self.enter('payment')
   self.emit('assert_choices_consumed');self.done();return
  if c==8484:
   if p==0:self.emit('choose_target','source',player=p)
   self.emit('activate','source',value=1);self.move('source','graveyard');self.wallet[p][1]=2
  elif c==7076:self.emit('choose_color',player=p,value=4);self.emit('activate','subject',value=1);self.tapped['subject']=1;self.wallet[p][4]=1
  else:
   self.emit('choose_target','subject',player=p)
   if c in (8559,13311,4727):self.emit('choose_color',player=p,value=4)
   self.emit('activate','source',value=1);self.tapped['subject']=1;self.wallet[p][3 if c in (3725,7364) else 4]=2 if c in (7364,4727) else 1
  self.emit('assert_stack',value=0);self.emit('assert_choices_consumed');self.done()
  if c in (8484,8559):self.cash_cast('payment')

def operations(raw):
 for s in raw:
  if s[0]=='choose_mana_source':yield dict(op=s[0],ref=s[1])
  elif s[0]=='choose_activation_mode':yield dict(op=s[0],ref=s[1],player=s[4],mode_label=s[3],fallback_color=s[8],allow_auto_nonmana=bool(s[5]))
  elif s[0]=='require_activation_mode':yield dict(op=s[0],value=s[5])
  elif s[0]=='assert_counter':yield dict(op=s[0],ref=s[1],counter_kind=s[3],value=s[5])
  else:yield from inherited_operations([s])
def expand(name,c,d,s,selected,rows,oracle):
 validate_witnesses(oracle,rows);names={r['csvid']:n for n,r in rows.items()};zones={v:k for k,v in ZONES.items()};out=[]
 for v in selected:
  k,p=v.rsplit('_',1);b=Board(c,name,k,int(p),rows,oracle);b.run()
  out.append(dict(name=f'{PREFIX}_{c}_{v}',card=name,fixture='empty_main',seed=SEED,setup=[dict(ref=r,name=names[i],player=p,zone=zones[z],**({'state':['tapped' if f==1 else 'untapped']} if z==1 else {})) for r,p,z,i,f in b.setup],steps=list(operations(b.steps)),_recipe=dict(family=FAMILY,version=2,variant=v,params=d['params'],oracle_text=d['oracle_text'],covered_clauses=d['oracle_text'].splitlines()+['Actual paid source and own/foreign recipient resource costs, output and physical owner/controller/life/library/mana/P-T receipts. Native provider proxy transports the actual recipient action; foreign scope is tested through a complete real spell cast. Overlaid entry sacrifices precede real new land play. Both independent Sachi clauses retain correct ownership and other-only scope.'],untested_components=['Full batch070 expansion required before enrollment; current pilots establish grant transport and own/foreign scope only. No raw availability-only, strategic AI preference or protocol failure Known.'])))
 return out




from copy import deepcopy
_PilotBoard=Board;_PilotExpand=expand
COMMON=('paid','countered','bounced','replayed','destroyed','exiled','source_fresh','recipient_fresh','source_tapped','recipient_tapped','offturn','spend','repeat_denied','repeat_untap','humility','humility_restore','lignify','lignify_restore','recipient_lignify','protected_cost','control','control_return','transport_control','suppression','damping','heartstone','ability_counter','auto_payment','type_added','type_removed','type_restore','provider_type_removed')
ANY={8559,13311,7076,4727};CREATURES={8484,8559,13311,3725,7076,7364}
MATRIX_MODES={c:COMMON for c in IDS if c!=3862}
for c in ANY:MATRIX_MODES[c]+=('black','blue','green','red','white')
MATRIX_MODES[8484]=tuple(k for k in COMMON if k not in ('recipient_lignify','type_added','type_removed','type_restore','provider_type_removed','recipient_fresh','repeat_untap'))+('other_cost','fresh_other_cost','tapped_other_cost','protected_other_cost','type_added_other','repeat_other','auto_payment_other')
MATRIX_MODES[7076]=tuple(k for k in MATRIX_MODES[7076] if k not in ('recipient_lignify','type_added','type_removed','type_restore','provider_type_removed'))
MATRIX_MODES[4727]=tuple(k for k in MATRIX_MODES[4727] if k not in ('lignify','lignify_restore','recipient_lignify','type_added','type_removed','type_restore','provider_type_removed','repeat_untap','recipient_fresh'))+('entry_zero','entry_many','entry_tapped','entry_indestructible','reentry','entry_counter_denied')
MATRIX_MODES[7364]+=('source_itself','snake_only','snake_type_removed','snake_type_restored','snake_type_added','snake_lignify','snake_counter','snake_humility','snake_combat','snake_defend','snake_lord_removed_combat')
MATRIX_MODES[3862]=('paid','countered','direct','tapped_cost','multiple_costs','offturn','expired','land_before','land_after','land_acquired','land_replayed','transport_control','suppression','damping','heartstone','ability_counter')
def seats(c,k):return (0,) if c==8484 and k in ('other_cost','fresh_other_cost','tapped_other_cost','protected_other_cost','type_added_other','repeat_other','auto_payment_other') or c==3862 and k=='multiple_costs' else (0,1)
def variants(s):return [f'{k}_{p}' for k in ('own','foreign',*MATRIX_MODES[s['csvid']]) for p in ((0,1) if k in ('own','foreign') else seats(s['csvid'],k))]

class GrantMatrix(_PilotBoard):
 def build(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.mode='own';_PilotBoard.build(self);self.mode=k;self.blanked=set();self.snake_counter=False;self.recipient='source' if c==8484 else 'subject';self.fresh_recipient=False;self.added_types={};self.snake_counter=False
  if c==8484 and k in ('other_cost','fresh_other_cost','tapped_other_cost','protected_other_cost','type_added_other','repeat_other','auto_payment_other'):
   self.add('subject','Goblin Piker' if k=='type_added_other' else 'Sliver Construct',p,'hand' if k=='fresh_other_cost' else 'battlefield');self.recipient='subject'
  if k in ('type_added','snake_type_added'):
   self.drop('subject');self.add('subject','Goblin Piker',p,'battlefield')
  if k=='snake_only':self.drop('subject');self.add('subject','River Boa',p,'battlefield')
  if k=='recipient_fresh' and c in CREATURES and c!=8484:self.drop('subject');self.add('subject','Elvish Piper' if c==7364 else 'Grizzly Bears' if c==3725 else 'Sliver Construct',p,'hand')
  if k=='recipient_fresh' and c==7076:self.drop('subject');self.add('subject','Plains',p,'hand')
  if k=='control' and c!=8484:
   o=self.objects['subject'];o['player']=q;self.owners['subject']=q
   if c==4727:o['zone']='battlefield'
   self.setup=[(r,q if r=='subject' else s,1 if c==4727 and r=='subject' else z,i,8 if c==4727 and r=='subject' else f) for r,s,z,i,f in self.setup]
  if c not in (8484,8559,3862):self.add('payment','Elvish Warrior' if c==7364 else 'Grizzly Bears' if c==3725 else 'Goblin Piker' if c==4727 else 'Raging Goblin',p,'hand')
  if k=='countered':self.add('counter','Counterspell',q,'hand')
  if k in ('bounced','replayed','destroyed','exiled'):
   n='Boomerang' if k in ('bounced','replayed') else 'Disenchant' if c==4727 and k=='destroyed' else 'Murder' if k=='destroyed' else 'Erase' if c==4727 else 'Swords to Plowshares';self.add('answer',n,q,'hand')
  if c==4727:
   if k=='entry_zero':self.drop('entry_land')
   if k=='entry_many':
    for i,n in enumerate(('Forest','Mountain','Darksteel Citadel')):self.add(f'entry_extra{i}',n,p,'battlefield')
    self.add('foreign_entry','Island',q,'battlefield')
   if k=='entry_indestructible':self.drop('entry_land');self.add('entry_land','Darksteel Citadel',p,'battlefield')
   if k=='entry_tapped':self.tapped['entry_land']=1
   if k in ('replayed','reentry'):self.add('replacement','Forest',p,'hand')
   if k=='reentry':self.add('blink','Flicker',p,'hand')
   if k=='entry_counter_denied':self.add('entry_counter','Disallow',q,'hand')
  if k in ('humility','humility_restore','lignify','lignify_restore','recipient_lignify','snake_lignify','snake_humility'):self.add('blank','Humility' if 'humility' in k else 'Lignify',p,'hand')
  if k in ('humility_restore','lignify_restore'):self.add('restore','Disenchant',p,'hand')
  if k=='snake_counter':self.add('layer','Burst of Strength',p,'hand')
  if k in ('control','control_return'):self.add('theft','Confiscate',q,'hand');self.add('restore_control','Disenchant',p,'hand')
  if k in ('suppression','damping','heartstone'):self.add('modifier',{'suppression':'Suppression Field','damping':'Damping Matrix','heartstone':'Heartstone'}[k],q,'hand')
  if k=='ability_counter':self.add('ability_counter','Squelch',q,'hand')
  if k in ('protected_cost','protected_other_cost'):self.add('shield','Spiritual Asylum' if c in (7076,4727) else "Alexi's Cloak",p if c in (7076,4727) else q,'hand')
  if k in ('source_tapped','recipient_tapped','recipient_fresh','repeat_denied','tapped_other_cost'):
   self.add('tapper','Scepter of Dominance' if c==4727 and k=='source_tapped' else 'Icy Manipulator',q,'battlefield')
   if k in ('recipient_tapped','recipient_fresh','repeat_denied') and c in (8559,13311,3725,7364):self.add('tapper2','Icy Manipulator',q,'battlefield')
  if k=='repeat_untap':self.add('untap','Twiddle',q,'hand')
  if k=='recipient_lignify' and c in (8559,13311,3725,7364) or k=='auto_payment' and c in (8559,13311,3725,7364):self.add('tapper','Icy Manipulator',q,'battlefield')
  if k in ('type_added','type_removed','type_restore','provider_type_removed','snake_type_removed','snake_type_restored','snake_type_added','type_added_other','auto_payment_other'):self.add('typechanger','Amoeboid Changeling',q,'battlefield')
  if k in ('type_removed','type_restore') and c in (8559,13311,3725,7364) or k=='snake_only':
   self.add('tapper','Icy Manipulator',q,'battlefield')
  if k=='repeat_denied':self.add('probe2','Elvish Warrior' if c==7364 else 'Grizzly Bears' if c in (8484,3725) else 'Raging Goblin',p,'hand')
  if k=='repeat_other':self.add('subject2','Sliver Construct',p,'hand');self.add('payment2','Fellwar Stone',p,'hand')
  if k in ('snake_combat','snake_defend','snake_lord_removed_combat'):self.add('combat_peer','Horned Turtle',q,'battlefield')
  if k=='snake_lord_removed_combat':self.add('answer','Murder',q,'hand')
  if c==3862:
   if k=='land_before':self.drop('subject');self.add('subject','Plains',p,'hand')
   if k in ('land_after','land_acquired'):
    self.add('spent_black','Darksteel Myr',p,'hand');self.add('payment2','Dark Ritual',p,'hand');self.add('later_land','Forest' if k=='land_after' else 'Plains',p if k=='land_after' else q,'hand' if k=='land_after' else 'battlefield')
   if k=='land_acquired':self.add('annex','Annex',p,'hand')
   if k=='land_replayed':self.add('bounce_land','Boomerang',q,'hand')
   if k in ('multiple_costs',):self.add('subject2','Forest',p,'battlefield')
   if k=='tapped_cost':self.add('tapper','Icy Manipulator',q,'battlefield')
 def subtype(self,r,t):
  if r in self.blanked:return t=='Treefolk'
  if r in self.type_overrides:return 'ALL' in self.type_overrides[r] or t in self.type_overrides[r]
  return t in self.oracle[self.objects[r]['name']]['type_line'].split('—')[-1].split()
 def provider_active(self):return self.csvid==3862 and self.native_carrier or self.objects['source']['zone']=='battlefield' and not (self.humility and self.csvid in CREATURES or 'source' in self.blanked)
 def stats(self,r='source'):
  o=self.oracle[self.objects[r]['name']];a,b=int(o['power']),int(o['toughness'])
  if self.humility:a=b=1
  if r in self.blanked:a,b=0,4
  if self.csvid==7364 and self.provider_active() and r!='source' and self.objects[r]['player']==self.objects['source']['player'] and self.subtype(r,'Snake'):b+=1
  plus=self.counter_bonus if r=='source' else self.plus.get(r,0);return a+plus,b+plus
 def phase_model(self):
  super().phase_model()
  if self.csvid==3862:self.native_carrier=False
 def state(self):
  super().state()
  for r,v in self.plus.items():
   if self.objects[r]['zone']=='battlefield':self.observe(r,'plus1_counters',v)
 def add_source(self):
  if self.csvid==3862:self.move('source','graveyard');self.native_carrier=True;self.emit('bind_permanent','native_carrier',player=self.owner,value=3863,index=-1)
  else:
   if self.csvid==4727:
    for r,o in list(self.objects.items()):
     if o['zone']=='battlefield' and o['player']==self.objects['source']['player'] and 'Land' in self.oracle[o['name']]['type_line']:self.move(r,'graveyard')
   self.enter('source')
  self.done()
 def grant_output(self):return (1,2) if self.csvid==8484 else (1,1) if self.csvid==3862 else (3,2) if self.csvid==7364 else (3,1) if self.csvid==3725 else ({'black':1,'blue':2,'green':3,'red':4,'white':5}.get(self.mode,4),2 if self.csvid==4727 else 1)
 def grant_allowed(self):
  r=self.recipient;c=self.csvid;o=self.objects[r]
  if not self.provider_active() or o['zone']!='battlefield':return False
  if c not in (8484,8559) and o['player']!=self.objects['source']['player']:return False
  if c in (8484,8559,13311) and not self.subtype(r,'Sliver'):return False
  if c==7364 and not self.subtype(r,'Shaman'):return False
  if c in (7076,4727,3862) and 'Land' not in self.oracle[o['name']]['type_line']:return False
  if c not in (8484,3862) and (self.tapped[r] or self.fresh_recipient):return False
  return r not in self.blanked and not (self.humility and 'Creature' in self.oracle[o['name']]['type_line'])
 def grant_action(self,*,expected=None,force=False):
  c,p,r=self.csvid,self.objects[self.recipient]['player'],self.recipient;ok=self.grant_allowed() if expected is None else expected;col,n=self.grant_output()
  if ok or force:
   if c==7076:self.emit('choose_color',player=p,value=col)
   elif c==3862:
    if p==0:self.emit('choose_target',r,player=p)
   elif c==8484:
    if p==0:self.emit('choose_target',r,player=p)
   else:
    self.emit('choose_target',r,player=p)
    if c in ANY:self.emit('choose_color',player=p,value=col)
  self.emit('activate','subject' if c==7076 else 'native_carrier' if c==3862 else 'source',value=int(ok))
  if ok:
   self.wallet[p][col]+=n
   if c in (8484,3862):self.move(r,'graveyard')
   else:self.tapped[r]=1
  self.emit('assert_stack',value=0);return ok
 def fork_action(self,*,positive=False,expected=None):
  fields=('objects','owners','wallet','tapped','damage','plus','auras','library','ordered','shuffles','shuffle_known','valid_ref','native_carrier');saved={n:deepcopy(getattr(self,n)) for n in fields};self.emit('capture');self.grant_action(expected=expected,force=True);self.state()
  if positive:self.emit('assert_choices_consumed')
  self.emit('restore')
  for n,v in saved.items():setattr(self,n,v)
  self.done()
 def tap_named(self,r,tool='tapper'):
  q=self.objects[tool]['player'];fee=[0,0,0,0,0,1] if self.objects[tool]['name']=='Scepter of Dominance' else [1,0,0,0,0,0];self.fund(q,fee);self.emit('choose_target',r,player=q);self.emit('activate',tool,value=1);self.wallet[q]=list(ZERO);self.tapped[tool]=1;self.emit('assert_stack',value=1);self.settle();self.tapped[r]=1;self.done()
 def type_change(self,r,added=False):
  q=self.foe
  if self.csvid in (8484,8559):self.emit('choose_dialog',player=q,value=0)
  self.emit('choose_target',r,player=q);self.emit('choose_dialog',player=q,value=0 if added else 1);self.emit('activate','typechanger',value=1);self.tapped['typechanger']=1;self.emit('assert_stack',value=1);self.settle();self.type_overrides[r]={'ALL'} if added else set();self.done()
 def blank_target(self,r='source'):
  self.cast_paid('blank',targets=() if self.objects['blank']['name']=='Humility' else (r,));self.settle();self.enter('blank')
  if self.objects['blank']['name']=='Humility':self.humility=True
  else:self.blanked.add(r);self.auras['blank']=r
  self.done()
 def probe(self,r='payment',allowed=False):
  if self.csvid==3725:self.fund(self.objects[r]['player'],[1,0,0,0,0,0])
  self.emit('cast',r,value=int(allowed));self.emit('assert_stack',value=int(allowed));self.emit('require_card',r,prop='in_hand',value=int(not allowed));self.done()
 def rain_payment(self,spell='payment',land='subject'):
  p=self.owner
  if p==0:self.emit('choose_mana_source','native_carrier');self.emit('choose_target',land,player=p)
  self.emit('cast',spell,value=1);self.move(spell,'stack');self.move(land,'graveyard');self.emit('assert_stack',value=1);self.state();self.settle();self.move(spell,'graveyard');self.wallet[p][1]+=3;self.done()
 def rain_locked_probe(self,spell,land):
  fields=('objects','owners','wallet','tapped','damage','plus','auras','library','ordered','shuffles','shuffle_known');saved={n:deepcopy(getattr(self,n)) for n in fields};self.emit('capture')
  if self.owner==0:self.emit('choose_mana_source','native_carrier');self.emit('choose_target',land,player=self.owner)
  self.emit('cast',spell,value=0);self.emit('assert_stack',value=0);self.observe(spell,'in_hand',1);self.state();self.emit('restore')
  for n,v in saved.items():setattr(self,n,v)
  self.done()
 def rain_run(self):
  k,p=self.mode,self.owner
  if k=='land_before':self.emit('play_land','subject',value=1);self.enter('subject');self.done()
  if k=='offturn':self.emit('turn',player=self.foe);self.current=self.foe
  if k in ('suppression','damping','heartstone'):
   self.emit('turn',player=self.foe);self.current=self.foe;self.cast_paid('modifier');self.settle();self.enter('modifier');self.done()
  self.cast_paid('source')
  if k=='countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();self.probe();return
  self.settle();self.add_source()
  if k=='paid':return
  if k=='expired':self.emit('cleanup');self.emit('refresh');self.native_carrier=False;self.done();self.probe();return
  if k=='land_replayed':
   self.cast_paid('bounce_land',targets=('subject',));self.settle();self.move('bounce_land','graveyard');self.move('subject','hand');self.emit('bind_hand','subject',player=p,value=self.rows['Plains']['csvid'],index=-1);self.emit('play_land','subject',value=1);self.enter('subject');self.done();self.rain_locked_probe('payment','subject');return
  if k in ('land_after','land_acquired'):
   self.rain_payment();self.cash_cast('spent_black')
   if k=='land_after':self.emit('play_land','later_land',value=1);self.enter('later_land')
   else:
    self.cast_paid('annex',targets=('later_land',));self.settle();self.enter('annex');self.auras['annex']='later_land';self.objects['later_land']['player']=p;self.emit('bind_permanent','later_land',player=p,value=self.rows['Plains']['csvid'],index=-1)
   self.done();self.rain_locked_probe('payment2','later_land');return
  if k=='tapped_cost':self.tap_named('subject')
  if k in ('suppression','damping','transport_control'):
   self.fund(p,[2 if k=='suppression' else 0,0,0,0,0,0]);self.fork_action(positive=k=='transport_control');return
  self.grant_action();self.emit('assert_choices_consumed');self.done()
  if k=='multiple_costs':self.recipient='subject2';self.grant_action();self.emit('assert_choices_consumed');self.done()
  if k=='ability_counter':self.fund(self.foe,self.cost('ability_counter'));self.emit('cast','ability_counter',value=0);self.done()
 def run(self):
  c,k,p,q=self.csvid,self.mode,self.owner,self.foe;self.emit('turn',player=p);self.emit('present_ai_dialogs',value=1);self.fund(0,ZERO);self.fund(1,ZERO);self.done()
  if c==3862:self.rain_run();return
  self.cast_paid('source')
  if k=='countered':self.cast_paid('counter',response=True);self.settle(response=True);self.move('counter','graveyard');self.move('source','graveyard');self.done();self.probe();return
  self.settle();self.add_source()
  if k=='paid':return
  if k!='source_fresh':self.next_turn();self.next_turn()
  if c==4727 and self.objects['subject']['zone']=='hand':self.emit('play_land','subject',value=1);self.enter('subject');self.done()
  if k in ('bounced','replayed','destroyed','exiled'):
   power=self.stats()[0] if c in CREATURES else 0;self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','hand' if k in ('bounced','replayed') else 'exile' if k=='exiled' else 'graveyard')
   if k=='exiled' and c in CREATURES:self.life[p]+=max(0,power)
   self.done()
   if k!='replayed':self.probe();return
   self.emit('bind_hand','source',player=p,value=c,index=-1)
   if c==4727:self.next_turn();self.next_turn()
   self.cast_paid('source');self.settle();self.add_source()
   if c==4727:self.emit('play_land','replacement',value=1);self.enter('replacement');self.recipient='replacement';self.done()
  if k=='reentry':
   self.next_turn();self.next_turn();self.cast_paid('blink',targets=('source',));self.settle();self.move('blink','graveyard');self.move('source','exile');self.add_source();self.emit('play_land','replacement',value=1);self.enter('replacement');self.recipient='replacement';self.done()
  if k=='entry_counter_denied':self.fund(q,self.cost('entry_counter'));self.emit('cast','entry_counter',value=0);self.done();return
  if k in ('control','control_return'):
   self.next_turn();self.cast_paid('theft',targets=('source',));self.settle();self.enter('theft');self.auras['theft']='source';self.objects['source']['player']=q;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=q,value=c,index=-1);self.valid_ref=True
   if k=='control_return':self.cast_paid('restore_control',targets=('theft',));self.settle();self.move('restore_control','graveyard');self.move('theft','graveyard');self.objects['source']['player']=p;self.valid_ref=False;self.done();self.emit('bind_permanent','source',player=p,value=c,index=-1);self.valid_ref=True
  if k=='offturn':self.next_turn()
  if k in ('humility','humility_restore','lignify','lignify_restore','recipient_lignify','snake_lignify','snake_humility'):
   self.blank_target('subject' if k=='recipient_lignify' else 'own_snake' if k=='snake_lignify' else 'source')
   if k.endswith('restore'):self.cast_paid('restore',targets=('blank',));self.settle();self.move('restore','graveyard');self.move('blank','graveyard');self.humility=False;self.blanked.clear();self.done()
   elif c==7076 or k=='recipient_lignify' and c in (8559,13311,3725,7364):
    if k=='recipient_lignify':
     # Isolate the blanked creature by tapping the other possible mana source.
     self.tap_named('source')
     if c==3725:self.grant_action(expected=False);self.done()
    self.probe();return
   elif k not in ('snake_lignify',):self.fork_action(expected=self.grant_allowed(),positive=self.grant_allowed());return
  if k=='snake_counter':self.cast_paid('layer',targets=('own_snake',));self.settle();self.move('layer','graveyard');self.plus['own_snake']=1;self.done()
  if k in ('type_added','type_removed','type_restore','provider_type_removed','snake_type_removed','snake_type_restored','snake_type_added','type_added_other','auto_payment_other'):
   self.type_change('source' if k in ('provider_type_removed','auto_payment_other') else 'own_snake' if k in ('snake_type_removed','snake_type_restored') else 'subject',added=k in ('type_added','snake_type_added','type_added_other'))
   if k in ('type_restore','snake_type_restored'):self.next_turn()
  if k=='source_itself':self.recipient='source'
  if k in ('recipient_fresh','fresh_other_cost') and self.objects[self.recipient]['zone']=='hand':
   if c==7076:self.emit('play_land',self.recipient,value=1)
   else:self.cast_paid(self.recipient);self.settle();self.fresh_recipient=True
   self.enter(self.recipient);self.done()
  if k in ('source_tapped','recipient_tapped','tapped_other_cost'):self.tap_named('source' if k=='source_tapped' else self.recipient)
  if k in ('recipient_tapped','recipient_fresh','repeat_denied','type_removed','snake_only') and c in (8559,13311,3725,7364):self.tap_named('source','tapper2' if 'tapper2' in self.objects else 'tapper')
  if k in ('recipient_tapped','recipient_fresh','type_removed','snake_only') and c!=8484 and (self.tapped[self.recipient] or self.fresh_recipient or not self.grant_allowed()):self.probe();return
  if k in ('protected_cost','protected_other_cost'):
   self.cast_paid('shield',targets=() if c in (7076,4727) else (self.recipient,));self.settle();self.enter('shield')
   if c not in (7076,4727):self.auras['shield']=self.recipient
   self.done()
  if k in ('suppression','damping','heartstone'):
   if self.current!=q:self.next_turn()
   self.cast_paid('modifier');self.settle();self.enter('modifier');self.done()
  if k in ('suppression','damping','transport_control'):
   self.fund(self.objects[self.recipient]['player'],[2 if k=='suppression' else 0,0,0,0,0,0]);self.fork_action(positive=k=='transport_control');return
  if k in ('auto_payment','auto_payment_other'):
   if k=='auto_payment' and c in (8559,13311,3725,7364):self.tap_named('source')
   if c==3725:self.fund(p,[1,0,0,0,0,0])
   fields=('objects','owners','wallet','tapped','damage','plus','auras','library','ordered','shuffles','shuffle_known');saved={n:deepcopy(getattr(self,n)) for n in fields};self.emit('capture')
   if p==0:
    self.emit('choose_mana_source','subject' if c==7076 else 'source')
    if c!=7076:self.emit('choose_target',self.recipient,player=p)
   elif c in (4727,8559,13311,3725,7364):self.emit('choose_target',self.recipient,player=p)
   self.emit('cast','payment',value=1);col,n=self.grant_output();self.wallet[p][col]+=n;self.wallet[p]=self.pay_from_pool(p,self.cost('payment'))[0];self.move('payment','stack')
   if c==8484:self.move(self.recipient,'graveyard')
   else:self.tapped[self.recipient]=1
   self.emit('assert_stack',value=1);self.observe('payment','in_hand',0);self.state();self.emit('assert_choices_consumed');self.emit('restore')
   for n,v in saved.items():setattr(self,n,v)
   self.done();return
  if k in ('snake_combat','snake_defend','snake_lord_removed_combat'):
   if k=='snake_lord_removed_combat':self.cast_paid('answer',targets=('source',));self.settle();self.move('answer','graveyard');self.move('source','graveyard');self.done()
   defend=k=='snake_defend'
   if defend:self.next_turn()
   a,b=('combat_peer','own_snake') if defend else ('own_snake','combat_peer');self.emit('begin_attackers');self.emit('attack',a,value=1);self.tapped[a]=1;self.emit('finish_attackers');self.settle();self.emit('begin_blockers');self.emit('block',b,other=a,value=1);self.emit('advance_combat');self.emit('combat_damage');self.settle();self.emit('end_combat');self.damage['own_snake']=1;self.damage['combat_peer']=2
   if k=='snake_lord_removed_combat':self.move('own_snake','graveyard')
   self.done();return
  self.grant_action();self.emit('assert_choices_consumed');self.done()
  if k in ('spend','repeat_denied'):self.cash_cast('payment',topup=c==3725)
  if k=='repeat_denied':self.probe('probe2');return
  if k=='repeat_untap':
   self.cast_paid('untap',targets=(self.recipient,));self.emit('choose_dialog',player=q,value=1);self.settle();self.move('untap','graveyard');self.tapped[self.recipient]=0;self.done();self.grant_action();self.emit('assert_choices_consumed');self.done()
  if k=='repeat_other':self.cash_cast('payment');self.cast_paid('subject2');self.settle();self.enter('subject2');self.recipient='subject2';self.done();self.grant_action();self.emit('assert_choices_consumed');self.done();self.cash_cast('payment2')
  if k=='ability_counter':self.fund(q,self.cost('ability_counter'));self.emit('cast','ability_counter',value=0);self.done()

def Board(c,name,mode,owner,rows,oracle):return GrantMatrix(c,name,mode,owner,rows,oracle) if mode in MATRIX_MODES[c] else _PilotBoard(c,name,mode,owner,rows,oracle)
def expand(name,c,d,s,selected,rows,oracle):
 out=_PilotExpand(name,c,d,s,selected,rows,oracle)
 for r in out:
  if r['_recipe']['variant'].rsplit('_',1)[0] in MATRIX_MODES[c]:r['_recipe']['covered_clauses']=d['oracle_text'].splitlines()+['Whole source identity, actual own/foreign provider and recipient costs, current type/control/layers, all printed output colors, lifecycle, spell counters, real payment/repeat/untap and timing/modifiers. Overlaid sacrifices all old own lands before replacement land play. Rain locks recipient set at resolution through actual new land entry, acquisition, bounce/replay and cleanup; bounded snapshot checks all effects BEFORE restore with no later game action. Sachi other-own-Snake bonus and own-Shaman grant are independent.'];r['_recipe']['untested_components']=['Arbitrary multiplayer excluded. Native provider/carrier objects are transport only; no synthetic rules history. Exact paired original/isolated evidence and whole Oracle are required for every genuine bug; no fixture, unavailable input, ignored choice or discretionary AI slot preference Known.']
 return out
